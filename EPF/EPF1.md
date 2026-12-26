# EPF1 – Drehturm-Plattform fürs CatFinder-Netz

**Stand 2026-12-08: in der Hecke mit Kopf IR1 (Programm `EPF1_IR1_IRSpot_6_3_0`), Schalter AUTO.**

Seit 2026-12-08 liegt alles unter `EPF/`: Nomenklatur in [README.md](README.md), Köpfe in
[Koepfe.md](Koepfe.md), gemeinsamer Code in der Bibliothek `EPFCore`.

EPF1 ist ein neues Gerät im CatFinder-Netz: ein **Drehturm** (Pan), auf dem
verschiedene Elemente montiert werden können, z. B. Lidar, Lichter oder Laser. Die
Firmware gibt es **je Kopf ein Programm** (früher Betriebsarten `EPF1_MODE_...`):
`EPF1_TF1_Scan_6_3_0` (TOFSense-F), `EPF1_RF2_Scan_6_3_0` (X40), `EPF1_IR1_IRSpot_6_3_0` (IR-Strahler).

### IR-Strahler (`EPF1_IR1_IRSpot_6_3_0`)

- Schaltleitung = **SDA des Slave-Ports (GPIO7, Turmkabel GE)**: HIGH = Strahler ein, LOW = aus.
- Schalter wie Dome-C1 (`stgIrLight` + `stgIrAuto`, persistiert, VPS/Display: AUS / EIN / AUTO):
  AUS = aus, EIN = dauernd ein, **AUTO = Katze anleuchten**: jede `catObserved` eines anderen
  Sensors schaltet 60 s ein; mit Welt-Koordinaten und gültiger EPF1-Pose dreht der Turm
  in Richtung der Katze (Nachführung alle ≥ 0,3 s, Totband 2°). Danach aus und zurück auf 0.
- **AUTO ruht bei Tag und bei Personen** (seit 2026-12-26), auch mitten im Anleuchten: Strahler
  aus, Turm auf 0. EIN von Hand gilt immer.
  - **Tag** = KIVision-Kamera misst ≥ 150 Lux (`min_lux`, Ende erst unter 127), gemeldet als
    `mowFlagDay` im `mowerState` alle 5 s. 60 s ohne Meldung = „nicht Tag“, er arbeitet also
    auch ohne KIVision. Der Strahler selbst hebt den Wert nur von 11 auf 22–24 Lux.
  - **Person** = `fireInhibit` mit `inhibitPerson` von KIVision: Ruhe bis 60 s nach der letzten
    Sichtung, danach braucht es eine neue `catObserved`.
- **Servo-Mitte = Pan-0:** beim Start (Pan-0 ≠ 2048) und bei „NULL HIER“ setzt die Firmware den
  Positions-Offset des Pan-Servos (EEPROM 0x1F, Ist = Roh − Offset, modulo 4096) so, dass die 0 bei 2048
  liegt -> Fenster ±170° symmetrisch um die 0. 2026-11-14: Offset ab Werk 1959, jetzt −782.
- Standort Hecke: **Pan nur ±85°** um die 0 (`MODE_PAN_LIMIT_DEG`, gilt für alle Pan-Befehle).
- Seriell `i` = IR-Status. Meldungen „IR-Strahler …“ / „IR zielt auf Katze …“ im Debug-Fenster
  (gehen dort gelegentlich verloren, direkt auf 239.0.0.57:8300 sind sie vollständig).

- **Mechanik und Elektronik** = „Turn Base Compact“ von MapDiscovery
  (`../MapDiscovery/PanTiltHead_WM`, `TurnBaseConfig.h`): **Seeed XIAO ESP32-S3**.
  **Der Tilt gehört nicht zum Turm, sondern zum Kopf TH1** (SC15, `EPFHeadTH1.h`); ein
  Programm mit TH1 im Namen setzt `EPF_HEAD_TH1`.
- Schema: `Schema_EPF1.pdf` (gedreht gescannt).

## Pinbelegung (XIAO ESP32-S3, aus dem Schema)

