// =====================================================================
//  EPFCore.h -- gemeinsamer Kern der Turm-Programme EPF0 / EPF1
// ---------------------------------------------------------------------
//  Programmname: <Turm>_<Koepfe von unten>_<Funktion>_6_3_0, siehe EPF/README.md.
//  Das Programm setzt VOR dem Einbinden:
//    EPF_TURM      0 oder 1 (Hardware in EPFHw.h)
//    EPF_PROGRAM   Programmname (Text), z.B. "EPF1_IR1_IRSpot_6_3_0"
//    MODE_NAME     Kurzname der Funktion fuer Meldungen, z.B. "IR"
//    MODE_STG      eigene Einstellungs-Bits (stg...), MODE_ACTIONS eigene Aktionen (act...)
//    EPF_HEADS     montierte Koepfe von unten, '+' getrennt (Kuerzel aus EPF/Koepfe.md), z.B. "TH1+SP1"
//    MODE_ROLES    role*-Bits (xComDef6_3.h), die gelten, wenn alle Koepfe da sind
//    MODE_ACT_RANGE_MM / MODE_ACT_MIN_MM / MODE_COV_LEFT_DEG / MODE_COV_RIGHT_DEG /
//    MODE_COV_RANGE_MM   optional, fuer roleReport (Default 0)
//    MODE_PAN_LIMIT_DEG  optional: Pan zusaetzlich auf +/- so viel um die 0 begrenzen
//    MC_QUEUE_LEN  optional: Multicast-Warteschlange (Meldungen, die nicht verloren gehen duerfen)
//    EPF_HEAD_TH1  wenn der Tilt-Kopf TH1 montiert ist (sonst gibt es keinen Tilt)
//  und stellt die Kopf-Funktionen bereit (siehe "Schnittstelle zum Kopf" unten).
//  setup()/loop() des Programms rufen epfSetup()/epfLoop().
//
//  Kern, fuer alle Koepfe gleich:
//  - WLAN per DHCP, HB, OTA, Einstellungen/Aktionen wie die anderen Geraete
//  - Beim Start faehrt der Turm auf 0 (Pan-0 aus NVS, Default 2048; mit TH1 auch Tilt 0)
//  - Welt-Pose (NVS, poseReport, manuelle Pose 24-27 generisch in xComProc)
//  - Stell-Protokoll fuer das CYD (EPFStell.h)
//
//  Kommandos (commandMsg an den Turm), Kern:
//    cmdClearPose (19)    Pose vergessen
//    cmdRichtung  (1)     info = Pan-Winkel in Grad*10 relativ zur 0 (z.B. 900 = +90 Grad)
//    cmdAdjustAngle (3)   info = neue Pan-0 in Servo-Ticks (0..4095), gespeichert, faehrt hin
//  plus die des Kopfs (Scan: cmdCalibrate 18 = Rundumscan + Lokalisierung).
//  Seriell (115200): ? Hilfe | p Servos | b IDs | a <grad> | t <grad> (TH1) | 0 | z <ticks> | f/F + Kopf
// =====================================================================
#pragma once

#if !defined(EPF_PROGRAM) || !defined(MODE_NAME) || !defined(MODE_STG) || !defined(MODE_ACTIONS)
  #error "Vor #include <EPFCore.h>: EPF_PROGRAM, MODE_NAME, MODE_STG, MODE_ACTIONS setzen"
#endif
#if !defined(EPF_HEADS) || !defined(MODE_ROLES)
  #error "Vor #include <EPFCore.h>: EPF_HEADS (z.B. \"IR1\") und MODE_ROLES (role*-Bits) setzen"
#endif
#ifndef MODE_ACT_RANGE_MM
#define MODE_ACT_RANGE_MM  0
#endif
#ifndef MODE_ACT_MIN_MM
#define MODE_ACT_MIN_MM    0
#endif
#ifndef MODE_COV_LEFT_DEG
#define MODE_COV_LEFT_DEG  0
#endif
#ifndef MODE_COV_RIGHT_DEG
#define MODE_COV_RIGHT_DEG 0
#endif
#ifndef MODE_COV_RANGE_MM
#define MODE_COV_RANGE_MM  0
#endif
#define ROLE_RECHECK_MS    60000UL     // Koepfe so oft neu pruefen (nur wenn kein Scan laeuft)

