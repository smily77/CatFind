# EPF3 Drehturm: Gehaeuse

Stand 2026-12-10 (Rev. 2: Buchse L712AS, Befestigung -x, Ecksaeulen). EPF3 = Feetech **ST3020** (Pan, 12 V), **M5Stack Stamp** (ESP32), DC-DC 12 V -> 5 V
(17 x 12 mm), 1 kOhm fuer den Servobus. Kabel direkt auf den Stamp geloetet, einziger Stecker
ist der am Servo. Speisung 12 V ueber die wasserdichte Buchse **Switchcraft L712AS**.

| Datei | Teil | Druck (P1S, 0,4 mm, 0,2 mm) |
|---|---|---|
| `EPF3_Gehaeuse.stl` | Gehaeuse, unten offen | offene Seite aufs Bett, ohne Stuetzen (Dach ueberbrueckt 29,6 mm) |
| `EPF3_Boden.stl` | Boden mit Dichtnut | flach, Senkungen aufs Bett |
| `EPF3_Kopfadapter.stl` | Kopfadapter auf dem Horn | Oberseite aufs Bett, wie das Cover-Template |
| `EPF3_Gehaeuse.py` | build123d-Skript, erzeugt alle drei STL | `uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF3_Gehaeuse.py` |
| `EPF3_Schnitt.png`, `EPF3_Explosion.png` | Schnitte und Explosionsbild mit dem Servo (Waveshare-STEP) | |

## Masse
- Gehaeuse 46,0 x 45,4 mm, mit den Ecksaeulen 59,0 x 58,4 mm. Hoehe Boden-Unterkante bis
  Kopfauflage 74,5 mm (Boden 3, Gehaeuse 47,5, Kamin bis +8, Adapter-Oberseite +25,5).
- Breiter als Rev. 1 (34,4) wegen der Buchse (+7,3 mm Schacht) und der dicken
  Befestigungswand (+4,3 mm). Die Buchse hinter dem Servo haette das Gehaeuse ~20 mm laenger gemacht.
- Kopfadapter = Fussabdruck eines Kopfs (49,5 x 59,68 mm), Kopfmitte auf der Drehachse.

## Aufbau
- **Servo** wird von unten in die Tasche geschoben, der Kragen (Oe13) geht durchs Dach. Der Boden
  drueckt das Servo mit einem Ring auf den Absatz um den unteren Zapfen (Oe12,9, 1,5 mm unter
  der Servo-Unterseite) und zwei Stuetzen auf die Unterseite ans Dach. Keine
  Schrauben am Servo, die Tasche (0,2 mm Luft) haelt es gegen Verdrehen.
- **Schacht** 16,3 mm breit neben dem Servo (+x). Oben an der -y-Schmalseite sitzt die Buchse,
  darunter der Stamp hochkant an der Aussenwand (steht auf der Ablage, Unterkante z -38,5), der
  DC-DC oben neben der Buchse (y -7..+10). Festkleben (Doppelklebeband/Heisskleber).
- **Buchse L712AS** in der -y-Schmalseite, oben (Mitte 9 mm unter dem Servodeckel, 18,45 mm neben
  der Achse). Loch Oe11,3 (empfohlen 11,18), Wand dort innen plan auf **2,0 mm** gesenkt (max. 2,29).
  Einbau **von innen, vor dem Servo**: Buchse von unten in den Schacht, Flansch mit O-Ring an die
  Innenwand, aussen Scheibe + Mutter (von Hand, dann 8-10 lb-in). Platz innen geprueft fuer Flansch,
  Koerper und Loetfahnen (~19 mm tief), aussen fuer Mutter und Stecker (0,8 mm zur Ecksaeule).
- **Befestigung**: 4 Gewindeeinsaetze M3 x 3 x 4,6 in der -x-Wand (gegenueber dem Schacht),
  Quadrat **30 x 30 mm**, Mitte y -10 / z -22 (also 10 mm vor der Achse Richtung fernes Ende,
  22 mm unter dem Servodeckel). Loch Oe4,1, 5,5 tief, dahinter 1,2 mm geschlossen -> Schraube
  hoechstens **5 mm** in die Wand (Einsatz 3 + 2).
