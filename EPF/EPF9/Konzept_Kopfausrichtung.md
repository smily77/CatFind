# EPF9: Kopf im Feld ausrichten (Konzept, noch nicht umgesetzt)

Stand 2026-12-13. Ausloeser: Die EPF2-Rettungsscheibe hat gezeigt, dass sich eine Zwischenscheibe auf dem
Horn gut drucken laesst. Beim EPF9 dreht das DS-H008 nur **300 Grad**. 60 Grad bleiben tot, und wo dieser
tote Winkel liegt, haengt davon ab, wie der Kopf auf dem Servo sitzt. Ein Servobus-Servo (ST3215, 360 Grad)
hat dieses Problem nicht.

## Was wirklich gebraucht wird
- Die Software kennt die Ausrichtung des Turms schon: die Pose hat einen Heading-Wert (`myPose.heading`,
  `EPFScan.h` rechnet Zielrichtungen damit um), dazu kommt der Pan-0-Offset. **Die Feinausrichtung macht
  also die Software.**
- Die Mechanik muss nur dafuer sorgen, dass der **tote Winkel (60 Grad) dorthin zeigt, wo nichts zu tun ist**
  (Wand, Hecke, hinter dem Turm). Dafuer reicht eine Rasterung in Schritten von etwa 15 Grad: der Rest
  (hoechstens +/-7,5 Grad) geht von der nutzbaren Breite ab, dann bleiben **mindestens 285 Grad**.
- Ausrichten im Feld: Turm montieren, Servo einschalten (es haelt seine Mittelstellung = "0 Grad"),
  Kopf loesen, in die gewuenschte Richtung drehen, festziehen. Kein Zerlegen, kein Horn abziehen.

## Moeglichkeiten
| | Wie | Raster | Im Feld | Haelt sicher | Neuer Druck |
|---|---|---|---|---|---|
| A | Horn auf der Verzahnung (25 Zaehne) umstecken | 14,4 Grad | schlecht: Kopf ab, Hornschraube raus, Horn abziehen | ja | nein |
| B | Kopf auf der Scheibe nur geklemmt (Reibung) | stufenlos | gut | Kunststoff setzt sich, kann bei einem Schlag rutschen | ja |
| **C** | **Stirnverzahnung zwischen Scheibe und Kopf**, eine Mittelschraube | **15 Grad (24 Zaehne)** | **gut: Schraube 2-3 Umdrehungen loesen, Kopf anheben, drehen, festziehen** | **ja, formschluessig** | ja |

A geht sofort und ohne Druck, ist aber muehsam und braucht Werkzeug am Horn. B wuerde rutschen, wenn
der Kopf irgendwo anschlaegt, und waere danach unbemerkt verdreht. **Vorschlag: C.**

## Vorschlag C im Detail
**Scheibe** (fest auf dem Alu-Horn, wird einmal montiert):
- Fuss Oe20,6 im Kamin (Kamin innen r 10,8 -> 0,5 Luft), sitzt auf dem Horn.
- 4x M3 Senkkopf von oben in die Gewinde des Horns (r 7). Diese Schrauben verschwinden spaeter unter dem Kopf.
- Oben, ueber dem Kamin (Kamin endet z 8,6, darueber 1 mm Luft), ein **Kranz Oe27** mit **24 Zaehnen**
  auf der Oberseite (Ring r 9..13,5, Zahnhoehe ca. 1 mm, 90 Grad Flanken; Teilung aussen 3,5 mm, gut druckbar).
  Der Kranz ragt ueber den Kamin hinaus und wirkt gleichzeitig als **Regendach** ueber dem Spalt zum Kamin.
- In der Mitte ein **Gewindeeinsatz M4** (oder M3, siehe Fragen) und ein **Zentrierzapfen**.
- Markierungen am Kranzrand alle 15 Grad, "0" auf der Servo-Mittelstellung.

**Kopf**:
- Unterseite: Gegenverzahnung (24 Zaehne) und Zentrierbohrung fuer den Zapfen.
- **Eine Mittelschraube** von oben durch das vorhandene Zugangsloch in den Einsatz (M4 x 16..20
  Zylinderkopf). Die bisherigen 4 Hornschrauben im Kopf entfallen.
- Strich am Kopf als Zeiger auf die Kranzmarken (zum Wiederfinden nach einem Umbau).

**Was sich am EPF9-Gehaeuse aendert**: nichts. Der Kopf wird nur etwa so hoch wie jetzt (Kranz statt
Nabe im Kamin); das rechne ich beim Konstruieren genau nach.

**Ablauf im Feld**
1. Turm montieren, einschalten, Servo faehrt auf Mitte (150 Grad = "0").
2. Mittelschraube 2-3 Umdrehungen loesen, Kopf 1,5 mm anheben, drehen, bis der tote Winkel nach hinten
   zeigt, einrasten, festziehen.
3. Richtung des Kopfes in der Pose eintragen (Heading wie bei EPF1, "Pose von Hand"). Fertig, die
   Software rechnet die Restabweichung heraus.

## Fragen an dich, bevor ich konstruiere
1. **Raster**: 15 Grad (24 Zaehne, robust) oder 10 Grad (36 Zaehne, feiner, Zaehne kleiner)?
2. **Mittelschraube**: M4 (fester, Einsatz Oe5,6) oder M3 (gleiche Teile wie ueberall)?
3. **Horn beim EPF9**: sitzt es wie angenommen (Oberseite 7,1 ueber dem Servo, also 5,6 ueber dem Dach)?
   Beim EPF2 war es hoeher als im Modell; am gedruckten EPF9 einmal messen: Abstand Hornoberseite - Dach.
4. Soll derselbe Aufbau (Scheibe mit Kranz) spaeter auch fuer EPF2/EPF3 gelten? Dort braucht es ihn nicht
   (360 Grad), aber dann waeren alle Koepfe gleich zu montieren.