| GPIO | Funktion | Bemerkung |
|---|---|---|
| 1 (D0) | Servo-Bus TX | über **1 kΩ** auf die Servo-Datenleitung |
| 2 (D1) | Servo-Bus RX | direkt auf die Datenleitung |
| 7 / 8 (D8/D9) | Slave-Port / Turmkabel „SIS“ | UART oder I2C je nach Aufsatz. TOFSense-F: I2C, SDA 7, SCL 8 (2026-11-14 erkannt) |
| 5 / 6 (D4/D5) | I2C-AUX-Stecker | SDA/SCL-Zuordnung noch prüfen |
| 4 (D3) | WS2812 (5 mm) | aus dem Schema gelesen, noch nicht bestätigt |

## Turmkabel (laut Schema)

| Farbe | Signal |
|---|---|
| GR | +12 V |
| BR | Servo-Datenleitung |
| OR | SIS (SCL) |
| GE | SIS (SDA) |
| RT | +5 V |
| BL | GND |

## Servos

| Achse | Typ | ID | Origin | Umrechnung | Grenze (vorläufig, aus MapDiscovery) |
|---|---|---|---|---|---|
| Pan | Feetech ST3215 (EPF0: ST3020) | 2 | 2048 | 4096 Ticks/360° | ±170° |
| Tilt (Kopf TH1, nicht Turm) | SC15 | 4 | 680 | 1024/180° | ±30° |

- Servo-Bus mit 1 Mbit/s, Library `FeetechBusServos` (smily77/SerialServo).
- ST und SC sind verschiedene Klassen (`FeetechST3020` / `FeetechSC15`), weil ihre
  Byte-Reihenfolge verschieden ist. Wer sie verwechselt, bekommt falsche Positionen
  ohne Fehlermeldung.
- Tilt antwortet mit `returnDelayUnits = 3`, damit sich die Antworten auf dem
  geteilten Bus nicht überlagern.
- Getriebespiel Pan: MapDiscovery fährt deshalb immer von der gleichen Seite an
  (`panApproach`, 5° Rückzug). Das lässt sich übernehmen, wenn es genau sein muss.

## Dateien

| Datei | Zweck |
|---|---|
| `EPFCore/src/EPFHw.h` | Pins, Board, NVS je Turm (`EPF_TURM` 0/1). Gemeinsam für Test und Programme |
| `EPFCore/src/EPFHeadTH1.h` | Kopf TH1 (Tilt, SC15): nur für Programme mit `EPF_HEAD_TH1` |
| `EPFCore/src/EPFCore.h` | Kern: Bus, Servos, Pan-0, Pose, OTA, Kommandos, Stell-Protokoll |
| `EPFCore/src/EPFScan.h` | Rundumscan → VPS `/localize`, für Entfernungsmesser-Köpfe |
| `EPF1_TF1_Scan_6_3_0/` | TOFSense-F (`rangerTOF.ino`) |
| `EPF1_RF2_Scan_6_3_0/` | X40-Laser 40 m (`rangerX40.ino`, Library smily77/Laser_RangeFinder_X40, Versorgung 2–3,3 V!) |
| `EPF1_IR1_IRSpot_6_3_0/` | IR-Strahler |
| `Hilfsprogramme/EPF1_HwTest/` | Inbetriebnahme ohne WLAN: Servos, Servo-IDs, Pixel, I2C über den USB-Monitor |
| `Hilfsprogramme/EPF1_Stell/` | CYD28 mit Drehknopf (COM3): Turm drehen, „NULL HIER“ (2× tippen) setzt die Pan-0, „AUF 0“, „SCAN“. UDP 4330, findet EPF1 per Broadcast |
| `Schema_EPF1.pdf` | Schaltplan (gespiegelter Scan) |

## Erste Inbetriebnahme

```bash
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 EPF/Hilfsprogramme/EPF1_HwTest
arduino-cli upload  --fqbn esp32:esp32:XIAO_ESP32S3 --port COMx EPF/Hilfsprogramme/EPF1_HwTest
```