#include <Arduino.h>
#include <xComDef6_3.h>
#include "EPFHw.h"
#include <Wire.h>
#include <WiFiUdp.h>
#include <Preferences.h>
#include <Adafruit_NeoPixel.h>
#include <FeetechBus.h>
#include <FeetechST3020.h>
#include <FeetechSC15.h>

// --- Einstellungen fuer xComProc -------------------------------------------------------
#define hostName      EPF_NAME
#define periodeForHB  10000            // ms zwischen zwei Heartbeats
#define HB_BLINK_MS   150
#define STG_SUPPORTED ((1u<<stgHbLed)|MODE_STG)
#define STG_DEFAULT   ((1u<<stgHbLed)|MODE_STG)
#define STG_PERSIST   ((1u<<stgHbLed)|MODE_STG)
#define STG_ACTIONS   MODE_ACTIONS
#define DEBUG true

byte ID = EPF_ID;

#if pixelPin >= 0
Adafruit_NeoPixel pixel(1, pixelPin, NEO_RGB + NEO_KHZ800);
#endif
FeetechBus    servoBus(Serial1);
FeetechST3020 pan(servoBus, panServoID);
#ifdef EPF_HEAD_TH1
#include "EPFHeadTH1.h"
FeetechSC15   tilt(servoBus, tiltServoID);   // Kopf TH1
#endif

#define USE_VPS_LOCALIZE
#include <xComProc6_3.h>

// --- Schnittstelle zum Kopf (im Programm umgesetzt) ------------------------------------
void        modeSetup();
void        modeLoop();
bool        modeCommand(const cmdPayload& c);   // true = erledigt
void        modeObservation(const xMsg& m);     // jede Multicast-Meldung
const char* modeHelp();
bool        modeSerial(char c, float arg);      // true = erledigt
void        requestScan(int step);              // Stell-Protokoll SCAN; ohne Scan nur Meldung
// Ist der Kopf mit diesem Kuerzel da? checkable = false: nicht pruefbar, gilt als vorhanden.
// TH1 prueft der Kern selbst; alle anderen Kuerzel aus EPF_HEADS fragt er hier.
bool        modeHeadCheck(const char* kuerzel, bool& checkable);

uint16_t panOrigin = panServoOrigin;    // Pan-0 in Ticks (NVS EPF_NVS/"panOrg")
bool     hadNVSpose = false;
unsigned long bootMs = 0, lastHBms = 0, hbBlinkUntil = 0;
uint16_t panGoal = panServoOrigin;      // zuletzt befohlene Pan-Stellung (Ticks)
bool     busy = false;                  // langer Ablauf (Scan) laeuft
WiFiUDP  stellUdp;

// ----------------------------------------------------------------- Hilfen
void writelnComment(String comment) { if (DEBUG) Serial << comment << endl; }
void writeComment(String comment)   { if (DEBUG) Serial << comment; }

void say(const String& s) { Serial.println(s); sendUdpTextln(String(EPF_NAME) + ": " + s); }

void setPix(uint32_t rgb) {
#if pixelPin >= 0
  pixel.setPixelColor(0, pixel.Color((rgb >> 16) & 0xFF, (rgb >> 8) & 0xFF, rgb & 0xFF));
  pixel.show();
#else
  (void)rgb;
#endif
}
uint32_t idleColor() { return myPose.validWorldPose ? 0x001000 : 0x100000; }

uint16_t clampPan(int32_t ticks) {
#ifdef MODE_PAN_LIMIT_DEG                 // der Kopf begrenzt zusaetzlich um die 0 (z.B. IR in der Hecke)
  const int32_t lim = (int32_t)(MODE_PAN_LIMIT_DEG * PAN_TICKS_PER_DEG);
  ticks = constrain(ticks, (int32_t)panOrigin - lim, (int32_t)panOrigin + lim);
#endif
  return (uint16_t)constrain(ticks, PAN_PHYS_MIN, PAN_PHYS_MAX);
}
uint16_t panDegToTicks(float deg) { return clampPan(lroundf(panOrigin + deg * PAN_TICKS_PER_DEG)); }
float panTicksToDeg(uint16_t t) { return ((int32_t)t - (int32_t)panOrigin) / PAN_TICKS_PER_DEG; }
#ifdef EPF_HEAD_TH1
uint16_t tiltDegToTicks(float deg) {
  deg = constrain(deg, -TILT_LIMIT_DEG, TILT_LIMIT_DEG);
  return (uint16_t)constrain((int32_t)lroundf(tiltServoOrigin + deg * TILT_TICKS_PER_DEG), 0, TILT_TICKS_MAX);
}
#endif
// Tilt auf 0 - ohne TH1 nichts
void tiltHome(uint16_t timeMs) {
#ifdef EPF_HEAD_TH1
  tilt.moveTime(tiltDegToTicks(0), timeMs, 400);
#else
  (void)timeMs;
#endif
}

