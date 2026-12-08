// EPFServo.h -- EPFCore: Servo-Bus und Pan-Geometrie, fuer beide Tuerme gleich.
// Ohne Board-Pruefung: auch das CYD-Stellgeraet (EPF1_Stell) bindet das ein.
#pragma once

// ── Servo-Bus (Feetech, Half-Duplex, 1 Mbit/s) ────────────────────────────────
#define servoBusSpeed   1000000
#define panServoID      2             // EPF1: ST3215, EPF0: ST3020 (gleiche STS-Registerkarte)
#define panServoOrigin  2048
#define PAN_TICKS_PER_DEG (4096.0f / 360.0f)
#define tiltServoID     4
#define PAN_LIMIT_DEG   170.0f
#define TILT_LIMIT_DEG  30.0f
// Physisches Pan-Fenster (Kabel!) in absoluten Servo-Ticks - unabhaengig davon, wohin
// die 0 per "NULL HIER" verschoben wurde.
#define PAN_PHYS_MIN    ((int)(panServoOrigin - PAN_LIMIT_DEG * PAN_TICKS_PER_DEG))
#define PAN_PHYS_MAX    ((int)(panServoOrigin + PAN_LIMIT_DEG * PAN_TICKS_PER_DEG))
