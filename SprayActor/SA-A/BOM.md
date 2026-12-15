# SA-A: Stückliste (BOM)

Stand 2026-12-15, für **einen** SA-A als Prototyp. Grundlage: `Schema_SA-A.svg`,
`../SprayHead/Schema_SprayHead.svg` und `GesamtKonzeptCatFinder.md` (Abschnitte „SA-A“ und
„Kupplung und Bus-Köpfe, Sprühkopf“). Entwurf, noch nicht zur Umsetzung oder Bestellung
freigegeben.

| Status | Bedeutung |
|---|---|
| **vorhanden** | laut Notizen beim User vorhanden; Stückzahl vor dem Bau prüfen |
| **fest** | Typ entschieden, Bestand nicht bekannt |
| **Vorschlag** | Typ oder Wert vorgeschlagen, noch nicht bestätigt |
| **offen** | wird gebraucht, Typ oder Wert fehlt noch |

## 1. Akku, Schutz und Laden

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 1.1 | Akkuzellen | 18650 Li-Ion, 2S3P, ca. 60 Wh | 6 | Vorschlag | rund 2,8 Ah je Zelle; alle gleich, Typ offen |
| 1.2 | Zellenhalter oder Pack | 2S3P, verschweisst oder Halter | 1 | offen | hängt vom Gehäuse ab |
| 1.3 | BMS | 2S, mit Balancing, ca. 10 A, kleiner Ruhestrom | 1 | offen | Strom erst nach Messung von Kit 01 festlegen |
| 1.4 | Sicherung mit Halter | direkt am Akku-Plus | 1 | offen | Wert nach Messung von Kit 01 |
| 1.5 | Hauptschalter | ca. 10 A DC | 1 | offen | fehlt bisher im Schema; alternativ Akkustecker |
| 1.6 | Akkustecker | z. B. XT30, Paar | 1 | Vorschlag | |
| 1.7 | Ladebuchse | spritzwassergeschützt mit Kappe | 1 | offen | nur beim Laden über Buchse |
| 1.8 | Ladegerät | 8,4 V Li-Ion CC/CV, ca. 2 A | 1 | offen | extern |

## 2. Speisung und Schalter

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 2.1 | Wandler 3,3 V, dauernd an | S09 3,3 V (Bastelgarage, CHF 4.90) | 1 | fest | EN an VIN+ |
| 2.2 | Wandler 5 V, geschaltet | S09 5 V (Bastelgarage, CHF 4.90) | 1 | fest | EN an GPIO 5 |
| 2.3 | Widerstand EN → GND | 100 kΩ | 1 | fest | 5 V bleibt im Reset aus |
| 2.4 | Elko am 3,3-V-Ausgang | 220 µF, ≥ 6,3 V | 1 | Vorschlag | WLAN-Spitzen |
| 2.5 | Relais K1 | Spule für 6–8,4 V, 1 Schliesser | 1 | offen | Kontakt muss Servo und Kit zusammen tragen |
| 2.6 | Spulentreiber | BS170 | 1 | fest | |
| 2.7 | Freilaufdiode Spule | 1N4148 | 1 | fest | |
| 2.8 | Gate-Widerstände | 100 Ω und 100 kΩ | je 1 | fest | |
| 2.9 | Teiler Akkuspannung | 1 MΩ und 470 kΩ | je 1 | Vorschlag | 8,4 V → 2,7 V |
| 2.10 | Kondensator am Teiler | 100 nF | 1 | Vorschlag | |