void sendHB() {
  hbPayload hb; hb.ip = getLastIpByte(); hb.HBperiode = periodeForHB;
  broadcastMsg(HB, hb);
  lastHBms = millis();
  if (settingOn(stgHbLed)) hbBlinkUntil = millis() + HB_BLINK_MS;
}

void panTo(uint16_t ticks, uint16_t timeMs, uint16_t speed) {
  panGoal = clampPan(ticks);
  pan.moveTime(panGoal, timeMs, speed);
}

void goHome(uint16_t timeMs = 1500) {
  panTo(panOrigin, timeMs, 400);
  tiltHome(timeMs);
}

// ----------------------------------------------------------------- Pan-0 (NVS)
static void loadOrigin() {
  Preferences p; p.begin(EPF_NVS, true);
  panOrigin = p.getUShort("panOrg", panServoOrigin);
  p.end();
  if (panOrigin > 4095) panOrigin = panServoOrigin;
}
static void saveOrigin() {
  Preferences p; p.begin(EPF_NVS, false);
  p.putUShort("panOrg", panOrigin);
  p.end();
}

// --- Servo-Mitte auf die Ist-Stellung legen (STS-Offset im Servo-EEPROM) -------------
// Das Pan-Fenster (PAN_PHYS_MIN/MAX, 2048 +/-170 Grad) liegt in Servo-Ticks. Lag die 0
// weit neben 2048 (z.B. 3403), reichte das Fenster einseitig nur bis +50,9 Grad. Die
// STS-Servos haben einen Positions-Offset (Register 0x1F, Bit 11 = Vorzeichen, Ist = Roh - Offset):
// damit meldet er die aktuelle Stellung als 2048, die 0 sitzt mittig im Fenster.
#define STS_ADDR_OFS  0x1F
#define STS_ADDR_LOCK 0x37
static bool stsReadOfs(int16_t& o) {
  uint8_t b[2] = {0, 0};
  if (!servoBus.readData(panServoID, STS_ADDR_OFS, 2, b)) return false;
  uint16_t r = (uint16_t)b[0] | ((uint16_t)b[1] << 8);
  o = (r & 0x800) ? -(int16_t)(r & 0x7FF) : (int16_t)(r & 0x7FF);
  return true;
}
static bool stsWriteOfs(int16_t o) {
  uint16_t r = o < 0 ? (uint16_t)(((-o) & 0x7FF) | 0x800) : (uint16_t)(o & 0x7FF);
  uint8_t lk = 0, b[2] = {(uint8_t)(r & 0xFF), (uint8_t)(r >> 8)};
  servoBus.writeData(panServoID, STS_ADDR_LOCK, &lk, 1); delay(10);
  bool ok = servoBus.writeData(panServoID, STS_ADDR_OFS, b, 2); delay(20);
  lk = 1; servoBus.writeData(panServoID, STS_ADDR_LOCK, &lk, 1); delay(10);
  return ok;
}
// Ist-Stellung wird Servo-Mitte 2048 = Pan-0 (gespeichert). Rueckgabe false = Pan-0 bleibt.
bool centerServoHere() {
  uint16_t p = 0; int16_t o = 0;
  if (!pan.readPresentPosition(p) || !stsReadOfs(o)) { say("Zentrieren: Pan antwortet nicht"); return false; }
  const int d = (int)p - 2048;
  if (abs(d) <= 4) {                             // sitzt schon
    if (panOrigin != 2048) { panOrigin = 2048; saveOrigin(); }
    return true;
  }
  pan.setTorque(false);                          // sonst springt er auf das alte Soll im neuen Bezug
  bool done = false; uint16_t q = p;
  for (int s = 1; s >= -1 && !done; s -= 2) {    // Vorzeichen-Konvention am Servo pruefen
    int n = o + s * d;
    n = ((n + 2048) % 4096 + 4096) % 4096 - 2048;   // Offset ist modulo 4096 (Servo hat ab Werk z.B. 1959)
    if (n < -2047) n = -2047;                        // 11 Bit + Vorzeichen
    stsWriteOfs((int16_t)n); delay(60);
    if (pan.readPresentPosition(q) && abs((int)q - 2048) <= 8) done = true;
  }
  if (!done) { stsWriteOfs(o); delay(60); pan.readPresentPosition(q); }
  panGoal = q;
  pan.moveTime(q, 0, 0);                         // Soll = Ist, dann wieder Drehmoment
  pan.setTorque(true);
  if (!done) { say("Zentrieren fehlgeschlagen - Offset zurueck auf " + String(o)); return false; }
  int16_t nO = 0; stsReadOfs(nO);
  panOrigin = 2048; saveOrigin();
  say("Servo zentriert: Ist " + String(p) + " -> " + String(q) + " Ticks (Offset " + String(o) + " -> " +
      String(nO) + "), Pan-0 = 2048, Fenster +/-" + String((int)PAN_LIMIT_DEG) + " Grad");
  return true;
}

