# EPF9 Drehturm — Gehaeuse fuer DSPower DS-H008 (300 Grad, PWM)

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
| `EPF9_Kopfadapter.stl` | Kopfadapter (Template-Cover-Oberseite) | Oberseite aufs Bett |
| `EPF9_Probe_Glockenrand.stl` | nur der Glockenrand unterhalb z -37,0 | offen nach unten |

## Servo
- **Beide Befestigungslaschen bleiben dran.** Der Innenraum ist an beiden Enden verlaengert:
  am Hornende bis y +17,8 (Laschen + Kabeltuelle/Kabelbogen), am fernen Ende bis y -37,8 (Lasche).
  Die Buchse in der -y-Wand liegt im Schacht daneben (x ab 10,1), die Lasche reicht nur bis x +/-9.
- Kein Federring: 4 Andruecknoppen (Kegel Oe3 -> Oe1,2) auf dem Stopfen um die Achse ragen 0,15 mm
  in den Servoboden und werden beim Schliessen angedrueckt.

## Bilder
`EPF9_Schnitte.png` (Schnitte x=0, y=0, z=-20), `EPF9_3D_Laengsschnitt.png`, `EPF9_3D_Draufsicht_Schnitt.png`,
`EPF9_3D_Innen_unten.png`; erzeugt mit `../../Hilfsprogramme/3D/render_turm.py` (Aufruf im Kopf des Skripts).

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