## 3. Steuerung, Funk und Sensoren

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 3.1 | Prozessor | ESP32-S3-WROOM-1-N8 (nacktes Modul) | 1 | fest | WROOM-1U nur bei externer Antenne |
| 3.2 | Trägerplatine | Adapter/Lochraster, später SA-A-PCB Rev 1 | 1 | offen | für Funktionstests genügt ein S3-Board |
| 3.3 | Funkmodul | RFM95 (SX1276), 868 MHz | 1 | vorhanden | |
| 3.4 | Antenne 868 MHz | Typ, evtl. mit Kabel und Buchse | 1 | offen | Abstand zur WLAN-Antenne |
| 3.5 | Bewegungssensor | ADXL362 (Modul, SPI) | 1 | fest | User besorgt ihn |
| 3.6 | Füllstandsensor | XKC-Y25-PNP | 1 | vorhanden | |
| 3.7 | Teiler Füllstand | 10 kΩ und 20 kΩ | je 1 | Vorschlag | 5 V → 3,3 V |
| 3.8 | Widerstand Servobus TX | 1 kΩ | 1 | fest | |
| 3.9 | Pull-ups I2C (SDA, SCL) | z. B. 4,7 kΩ | 2 | offen | Lage offen: kein Strom in stromlose Köpfe |
| 3.10 | EN- und BOOT-Beschaltung | 2× 10 kΩ, 1× 1 µF | 1 Satz | fest | |
| 3.11 | Taster RESET, BOOT | Kurzhubtaster | 2 | fest | |
| 3.12 | Programmierleiste J-PROG | Stiftleiste 3-polig | 1 | fest | temporär |
| 3.13 | Abblockkondensatoren | ca. 4× 100 nF, 1× 10 µF | 1 Satz | Vorschlag | ESP32, RFM95, ADXL362; fehlen im Schema |

## 4. Drehturm und Kupplung

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 4.1 | Pan-Servo | Feetech ST3020, 6–12 V | 1 | fest | |
| 4.2 | Kupplung auf dem Pan | 6-polig, Stecker und Gegenstück | 1 | fest | wie MapDiscovery/EPF1 |
| 4.3 | Elko an der Servo-Schiene | Wert offen | 1 | offen | fehlt im Schema; hinter dem Relais erhöht er dessen Einschaltstrom |
| 4.4 | Leitungen durch den Drehturm | 6 Adern, +12V/GND für den Kit-Strom | 1 Satz | offen | Querschnitt nach Messung von Kit 01 |

## 5. Pose-Kopf (einer davon)

| Nr. | Teil | Leitung | Status | Bemerkung |
|---|---|---|---|---|
| 5.1a | TF1, TOFSense-F | I2C | vorhanden | Reichweite für den Rasen fraglich |
| 5.1b | RF2, X40 | seriell | vorhanden | |
| 5.1c | R-50C | I2C nach Umstellung | offen | Gehäuse gezeichnet, I2C nicht getestet |

**Offen:** Wahl des Kopfs. Er muss oben eine Kupplung haben, der Sprühkopf sitzt darüber.

## 6. Sprühkopf mit Kit 01

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 6.1 | Sprüh-Kit | Bambu ZC004 (Kit 01), 7,4 V | 1 | fest | Strom unbekannt |
| 6.2 | Wandler für das Kit | aus 6–8,4 V auf 7,4 V | 1 | offen | siehe Punkt A |
| 6.3 | Controller | RP2040-Zero | 1 | vorhanden | Firmware 1.3 |
| 6.4 | Schaltmodul Kit | D4184 | 1 | fest | VIN+ und Spannung beim Kit 01 prüfen |
| 6.5 | Freilaufdiode Kit | 1N5819 (1 A) | 1 | fest | nach Strommessung prüfen |
| 6.6 | Ziellaser | 5 V, 20–40 mA | 1 | fest | genauer Typ offen |
| 6.7 | Laserschalter | BS170 | 1 | fest | |
| 6.8 | Pixel | WS2812B | 1–3 | fest | |
| 6.9 | Diode Pixel-Speisung | 1N4001 | 1 | fest | keine Schottky-Diode |
| 6.10 | Widerstände | 1 kΩ, 330 Ω, 100 Ω je 1×; 100 kΩ 2× | 1 Satz | fest | |
| 6.11 | Elko | 1000 µF | 1 | offen | siehe Punkt B |
| 6.12 | Brücke J3, evtl. J1/J2 | Stiftleisten und Jumper | 1 Satz | fest | J3 gesteckt = Kit 01 |
| 6.13 | Kupplung unten | 6-polig | 1 | fest | |

