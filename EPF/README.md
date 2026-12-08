# EPF – Drehtürme und Köpfe

Stand 2026-12-08, Nomenklatur festgelegt mit dem User. Die Umstellung der bestehenden
Programme (heute `EPF1/EPF1_6_3_0`) folgt.

## Türme

| Turm | Busgerät | Hardware |
|---|---|---|
| **EPF0** | #24 (DHCP) | Drehturm des MapDiscovery: ESP32 Dev, Pan ST3020 an 12 V |
| **EPF1** | #23 (DHCP) | XIAO ESP32-S3, Pan ST3215 |

- Die **Bus-ID gehört zum Turm**, nicht zum Kopf. EPF1 ist #23, egal welcher Kopf montiert ist.
- Der Turm soll zur Laufzeit melden, welche Rolle er mit dem montierten Kopf hat
  (z. B. Aktor mit Reichweite, IR-Strahler). Wer heute nach dem festen Typ aus
  `xComDef6_3.h` entscheidet (z. B. der Button), soll künftig nach dieser Meldung gehen.
- Die Köpfe stehen in [Koepfe.md](Koepfe.md).

## Programmnamen

```
<Turm>_<Köpfe von unten nach oben>_<Funktion>_<Protokollversion>
```

- **Turm:** `EPF0` oder `EPF1`, wenn das Programm nur für diesen Turm umgesetzt ist;
  `EPFx`, wenn es auf beiden läuft. Die Türme unterscheiden sich nur durch
  Compiler-Direktiven.
- **Köpfe:** die Kürzel aus `Koepfe.md`, vom untersten Kopf an.
- **Funktion:** was das Programm tut, z. B. `IRSpot`, `Scan`, `Spray`.
- **Protokollversion:** xCom-Version wie bei allen Bus-Programmen, heute `6_3_0`.

Beispiele:

| Programm | Bedeutung |
|---|---|
| `EPF1_IR1_IRSpot_6_3_0` | IR-Strahler, nur auf EPF1 umgesetzt |
| `EPFx_TH1_SP1_Spray_6_3_0` | Tilt-Kopf, darauf der Sprühkopf, auf EPF0 und EPF1 |

## Gemeinsamer Code: Bibliothek EPFCore

Was alle Turm-Programme brauchen (Servobus, Pan-0, Pose, xCom-Bus, OTA, Stell-Protokoll),
kommt in die Bibliothek **EPFCore**. Die Programme enthalten nur noch den
kopfspezifischen Teil. Die Hardware-Unterschiede zwischen EPF0 und EPF1 (Board, Pins,
Servo, ID) wählt eine Compiler-Direktive.

## Hilfs- und Testprogramme

Hilfs- und Testprogramme (z. B. Hardwaretest, Stellgerät) folgen dem Namensschema
nicht. Sie liegen unter `EPF/` in einem eigenen Bereich.
