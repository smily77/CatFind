# EPF-Köpfe

Stand 2026-12-08. Köpfe, die auf die **Kupplung** eines Drehturms (EPF0, EPF1) oder eines
anderen Unterteils (SA-L) passen. Kupplung und Bus-IDs sind beschrieben in
`GesamtKonzeptCatFinder.md`, Abschnitt „Kupplung und Bus-Köpfe, Sprühkopf".

Kupplung, von einem Befestigungsloch zum anderen:

| Pin | Leitung | Farbe |
|---|---|---|
| 1 | GND | schwarz |
| 2 | +5V | rot |
| 3 | AUX 2 · SDA | gelb |
| 4 | AUX 1 · SCL | grün |
| 5 | BUS (Feetech-Servobus) | gelb |
| 6 | +12V | orange |

## Übersicht

| Kürzel | Kopf | Leitung | Adresse / ID | Kaskadierbar | Erkennung zur Laufzeit |
|---|---|---|---|---|---|
| **TF1** | TOFSense-F (Lidar) | I2C (Pin 3/4) | I2C 0x08 | ja | I2C-Scan |
| **LM1** | LaserMarker | nur Speisung | Busgerät #15, IP .182, UDP 23456 | ja | Heartbeat im Netz, nicht über die Kupplung |
| **RF1** | SEN0366 Laser-Rangefinder | Seriell (Pin 3/4), 9600 Bd | – | nein | Abfrage seriell (`LaserRangefinderAuto`) |
| **RF2** | X40 Laser-Rangefinder | Seriell (Pin 3/4), 19200 Bd | – | ja | Abfrage seriell (`LaserRangefinderAuto`) |
| **IR1** | IR-Strahler | heute Schaltleitung SDA (Pin 3); später Servobus | heute –; später Klasse 2, ID 32–47 | nein | heute nicht; später Servobus Reg. 3/4 |
| **TH1** | Tilt-Kopf (Feetech SC15) | Servobus (Pin 5) | Servo-ID 4 | ja | Ping auf ID 4 |
| **SP1** | Sprühkopf mit Spray-Kit 02 | Servobus (Pin 5) | Klasse 1, Block 1: ID 20–23 | nein | Servobus, ID 23 Reg. 3/4 |

Kürzel: zwei Buchstaben für die Art des Kopfs (z. B. RF = Rangefinder), die Zahl
unterscheidet die Ausführungen derselben Art. Die Nomenklatur ist noch in Arbeit.

**Kaskadierbar** heisst: Der Kopf trägt oben wieder eine Kupplung und reicht alle
Leitungen durch. Bei **I2C** und am **Servobus** können mehrere Köpfe gleichzeitig
arbeiten, solange ihre Adressen verschieden sind. **Seriell** geht nur ein Gerät auf
den AUX-Leitungen. Ein serieller Kopf ist daher nur mechanisch kaskadierbar, oder wenn
der Kopf darüber die AUX-Leitungen nicht braucht.

## Die Köpfe im Einzelnen

### TF1 · TOFSense-F
Lidar-Entfernungsmesser an I2C, Adresse 0x08. Gültige Messung = Status 1 (empirisch,
EPF1 2026-11-14). Programm `EPF1_TF1_Scan_6_3_0` (`rangerTOF.ino`).

### LM1 · LaserMarker
Eigenständiges Busgerät **#15** (ESP32-C3, feste IP .182). Bezieht von der Kupplung nur
die Speisung und wird über das Netz angesprochen, nicht über die Kupplung (UDP 23456,
Kommandos 11 Hauptlaser, 13 Aux, 14 Pixel). Sitzt heute auf dem MapDiscoveryV2.

### RF1 · SEN0366
Laser-Rangefinder, seriell 9600 Baud, Bibliothek `LaserRangefinder_SEN0366`.
`LaserRangefinderAuto` unterscheidet ihn vom X40. Nicht kaskadierbar.

### RF2 · X40
Laser-Rangefinder, seriell 19200 Baud. Antwortet zweiteilig: zuerst ein „D" als Echo,
rund 1,8 s später der Messwert. Rund 33,5 m bedeutet „kein Ziel". Bibliothek
`Laser_RangeFinder_X40`, die automatische Erkennung übernimmt `LaserRangefinderAuto`.
Programm `EPF1_RF2_Scan_6_3_0` (`rangerX40.ino`).

### IR1 · IR-Strahler
Heute an der SDA-Leitung (Pin 3) geschaltet, HIGH = ein. Schalter AUS/EIN/AUTO wie beim
Dome-C1, AUTO = 60 s nach catObserved, dreht zur Katze; ruht bei Tag (≥ 150 Lux) und bei Personen. Programm
`EPF1_IR1_IRSpot_6_3_0`. Solange er in der Hecke steht, ist Pan auf ±85° begrenzt.
**Umbau geplant:** eigener Controller (RP2040-Zero, bestellt) am Servobus wie der
Sprühkopf, Klasse 2 (ID 32–47). Danach meldet er sich am Bus selbst.

### TH1 · Tilt-Kopf
Feetech **SC15**, Servo-ID 4, 1024 Ticks auf 180°, Nullstellung 680, Speisung 5 V.
Trägt oben wieder eine Kupplung.

### SP1 · Sprühkopf mit Spray-Kit 02
RP2040-Zero am Servobus, verhält sich dort wie ein Servo. Adressblock über Jumper:
**J1 (GP5–GP6) gesteckt, J2 (GP7–GP8) offen**, also Block B = 1 mit den IDs
**20 Sprühen, 21 Laser, 22 Pixel, 23 Status**. Modellnummer 0x5301 in Register 3/4 (0x53 = Sprühkopf, 0x01 = Kit 02; Kit-01-Kopf = 0x5302 mit Brücke J3).
Notgrenzen im Kopf: Sprühen 20 s, Laser 120 s. Firmware
`SprayActor/SprayHead/SprayHead/SprayHead.ino`, Bibliotheksklasse `FeetechSprayHead`.
Diese Ausführung ist nicht kaskadierbar.
