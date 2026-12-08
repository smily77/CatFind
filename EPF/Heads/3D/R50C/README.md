# EPF-Kopf R50-C (Lidar AERO SELFIE R50-C)

Abgeleitet vom Gehaeuse-Template in `../Template/` (Kopie von D:\EPFHeadHousing, mit Designregeln). Stand 2026-12-08.

| Datei | Teil | Aenderung gegenueber Template |
|---|---|---|
| `R50C_Cover.stl` | Cover | 24,5 mm statt 16,5 mm hoch (+8 mm, eingefuegt bei z=10,5 ueber den Domen); Sensortasche, Frontfenster mit 0,6-mm-Lippe, Fuehrungen mit Quetschrippen, Anschlag hinten |
| `R50C_BackCover.stl` | Rueckdeckel | Platte 21 statt 13 mm hoch (+8 mm), Schraubloecher unveraendert |
| `R50C_Clip_R50oben.stl` | Clip | Lochabstand 26,1 statt 18,1 mm, nur wenn der R50-Kopf **oben** sitzt. Sitzt er **unten**, passt der Original-Clip |
| `R50C_Stuetze.stl` | Stuetze (optional) | Steht auf dem Boden, haelt den Sensor von unten (0,15 mm Luft) |
| Boden | – | Original `../Template/TurnBaseHeadTemplateBase.stl` |

Unveraendert: alle Loecher (M3-Dome 12 mm tief von der Bodenseite wie im Original, also
gleiche Schrauben), Stapelloecher 7 mm unter Oberkante, Pogo-Aussparung, Nuten.

## Sensor
Masse laut Massbild: Koerper 20,5 x 13,6 x 21,4 mm, R3, Laschen gesamt 28,5 mm,
Stecker-Aussparung unten 8 x 4 mm, 4,2 mm vor der Rueckseite. Sensor liegt oben am
Deckel an, Front 1 mm hinter der Aussenflaeche, Stecker zeigt zum Boden (7,7 mm Platz
fuer GH1.25-Stecker und Kabel). Laschenbereich ist frei, die Laschenloecher werden
nicht benutzt.

## Druck (P1S, 0,4 mm, 0,2 mm)
- Cover wie das Template: Oberseite (Pogo-Schlitz) aufs Bett, ohne Stuetzen.
  Das Frontfenster ueberbrueckt 19 mm.
- Einbau: Sensor von unten in die Tasche druecken, Front voran an die Lippe. Die
  Quetschrippen klemmen ihn. Bei Bedarf einen Tropfen Heisskleber, oder die Stuetze einlegen.

## Bilder
`R50C_Massbild.png` (Masszeichnung des Sensors), Renderings `R50C_Cover_aussen.png`,
`R50C_Cover_innen.png`, `R50C_BackCover.png`, `R50C_Clip_R50oben.png`, `R50C_Stuetze.png`.
