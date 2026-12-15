# EPF9: Kopf im Feld ausrichten

**Umgesetzt 2026-12-13 als Druckknopf-Raste, 15 Grad** (User-Entscheid; siehe `3D/Kopf/README.md`).
Zwischenstand Madenschrauben-Klemmung verworfen: der User wollte einen Knopf zum Druecken.
Wellenscheibe mit 24 Rasttaschen, Rastschieber mit 3 Zaehnen, Knopf in Blickrichtung rechts, Druckfeder links.
Rueckmeldung User: Kopf lag nur auf -> wuerde kippen; Scheibe unten zu dick. Daher: Bajonett (3 ungleich verteilte
Haken im Kopf, Nut + Kerben an der Scheibe) und Scheibe wie die EPF2-Notscheibe (Unterteil Oe20,6 im Kamin + Scheibe 7,6 dick).

Stand 2026-12-13, Fassung 2 nach Rueckmeldung des Users.

## Ausgangslage
- Das DS-H008 dreht nur **300 Grad**. Wo die 60 Grad tote Zone liegt, haengt davon ab, wie der Kopf auf
  dem Servo sitzt. Ein Servobus-Servo (ST3215, 360 Grad) hat dieses Problem nicht.
- Die Feinausrichtung macht die Software: Pose-Heading (`myPose.heading`, `EPFScan.h`) und Pan-0-Offset.
  Die Mechanik muss nur die tote Zone nach hinten legen (Wand, Hecke).

## Vorgaben (User, 2026-12-13)
1. **Kein Alu-Horn.** Eine selbst gedruckte Scheibe sitzt direkt auf der Verzahnung der Servowelle
   (25 Zaehne) und wird mit **einer M3-Schraube in der Welle** gehalten. Die Form der Scheibe ist frei.
2. **Nichts darf von oben bedient werden**: auf dem Kopf sitzen die Sensoren, die bleiben drauf.
   Loesen und Festziehen muss **von der Seite** gehen.
3. Raster 10 Grad ist gut (15 Grad ginge auch). **Eine geklemmte, einfach loesbare Loesung ist auch ok**,
   2 Jahre Haltbarkeit reichen.

## Vorschlag: Klemmring mit seitlicher Schraube (stufenlos)
Weil Klemmen erlaubt ist, braucht es kein Raster: der Kopf laesst sich stufenlos drehen.
Die verbleibende Abweichung traegt man ohnehin im Pose-Heading ein.

**Scheibe** (in der Werkstatt einmal montiert, danach nie mehr angefasst):
- Unten Innenverzahnung 25 Zaehne auf der Welle (z 2,6..6,6), M3-Schraube von oben in die Welle,
  Schraubenkopf versenkt in der Scheibe.
- Unterer Teil Oe20,6 im Kamin (0,5 Luft zur Kaminwand), oben ein **Bund**, der ueber den Kamin
  greift (Regendach, und der Kopf liegt darauf auf: traegt das Gewicht nach unten).
- Darueber ein **runder Klemmzapfen** Oe18, ca. 6 hoch, aussen fein geriffelt (z.B. 72 Rillen 0,3 tief):
  greift besser als glatter Kunststoff und rutscht auch dann nicht gleich, wenn die Klemmung nachlaesst.
- Am Bundrand Striche alle 10 Grad, "0" = Servo-Mitte.

**Kopf** (Unterseite neu, Oberseite mit den Sensoren bleibt wie das Template):
- Unten ein **geschlitzter Klemmring** um den Zapfen (Bohrung Oe18,2, Schlitz 1,5).
- **Eine M3-Schraube quer zum Schlitz** (tangential, Mutter oder Gewindeeinsatz auf der anderen Seite).
  Erreichbar durch einen **waagrechten Kanal von der Kopfseite** her (Inbus 2,5 mm, lange Seite).
  Seite siehe offene Punkte.
- Zeigerstrich am Kopf gegenueber den Bundmarken.

**Haltekraft (Abschaetzung)**: M3 mit ca. 400 N Klemmkraft auf Oe18 ergibt rund 3 Nm Reibmoment.
Der Vergleich mit dem Haltemoment des DS-H008 (Datenblatt) steht noch aus; ist das Servo staerker,
wird der Klemmzapfen groesser. Wenn sich der
Kunststoff setzt, Schraube nachziehen (von der Seite).

**Ablauf im Feld**
1. Turm montieren, einschalten, Servo faehrt auf Mitte (= "0").
2. Seitliche Schraube 1-2 Umdrehungen loesen, Kopf drehen, bis die tote Zone nach hinten zeigt.
3. Schraube anziehen, Richtung des Kopfes als Heading in die Pose eintragen.

**Gehaeuse EPF9**: bleibt wie gedruckt. Der Kopf wird voraussichtlich 2..4 mm hoeher (Klemmring unter
der Platte); das rechne ich beim Konstruieren nach.

## Alternative, falls die Klemmung nicht haelt: Nonius-Raste (formschluessig, 10 Grad)
- Bund der Scheibe mit 18 Kerben (alle 20 Grad, bei Oe24 ca. 4 mm Abstand, gut druckbar).
- Im Kopf 2 waagrechte M3-Schrauben von der Seite, um 10 Grad versetzt zueinander: immer eine von beiden
  trifft eine Kerbe. Ergibt 10-Grad-Schritte ohne feine Zaehne.
- Laesst sich spaeter nachruesten (Kerben + Gewindeeinsaetze), ohne die Klemmung aufzugeben.

## Offene Punkte
1. **Verzahnung der Welle**: 25 Zaehne, Aussendurchmesser? Ich suche die Masse im STEP/Datenblatt
   (DS-H008_1.pdf). Fuer den Druck plane ich eine kleine **Probe-Nabe** (nur die Innenverzahnung), um das
   Uebermass einzustellen, bevor die ganze Scheibe gedruckt wird.
2. **M3-Schraube in der Welle**: Laenge so, dass sie die Scheibe durchgreift und ca. 4 mm in der Welle sitzt.
   Gewindetiefe in der Welle pruefe ich ebenfalls im STEP.
3. Seite fuer den Schraubkanal: Der Kanal dreht mit dem Kopf mit. Vorne (0 Grad) zeigen die Sensoren hin,
   hinten liegt die tote Zone und damit meist die Wand oder der Mast. Darum schlage ich eine **Seite des
   Kopfes** vor (90 Grad zur Blickrichtung), dort ist nach dem Ausrichten praktisch immer Platz fuer den Inbus.
   Links oder rechts? Und darf der Kanal eines der seitlichen Zubehoerloecher ersetzen?
