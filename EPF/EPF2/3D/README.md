# EPF2 Drehturm — Gehaeuse fuer Feetech ST3215

Gleiches Prinzip wie EPF3 Variante 2 Rev. c (`../../EPF3/3D/`, Glocke + Stopfen mit radialem
O-Ring), angepasst auf das ST3215 (Waveshare-STEP `ST3215-3D.zip`, Zeichnung `ST3215-2D.zip`).
Skript: `EPF2_Gehaeuse.py` (importiert Hilfsfunktionen und Kopfadapter aus dem EPF3-Skript).

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF2_Gehaeuse.py

Mit `ST3215_DIR` (Servo-Teile w0..w7.stl in Weltkoordinaten) prueft das Skript Servo, Horn,
Gehaeuse und Stopfen gegeneinander: keine Ueberschneidung, Servo geht mit 0,49 mm Luft durch die Bohrung.

| Datei | Teil | Druck |
|---|---|---|
| `EPF2_Gehaeuse.stl` | Glocke mit Dach, Kamin, Schacht, Buchse, Befestigung -x | offen nach unten |
| `EPF2_Boden.stl` | Stopfen mit O-Ring-Nut, Sockel mit 4 Andruecknoppen | Unterseite aufs Bett |
| `EPF2_Kopfadapter.stl` | Kopfadapter (Template-Cover-Oberseite) | Oberseite aufs Bett |
| `EPF2_Probe_Glockenrand.stl` | nur der Glockenrand unterhalb z -30,8, zum Testen des O-Ring-Sitzes | offen nach unten |

## Bilder
`EPF2_Schnitte.png` (Schnitte x=0, y=0, z=-20), `EPF2_3D_Laengsschnitt.png`, `EPF2_3D_Draufsicht_Schnitt.png`,
`EPF2_3D_Innen_unten.png`; erzeugt mit `../../Hilfsprogramme/3D/render_turm.py` (Aufruf im Kopf des Skripts).

## Masse
- Grundflaeche **50,5 x 52,2 mm** (EPF3 V2: 46,0 x 47,2; das ST3215 ist 4,5 breiter und 5 laenger).
- Hoehe Gehaeuse z -44,0..4,4 (Dach), Kamin bis 10,9, Kopfadapter bis 28,4: gesamt **72,4 mm**
  (EPF3 V2: 77,1), weil das ST3215 niedriger ist.
- Elektronikschacht +x 16,3 breit wie EPF3, Buchse L712AS in der -y-Wand oben (x 20,7, z -6,1).
- Befestigung -x: 4 Einsaetze M3 im Quadrat 30, Mitte y -12,5, z -15.

## Was anders ist als beim EPF3
- **Oberseite ST3215 nicht flach**: am Hornende z 0, ab r 10,8 um die Achse (und am Rand ab y -5,5)
  eine Erhoehung bis z 2,6. Horn: Nabe Oe10,6 z 0,2..2,2, Scheibe Oe19,2 z 2,2..4,7.
  Darum ist das **Dach gestuft**: auf dem Hornende liegt das Servo am Dach an (z 0, fester Anschlag
  wie bisher), darueber ein Napf r 10,0 fuer Horn und Adapter-Nabe (Boden z 0..1,5, Loch Oe11,6 fuer
  die Hornnabe). Ueber der Erhoehung und dem Schacht ist der Innenraum bis z 2,9 hoch, die
  Dachoberseite liegt ueberall auf z 4,4. Die Grenze zur Erhoehung folgt deren steiler Flanke
  (r 10,8 + z/3,9) mit 0,2 mm Luft; der Ring zwischen Napf und Erhoehung ist dadurch 0,98..1,34 mm dick.
- **Unterseite**: tiefster Punkt ist die Erhoehung hinter den Steckerbuchsen (z -32,4) und der Zapfen
  (Oe6 bis z -33,1). Der Stopfen liegt 0,3 unter der Erhoehung; um den Zapfen ein Sockel r 8,5 mit
  Tasche fuer Ring und Zapfen. **Kein Federring**: 4 Andruecknoppen (Kegel Oe3 -> Oe1,2, r 6,5) auf dem
  Sockel ragen 0,15 mm in den flachen Boden am Hornende und werden beim Schliessen angedrueckt.
  Unter den Buchsen (eingesenkt z -27,5) bleiben bis zum Stopfen 2,2..9,4 mm fuer Stecker und
  Kabel; die Kabel gehen seitlich (+x) in den Schacht.
