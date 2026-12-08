// EPFHeadTH1.h -- EPFCore: Kopf TH1 = Tilt-Kopf (Feetech SC15 am Servobus)
// Der Tilt gehoert zum Kopf, nicht zum Turm (siehe EPF/Koepfe.md). Ein Programm mit TH1
// im Namen setzt vor #include <EPFCore.h>:  #define EPF_HEAD_TH1
// Ohne Board-Pruefung: auch der Hardware-Test bindet das ein.
#pragma once

#define tiltServoID        4
#define tiltServoOrigin    680                  // SC15: 1024 Ticks auf 180 Grad
#define TILT_TICKS_PER_DEG (1024.0f / 180.0f)
#define TILT_TICKS_MAX     1023
#define TILT_LIMIT_DEG     30.0f