// Aktuelle Ist-Stellung wird die neue 0 (gespeichert, Servo dort zentriert). Die Pose-
// Ausrichtung haengt an der 0 -> eine vorhandene Pose stimmt danach nicht mehr und wird verworfen.
void zeroHere() {
  uint16_t pos = 0;
  if (!pan.readPresentPosition(pos)) { say("NULL HIER: Pan antwortet nicht"); return; }
  if (!centerServoHere()) {                      // Notweg: nur die Pan-0 verschieben
    panOrigin = pos; panGoal = pos;
    saveOrigin();
  }
  if (myPose.validWorldPose) {
    clearPose(); myPose.validWorldPose = false; hadNVSpose = false; sendPoseReport();
  }
  setPix(idleColor());
  say("Neue Pan-0: " + String(panOrigin) + " Ticks (gespeichert, Pose verworfen)");
}

// ----------------------------------------------------------------- Stell-Protokoll (CYD)
static void stellReply(IPAddress ip, uint16_t port) {
  StellState s = {};
  s.magic = STELL_MAGIC;
  uint16_t pos = 0; uint8_t t = 0;
  s.servoOk = pan.readPresentPosition(pos) ? 1 : 0;
  pan.readCurrentTemperature(t);
  s.panGoal = panGoal; s.panPos = pos; s.panOrigin = panOrigin; s.tempC = t;
  s.busy = busy ? 1 : 0;
  s.poseValid = myPose.validWorldPose ? 1 : 0;
  s.poseX = myPose.worldX; s.poseY = myPose.worldY;
  s.poseHead = (uint16_t)lroundf(myPose.heading) % 4096; s.poseMir = myPose.mirror;
  stellUdp.beginPacket(ip, port);
  stellUdp.write((const uint8_t*)&s, sizeof(s));
  stellUdp.endPacket();
}
static void stellPoll() {
  int len = stellUdp.parsePacket();
  if (len <= 0) return;
  StellCmd c;
  if (len != sizeof(c)) { stellUdp.flush(); return; }
  stellUdp.read((uint8_t*)&c, sizeof(c));
  if (c.magic != STELL_MAGIC) return;
  if (!busy) {                                   // waehrend eines Scans nur Zustand melden
    switch (c.type) {
      case ST_PAN:       panTo(c.value, 0, 0); break;            // so schnell wie moeglich
      case ST_ZERO_HERE: zeroHere(); break;
      case ST_GO_ZERO:   panTo(panOrigin, 1500, 400); break;
      case ST_SCAN:      requestScan(c.value); break;      // value = Schritt in Grad
      default: break;
    }
  }
  stellReply(stellUdp.remoteIP(), stellUdp.remotePort());
}

