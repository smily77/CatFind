# EPF9 Kopf V2 — fest und flach (Rueckfallloesung, falls die Raste zu viel Spiel hat)

Stand 2026-12-13. Gehaeuse in `../Gehaeuse/`.

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_KopfV2.py

Skript `EPF9_KopfV2.py`, Bilder `EPF9_KopfV2_Illustration.png` (Explosion, Schnitt, Montage; Skript
`EPF9_KopfV2_Illustration.py`) und `EPF9_KopfV2_Schnitt.png`. Keine Verstellung im Feld: Ausrichtung ueber die
Wellenverzahnung (Scheibe umstecken, 25 Zaehne = 14,4-Grad-Schritte) und das Pose-Heading.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_V2_Wellenscheibe.stl` | Oe20,6 im Kamin auf der Welle, oben Scheibe 4,6 mit 4 Kernloechern | umgedreht: Oberseite aufs Bett |
| `EPF9_V2_Kopfadapter.stl` | Kopfadapter mit Tasche fuer die Scheibe | Oberseite aufs Bett |

- Wellenscheibe aufgebaut wie die EPF2-Notscheibe (`TurnbaseServoFix`): Unterteil Oe20,6 mit deren Innenverzahnung
  (`../Wellenverzahnung25_Profil.csv`) auf der Welle, 0,4 ueber dem Bund, im Kamin mit 0,5 Luft (r 10,3 zu 10,8).
  **M3 x 8** in die Welle, Kopf in der Scheibe (Senkung Oe5,8 von oben, Boden 1,2). Scheibenteil z 9,6..14,2 (1 mm ueber dem Kamin),
  **1 mm ueber dem Kamin**, 4 Kernloecher Oe2,6 auf r 7 (0/90/180/270 Grad), 4,2 tief.
- Kopf: Platte ab z 10,6 (2 mm ueber dem Kamin, 4,6 mm ueber dem Kabelroehrchen fuer die Kabelschlaufe), unten
  eine Tasche Oe21,2, in der die Scheibe sitzt (Scheibe liegt an der Taschendecke an). **4x M3 x 10** Zylinderkopf
  von oben (6 mm Klemmlaenge, 4 mm im Kernloch); Zentralschraube durch das Mittelloch erreichbar.
- **Gesamthoehe 74,3** (bisher EPF9 76,3, Raste 80,9). Keine Ueberschneidung mit dem Gehaeuse, auch bei
  +/-150 Grad Servodrehung.
- Achtung: die Schrauben werden von oben angezogen, also vor dem Aufsetzen der Sensoren montieren.
