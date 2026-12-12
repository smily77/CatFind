# EPF9 Drehturm — Gehaeuse fuer DSPower DS-H008 (300 Grad, PWM)

Gleiches Prinzip wie EPF3 V2 Rev. c und EPF2: Glocke + Stopfen mit radialem O-Ring, Servo zwischen
Dach und Federring, 4 Senkschrauben waagrecht unter dem O-Ring. Servodaten aus `D:\DS-H008`
(`DS-H008_Dafte_3D.stp`, `DS-H008_1.pdf`); die Lage des Kabels hat der User angegeben (Stirnseite am
Hornende, unten, steht nicht weiter vor als die Befestigungslasche).

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Gehaeuse.py

Mit `H008_DIR` (Servo-Teile w0..w6.stl in Weltkoordinaten) prueft das Skript Servo, Horn (angenommen),
Gehaeuse und Stopfen gegeneinander: keine Ueberschneidung; Servo geht mit 0,28 mm Luft durch die Bohrung.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_Gehaeuse.stl` | Glocke mit Dach, Kamin, Schacht, Buchse, Befestigung -x | offen nach unten |
| `EPF9_Boden.stl` | Stopfen mit O-Ring-Nut und Tasche fuer den Federring | Unterseite aufs Bett |
| `EPF9_Kopfadapter.stl` | Kopfadapter (Template-Cover-Oberseite) | Oberseite aufs Bett |
| `EPF9_Probe_Glockenrand.stl` | nur der Glockenrand unterhalb z -37,0 | offen nach unten |

## Vorbereitung Servo
- **Befestigungslasche am fernen Ende (gegenueber dem Horn) buendig absaegen/abfeilen.** Spart 7,5 mm Laenge.
- Die Lasche am Hornende darf bleiben: dort ist der Innenraum fuer Kabeltuelle und Kabelbogen ohnehin
  bis y +17,8 verlaengert, die Lasche hat darin Platz (geht mit 0,9 mm Luft durch die Bohrung).

## Masse
- Grundflaeche **45,8 x 54,6 mm** (EPF3 V2 46,0 x 47,2; +7,4 in y fuer das Kabel am Hornende).
- Gehaeuse z -50,2..1,5 (Dach), Kamin bis 9,0, Kopfadapter bis 26,5: gesamt **76,7 mm**.
- DS-H008: Koerper 40 x 20, Boden z -38,6 flach, Oberseite z 0, Bund um die Achse r 7,5 bis z 1,5 und
  r 5 bis z 2,6, Verzahnung 25T bis z 6,6. Dach liegt auf der Oberseite (z 0), Loch Oe16,6 fuer den Bund.
- Schacht +x 16,3 breit, Buchse L712AS in der -y-Wand (x 18,35, z -9), Ablage Stamp darunter wie EPF3.
- Befestigung -x: 4 Einsaetze M3 im Quadrat 30, Mitte y -6,2, z -21,5.

## Annahmen, bitte pruefen
- **Horn**: rundes Alu-Horn 25T wie beim EPF3 (Oe20, 4,5 dick, 4x M3 auf r 7), Unterseite z 3,0
  (0,4 ueber dem Bund). Der Kopfadapter ist dafuer gebaut. Ein anderes Horn -> `HORN_*` im Skript anpassen.
- **Kabel**: Tuelle samt Bogen bleibt innerhalb y +17,5 (Laschenende), Kabel geht von dort seitlich in
  den Schacht. Die Fuehrungsrippe +y sitzt deshalb am Servoende (y 8,2..9,8) und erst ab 8 mm ueber
  dem Boden.

## Teileliste
- O-Ring **48 x 2** (Nutgrund-Umfang 154,2 mm, 2,3 % gedehnt), O-Ring 8 x 2 (Federring unter der Achse)
- 4x M3 x 8 Senkkopf (waagrecht, Kernloch Oe2,6, -x-Seite 3,4 tief versenkt)
- 4x M3 x 8 Zylinderkopf (Kopfadapter aufs Horn, wie EPF3)
- Einsaetze M3 x 3 x 4,6: 4x Befestigung -x, 3x unten im Stopfen

## Elektrik (nicht Teil des Gehaeuses)
PWM-Servo: kein Servobus, Signal direkt vom Stamp. Blockierstrom bis 5 A: der DC-DC 12 -> 5 V muss das liefern.
