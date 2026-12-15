# EPF9 Drehturm (DSPower DS-H008, 300 Grad, PWM) — 3D-Teile

| Ordner | Inhalt | Status |
|---|---|---|
| [`Gehaeuse/`](Gehaeuse/README.md) | Gehaeuse (Glocke), Boden (Stopfen), Probe-Glockenrand, Skript `EPF9_Gehaeuse.py`; dazu der urspruengliche Kopfadapter fuer das Alu-Horn (ersetzt) | gedruckt |
| [`Kopf/`](Kopf/README.md) | Kopf im Feld ausrichtbar: Wellenscheibe, Rastschieber (Druckknopf, 15 Grad), Kopfadapter mit Bajonett (76,8 mm) | neuer, flacher Stand 2026-12-15, noch nicht gedruckt |
| [`Kopf_V2/`](Kopf_V2/README.md) | Kopf fest und flach (73,8 mm): Wellenscheibe im Kamin + Kopfadapter mit 4 Schrauben | Rueckfallloesung |

- `Wellenverzahnung25_Profil.csv`: Innenverzahnung 25 Zaehne fuer die Servowelle, uebernommen aus der
  EPF2-Notscheibe (`../../EPF2/3D/EPF2_Rettungsscheibe.stl`); von `Kopf/` und `Kopf_V2/` verwendet.
- Die Skripte in `Kopf/` und `Kopf_V2/` importieren `Gehaeuse/EPF9_Gehaeuse.py` und pruefen gegen
  `Gehaeuse/EPF9_Gehaeuse.stl`; jeweils aus dem eigenen Ordner aufrufen.
- Konzept zur Kopfausrichtung: `../Konzept_Kopfausrichtung.md`.