## 7. Wasser und Mechanik

| Nr. | Teil | Menge | Status | Bemerkung |
|---|---|---|---|---|
| 7.1 | Tank, nichtmetallisch | 1 | offen | Inhalt erst nach Messung „Wasser pro Schuss“ |
| 7.2 | Schlauch, Ansaugung, evtl. Filter | 1 Satz | offen | Tank fest oder auf dem Turm noch nicht entschieden |
| 7.3 | Gehäuse mit Dichtung | 1 | offen | 3D-Druck, Regenschutz |
| 7.4 | Gehäuse Sprühkopf für Kit 01 | 1 | offen | grösser und schwerer als Kit 02 |
| 7.5 | Schrauben, Einsätze, O-Ringe, Kabeldurchführungen | 1 Satz | offen | folgt aus der Konstruktion |

## 8. SA-Basis (Gegenstelle, eine für bis zu zwei SA-A)

Ohne sie wird der SA-A nicht geweckt.

| Nr. | Teil | Typ / Wert | Menge | Status | Bemerkung |
|---|---|---|---|---|---|
| 8.1 | Prozessor | XIAO ESP32-S3 mit IPEX-WLAN-Antenne | 1 | fest | Antenne noch prüfen |
| 8.2 | Funkmodul | RFM95, 868 MHz | 1 | vorhanden | das zweite Stück |
| 8.3 | Antenne 868 MHz | | 1 | offen | |
| 8.4 | Radar | wie Dome-C1 | 1 | fest | |
| 8.5 | Luftdrucksensor | BMP180 | 1 | fest | |
| 8.6 | LED-Pixel | an 3,3 V | 1 | fest | |
| 8.7 | IR-Schalter | wie Dome-C1 | 1 | fest | |
| 8.8 | Netzteil und Gehäuse | | 1 | offen | |

## 9. Nur zum Aufbau und Testen

| Teil | Bemerkung |
|---|---|
| USB-Seriell-Adapter 3,3 V (CP2102 oder CH340) | erstes Flashen |
| Labornetzteil, einstellbar 6–8,4 V | ersetzt den Akku bis BMS und Zellen da sind |
| Strommessgerät µA bis A | Ruhestrom und Anlaufstrom des Kits |

## Optional, nicht entschieden

- Zweites Sprüh-Kit (doppelläufig)
- Zweiter Servo für die Neigung
- Solarzelle

## Beim Zusammenstellen aufgefallen

- **A. Wandler im Sprühkopf (6.2):** Ein reiner Step-down liefert 7,4 V nur, solange der Akku
  darüber liegt. Das ist bei 2S nur im oberen Teil der Ladung der Fall, danach sinkt die
  Kit-Spannung mit. Möglichkeiten: hinnehmen, Buck-Boost, oder das Kit direkt am Akku
  betreiben. Das Kit hat laut Angabe selbst einen 7,4-V-Li-Ion-Akku; falls es 2S ohne Regler
  ist, sieht es voll geladen ebenfalls 8,4 V. Am Kit nachmessen, der Wandler könnte entfallen.
- **B. Elko im Sprühkopf (6.11):** Die 1000 µF sitzen im Schema an 5 V, weil Kit 02 dort hängt.
  Beim Kit 01 gehören sie an dessen eigene Speisung. An 5 V genügt weniger, sonst belasten
  sie den S09 (600 mA) bei jedem Einschalten.
- **C. Im Schema fehlen:** BMS, Sicherung, Hauptschalter, Ladebuchse (1.3–1.7),
  Abblockkondensatoren (3.13) und der Elko an der Servo-Schiene (4.3).
- **D. Strom von Kit 01 messen:** Davon hängen BMS, Sicherung, Relais, Wandler, Freilaufdiode
  und Leitungsquerschnitt ab (1.3, 1.4, 2.5, 4.4, 6.2, 6.5).
