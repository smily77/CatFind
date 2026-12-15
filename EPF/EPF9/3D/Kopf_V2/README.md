# EPF9 Kopf V2 — fest und flach (Rueckfallloesung, falls die Raste zu viel Spiel hat)

Stand 2026-12-15 (Scheibe nur noch 1,5 mm ueber dem Kamin). Gehaeuse in `../Gehaeuse/`.

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_KopfV2.py

Skript `EPF9_KopfV2.py`, Bilder `EPF9_KopfV2_Illustration.png` (Explosion, Schnitt, Montage; Skript
`EPF9_KopfV2_Illustration.py`) und `EPF9_KopfV2_Schnitt.png`. Keine Verstellung im Feld: Ausrichtung ueber die
Wellenverzahnung (Scheibe umstecken, 25 Zaehne = 14,4-Grad-Schritte) und das Pose-Heading.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_V2_Wellenscheibe.stl` | Oe20,6 x 7,1 im Kamin auf der Welle, 4 Kernloecher | umgedreht: Oberseite aufs Bett |
| `EPF9_V2_Kopfadapter.stl` | Kopfadapter, ebene Platte liegt auf der Scheibe | Oberseite aufs Bett |

- Wellenscheibe aufgebaut wie die EPF2-Notscheibe (`TurnbaseServoFix`): Unterteil Oe20,6 mit deren Innenverzahnung
  (`../Wellenverzahnung25_Profil.csv`) auf der Welle, 0,4 ueber dem Bund, im Kamin mit 0,5 Luft (r 10,3 zu 10,8).
  **M3 x 8** in die Welle (Senkung Oe5,8 von oben, Boden 1,2; der Schraubenkopf ragt 0,9 mm ins Mittelloch des
  Kopfes). Oberseite z 10,1 = **1,5 mm ueber dem Kamin**, 4 Kernloecher Oe2,6 auf r 7 (0/90/180/270 Grad), 5,7 tief.
- Kopf: Platte liegt eben auf der Scheibe (1,5 mm ueber dem Kamin, 4,1 mm ueber dem Kabelroehrchen fuer die
  Kabelschlaufe). **4x M3 x 10** Zylinderkopf
  von oben (6 mm Klemmlaenge, 4 mm im Kernloch); Zentralschraube durch das Mittelloch erreichbar.
- **Gesamthoehe 73,8** (bisher EPF9 76,3, Raste 76,8). Keine Ueberschneidung mit dem Gehaeuse, auch bei
  +/-150 Grad Servodrehung.
- Scheibe und Kopfadapter nicht mit dem Stand 2026-12-14 (Tasche im Kopf) mischen.
- Achtung: die Schrauben werden von oben angezogen, also vor dem Aufsetzen der Sensoren montieren.