// Waehrend langer Ablaeufe (Scan, HTTP) OTA + HB + CYD weiterbedienen
void service() {
  ArduinoOTA.handle();
  if (millis() - lastHBms >= periodeForHB) sendHB();
  stellPoll();
}
void waitMs(unsigned long ms) {
  unsigned long t0 = millis();
  while (millis() - t0 < ms) { service(); delay(2); }
}

// ----------------------------------------------------------------- Servos
static void initServos() {
  servoBus.beginPins(servoBusSpeed, SERVO_RX_PIN, SERVO_TX_PIN);
  delay(100);
  FeetechST3020::Profile pPan;
  pPan.statusReturnLevel = 1; pPan.returnDelayUnits = 0; pPan.torqueOnAfterInit = true;
  bool okP = pan.init(pPan);
  pan.setMode(ServoMode::POSITION);
  Serial << "Servo Pan: " << (okP ? "OK" : "FAIL") << endl;
#ifdef EPF_HEAD_TH1
  FeetechSC15::Profile pTilt;
  pTilt.statusReturnLevel = 1; pTilt.returnDelayUnits = 3; pTilt.torqueOnAfterInit = true;   // Antworten staffeln
  bool okT = tilt.init(pTilt);
  tilt.setMode(ServoMode::POSITION);
  Serial << "Kopf TH1 Tilt: " << (okT ? "OK" : "FAIL") << endl;
#endif
}

// ----------------------------------------------------------------- Rolle zur Laufzeit
// Die Bus-ID gehoert zum Turm, die Rolle zum Kopf: der Turm meldet per roleReport, was er
// mit den montierten Koepfen IST. Fehlt ein pruefbarer Kopf, gilt keine der MODE_ROLES.
static bool headCheck(const char* k, bool& checkable) {
#ifdef EPF_HEAD_TH1
  if (!strcmp(k, "TH1")) { checkable = true; return tilt.ping(); }
#endif
  checkable = false;
  return modeHeadCheck(k, checkable);
}

static void buildRole(rolePayload& r) {
  memset(&r, 0, sizeof(r));
  strncpy(r.heads, EPF_HEADS, sizeof(r.heads) - 1);
  char buf[sizeof(r.heads)];
  strncpy(buf, EPF_HEADS, sizeof(buf) - 1); buf[sizeof(buf) - 1] = 0;
  bool all = true; uint8_t i = 0;
  for (char* k = strtok(buf, "+"); k && i < 8; k = strtok(nullptr, "+"), i++) {
    bool chk = false, ok = headCheck(k, chk);
    if (chk) r.headsChecked |= (uint8_t)(1u << i);
    if (ok)  r.headsFound   |= (uint8_t)(1u << i);
    else     all = false;
  }
  r.rolesPlanned = (uint8_t)(MODE_ROLES);
  r.roles        = all ? r.rolesPlanned : 0;
  r.actRangeMm   = MODE_ACT_RANGE_MM;  r.actMinMm    = MODE_ACT_MIN_MM;
  r.covLeftDeg   = MODE_COV_LEFT_DEG;  r.covRightDeg = MODE_COV_RIGHT_DEG;
  r.covRangeMm   = MODE_COV_RANGE_MM;
}

String roleText(const rolePayload& r) {
  static const char* nm[] = {"Aktor", "Sensor", "Licht", "Marker", "Ortung"};
  String s = "Rolle ";
  bool any = false;
  for (int b = 0; b < 5; b++) if (r.roles & (1u << b)) { s += (any ? "+" : ""); s += nm[b]; any = true; }
  if (!any) s += "keine";
  if (r.roles != r.rolesPlanned) s += " (geplant 0x" + String(r.rolesPlanned, HEX) + ")";
  s += ", Koepfe ";
  char buf[sizeof(r.heads)];
  memcpy(buf, r.heads, sizeof(buf)); buf[sizeof(buf) - 1] = 0;
  uint8_t i = 0;
  for (char* k = strtok(buf, "+"); k; k = strtok(nullptr, "+"), i++) {
    s += (i ? " " : ""); s += k;
    s += !(r.headsFound & (1u << i)) ? " fehlt" : ((r.headsChecked & (1u << i)) ? " da" : " (angesagt)");
  }
  return s;
}

