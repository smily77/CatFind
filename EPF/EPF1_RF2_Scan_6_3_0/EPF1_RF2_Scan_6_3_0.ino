// =====================================================================
//  EPF1_RF2_Scan_6_3_0 -- EPF1 (Busgeraet #23) mit Kopf RF2 = X40 Laser-Rangefinder
// ---------------------------------------------------------------------
//  Programmname nach EPF/README.md: Turm EPF1, Kopf RF2, Funktion Scan, xCom 6_3_0.
//  Rundumscan -> VPS /localize -> Welt-Pose (EPFScan.h), Entfernungsmesser in rangerX40.ino.
//  UART 19200 8N1, ASCII-Befehle S/O/D/C (Library X40LaserDistanceMeter). Versorgung 2..3,3 V!
//
//  Board: esp32:esp32:XIAO_ESP32S3
// =====================================================================
#define EPF_TURM     1
#define EPF_PROGRAM  "EPF1_RF2_Scan_6_3_0"
#define MODE_NAME    "RF2 Scan"
#define RANGER_NAME  "X40"
#define RANGER_HEAD  "RF2"
#define EPF_HEADS    "RF2"
#define MODE_ROLES   roleLocate
#define MODE_ACTIONS ((1u<<actCalibrate)|(1u<<actClearPose))
#define MODE_STG     0u
#define VPS_LOC_TIMEOUT_MS 30000

#define X40_BAUD            19200
#define X40_MEAS_TIMEOUT_MS 2500     // eine Messung (D) wartet hoechstens so lange
#define X40_MIN_MM          100
#define X40_MAX_MM          30000    // ~33,5 m kommt bei "kein Ziel"
// hier oben: die Arduino-Prototypen stehen sonst vor dem Struct
struct X40Result { bool ok; int32_t mm; int sq; String raw; };

#include <EPFCore.h>
#include <EPFScan.h>

void setup() { epfSetup(); }
void loop()  { epfLoop(); }
