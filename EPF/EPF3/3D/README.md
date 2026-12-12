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

---

# Variante 2 "Glocke + Stopfen" (Alternative zu Gehaeuse/Boden Rev. 3)

Stand 2026-12-12. Kopfadapter, Kamin, Kabelroehrchen, Buchse, Schacht und Befestigung -x
(4 Einsaetze) bleiben wie oben. Neu sind nur Gehaeuse und Boden.

| Datei | Teil | Druck |
|---|---|---|
| `EPF3_V2_Gehaeuse.stl` | Glocke, unten offen | offene Seite aufs Bett, ohne Stuetzen |
| `EPF3_V2_Boden.stl` | Stopfen mit O-Ring-Nut | Unterseite aufs Bett |
| `EPF3_V2_Probe_Glockenrand.stl` | nur die unteren 13,6 mm der Glocke | zuerst drucken: O-Ring-Sitz + Schrauben testen |
| `EPF3_V2_Gehaeuse.py` | Skript (importiert `EPF3_Gehaeuse.py`) | wie oben, `uv run ... EPF3_V2_Gehaeuse.py` |
| `EPF3_V2_Schnitt.png`, `EPF3_V2_Explosion.png` | Schnitte mit Servo, Explosionsbild | |

## Was anders ist als Rev. 3
- **Wasser**: Die Gehaeusewand geht 1,4 mm unter den Boden (Tropfkante = Gehaeuse-Unterkante).
  Wasser laeuft aussen am Gehaeuse herunter und tropft ab, es laeuft nie ueber eine Fuge.
  Die einzige Fuge zeigt nach unten.
- **Dichtung ohne mechanische Aufgabe**: geschlossener **O-Ring 44 x 2** (NBR 70 oder Silikon) radial
  am Umfang des Stopfens. Die Pressung ergibt sich aus Bohrung und Nutgrund, nicht aus
  Schraubenkraft; der O-Ring wird nicht axial belastet. Kein Faden mehr, keine Stossstelle.
  Nutgrund-Umfang 139,8 mm, 44 x 2 wird 1,1 % gedehnt. Mit etwas Silikonfett einsetzen.
  Rev. b (2026-12-12): Nut 0,5 mm tiefer, weil der Probedruck sehr streng ging. Nominal ist der
  Nutgrund jetzt 2,05 unter der Bohrung (keine Pressung auf dem Papier); die reale Pressung kommt
  aus der Drucktoleranz (Bohrung druckt kleiner, Stopfen groesser).
- **Schrauben ausserhalb der Dichtung**: 4x **M3 x 8 Senkkopf** waagrecht durch die Glockenwand
  (je eine von jeder Seite: Mitte +x und -x bei y = -10, y-Enden bei x = 12; die -x-Schraube ist in der
  5,8 dicken Wand 3,4 tief versenkt (Oe6,8), damit auch dort M3 x 8 reicht und nichts uebersteht), 4,4 mm **unter** dem O-Ring, in Gewindeeinsaetze
  Kernloecher **Oe2,6** im Stopfen (6,5 tief), M3 direkt eingeschraubt, keine Einsaetze (Rev. b Oe3,0
  drehte nach einmal Eindrehen durch -> Rev. c Oe2,6). Sie halten den Stopfen und stuetzen die duennen
  Waende in der Mitte gegen den O-Ring-Druck.
- **Servo**: wird von unten in die Tasche geschoben und liegt oben flach am Dach an (wie bisher). Von unten
  drueckt ein **O-Ring 8 x 2 als Federring** auf den Absatz um den Zapfen (z -41,5), genau unter der
  Abtriebsachse, Auflage im Stopfen z -43,0 -> 25 % zusammengedrueckt (Toleranz +/-0,2 -> 15..35 %).
  Damit ist das Servo zwischen Dach und Federring gehalten, der Stopfen sitzt auf den Schrauben,
  und Druck- und Servotoleranzen nimmt der Federring auf, nicht die Dichtung.
- **Kompakter**: keine Ecksaeulen mehr. Grundflaeche **46,0 x 47,2 mm** (Rev. 3 mit Saeulen 59,0 x 58,4).
  Dafuer 2,6 mm hoeher (Unterkante z -51,6 statt -49,0), weil Nut und Schrauben uebereinander liegen.

## Masse
- Bohrung (Dichtzone, z -51,6..-40,9): x -11,2..26,6, y -31,2..11,2, Ecken R 4,5, darueber
  45-Grad-Uebergang in die Servotasche (Rev. 3). Die Bohrung ist an -x und an den y-Enden 0,9 mm
  groesser als die Tasche, damit das Servo (Ecken R 1,5) durch die runden Ecken passt (0,25 Luft geprueft).
- Wand: y-Enden 2,4 (oberhalb z -40 3,3; Buchse innen auf 2,0 plangesenkt), +x 2,4, -x 5,8 in der Bohrung.
- Stopfen: 0,15 mm Luft je Seite, z -50,2..-40,3 (0,3 unter dem Servo), Nut 2,7 breit z -44,3..-41,6,
  Nutgrund 2,05 unter der Bohrung (Rev. b, vorher 1,55). Oben 1-mm-Fase. Unten 3 blinde Loecher Oe4,1
  5 tief (Einsatz M3): (18/-22), (18/2) und Mitte des ganzen Gehaeuses (6,0/-10, Rev. c). Zum Herausziehen bzw. Befestigen.

## Montage
1. Buchse, Stamp, DC-DC wie Rev. 3. Servo von unten bis ans Dach schieben, Leitungen durchs Roehrchen.
2. O-Ring 8 x 2 in die Tasche des Stopfens legen, O-Ring 44 x 2 (gefettet) in die Nut.
3. Stopfen gerade von unten einschieben (Einfuehrfase 1 mm), bis die Loecher fluchten, 4 Schrauben rein.

## Zu pruefen am Probe-Ring
- Stopfen geht mit O-Ring mit maessiger Kraft rein und sitzt dicht (Pressung haengt an der XY-Masshaltigkeit:
  +/-0,1 mm am Druck sind +/-5 % Pressung). Zu stramm: `PLUG_CLR`/`GLAND` im Skript anpassen.
- Die Schraubenloecher in der Wand liegen auf dem Weg des O-Rings: Kanten innen leicht entgraten.