- **Dach**: Kamin um die Achse (bis 8 mm hoch) und daneben ein Roehrchen Oe4,5 fuer die
  6 Kupplungsleitungen. Nach dem Verlegen das Roehrchen mit Silikon um die Litzen abdichten.
- **Boden**: 2-mm-Silikonschnur in der Nut (2,2 x 1,5 mm, 25 % Pressung), Zentrierkragen innen,
  4x M3-Senkkopf **M3 x 8** in Gewindeeinsaetze M3 x 3 x 4,6 (Loch Oe4,1, 8 tief) in den
  **Ecksaeulen**. Die Saeulen gehen ueber die ganze Hoehe bis ins Dach und greifen in beide Waende,
  sie koennen nicht abbrechen. Die Schrauben liegen ausserhalb der Dichtung. Der Boden steht
  1,2 mm ueber (Tropfkante). Keine Kabeleinfuehrung mehr im Boden.
- **Kopfadapter** (Rev. 4): massive Platte 13,5 mm dick, sitzt mit einer Nabe Oe20 auf dem
  Alu-Horn des ST3020 (Kegel 45 Grad von der Nabe zur Platte, 0,5 mm ueber dem Kamin). 4x **M3** Zylinderkopf von oben in die Horngewinde (r = 7 mm), Durchgang Oe3,4, Senkung Oe6 (Kopf ~5,5), 15 mm tief, Klemmlaenge 4 mm: **M3 x 8** (4 mm im Horn, Horn 4,5 dick) oder M3 x 6 (nur 2 mm). Loch Oe6,5 in der Mitte fuer die Hornschraube. Unter der Platte (z 6..12) liegt die Kabelschlaufe.
  Die Oberseite ist ein exakter Ausschnitt des Template-Covers (Pogo-Schlitz und Nuten
  unveraendert), dort wird die Pogo-Leiste eingeklebt wie bei einem Kopf; darunter ist der
  Loetraum offen. Der Schirmrand reicht bis 4 mm ueber das Dach und deckt Kamin und
  Kabelroehrchen ab.
- **Loecher seitlich und vorne** wie am Turm TurnBaseUpServo: Oe4 5 tief (Einsatz M3 x 3 x 4,6 oder M3),
  dann Oe3 bis 12 tief. Seitlich je 3 (7 mm unter der Oberseite, Lage wie die Stapelloecher der Koepfe),
  vorne 3 (Mitte 10 mm unter der Oberseite, 10 / 11 mm daneben 6 mm darunter). Clip: Standard-Kopf ->
  Template-Clip (18,1), R50-C -> `R50C_Clip_R50oben.stl` (26,1).
- **Leitungen zur Kupplung**: vom Roehrchen um den Kamin herum zur Pogo-Leiste, genug Schlaufe
  fuer den Drehbereich lassen (weiche Silikonlitze).

## Annahmen, bitte pruefen
- Servostecker: das ST3020 hat auf beiden Seiten einen, der zum Schacht wird benutzt.
- Buchse: Masse laut Switchcraft-Zeichnung L712AS Rev. G (Stecker 761KS.. grob als Oe15,2 angenommen).
- ST3020-Masse aus dem Feetech-Datenblatt (STS3020) und dem Waveshare-STEP: Gehaeuse
  40,2 x 20,2 x 40, Achse 10,1 mm vom Ende, Horn-Unterkante 2,0 mm ueber dem Servo (0,5 mm Luft
  zum Dach).
  Unterseite: Absatz um den Zapfen 1,5 mm (plane Flaeche r 4,4..5,8), darin Ring bis 1,8 mm,
  Zapfen 5,7 mm (Rev. 3, nach Probedruck: Rev. 2 hatte den Absatz nicht, Boden ging nicht zu).
- Stamp 24 x 18 x 4,6 mm (Stamp Pico), DC-DC 17 x 12 mm laut Angebot.
