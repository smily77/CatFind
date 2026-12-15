# EPF9 Kopf — im Feld ausrichtbar: Druckknopf-Raste 15 Grad + Bajonett

Stand 2026-12-15 (flach, 76,8 statt 80,9 mm), Konzept `../../Konzept_Kopfausrichtung.md`. Gehaeuse in `../Gehaeuse/`.

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Kopfausrichtung.py

> **Fehldruck 2026-12-15:** Bis Commit `2b65015` passten Kopf und Scheibe nicht zusammen. Das Pruefskript hatte den Kopf
> zum Umdrehen gespiegelt statt gedreht, die Kerben der Scheibe lagen dadurch falsch (Bild `EPF9_Passung_Haken.png`).
> Korrigiert ist nur die **Wellenscheibe**, Kopf und Schieber sind unveraendert. Geprueft wird jetzt mit
> `EPF9_Passungspruefung.py` an den fertigen STL-Dateien, nur mit echten Bewegungen.
> **Hoher Kopf (80,9 mm) schon gedruckt?** Passende Scheibe, Schieber und Probe liegen in `Rettung_hoher_Kopf/`.

Ersetzt Alu-Horn und `../Gehaeuse/EPF9_Kopfadapter.stl`. Skript `EPF9_Kopfausrichtung.py`; Bilder `EPF9_Kopfausrichtung_Illustration.png`
(Explosion, Schnitt, Funktion) und `EPF9_Kopfausrichtung_Schnitt.png`, erzeugt mit `EPF9_Kopfausrichtung_Illustration.py`.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_Wellenscheibe.stl` | Unterteil Oe20,6 im Kamin + Rastkranz Oe28 mit 24 Taschen, darueber Rand Oe31 x 1,2 mit Kerben | **umgedreht: Oberseite aufs Bett** (wie die EPF2-Notscheibe) |
| `EPF9_Rastschieber.stl` | Rahmen mit Knopf, 3 Zaehnen und Fuehrungsstift | flach aufs Bett (wie im STL) |
| `EPF9_Kopfadapter_Raste.stl` | Kopfadapter mit Zentrierzapfen, 3 Haken, Federnocken, Knopfloch | Oberseite aufs Bett |
| `EPF9_Probe_Scheibenrand.stl` | nur der Rand der Scheibe, 1,3 cm3 | umgedreht |
| `EPF9_Probe_Hakenzone.stl` | nur Haken und Zapfen des Kopfs, 2,6 cm3 | wie im STL |

- **Zuerst die beiden Probestuecke drucken** und zusammenstecken, erst danach den Kopf (36 cm3).
- **Alle drei Teile gehoeren zusammen**: nicht mit Teilen vom Stand 2026-12-13/14 mischen.
- **Wellenscheibe**: Unterteil Oe20,6 im Kamin (0,5 Luft zur Kaminwand) mit der Innenverzahnung 25 Zaehne der
  Notscheibe (`../Wellenverzahnung25_Profil.csv`, r 2,81..3,07, 4 mm lang), **M3 x 8 Zylinderkopf** von oben in
  die Welle (Boden 1,6, Senkung Oe6,4). Darueber, 1 mm ueber dem Kamin, der Rastkranz Oe28 (z 9,6..13,1,
  24 Taschen 2,6 x 1,6, unten offen) und der Rand Oe31 (z 13,1..14,3) mit 3 Kerben fuer die Haken
  (75/225/300 Grad) und einer breiten Kerbe bei 180 Grad fuer die Zaehne.
- **Hoehe**: Haken, Zaehne und Schieber liegen auf gleicher Hoehe neben dem Kranz, der Rand liegt in einer Mulde
  der Kopfplatte. Die Kopfplatte ist 4,5 mm ueber dem Kamin. Tiefer geht es nicht: der Schieber (3 mm) dreht
  ueber das Kabelroehrchen und das Kabel (Abstand 3,8 mm).
- **Kopf**: Mulde liegt auf der Scheibe, Zentrierzapfen Oe6,1 in der Schraubensenkung. **3 Haken** (Lippe 2 dick,
  greift 1,2 mm unter den Rand) halten den Kopf gegen Abheben und Kippen (Bajonett). Nur in **einer** Stellung
  (Montagestellung) ist der Kopf frei; in allen anderen 23 Stellungen greifen mindestens 2 Haken (geprueft).
  Keine Loecher oben, kein Zubehoerloch betroffen.
- **Rastschieber** unter der Platte, auf Hoehe der Taschen (z 9,8..12,8), rund um die Scheibe. **Knopf in
  Blickrichtung der Sensoren rechts** (steht 2 mm vor), links 3 Zaehne (je 15 Grad versetzt). **Druckfeder
  Da 4, L0 10, Blocklaenge < 4** auf dem Fuehrungsstift links (eingerastet 8, gedrueckt 6 mm). Gefuehrt
  rechts im Knopfloch, links mit dem Stift Oe3 in der Bohrung der Wand.
- **Bedienung**: Knopf druecken und halten, Kopf drehen, loslassen -> rastet ein. Spiel ca. +/-0,9 Grad.
  Zahnlast bei 2,3 Nm (DS-H008 Stillstand) ca. 12 MPa Scherung auf 3 Zaehne.
- **Montage Kopf**: Kopf umgedreht hinlegen, Feder in die Tasche des Federnockens, Schieber mit dem Stift voran
  in Feder und Wandbohrung (ca. 12 Grad gekippt), ca. 3,7 mm Richtung Feder druecken, bis der Knopf innen an der
  Wand vorbeigeht, absenken, loslassen. (Bis 2026-12-14 stiess der Rahmen dabei am Federnocken an.)
- **Aufsetzen**: Scheibe mit M3 x 8 auf der Welle festschrauben. Kopf so drehen, dass die Haken ueber den
  Kerben stehen (einzige Stellung, in der er ganz absinkt), Knopf gedrueckt halten, Kopf aufsetzen, ein Stueck
  drehen, loslassen. Abnehmen umgekehrt (zurueck in die Montagestellung).
- Gesamthoehe 76,8 (Stand 2026-12-14: 80,9; Alu-Horn-Adapter: 76,3). Kollisionspruefung 0: Kopf/Gehaeuse/Scheibe (alle Drehstellungen),
  Schieber eingerastet und gedrueckt gegen Kopf und Scheibe; eingerastet sperrt die Raste.
- Kabel vom Roehrchen zum Pogo: unter dem Schieber (frei bis z 9,8) seitlich nach hinten fuehren.