// force = immer senden; sonst nur bei Aenderung
void updateRole(bool force) {
  rolePayload r; buildRole(r);
  bool changed = !myRoleValid || memcmp(&r, &myRole, sizeof(r)) != 0;
  myRole = r; myRoleValid = true;
  if (changed || force) {
    sendRoleReport();
    if (changed) say(roleText(r));
  }
}

void reportServos() {
  uint16_t pp = 0; uint8_t pt = 0;
  bool a = pan.readPresentPosition(pp);
  pan.readCurrentTemperature(pt);
  String tiltTxt = "";
#ifdef EPF_HEAD_TH1
  uint16_t tp = 0; uint8_t tt = 0;
  bool b = tilt.readPresentPosition(tp);
  tilt.readCurrentTemperature(tt);
  tiltTxt = ", TH1 Tilt " + (b ? String(tp) + " Ticks, " + String(tt) + " C" : String("keine Antwort"));
#endif
  say("Pan " + (a ? String(pp) + " Ticks (" + String(panTicksToDeg(pp), 1) + " Grad)" : String("keine Antwort")) +
      ", Pan-0 " + String(panOrigin) + ", " + String(pt) + " C" + tiltTxt);
  // Kennung des Pan-Servos (STS-Registerkarte, ST3020/ST3215 gleich): Firmware 0/1,
  // Modell 3/4 (LE), Spannungsgrenzen 0x0E/0x0F, Totzone 0x1A/0x1B, Ist-Spannung 0x3E (0,1 V)
  uint8_t v[5] = {0}, lim[2] = {0}, db[2] = {0}, u = 0;
  bool k = servoBus.readData(panServoID, 0x00, 5, v);
  servoBus.readData(panServoID, 0x0E, 2, lim);
  servoBus.readData(panServoID, 0x1A, 2, db);
  servoBus.readData(panServoID, 0x3E, 1, &u);
  if (!k) { say("Pan-Servo: Kennung nicht lesbar"); return; }
  char s[120];
  snprintf(s, sizeof(s), "Pan-Servo ID %d: Modell %u (0x%04X), FW %u.%u, Speisung %.1f V, Grenzen %.1f-%.1f V, Totzone %u/%u",
           panServoID, (unsigned)(v[3] | (v[4] << 8)), (unsigned)(v[3] | (v[4] << 8)), v[0], v[1],
           u / 10.0, lim[1] / 10.0, lim[0] / 10.0, db[0], db[1]);
  say(s);
}

// ----------------------------------------------------------------- Kommandos
static void handleDeviceCmd(const xMsg& m) {
  if (m.header.msgCode != commandMsg) return;
  cmdPayload c;
  if (!getPayload(m, c)) return;
  if (modeCommand(c)) return;                    // zuerst der Kopf
  switch (c.cmd) {
    case cmdClearPose:
      clearPose(); myPose.validWorldPose = false; myPose.worldX = 0; myPose.worldY = 0;
      hadNVSpose = false; sendPoseReport(); setPix(idleColor());
      say("Pose geloescht");
      break;
    case cmdRichtung:
      panTo(panDegToTicks(c.info / 10.0f), 1500, 400);
      {
        float got = panTicksToDeg(panGoal), want = c.info / 10.0f;
        say("Pan -> " + String(got, 1) + " Grad" +
            (fabsf(got - want) > 0.5f ? " (Anschlag, gewuenscht " + String(want, 1) + ")" : String("")));
      }
      break;
    case cmdAdjustAngle:
      if (c.info >= 0 && c.info <= 4095) {
        panOrigin = (uint16_t)c.info; saveOrigin(); goHome();
        say("Pan-0 neu: " + String(panOrigin) + " Ticks (gespeichert)");
      }
      break;
    default: break;
  }
}

