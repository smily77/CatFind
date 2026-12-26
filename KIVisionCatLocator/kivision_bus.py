"""KIVisionCatLocator als Busgeraet (Phase 3).

Der Pi verhaelt sich auf dem xCom-Bus wie ein ESP32-Sensor:
  * HB alle 10 s (hbPayload, IP-Oktett + Periode)
  * settingsReport beim Start, auf settingsRequest und nach jeder Aenderung
  * poseReport auf poseRequest (bis Phase 4 ohne gueltige Pose)
  * visionObserved: bewegte Spuren der Kamera in Welt-mm (Phase 5B)
  * fireInhibit: Feuersperre fuer alle Aktoren, solange eine Person sicher
    erkannt ist (PersonGuard in kivision_web.py)
  * Kommandos: cmdSetSetting (stgCamAi = KI-Erkennung, stgActive = Ruhemodus),
    cmdReboot (startet das Programm neu, systemd holt es zurueck)
  * Debug-Text auf den Text-Multicast -> VPS-Debugfenster

Settings wie beim CatCam (hwDef.h dort): stgCamAi persistiert (steckt in der
Web-Konfiguration als detect.enabled), stgActive bewusst nicht - nach einem
Neustart ist das Geraet immer aktiv, cmdReboot ist also zugleich "zurueck auf
normal".
"""

import math
import os
import threading
import time

from xcom import Bus

HB_PERIOD_MS = 10000     # == periodeForHB der CatCam; VPS erwartet 10 s fuer Kameras
REJOIN_S = 60            # Multicast-Mitgliedschaft auffrischen (WLAN-Abrisse)
VPS_RETRY_S = 60.0       # VPS-Adresse noch unbekannt -> so oft beim Manager nachfragen
VPS_RECHECK_S = 6 * 3600.0  # bekannt -> selten nachfragen (VPS-IP koennte wechseln)
MANAGER_OCTET = 180      # feste IP des Managers (xComDef: device[Manager].IP), bis sein HB kam
DEDUP_S = 1.5            # CatIdent sendet jede catDetected doppelt (40 ms Abstand)
WORLD_MAX_MM = 1000000   # unplausible Weltpunkte (Horizont) gar nicht erst packen
INHIBIT_REPEAT_S = (0.3, 0.8)  # fireInhibit zusaetzlich so spaet nochmals senden