- **O-Ring 50 x 2** statt 44 x 2 (groessere Bohrung). Nut wie EPF3 Rev. b (2,05 unter der Bohrung,
  2,7 breit), Nutgrund-Umfang 158,9 mm -> 1,1 % gedehnt.
- **Kopfadapter**: wie EPF3, Nabe Oe19,2 (Horn ST3215) statt 20, Napf/Kamin innen r 10,0 (0,4 Luft).
  Schirmrand, Kamin und Kabelroehrchen haben zum Dach dieselben Abstaende wie beim EPF3, darum
  Adapteroberseite z 28,4. Die Hornloecher sind im STEP Oe2,5 (M3-Gewinde). Die Senkungen der
  Hornschrauben liegen 8 mm ueber dem Horn (im Kegel; mit 4 mm wie beim EPF3 waeren sie seitlich aus
  der duennen Nabe ausgebrochen): Schrauben **M3 x 10** (8 Klemmlaenge + 2 im Horn, Horn 2,5 dick).

## Teileliste
- O-Ring 50 x 2 (NBR 70 oder Silikon)
- 4x M3 x 8 Senkkopf (waagrecht, Kernloch Oe2,6 im Stopfen, -x-Seite 3,4 tief versenkt)
- 4x M3 x 10 Zylinderkopf (Kopfadapter aufs Horn)
- Einsaetze M3 x 3 x 4,6: 4x Befestigung -x, 3x unten im Stopfen (Abziehen/Befestigen, eins in
  der Gehaeusemitte)

## Montage
1. Buchse, Stamp, DC-DC in den Schacht (Ablage fuer den Stamp an der +x-Wand, +y-Ende, damit er
   nicht unter der Buchse liegen muss). Servo von unten bis ans Dach schieben, Leitungen durchs Roehrchen.
2. Stecker einstecken, Kabel seitlich in den Schacht legen.
3. O-Ring 50 x 2 (gefettet) in die Nut, Stopfen einschieben, 4 Schrauben.

## Zu pruefen
- Zuerst `EPF2_Probe_Glockenrand.stl` + Stopfen drucken (O-Ring 50 x 2 Sitz, Schrauben).
- Platz fuer Stamp + DC-DC im Schacht: unter der Buchse 18 mm Hoehe, am +y-Ende volle Hoehe 35 mm.
- Kopfadapter dreht frei: min. 0,4 mm Luft (Nabe im Napf), geprueft ueber 360 Grad.

## Rettung erster Druck (2026-12-13): Kopfadapter auf Scheibe
Im ersten Druck war der Kragen (Kamin) zu eng fuer den Adapter und das Horn sass hoeher als im Modell.
Der Kragen wurde abgerissen, auf dem Horn sitzt die selbst konstruierte Scheibe `EPF2_Rettungsscheibe.stl`
(Oe19,8 x 4,6, 4 Gewinde M3 auf r 7,1, Mittelzapfen Oe7 bis 6,9 ueber der Scheibe, Loch Oe3,2 fuer die
Zentralschraube). Oberkante Scheibe gemessen 6,7 mm ueber dem Dach -> Welt z 11,1.

`EPF2_Kopfadapter_Scheibe.py` -> `EPF2_Kopfadapter_Scheibe.stl` (Oberseite aufs Bett), Bild `EPF2_Kopfadapter_Scheibe_Schnitt.png`:
- Nabe Oe19,8 liegt auf der Scheibe, darueber Kegel 45 Grad zur Platte; Schirmrand 2,5 ueber dem Dach wie bisher.
- Zapfenloch Oe7,6 bis 0,5 ueber die Zapfenspitze, darueber Zugangsloch Oe6,5 (Zentralschraube erreichbar).
- Senkungen erst ueber dem Zapfen: **4x M3 x 12** Zylinderkopf, 3,5 mm im Gewinde der Scheibe.
- Oberseite z 28,6 (Gesamthoehe 72,6), Kabelraum ueber dem Roehrchen 6,2 mm. Keine Ueberschneidung mit
  Scheibe und Gehaeuse; druckpruefung.py wie beim bisherigen Adapter.
