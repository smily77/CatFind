# EPF – Drehtürme und Köpfe

Stand 2026-12-08, Nomenklatur festgelegt mit dem User und umgesetzt.

| Ordner | Inhalt |
|---|---|
| `EPFCore/` | Bibliothek (per Junction in `Arduino/libraries/EPFCore`, siehe unten) |
| `EPF1_IR1_IRSpot_6_3_0/` | EPF1 mit IR-Strahler (läuft in der Hecke) |
| `EPF1_TF1_Scan_6_3_0/` | EPF1 mit TOFSense-F, Rundumscan |
| `EPF1_RF2_Scan_6_3_0/` | EPF1 mit X40, Rundumscan |
| `Hilfsprogramme/` | `EPF1_HwTest` (Inbetriebnahme), `EPF1_Stell` (CYD-Stellgerät) |
| `EPF1.md`, `Schema_EPF1.pdf` | Hardware und Geschichte des EPF1 |
| `Koepfe.md` | alle Köpfe mit Kürzel, Leitung, Adresse/ID |

## Türme

| Turm | Busgerät | Hardware |
|---|---|---|
| **EPF0** | #24 (DHCP) | Drehturm des MapDiscovery: ESP32 Dev, Pan ST3020 an 12 V |
| **EPF1** | #23 (DHCP) | XIAO ESP32-S3, Pan ST3215 |
| **EPF3** | offen | M5Stack Stamp, Pan ST3020 an 12 V, DC-DC 12->5 V; Gehaeuse `EPF3/3D/` |

- Die **Bus-ID gehört zum Turm**, nicht zum Kopf. EPF1 ist #23, egal welcher Kopf montiert ist.
- Der Turm soll zur Laufzeit melden, welche Rolle er mit dem montierten Kopf hat
  (z. B. Aktor mit Reichweite, IR-Strahler). Wer heute nach dem festen Typ aus
  `xComDef6_3.h` entscheidet (z. B. der Button), soll künftig nach dieser Meldung gehen.
- Die Köpfe stehen in [Koepfe.md](Koepfe.md).

## Programmnamen

```
<Turm>_<Köpfe von unten nach oben>_<Funktion>_<Protokollversion>
```

- **Turm:** `EPF0` oder `EPF1`, wenn das Programm nur für diesen Turm umgesetzt ist;
  `EPFx`, wenn es auf beiden läuft. Die Türme unterscheiden sich nur durch
  Compiler-Direktiven.
- **Köpfe:** die Kürzel aus `Koepfe.md`, vom untersten Kopf an.
- **Funktion:** was das Programm tut, z. B. `IRSpot`, `Scan`, `Spray`.
- **Protokollversion:** xCom-Version wie bei allen Bus-Programmen, heute `6_3_0`.

Beispiele:

| Programm | Bedeutung |
|---|---|
| `EPF1_IR1_IRSpot_6_3_0` | IR-Strahler, nur auf EPF1 umgesetzt |
| `EPFx_TH1_SP1_Spray_6_3_0` | Tilt-Kopf, darauf der Sprühkopf, auf EPF0 und EPF1 |

## Gemeinsamer Code: Bibliothek EPFCore

Was alle Turm-Programme brauchen (Servobus, Pan-0, Pose, xCom-Bus, OTA, Stell-Protokoll),
steckt in der Bibliothek **EPFCore**. Die Programme enthalten nur noch den
kopfspezifischen Teil. Die Hardware-Unterschiede zwischen EPF0 und EPF1 (Board, Pins,
Servo, ID) wählt `#define EPF_TURM 0|1` vor dem Einbinden.

| Datei | Inhalt |
|---|---|
| `EPFHw.h` | Hardware je Turm (Board-Prüfung, Pins, Servos, NVS-Name) |
| `EPFStell.h` | Stell-Protokoll (UDP 4330), auch für das CYD |
| `EPFCore.h` | Kern; das Programm ruft `epfSetup()`/`epfLoop()` und liefert die `mode...`-Funktionen |
| `EPFScan.h` | Rundumscan für Entfernungsmesser-Köpfe; das Programm liefert die `ranger...`-Funktionen |
| `EPFServo.h` | Servo-Bus und Pan-Geometrie, ohne Board-Prüfung (auch für das CYD) |
| `EPFHeadTH1.h` | Kopf TH1 (Tilt, SC15); Programme mit TH1 setzen `EPF_HEAD_TH1` |

Ein Programm setzt vor `#include <EPFCore.h>`: `EPF_TURM`, `EPF_PROGRAM`, `MODE_NAME`,
`MODE_STG`, `MODE_ACTIONS`, optional `MODE_PAN_LIMIT_DEG` und `EPF_HEAD_TH1`.

**Der Tilt gehört zum Kopf TH1, nicht zum Turm.** Ohne `EPF_HEAD_TH1` hat ein Programm keinen Tilt.

**Einbindung:** Die Bibliothek liegt nur im Repo. `Arduino/libraries/EPFCore` ist eine
Verzeichnis-Junction darauf (keine Adminrechte nötig). Auf einem neuen Rechner einmal:

```bat
mklink /J "%USERPROFILE%\Documents\Arduino\libraries\EPFCore" "%USERPROFILE%\Documents\GitHub\CatFind\EPF\EPFCore"
```

**EPF0:** In `EPFHw.h` vorbereitet (ESP32 Dev, Pins wie MapDiscovery), als Busgerät #24
noch nicht getestet; Status-Pixel und AUX-Stecker sind dort noch unbekannt.

## Rolle zur Laufzeit (roleReport)

Der Turm meldet per `roleReport` (msgCode 25, `rolePayload` in `xComDef6_3.h`), was er mit
den montierten Köpfen **ist**: Rollen (Aktor, Sensor, Licht, Marker, Ortung), Köpfe mit
gefunden/fehlt, Wirk- und Erfassungsbereich. Gesendet beim Start, bei Änderung (Köpfe alle
60 s neu geprüft) und als Antwort auf `settingsRequest`. Das Format ist allgemein, jedes
Gerät darf es senden; wer es sendet, für den gilt es statt der festen Werte in `device[]`.

- **Programm:** `EPF_HEADS` (z. B. `"TH1+SP1"`) und `MODE_ROLES` (z. B. `roleLight`), optional
  `MODE_ACT_RANGE_MM`, `MODE_ACT_MIN_MM`, `MODE_COV_*`; dazu `modeHeadCheck()`.
- **Prüfung:** TH1 prüft der Kern (Ping ID 4), Entfernungsmesser `EPFScan.h`
  (`rangerPresent`). IR1 ist heute nicht prüfbar und gilt als vorhanden.
- **Fehlt ein prüfbarer Kopf, gilt keine der geplanten Rollen.**
- **Weg:** Manager reicht `roles` an den VPS weiter, der Steuerungs-Tab zeigt Köpfe und Rolle.
- **Offen:** Button. Er schärft heute nur `type == PowerActor` über die feste IP und liest
  „scharf" aus dem PA-Heartbeat. Für einen EPF als Aktor kommt das mit dem ersten
  Sprühkopf-Programm.

## Hilfs- und Testprogramme

Hilfs- und Testprogramme (z. B. Hardwaretest, Stellgerät) folgen dem Namensschema
nicht. Sie liegen unter `EPF/` in einem eigenen Bereich.