class BusNode:
    def __init__(self, defs, get_ai, set_ai, on_active, on_target=None, on_shot=None,
                 on_vps=None, vps_known=None):
        """get_ai()/set_ai(bool): KI-Erkennung lesen/setzen (persistiert die
        Web-Konfiguration). on_active(bool): Ruhemodus umschalten.
        on_target(msg, kind, payload): ein Sensor meldet ein Ziel (kind
        "observed", posPayload) bzw. das Modell eine Katze ("detected",
        catDetectedPayload) - daraus entstehen die Radar-Bilder."""
        self.x = defs
        self.id = defs.KIVision
        self.bus = Bus(defs, self.id)
        self._get_ai, self._set_ai, self._on_active = get_ai, set_ai, on_active
        self._on_target = on_target
        self._on_shot = on_shot
        # VPS-Adresse vom Manager lernen (vpsRequest/vpsReport): on_vps(ip, port) speichert,
        # vps_known() sagt, ob schon eine bekannt ist (dann nur noch selten nachfragen).
        self._on_vps = on_vps
        self._vps_known = vps_known or (lambda: False)
        self.active = True
        self.supported = (1 << defs.stgCamAi) | (1 << defs.stgActive)
        self.actions = 0
        self.last_cmd = ""
        self.vision_tx = 0
        self.inhibit_tx = 0
        self.mower_tx = 0
        self.hb_tx = 0
        self._last_det = {}     # (Absender, Code) -> (Zeit, Payload) fuer den Doppel-Filter
        self.started = time.time()
        self._lock = threading.Lock()
        self._stop = threading.Event()

    # -- Zustand -----------------------------------------------------------
    def values(self):
        v = 0
        if self._get_ai():
            v |= 1 << self.x.stgCamAi
        if self.active:
            v |= 1 << self.x.stgActive
        return v

    def status(self):
        return {
            "id": self.id,
            "ip": self.bus.ip,
            "active": self.active,
            "ai": bool(self._get_ai()),
            "tx": self.bus.stats["tx"],
            "rx": self.bus.stats["rx"],
            "bad": self.bus.stats["bad"],
            "rx_age": (round(time.time() - self.bus.stats["last_rx"], 1)
                       if self.bus.stats["last_rx"] else None),
            "peers": len(self.bus.device_ips),
            "last_cmd": self.last_cmd,
            "vision_tx": self.vision_tx,
            "inhibit_tx": self.inhibit_tx,
            "hb_tx": self.hb_tx,
        }

    # -- Senden ------------------------------------------------------------
    def send_hb(self):
        self.hb_tx += 1
        self.bus.broadcast(self.x.HB, self.x.pack("hbPayload", ip=self.bus.octet,
                                                   HBperiode=HB_PERIOD_MS))

    def send_settings(self):
        self.bus.broadcast(self.x.settingsReport, self.x.pack(
            "settingsPayload", supported=self.supported, values=self.values(),
            actions=self.actions))

    def send_pose(self):
        # Phase 4 (Homographie) liefert die Pose; bis dahin ehrlich "ungueltig".
        self.bus.broadcast(self.x.poseReport, self.x.pack(
            "worldPosePayload", validWorldPose=0, worldX=0, worldY=0, heading=0.0, mirror=1))

    def send_vision(self, wx, wy, width, sensor=0):
        """Bewegtes Ziel am Boden (Welt-mm) als visionObserved - nicht als
        catObserved, auf das die PowerActors ohne Absender-Pruefung feuern."""
        if not hasattr(self.x, "visionObserved"):
            return                      # alter Header ohne den Code: lieber nichts senden
        if not all(math.isfinite(v) and abs(v) < WORLD_MAX_MM for v in (wx, wy, width)):
            return                      # sonst struct.error beim Packen
        self.bus.broadcast(self.x.visionObserved, self.x.pack(
            "posPayload", x=wx, y=wy, radius=0.0, angle=0.0, targetSpeed=0, res=width,
            worldX=wx, worldY=wy, worldValid=1, sensor=sensor))
        self.vision_tx += 1

    def send_inhibit(self, reason, hold_ms, score, world=None):
        """Feuersperre fuer alle Aktoren (fireInhibit, Multicast). Die Aktoren
        sperren hold_ms ab Empfang; wer sie halten will, sendet erneut."""
        if not hasattr(self.x, "fireInhibit"):
            return                      # alter Header ohne den Code
        ok = bool(world) and all(math.isfinite(v) and abs(v) < WORLD_MAX_MM for v in world)
        wx, wy = (int(world[0]), int(world[1])) if ok else (0, 0)
        payload = self.x.pack(
            "fireInhibitPayload", reason=reason, holdMs=hold_ms,
            score=max(0, min(100, int(score))), worldValid=int(ok), worldX=wx, worldY=wy)
        self.bus.broadcast(self.x.fireInhibit, payload)
        # 2026-11-30: die ERSTE Sperre nach einer Pause kam beim Manager oft nicht an
        # (7 von ~16 Sperr-Beginnen seit 21.11., Sperre 2-6 s zu spaet oder gar nicht).
        # Darum dieselbe Meldung kurz danach nochmals - eine doppelte Sperre schadet
        # nicht (verlaengert nur), zeitlich gestaffelt statt am Stueck, falls der
        # Verlust an einem kurzen Funkloch / Stromsparfenster haengt.
        for delay in INHIBIT_REPEAT_S:
            t = threading.Timer(delay, self.bus.broadcast, (self.x.fireInhibit, payload))
            t.daemon = True
            t.start()
        self.inhibit_tx += 1

    def send_mower(self, state, night, lawn, conf, since_s, day=False):
        """Dock-Zustand des Rasenmaehers (mowerState, Broadcast). Entscheiden,
        ob er maeht, tut der Cat Identifier."""
        if not hasattr(self.x, "mowerState"):
            return                      # alter Header ohne den Code
        dock = {"home": self.x.mowDockHome, "away": self.x.mowDockAway}.get(
            state, self.x.mowDockUnknown)
        flags = (self.x.mowFlagNight if night else 0) | (self.x.mowFlagLawn if lawn else 0)
        if day:
            flags |= getattr(self.x, "mowFlagDay", 0)
        self.bus.broadcast(self.x.mowerState, self.x.pack(
            "mowerStatePayload", dock=dock, flags=flags, conf=max(0, min(100, int(conf))),
            sinceS=max(0, min(65535, int(since_s)))))
        self.mower_tx += 1

    def request_vps(self):
        """VPS-Adresse beim Manager erfragen: Unicast (kommt auch bei schlechtem
        Multicast-Empfang an) und zusaetzlich Broadcast."""
        if not hasattr(self.x, "vpsRequest"):
            return                      # alter Header ohne den Code
        self.bus.unicast(self.x.vpsRequest, b"",
                         self.bus.device_ips.get(self.x.Manager, MANAGER_OCTET))
        self.bus.broadcast(self.x.vpsRequest)

    def text(self, line):
        self.bus.text("KIVision: " + line)

    # -- Aenderungen aus der Weboberflaeche --------------------------------
    def settings_changed(self):
        self.send_settings()

    # -- Empfang -----------------------------------------------------------
    def _handle(self, m):
        x = self.x
        if m.code == x.settingsRequest:
            self.send_settings()
        elif m.code == x.poseRequest:
            self.send_pose()
        elif m.code in (x.catObserved, x.catDetected) and self._on_target:
            kind, name = (("observed", "posPayload") if m.code == x.catObserved
                          else ("detected", "catDetectedPayload"))
            # catDetected kommt vom CatIdent doppelt, beide Codes zusaetzlich
            # als Unicast-Kopie vom Manager (forwardToKIVision) -> nur einmal.
            if self._duplicate(m):
                return
            p = x.unpack_prefix(name, m.payload)
            if p:
                self._on_target(m, kind, p)
        elif m.code == getattr(x, "catHit", None) and self._on_shot:
            # Schuss eines Aktors (PA2 schickt beim Feuerbeginn Multicast + Unicast-Kopie)
            if self._duplicate(m):
                return
            p = x.unpack_prefix("posPayload", m.payload)
            if p:
                self._on_shot(m, p)
        elif m.code == getattr(x, "vpsReport", None) and self._on_vps:
            v = x.unpack("vpsPayload", m.payload)
            if v and m.sender == x.Manager:
                self._on_vps("%d.%d.%d.%d" % (v["ip0"], v["ip1"], v["ip2"], v["ip3"]), v["port"])
        elif m.code == x.commandMsg:
            c = x.unpack("cmdPayload", m.payload)
            if c:
                self._command(m, c["cmd"], c["info"])

    def _duplicate(self, m):
        """Zweite Kopie einer Ziel-Meldung (gleicher Absender und Code, gleiche
        Payload innerhalb DEDUP_S) - so dedupen auch Manager und CatCam."""
        now = time.monotonic()
        with self._lock:
            key = (m.sender, m.code)
            last = self._last_det.get(key)
            self._last_det[key] = (now, m.payload)
        return last is not None and last[1] == m.payload and now - last[0] < DEDUP_S

    def _command(self, m, cmd, info):
        x = self.x
        with self._lock:
            self.last_cmd = "%s cmd=%d info=%d von #%d" % (
                time.strftime("%H:%M:%S"), cmd, info, m.sender)
        if cmd == x.cmdSetSetting:
            idx, on = (info & 0xFFFFFFFF) >> 1, bool(info & 1)
            if idx < 16 and (self.supported >> idx) & 1:
                if idx == x.stgCamAi:
                    self._set_ai(on)
                    self.text("KI-Erkennung " + ("an" if on else "aus"))
                elif idx == x.stgActive:
                    self.active = on
                    self._on_active(on)
                    self.text("aktiv" if on else "Ruhemodus (nur HB)")
                self.send_settings()
        elif cmd == x.cmdReboot:
            self.text("Neustart per Kommando (cmdReboot) ...")
            threading.Thread(target=self._restart, daemon=True).start()

    def _restart(self):
        time.sleep(0.3)
        # Prozess beenden - systemd (Restart=always) startet ihn neu. Kamera und
        # Coral werden dabei sauber freigegeben, der Pi selbst bootet nicht.
        os._exit(0)

    # -- Lauf ----------------------------------------------------------------
    def start(self):
        self.bus.start(self._handle)
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        self.send_hb()
        self.send_settings()
        self.send_pose()
        self.text("online, IP %s, KI %s" % (self.bus.ip, "an" if self._get_ai() else "aus"))
        self.request_vps()
        last_hb = last_join = last_vps = time.monotonic()
        while not self._stop.wait(0.5):
            now = time.monotonic()
            # Jeder Fehler hier haette sonst den HB-Thread fuer immer beendet.
            try:
                if now - last_hb >= HB_PERIOD_MS / 1000.0:
                    last_hb = now
                    self.send_hb()
                if now - last_vps >= (VPS_RECHECK_S if self._vps_known() else VPS_RETRY_S):
                    last_vps = now
                    self.request_vps()
                if now - last_join >= REJOIN_S:
                    last_join = now
                    self.bus.rejoin()
            except Exception as exc:                          # noqa: BLE001
                print("[bus] HB/Rejoin-Fehler: %r" % exc, flush=True)