## Kopf im Feld ausrichten (2026-12-13, Konzept `../Konzept_Kopfausrichtung.md`): Druckknopf-Raste 15 Grad
Ersetzt Alu-Horn und `EPF9_Kopfadapter.stl`. Skript `EPF9_Kopfausrichtung.py`; Bilder `EPF9_Kopfausrichtung_Illustration.png`
(Explosion, Schnitt, Funktion) und `EPF9_Kopfausrichtung_Schnitt.png`, erzeugt mit `EPF9_Kopfausrichtung_Illustration.py`.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_Wellenscheibe.stl` | Rohr auf der Welle + Scheibe Oe28 x 7,6 mit 24 Rasttaschen, Nut und 3 Kerben | **umgedreht: Oberseite aufs Bett** (wie die EPF2-Notscheibe) |
| `EPF9_Rastschieber.stl` | Rahmen mit Knopf, 3 Zaehnen und Fuehrungsstift | flach aufs Bett (wie im STL) |
| `EPF9_Kopfadapter_Raste.stl` | Kopfadapter mit Zentrierzapfen, 3 Haken, Federnocken, Knopfloch | Oberseite aufs Bett |

- **Wellenscheibe** (aufgebaut wie die EPF2-Notscheibe): Rohr Oe7 mit der Innenverzahnung 25 Zaehne der
  Notscheibe (`Wellenverzahnung25_Profil.csv`, r 2,81..3,07, 4 mm lang), **M3 x 8 Zylinderkopf** von oben in
  die Welle (Boden 2,8, Senkung Oe6,4). Scheibe Oe28 x 7,6 (z 9,6..17,2, 1 mm ueber dem Kamin), von unten:
  24 Rasttaschen 2,6 x 1,6 (z 10,3..13,6), Steg 0,8, umlaufende Nut r 12,5 (z 14,4..16,0), Rand 1,2 mit
  3 Einfuehrkerben bei 60/165/285 Grad.
- **Kopf**: Platte liegt auf der Scheibe, Zentrierzapfen Oe6,1 in der Schraubensenkung. **3 Haken**
  (Lippe 1,2 dick, greift 1,2 mm unter den Rand) halten den Kopf gegen Abheben und Kippen (Bajonett).
  Die Haken sind ungleich verteilt: nur in **einer** Stellung stehen alle drei ueber den Kerben
  (Montagestellung); in allen anderen Stellungen haelt mindestens ein Haken, meist alle drei (geprueft).
  Keine Loecher oben, kein Zubehoerloch betroffen.
- **Rastschieber** unter der Platte, auf Hoehe der Taschen (z 10,5..13,5), rund um die Scheibe. Rechts (+x)
  3 Zaehne (je 15 Grad versetzt), links der **Knopf durch die linke Kopfwand** (steht 2 mm vor). **Druckfeder
  Da 4, L0 10, Blocklaenge < 4** auf dem Fuehrungsstift rechts (eingerastet 8, gedrueckt 6 mm). Gefuehrt
  links im Knopfloch, rechts mit dem Stift Oe3 in der Bohrung der rechten Wand.
- **Bedienung**: Knopf druecken und halten, Kopf drehen, loslassen -> rastet ein. Spiel ca. +/-0,9 Grad.
  Zahnlast bei 2,3 Nm (DS-H008 Stillstand) ca. 12 MPa Scherung auf 3 Zaehne.
- **Montage Kopf**: Kopf umgedreht hinlegen, Feder in die Tasche des Federnockens, Schieber mit dem Stift voran
  in Feder und Wandbohrung, ca. 3,6 mm nach rechts druecken, bis der Knopf innen an der linken Wand vorbeigeht,
  absenken, loslassen.
- **Aufsetzen**: Scheibe mit M3 x 8 auf der Welle festschrauben. Kopf so drehen, dass die Haken ueber den
  Kerben stehen (einzige Stellung, in der er ganz absinkt), Knopf gedrueckt halten, Kopf aufsetzen, ein Stueck
  drehen, loslassen. Abnehmen umgekehrt (zurueck in die Montagestellung).
- Gesamthoehe 80,9 (vorher 76,3). Kollisionspruefung 0: Kopf/Gehaeuse/Scheibe (alle Drehstellungen),
  Schieber eingerastet und gedrueckt gegen Kopf und Scheibe; eingerastet sperrt die Raste.
- Kabel vom Roehrchen zum Pogo: unter dem Schieber (frei bis z 14) seitlich nach hinten fuehren.

## Kopf V2 (2026-12-13): fest und flach, Rueckfallloesung falls die Raste zu viel Spiel hat
Skript `EPF9_KopfV2.py`, Bild `EPF9_KopfV2_Schnitt.png`. Keine Verstellung im Feld: Ausrichtung ueber die
Wellenverzahnung (Scheibe umstecken, 25 Zaehne = 14,4-Grad-Schritte) und das Pose-Heading.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_V2_Wellenscheibe.stl` | Scheibe Oe20,6 x 5,2 im Kamin direkt auf der Welle | umgedreht: Oberseite aufs Bett |
| `EPF9_V2_Kopfadapter.stl` | Kopfadapter, Nabe bis auf die Scheibe, Platte direkt darueber | Oberseite aufs Bett |

- Scheibe z 2,8..8,0 (0,5 Luft zum Kamin), Innenverzahnung der EPF2-Notscheibe (`Wellenverzahnung25_Profil.csv`),
  **M3 x 8** in die Welle (Boden 1,2), 4 Kernloecher Oe2,6 auf r 7 (0/90/180/270 Grad), 4,6 tief.
- Kopf: Nabe Oe20,6 reicht in den Kamin bis auf die Scheibe, Platte ab z 10,6 (2 mm ueber dem Kamin,
  4,6 mm ueber dem Kabelroehrchen fuer die Kabelschlaufe). **4x M3 x 10** Zylinderkopf von oben (Senkung
  bis 6 mm ueber der Scheibe, 4 mm im Kernloch); Zentralschraube durch das Mittelloch erreichbar.
- **Gesamthoehe 74,3** (bisher EPF9 76,3, Raste 80,9). Keine Ueberschneidung mit Gehaeuse, auch bei
  +/-150 Grad Servodrehung.
- Achtung: die Schrauben werden von oben angezogen, also vor dem Aufsetzen der Sensoren montieren.
