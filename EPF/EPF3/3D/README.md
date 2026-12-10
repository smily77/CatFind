# EPF3 Drehturm: Gehaeuse

Stand 2026-12-10. EPF3 = Feetech **ST3020** (Pan, 12 V), **M5Stack Stamp** (ESP32), DC-DC 12 V -> 5 V
(17 x 12 mm), 1 kOhm fuer den Servobus. Kabel direkt auf den Stamp geloetet, einziger Stecker
ist der am Servo.

| Datei | Teil | Druck (P1S, 0,4 mm, 0,2 mm) |
|---|---|---|
| `EPF3_Gehaeuse.stl` | Gehaeuse, unten offen | offene Seite aufs Bett, ohne Stuetzen (Dach ueberbrueckt 29,6 mm) |
| `EPF3_Boden.stl` | Boden mit Dichtnut | flach, Senkungen aufs Bett |
| `EPF3_Kopfadapter.stl` | Kopfadapter auf dem Horn | Oberseite aufs Bett, wie das Cover-Template |
| `EPF3_Gehaeuse.py` | build123d-Skript, erzeugt alle drei STL | `uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF3_Gehaeuse.py` |
| `EPF3_Schnitt.png`, `EPF3_Explosion.png` | Schnitte und Explosionsbild mit dem Servo (Waveshare-STEP) | |

## Masse
- Gehaeuse 34,4 x 45,4 mm, mit Schraublaschen 47,4 x 58,4 mm. Hoehe Boden-Unterkante bis
  Kopfauflage 67 mm (Boden 3, Gehaeuse 47,5, Kamin bis +8, Adapter-Oberseite +18).
- Kopfadapter = Fussabdruck eines Kopfs (49,5 x 59,68 mm), Kopfmitte auf der Drehachse.

## Aufbau
- **Servo** wird von unten in die Tasche geschoben, der Kragen (Oe13) geht durchs Dach. Der Boden
  drueckt das Servo mit einem Ring um den unteren Zapfen und zwei Stuetzen ans Dach. Keine
  Schrauben am Servo, die Tasche (0,2 mm Luft) haelt es gegen Verdrehen.
- **Elektronikschacht** 9 mm breit neben dem Servo (+x). Stamp hochkant an der Aussenwand, steht
  auf der Ablage (Unterkante z -20,5), darunter der DC-DC. Festkleben (Doppelklebeband/Heisskleber).
- **Dach**: Kamin um die Achse (bis 8 mm hoch) und daneben ein Roehrchen Oe4,5 fuer die
  6 Kupplungsleitungen. Nach dem Verlegen das Roehrchen mit Silikon um die Litzen abdichten.
- **Boden**: 2-mm-Silikonschnur in der Nut (2,2 x 1,5 mm, 25 % Pressung), Zentrierkragen innen,
  4x M3-Senkkopf **kurz (M3 x 8)** in Gewindeeinsaetze M3 x 3 x 4,6 (Loch Oe4,1, 6 tief) in den
  Laschen. Die Schrauben liegen ausserhalb der Dichtung. Der Boden steht 1,2 mm ueber (Tropfkante).
- **Speisung 12 V**: Kabeleinfuehrung Oe5,2 im Boden (mit Roehrchen innen), nach dem Einfaedeln
  mit Silikon/Heisskleber abdichten.
- **Kopfadapter**: sitzt auf dem Alu-Horn (Oe20) des ST3020, 4x **M2,5 x 6** Zylinderkopf von oben
  in die Horngewinde (r = 7 mm), Senkung Oe5. Loch Oe6,5 in der Mitte fuer die Hornschraube.
  Die Oberseite ist ein exakter Ausschnitt des Template-Covers (Pogo-Schlitz und Nuten
  unveraendert), dort wird die Pogo-Leiste eingeklebt wie bei einem Kopf; darunter ist der
  Loetraum offen. Der Schirmrand reicht bis 4 mm ueber das Dach und deckt Kamin und
  Kabelroehrchen ab.
- **Leitungen zur Kupplung**: vom Roehrchen um den Kamin herum zur Pogo-Leiste, genug Schlaufe
  fuer den Drehbereich lassen (weiche Silikonlitze).

## Annahmen, bitte pruefen
- **Servostecker auf der +x-Seite** (Elektronikschacht). Aus der Feetech-Masszeichnung gelesen
  (Projektion nach US-Norm angenommen): Blick von oben, Achse rechts -> Stecker zeigt zum
  Betrachter. Sitzt er auf der anderen Seite, im Skript spiegeln (bzw. melden).
- ST3020-Masse aus dem Feetech-Datenblatt (STS3020) und dem Waveshare-STEP: Gehaeuse
  40,2 x 20,2 x 40, Achse 10,1 mm vom Ende, Horn-Unterkante 2,0 mm ueber dem Servo (0,5 mm Luft
  zum Dach).
- Stamp 24 x 18 x 4,6 mm (Stamp Pico), DC-DC 17 x 12 mm laut Angebot.
- Keine Befestigung des Turms selbst vorgesehen (Pfahl, Platte?) - noch offen.