Monitor auf 115200 Baud. Beim Start fährt der Test **nichts** an. Er pingt nur
die Servos und meldet ihre Ist-Position. Danach mit `?` die Befehle anzeigen.
Reihenfolge:

1. `p`: Pan antwortet (ID 2)? Tilt (ID 4) nur, wenn der Kopf TH1 aufgesteckt ist.
2. `f`: Drehmoment aus, Turm von Hand drehen, mit `p` die Richtung prüfen.
3. `0`: auf Origin fahren, dann `a 30`, `t 10` usw.
4. `L/l`, `S/s`, `X/x`, `w r g b o`: einzelne Ausgänge prüfen.
5. `i`: I2C-Scan, zeigt angeschlossene Turm-Erweiterungen.

## Bus-Programme mit Entfernungsmesser (TF1, RF2)

- **Gerät #23 `EPF1`**, Typ `Turret`, DHCP. Der LaserMarker (#15)
  bleibt ein eigenes Gerät und wird vom Turm nur gespeist.
- Beim Start fährt der Turm **auf 0** (Pan-0 aus NVS, Default 2048 Ticks; mit TH1 auch Tilt 0).
- **TOFSense-F** am Slave-Port, beim Start automatisch gesucht: UART 921600 (beide
  Richtungen), dann I2C 0x08..0x17 (beide Richtungen). Dieses Modul: I2C 0x08.
  Gültig = **Status 1** (empirisch: alle Raummessungen 0,5–2,7 m hatten Status 1),
  Stärke > 0, 100..15000 mm.
- **Pose:** 30 s nach dem Boot (und per Aktion „Kalibrieren“) Rundumscan Pan
  −170..+170° in 1°-Schritten (~40 s), je Schritt Median aus 3 neuen Messungen, Bin = Ist-Winkel.
  Der Scan geht wie beim LidarC1 an den VPS-Localizer (`:8080/localize`), Übernahme
  nur bei conf=HOCH und inlier ≥ 0,6. Der Rohscan steht im VPS-Debug-Fenster
  (`EPF1 scan bin:mm ...`).
- Kommandos an #23: `cmdCalibrate` 18 = Scan, `cmdClearPose` 19, `cmdRichtung` 1 =
  Pan auf info/10 Grad, `cmdAdjustAngle` 3 = neue Pan-0 in Ticks (gespeichert).
- Seriell 115200: `c` Scan, `d` TOF lesen, `s` TOF suchen, `p` Servos, `b` Servo-IDs,
  `a <grad>`, `t <grad>`, `0`, `z <ticks>`, `f/F`.
- **Achtung Quality-Gate:** Drinnen hat der Localizer zwei Wohnzimmer-Scans mit
  conf=HOCH und inlier 0,65 bewertet, die Firmware hat diese falschen Posen übernommen.
  Die Gartenkarte ist offenbar zu gutmütig für kurze Scans. Ergebnis draussen gegen
  den bekannten Standort prüfen.

```bash
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3 EPF/EPF1_TF1_Scan_6_3_0
arduino-cli upload  --fqbn esp32:esp32:XIAO_ESP32S3 --port COMx EPF/EPF1_TF1_Scan_6_3_0   # oder OTA: --port <IP> --protocol network --upload-field password=
```

Geräte mit alter Firmware (`deviceCount` 23) verwerfen Nachrichten von #23. Das schadet
nicht, solange sie von EPF1 nichts brauchen. Neu geflasht sind Manager und VPS.

## Offen

1. ~~Tilt-Servo antwortet nicht~~: erledigt, der Tilt gehört zum Kopf TH1 (2026-12-08).
2. Pan-0 am realen Turm anpassen (`cmdAdjustAngle` / seriell `z`).
3. Endlagen Pan messen (`EPFServo.h`), Tilt (`EPFHeadTH1.h`).
4. Reicht der TOFSense-F-Scan (ein Strahl, 1°) für eine sichere Pose?
5. Aufgabe im Netz nach der Pose (Laser/Licht nachführen, Lidar-Detektion).
