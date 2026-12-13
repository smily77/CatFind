# EPF9 Kopf — im Feld ausrichtbar: Druckknopf-Raste 15 Grad + Bajonett

Stand 2026-12-13, Konzept `../../Konzept_Kopfausrichtung.md`. Gehaeuse in `../Gehaeuse/`.

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Kopfausrichtung.py

Ersetzt Alu-Horn und `../Gehaeuse/EPF9_Kopfadapter.stl`. Skript `EPF9_Kopfausrichtung.py`; Bilder `EPF9_Kopfausrichtung_Illustration.png`
(Explosion, Schnitt, Funktion) und `EPF9_Kopfausrichtung_Schnitt.png`, erzeugt mit `EPF9_Kopfausrichtung_Illustration.py`.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_Wellenscheibe.stl` | Unterteil Oe20,6 im Kamin + Scheibe Oe28 x 7,6 mit 24 Rasttaschen, Nut und 3 Kerben | **umgedreht: Oberseite aufs Bett** (wie die EPF2-Notscheibe) |
| `EPF9_Rastschieber.stl` | Rahmen mit Knopf, 3 Zaehnen und Fuehrungsstift | flach aufs Bett (wie im STL) |
| `EPF9_Kopfadapter_Raste.stl` | Kopfadapter mit Zentrierzapfen, 3 Haken, Federnocken, Knopfloch | Oberseite aufs Bett |

- **Wellenscheibe**: Unterteil Oe20,6 im Kamin (0,5 Luft zur Kaminwand) mit der Innenverzahnung 25 Zaehne der
  Notscheibe (`../Wellenverzahnung25_Profil.csv`, r 2,81..3,07, 4 mm lang), **M3 x 8 Zylinderkopf** von oben in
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
