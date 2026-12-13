# EPF9 Drehturm — Gehaeuse und Boden (Stopfen) fuer DSPower DS-H008 (300 Grad, PWM)

Gleiches Prinzip wie EPF3 V2 Rev. c und EPF2: Glocke + Stopfen mit radialem O-Ring, Servo zwischen
Dach und 4 Andruecknoppen auf dem Stopfen (kein Federring), 4 Senkschrauben waagrecht unter dem O-Ring. Servodaten aus `D:\DS-H008`
(`DS-H008_Dafte_3D.stp`, `DS-H008_1.pdf`); die Lage des Kabels hat der User angegeben (Stirnseite am
Hornende, unten, steht nicht weiter vor als die Befestigungslasche).

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Gehaeuse.py

Mit `H008_DIR` (Servo-Teile w0..w6.stl in Weltkoordinaten) prueft das Skript Servo, Horn (angenommen),
Gehaeuse und Stopfen gegeneinander: keine Ueberschneidung ausser den Noppen (0,15 Uebermass, gewollt); Servo mit Laschen
geht mit 0,89 mm Luft durch die Bohrung.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_Gehaeuse.stl` | Glocke mit Dach, Kamin, Schacht, Buchse, Befestigung -x | offen nach unten |
| `EPF9_Boden.stl` | Stopfen mit O-Ring-Nut und 4 Andruecknoppen | Unterseite aufs Bett |
| `EPF9_Kopfadapter.stl` | urspruenglicher Kopfadapter fuer das Alu-Horn, **ersetzt** durch `../Kopf/` bzw. `../Kopf_V2/` | Oberseite aufs Bett |
| `EPF9_Probe_Glockenrand.stl` | nur der Glockenrand unterhalb z -37,0 | offen nach unten |

## Servo
- **Beide Befestigungslaschen bleiben dran.** Der Innenraum ist an beiden Enden verlaengert:
  am Hornende bis y +17,8 (Laschen + Kabeltuelle/Kabelbogen), am fernen Ende bis y -37,8 (Lasche).
  Die Buchse in der -y-Wand liegt im Schacht daneben (x ab 10,1), die Lasche reicht nur bis x +/-9.
- Kein Federring: 4 Andruecknoppen (Kegel Oe3 -> Oe1,2) auf dem Stopfen um die Achse ragen 0,15 mm
  in den Servoboden und werden beim Schliessen angedrueckt.

## Bilder
`EPF9_Schnitte.png` (Schnitte x=0, y=0, z=-20), `EPF9_3D_Laengsschnitt.png`, `EPF9_3D_Draufsicht_Schnitt.png`,
`EPF9_3D_Innen_unten.png`; erzeugt mit `../../../Hilfsprogramme/3D/render_turm.py` (Aufruf im Kopf des Skripts).

## Masse
- Grundflaeche **45,8 x 62,2 mm** (Servo mit Laschen 55 lang, dazu Kabelbogen am Hornende).
- Gehaeuse z -50,2..1,5 (Dach), Kamin bis 8,6, Kopfadapter bis 26,1: gesamt **76,3 mm**.
- DS-H008: Koerper 40 x 20, Boden z -38,6 flach, Oberseite z 0, Bund um die Achse r 7,5 bis z 1,5 und
  r 5 bis z 2,6, Verzahnung 25T bis z 6,6. Dach liegt auf der Oberseite (z 0), Loch Oe16,6 fuer den Bund.
- Schacht +x 16,3 breit, Buchse L712AS in der -y-Wand (x 18,35, z -9), Ablage Stamp darunter wie EPF3.
- Befestigung -x: 4 Einsaetze M3 im Quadrat 30, Mitte y -10,0, z -21,5.

## Annahmen, bitte pruefen
- **Horn** (vom User bestaetigt): rundes Alu-Horn 25T wie beim EPF3 (Oe20, 4,5 dick, 4x M3 auf r 7).
  Angenommen: sitzt auf dem Bund (Unterseite z 2,6, Oberseite 7,1). Sitzt es hoeher, wird nur der Abstand
  Schirmrand-Dach groesser (Kamin bis 8,6, Adapter bis 26,1). Adapter dreht frei, min. 0,8 mm Luft.
- **Kabel**: Tuelle samt Bogen bleibt innerhalb y +17,5 (Laschenende), Kabel geht von dort seitlich in
  den Schacht; unterhalb z -31 bleibt am Hornende alles frei.

## Fuehrungen (druckbar, alle an einer Wand angebunden)
- An beiden Enden je ein Steg an der Stirnwand, Unterkante 45 Grad (Gehaeuse wird offen nach unten gedruckt):
  Anschlag gegen die Servo-Stirnseite (x 9,25..10,2, 0,1 Luft) und Seitenfuehrung (x 10,2..11,9, reicht
  1,8 neben das Servo). -y: unter der Buchse (bis z -17,8); +y: ueber dem Kabelweg (ab z -31 an der Wand).
- Auf der -x-Seite je eine Leiste an der -x-Wand als Stirnanschlag (x -10,2..-9,25).
- Die Laschen (x +/-8,97) gleiten beim Einschieben an den Anschlaegen vorbei.
- Ersetzt die frei stehenden Rippen der ersten Fassung (begannen in der Luft, nicht druckbar).

## Teileliste
- O-Ring **53 x 2** (Nutgrund-Umfang 169,4 mm, 1,7 % gedehnt; 52 x 2 ginge auch, 3,7 %)
- 4x M3 x 8 Senkkopf (waagrecht, Kernloch Oe2,6, -x-Seite 3,4 tief versenkt)
- 4x M3 x 8 Zylinderkopf (Kopfadapter aufs Horn, wie EPF3)
- Einsaetze M3 x 3 x 4,6: 4x Befestigung -x, 3x unten im Stopfen

## Elektrik (nicht Teil des Gehaeuses)
PWM-Servo: kein Servobus, Signal direkt vom Stamp. Blockierstrom bis 5 A: der DC-DC 12 -> 5 V muss das liefern.