static void handleSerial() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n'); line.trim();
  if (!line.length()) return;
  char c = line[0];
  float arg = line.length() > 1 ? line.substring(1).toFloat() : 0;
  if (modeSerial(c, arg)) return;
  switch (c) {
    case 'p': reportServos(); break;
    case 'b': {                                  // Servo-Bus absuchen (ST- und SC-Protokoll)
      for (uint8_t id = 0; id < 21; id++) {
        FeetechST3020 st(servoBus, id); FeetechSC15 sc(servoBus, id);
        uint16_t pos = 0;
        if (st.ping()) { bool r = st.readPresentPosition(pos); Serial << "  ID " << id << ": antwortet (ST-Lesung " << (r ? String(pos) : String("-")) << ")" << endl; }
        else if (sc.ping()) Serial << "  ID " << id << ": antwortet nur als SC" << endl;
      }
      Serial << "Bus-Suche fertig" << endl;
    } break;
    case 'a': panTo(panDegToTicks(arg), 1000, 400); Serial << "Pan -> " << arg << endl; break;
#ifdef EPF_HEAD_TH1
    case 't': tilt.moveTime(tiltDegToTicks(arg), 800, 400); Serial << "Tilt -> " << arg << endl; break;
#endif
    case '0': goHome(); Serial << "auf 0" << endl; break;
    case 'z': if (arg >= 0 && arg <= 4095) { panOrigin = (uint16_t)arg; saveOrigin(); goHome();
                Serial << "Pan-0 = " << panOrigin << endl; } break;
    case 'f': pan.setTorque(false);
#ifdef EPF_HEAD_TH1
              tilt.setTorque(false);
#endif
              Serial << "Drehmoment AUS" << endl; break;
    case 'F': pan.setTorque(true);
#ifdef EPF_HEAD_TH1
              tilt.setTorque(true);
#endif
              Serial << "Drehmoment EIN" << endl; break;
    default:  Serial << EPF_PROGRAM <<  " | p Servos | b Servo-IDs suchen | a <grad> | t <grad> (nur TH1) | 0 | z <ticks> | f/F | "
                     << modeHelp() << endl;
  }
}

// ----------------------------------------------------------------- setup/loop
void epfSetup() {
#if pixelPin >= 0
  pixel.begin();
#endif
  setPix(0x101000);
  Serial.begin(115200);
#if EPF_TURM == 1                      // XIAO S3: Serial = USB-CDC
  Serial.setTxTimeoutMs(0);             // USB steckt, Port zu: nicht blockieren (bremste den Scan)
#endif
  delay(1000);
  Serial << "=== " << EPF_PROGRAM << " (Busgeraet #" << ID << ", " << MODE_NAME << ") ===" << endl;

  loadOrigin();
  initServos();
  goHome(2000);                         // Turm auf 0, noch vor dem WLAN

  setUpWifi(device[ID].IP);             // IP 0 -> DHCP
  initMcUdp();
  initUnicast();
  initText2Udp();
  setUpOTA();
  stellUdp.begin(STELL_PORT);
  // Pan-0 noch nicht Servo-Mitte (alter Stand, z.B. 3403)? Der Turm steht seit goHome auf
  // der 0 -> dort einmalig zentrieren. Richtung der 0 bleibt, die Pose also auch.
  if (abs((int)panOrigin - 2048) > 4) centerServoHere();
  initSettings();
  hadNVSpose = loadPose(myPose);
  myPose.validWorldPose = hadNVSpose;
  modeSetup();
  say(String("Programm ") + EPF_PROGRAM);
  updateRole(true);                     // roleReport: was der Turm mit seinen Koepfen ist
  reportServos();
  sendHB();
  sendSettingsReport();
  sendPoseReport();
  setPix(idleColor());
  bootMs = millis();
}

void epfLoop() {
  service();
  if (ucDataReceived) { xMsg um = lastUcMsg; ucDataReceived = false; if (!handleCommonMsg(um)) handleDeviceCmd(um); }
  // mcFetch: mit MC_QUEUE_LEN (vom Programm gesetzt) aus der Warteschlange, sonst der Einzelpuffer
  xMsg cm;
  for (int n = 0; n < 16 && mcFetch(cm); n++) if (!handleCommonMsg(cm)) { modeObservation(cm); handleDeviceCmd(cm); }
  handleSerial();
  modeLoop();

  static unsigned long roleCheckMs = 0;
  if (!busy && millis() - roleCheckMs >= ROLE_RECHECK_MS) { roleCheckMs = millis(); updateRole(false); }

  if (hbBlinkUntil && millis() < hbBlinkUntil) setPix(0x003000);
  else if (hbBlinkUntil) { hbBlinkUntil = 0; setPix(idleColor()); }
}
