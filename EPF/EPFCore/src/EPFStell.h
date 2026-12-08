// EPFStell.h -- EPFCore: Stell-Protokoll (UDP, kein xCom) zwischen Turm und dem
// CYD-Bediengeraet EPF/Hilfsprogramme/EPF1_Stell. Das CYD sendet an Broadcast oder die
// gelernte IP, der Turm antwortet an den Absender.
#pragma once
#include <stdint.h>

#define STELL_PORT      4330
#define STELL_MAGIC     0xE1
enum : uint8_t { ST_POLL = 0, ST_PAN = 1, ST_ZERO_HERE = 2, ST_GO_ZERO = 3, ST_SCAN = 4 };
struct __attribute__((packed)) StellCmd   { uint8_t magic, type; uint16_t value; };   // ST_PAN: absolute Ticks
struct __attribute__((packed)) StellState {
  uint8_t  magic;
  uint8_t  servoOk;       // Pan antwortet
  uint16_t panGoal;       // absolute Ticks
  uint16_t panPos;        // absolute Ticks (Ist)
  uint16_t panOrigin;     // aktuelle 0 in Ticks
  uint8_t  tempC;
  uint8_t  busy;          // 1 = Scan laeuft
  uint8_t  poseValid;
  int32_t  poseX, poseY;  // mm
  uint16_t poseHead;      // PA-Einheiten 0..4095
  int8_t   poseMir;
};
