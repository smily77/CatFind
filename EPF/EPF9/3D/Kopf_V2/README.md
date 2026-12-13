# EPF9 Kopf V2 — fest und flach (Rueckfallloesung, falls die Raste zu viel Spiel hat)

Stand 2026-12-13. Gehaeuse in `../Gehaeuse/`.

    uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_KopfV2.py

Skript `EPF9_KopfV2.py`, Bilder `EPF9_KopfV2_Illustration.png` (Explosion, Schnitt, Montage; Skript
`EPF9_KopfV2_Illustration.py`) und `EPF9_KopfV2_Schnitt.png`. Keine Verstellung im Feld: Ausrichtung ueber die
Wellenverzahnung (Scheibe umstecken, 25 Zaehne = 14,4-Grad-Schritte) und das Pose-Heading.

| Datei | Teil | Druck |
|---|---|---|
| `EPF9_V2_Wellenscheibe.stl` | Scheibe Oe20,6 x 5,2 im Kamin direkt auf der Welle | umgedreht: Oberseite aufs Bett |
| `EPF9_V2_Kopfadapter.stl` | Kopfadapter, Nabe bis auf die Scheibe, Platte direkt darueber | Oberseite aufs Bett |

- Scheibe z 2,8..8,0 (0,5 Luft zum Kamin), Innenverzahnung der EPF2-Notscheibe (`../Wellenverzahnung25_Profil.csv`),
  **M3 x 8** in die Welle (Boden 1,2), 4 Kernloecher Oe2,6 auf r 7 (0/90/180/270 Grad), 4,6 tief.
- Kopf: Nabe Oe20,6 reicht in den Kamin bis auf die Scheibe, Platte ab z 10,6 (2 mm ueber dem Kamin,
  4,6 mm ueber dem Kabelroehrchen fuer die Kabelschlaufe). **4x M3 x 10** Zylinderkopf von oben (Senkung
  bis 6 mm ueber der Scheibe, 4 mm im Kernloch); Zentralschraube durch das Mittelloch erreichbar.
- **Gesamthoehe 74,3** (bisher EPF9 76,3, Raste 80,9). Keine Ueberschneidung mit Gehaeuse, auch bei
  +/-150 Grad Servodrehung.
- Achtung: die Schrauben werden von oben angezogen, also vor dem Aufsetzen der Sensoren montieren.
