// =====================================================================
//  EPF1_TF1_Scan_6_3_0 -- EPF1 (Busgeraet #23) mit Kopf TF1 = TOFSense-F
// ---------------------------------------------------------------------
//  Programmname nach EPF/README.md: Turm EPF1, Kopf TF1, Funktion Scan, xCom 6_3_0.
//  Rundumscan -> VPS /localize -> Welt-Pose (EPFScan.h), Entfernungsmesser in rangerTOF.ino.
//  Erkennung beim Start: zuerst UART (Werkseinstellung 921600, aktive Ausgabe,
//  16-Byte-Frame 0x57 0x00 ...), dann I2C (Adresse 0x08 + Modul-ID, Register 0x20).
//
//  Board: esp32:esp32:XIAO_ESP32S3
// =====================================================================
#define EPF_TURM     1
#define EPF_PROGRAM  "EPF1_TF1_Scan_6_3_0"
#define MODE_NAME    "TF1 Scan"
#define RANGER_NAME  "TOFSense"
#define RANGER_HEAD  "TF1"
#define EPF_HEADS    "TF1"
#define MODE_ROLES   roleLocate
#define MODE_ACTIONS ((1u<<actCalibrate)|(1u<<actClearPose))
#define MODE_STG     0u
#define VPS_LOC_TIMEOUT_MS 30000

#define TOF_UART_BAUD  921600
#define TOF_I2C_HZ     100000
#define TOF_MIN_MM     100          // naeher = Turm-/Gehaeuse-Reflex, verwerfen
#define TOF_MAX_MM     15000        // TOFSense-F: 15 m
#define TOF_VALID_STATUS 1          // dis_status gueltiger Messungen - empirisch 2026-11-14 an diesem
                                    // Modul (I2C): Raum 0,5..2,7 m alle Status 1. Andere Werte = verwerfen
#define SCAN_SAMPLES   3            // neue TOF-Messungen je Schritt (Median)
// hier oben: die Arduino-Prototypen stehen sonst vor dem Struct
struct TofFrame { uint32_t sysTime, dist; uint16_t status, strength; uint8_t precision; };

#include <EPFCore.h>
#include <EPFScan.h>

void setup() { epfSetup(); }
void loop()  { epfLoop(); }
