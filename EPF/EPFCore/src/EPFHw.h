// EPFHw.h -- EPFCore: Hardware der Drehtuerme EPF0 / EPF1
//
// Das Programm waehlt den Turm VOR dem Einbinden:  #define EPF_TURM 1   (bzw. 0)
// Gemeinsam fuer die Turm-Programme (ueber EPFCore.h) und den Hardware-Test.
//
//   EPF1 = Busgeraet #23: Seeed XIAO ESP32-S3, Pan ST3215, Tilt ST-Servo.
//          Board esp32:esp32:XIAO_ESP32S3. Schema: EPF/Schema_EPF1.pdf (gedreht gescannt).
//   EPF0 = Busgeraet #24: Drehturm des MapDiscovery, ESP32 Dev, Pan ST3020 an 12 V,
//          Tilt SC15. Board esp32:esp32:esp32. Pins aus MapDiscoveryV2/Common/MDV2Config.h.
//          Als Busgeraet NOCH NICHT GETESTET; Status-Pixel und AUX-Stecker unbekannt.
#pragma once

#ifndef EPF_TURM
  #error "EPF_TURM fehlt: im Programm vor dem Einbinden #define EPF_TURM 0 oder 1 setzen"
#endif

// ── Turm-Auswahl ──────────────────────────────────────────────────────────────
#if EPF_TURM == 1
  #if !defined(CONFIG_IDF_TARGET_ESP32S3)
    #error "EPF1 ist ein XIAO ESP32-S3: Board esp32:esp32:XIAO_ESP32S3 waehlen"
  #endif
  #define EPF_ID          EPF1          // Busgeraet #23 (xComDef6_3.h)
  #define EPF_NAME        "EPF1"
  #define EPF_NVS         "epf1"        // Pan-0 im NVS (Namensraum NICHT aendern: Pan-0 ginge verloren)
  #define TILT_SERVO_ST
  // Servo-Bus: TX --[1kΩ]--+-- Servo-Datenleitung, RX direkt
  #define SERVO_TX_PIN    1             // GPIO1 / D0 (ueber 1 kΩ)
  #define SERVO_RX_PIN    2             // GPIO2 / D1 (direkt)
  // Slave-Port / Turmkabel "SIS": UART oder I2C je nach Kopf (TOFSense-F: I2C, SDA 7, SCL 8)
  #define SLAVE_PIN_A     7             // GPIO7 / D8: UART-RX (Sensor-TX) bzw. I2C-SDA
  #define SLAVE_PIN_B     8             // GPIO8 / D9: UART-TX (Sensor-RX) bzw. I2C-SCL
  // I2C-AUX-Stecker
  #define AUX_PIN_SDA     5             // GPIO5 / D4  (Zuordnung SDA/SCL aus dem Schema, pruefen)
  #define AUX_PIN_SCL     6             // GPIO6 / D5
  #define pixelPin        4             // GPIO4 / D3 -> 1x WS2812 (5 mm), aus dem Schema gelesen
#elif EPF_TURM == 0
  #if !defined(CONFIG_IDF_TARGET_ESP32)
    #error "EPF0 ist ein ESP32 Dev: Board esp32:esp32:esp32 waehlen"
  #endif
  #define EPF_ID          EPF0          // Busgeraet #24 (xComDef6_3.h)
  #define EPF_NAME        "EPF0"
  #define EPF_NVS         "epf0"
  #define TILT_SERVO_SC
  #define SERVO_TX_PIN    16
  #define SERVO_RX_PIN    17
  #define SLAVE_PIN_A     26            // wie MapDiscovery: ESP-RX (Sensor-TX)
  #define SLAVE_PIN_B     25            // ESP-TX (Sensor-RX)
  #define pixelPin        -1            // kein Status-Pixel bekannt
#else
  #error "EPF_TURM muss 0 oder 1 sein"
#endif

// ── Tilt-Servo-Typ (je Turm oben gesetzt) ─────────────────────────────────────
//   TILT_SERVO_ST -> ST-Servo (ST3020/ST3215) - 4096 Ticks/360°, Origin 2048
//   TILT_SERVO_SC -> SC-Servo (SC15)          - 1024 Ticks/180°, Origin 680
#if defined(TILT_SERVO_ST) && defined(TILT_SERVO_SC)
  #error "TILT_SERVO_ST und TILT_SERVO_SC gleichzeitig gesetzt"
#elif defined(TILT_SERVO_SC)
  #define tiltServoOrigin    680
  #define TILT_TICKS_PER_DEG (1024.0f / 180.0f)
  #define TILT_TICKS_MAX     1023
#elif defined(TILT_SERVO_ST)
  #define tiltServoOrigin    2048
  #define TILT_TICKS_PER_DEG (4096.0f / 360.0f)
  #define TILT_TICKS_MAX     4095
#endif

#include "EPFServo.h"
#include "EPFStell.h"
