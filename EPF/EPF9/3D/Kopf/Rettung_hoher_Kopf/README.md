# Rettung fuer den gedruckten hohen Kopf (80,9 mm, Stand 2026-12-13/14)

Der grosse Kopf bleibt wie gedruckt. Neu zu drucken sind nur kleine Teile:

| Datei | Teil | Menge | Druck |
|---|---|---|---|
| `EPF9_Probe_Scheibenrand.stl` | nur Nut und Rand der Scheibe, **zuerst drucken und am Kopf testen** | 1,4 cm3 | umgedreht |
| `EPF9_Wellenscheibe.stl` | Scheibe mit den Kerben an der richtigen Stelle | 6,0 cm3 | umgedreht: Oberseite aufs Bett |
| `EPF9_Rastschieber.stl` | Steg duenner und Knopf 0,6 kuerzer (der alte stiess beim Einsetzen am Federnocken an) | 1,3 cm3 | flach |
| `EPF9_Kopfadapter_Raste.stl` | der bereits gedruckte Kopf, nur fuer die Pruefung, **nicht neu drucken** | | |

Probe: Rand mit den Kerben ueber die Haken stecken, er muss bis auf die Kopfplatte gehen und sich dann drehen lassen.
Pruefung: `../EPF9_Passungspruefung.py . hoch`, alle Punkte OK. Knopf steht 1,4 mm vor und wird 2 mm gedrueckt.
