// =====================================================================
//  EPF1_IR1_IRSpot_6_3_0 -- EPF1 (Busgeraet #23) mit Kopf IR1 = IR-Strahler
// ---------------------------------------------------------------------
//  Programmname nach EPF/README.md: Turm EPF1, Kopf IR1, Funktion IRSpot, xCom 6_3_0.
//  Kern (Bus, Servos, Pan-0, Pose, OTA, CYD) in der Bibliothek EPFCore.
//
//  Der Strahler haengt an der Schaltleitung IR_PIN (Slave-Port SDA, GPIO7): HIGH = ein.
//  Schalter wie beim Dome-C1 (stgIrLight + stgIrAuto, VPS/Display zeigen AUS/EIN/AUTO):
//    AUS  -> aus
//    EIN  -> dauernd ein, der Turm bleibt, wo er steht (cmdRichtung/CYD drehen ihn)
//    AUTO -> "Katze anleuchten": jede catObserved (irgendein Sensor) schaltet fuer IR_HOLD_MS
//            ein. Hat die Meldung Welt-Koordinaten und der Turm eine Welt-Pose, dreht er
//            in Richtung der Katze (laufend nachgefuehrt, begrenzt auf +/-MODE_PAN_LIMIT_DEG).
//            Nach Ablauf aus und zurueck auf 0.
//            AUTO ruht (Strahler aus, Turm auf 0) auch mitten im Anleuchten:
//            - bei Tag: KIVision meldet mowFlagDay (Lux >= 150) im mowerState alle 5 s. Bleibt die
//              Meldung aus (IR_DAY_STALE_MS), gilt "nicht Tag" -> er arbeitet ohne KIVision weiter.
//            - bei einer Person: fireInhibit mit inhibitPerson, so lange wie dort angegeben (60 s
//              nach der letzten Sichtung). Danach braucht es eine neue catObserved.
//            EIN von Hand gilt immer, auch bei Tag und Person.
//  Seriell: i = IR-Status (plus Kern-Befehle, ? = Hilfe)
//
//  Board: esp32:esp32:XIAO_ESP32S3
// =====================================================================
#define EPF_TURM     1
#define EPF_PROGRAM  "EPF1_IR1_IRSpot_6_3_0"
#define MODE_NAME    "IR"
#define EPF_HEADS    "IR1"
#define MODE_ROLES   roleLight
#define MODE_ACTIONS ((1u<<actClearPose))
#define MODE_STG     ((1u<<stgIrLight)|(1u<<stgIrAuto))
// Standort in der Hecke (2026-11-14): Pan nur +/-85 Grad um die 0. Gilt fuer ALLE Pan-
// Bewegungen (clampPan im Kern), solange der Strahler dort steht.
#define MODE_PAN_LIMIT_DEG 85.0f
#define MC_QUEUE_LEN 32                 // fireInhibit darf nicht von catObserved ueberschrieben werden
#include <EPFCore.h>

#define IR_PIN             SLAVE_PIN_A  // GPIO7, Turmkabel GE
#define IR_HOLD_MS         60000UL
#define IR_DAY_STALE_MS    60000UL      // so lange gilt die letzte Tag-Meldung (kommt alle 5 s)
#define IR_AIM_MIN_MS      300          // hoechstens so oft neu ausrichten
#define IR_AIM_MOVE_MS     400          // Fahrzeit je Nachfuehrung
#define IR_AIM_DEADBAND_DEG 2.0f        // kleinere Aenderungen nicht anfahren

void setup() { epfSetup(); }
void loop()  { epfLoop(); }

unsigned long irLastCatMs = 0, irLastAimMs = 0, irLastAimSay = 0;
bool     irHadCat = false, irAimPending = false;
int8_t   irOut = -1;                           // -1 = noch nie gesetzt
float    irAimDeg = 0, irAimedDeg = 1000;      // 1000 = noch nicht ausgerichtet
uint8_t  irAimSender = 0;
int32_t  irAimX = 0, irAimY = 0;

// Tag (mowFlagDay) und Personensperre (fireInhibit), ueberlaufsicher ueber Differenzen
bool     irDayRx = false;
unsigned long irDayMs = 0, irPersonMs = 0, irPersonHold = 0;
int8_t   irRestSaid = -1;                      // zuletzt gemeldeter Ruhegrund (0 keiner, 1 Tag, 2 Person)
static bool irDay()    { return irDayRx && millis() - irDayMs < IR_DAY_STALE_MS; }
static bool irPerson() { return irPersonHold && millis() - irPersonMs < irPersonHold; }
static int8_t irRest() { return irPerson() ? 2 : (irDay() ? 1 : 0); }
static const char* irRestName(int8_t r) { return r == 2 ? "Person" : (r == 1 ? "Tag" : "keiner"); }

static const char* irModeName() {
  return !settingOn(stgIrLight) ? "AUS" : (settingOn(stgIrAuto) ? "AUTO" : "EIN");
}

// Welt-Punkt -> Pan-Winkel relativ zur 0 (Grad), ueber die eigene Pose (wie der Scan:
// lokaler Winkel a <-> Pan-Winkel a)
static float irWorldToPanDeg(int32_t wx, int32_t wy) {
  int xl = 0, yl = 0;
  worldToLocal(wx, wy, myPose, xl, yl);
  return atan2f((float)yl, (float)xl) * 180.0f / (float)M_PI;
}

void requestScan(int) { say("Kopf IR1: kein Scan"); }

void modeSetup() {
  pinMode(IR_PIN, OUTPUT);
  digitalWrite(IR_PIN, LOW);
  say("Kopf " MODE_NAME " bereit: Strahler an GPIO" + String(IR_PIN) + ", Schalter " +
      irModeName() + ", Pan +/-" + String((int)MODE_PAN_LIMIT_DEG) + " Grad");
}

void modeObservation(const xMsg& m) {
  if (m.header.msgCode == mowerState) {          // Tag/Nacht von KIVision
    mowerStatePayload p;
    if (getPayload(m, p)) { irDayRx = p.flags & mowFlagDay; irDayMs = millis(); }
    return;
  }
  if (m.header.msgCode == fireInhibit) {
    fireInhibitPayload p;
    if (!getPayload(m, p) || p.reason != inhibitPerson) return;
    unsigned long left = irPerson() ? irPersonHold - (millis() - irPersonMs) : 0;
    if (p.holdMs > left) { irPersonMs = millis(); irPersonHold = p.holdMs; }   // nur verlaengern
    return;
  }
  if (m.header.msgCode != catObserved || m.header.sender == ID) return;
  posPayload o;
  if (!getPayload(m, o)) return;
  if (irRest()) return;                          // Tag oder Person: Meldung nicht einmal merken
  irLastCatMs = millis(); irHadCat = true;
  if (!o.worldValid || !myPose.validWorldPose) return;
  irAimDeg = irWorldToPanDeg(o.worldX, o.worldY);
  irAimSender = m.header.sender; irAimX = o.worldX; irAimY = o.worldY;
  irAimPending = true;
}

void modeLoop() {
  const bool autoMode = settingOn(stgIrLight) && settingOn(stgIrAuto);
  const int8_t rest = irRest();
  if (!rest) { if (irPersonHold && !irPerson()) irPersonHold = 0; }
  else { irHadCat = false; irAimPending = false; }   // laufendes Anleuchten abbrechen
  if (rest != irRestSaid) {
    say(rest ? String("IR-Automatik ruht: ") + irRestName(rest) : String("IR-Automatik bereit"));
    irRestSaid = rest;
  }
  bool want;
  if (!settingOn(stgIrLight)) want = false;
  else if (!autoMode)         want = true;
  else want = irHadCat && (millis() - irLastCatMs < IR_HOLD_MS);

  if ((int8_t)want != irOut) {
    digitalWrite(IR_PIN, want ? HIGH : LOW);
    if (irOut >= 0) say(String("IR-Strahler ") + irModeName() + ": " + (want ? "EIN" : "AUS"));
    if (!want && irOut == 1 && irAimedDeg < 999) { goHome(1500); irAimedDeg = 1000; }
    irOut = want;
  }

  if (!(autoMode && want && irAimPending) || busy) return;
  if (millis() - irLastAimMs < IR_AIM_MIN_MS) return;
  irAimPending = false;
  float d = constrain(irAimDeg, -MODE_PAN_LIMIT_DEG, MODE_PAN_LIMIT_DEG);
  if (irAimedDeg < 999 && fabsf(d - irAimedDeg) < IR_AIM_DEADBAND_DEG) return;
  panTo(panDegToTicks(d), IR_AIM_MOVE_MS, 0);
  irAimedDeg = d; irLastAimMs = millis();
  if (millis() - irLastAimSay > 5000) {          // Debug-Fenster nicht fluten
    irLastAimSay = millis();
    say("IR zielt auf Katze von #" + String(irAimSender) + " (" + String(irAimX) + "/" + String(irAimY) +
        "): Pan " + String(d, 1) + " Grad" + (d != irAimDeg ? " (Anschlag, Ziel " + String(irAimDeg, 1) + ")" : String("")));
  }
}

bool modeCommand(const cmdPayload&) { return false; }

// IR1 haengt heute an einer Schaltleitung: nicht pruefbar, gilt als vorhanden.
// Nach dem Umbau auf den Servobus (RP2040) hier per Register 3/4 pruefen.
bool modeHeadCheck(const char*, bool& checkable) { checkable = false; return true; }

const char* modeHelp() { return "i IR-Status"; }

bool modeSerial(char c, float) {
  switch (c) {
    case 'i':
      Serial << "IR " << irModeName() << ", Ausgang " << (digitalRead(IR_PIN) ? "EIN" : "AUS")
             << ", letzte Katze vor " << (irHadCat ? String((millis() - irLastCatMs) / 1000) + " s" : String("-"))
             << ", Ruhegrund " << irRestName(irRest())
             << ", Pose " << (myPose.validWorldPose ? "gueltig" : "ungueltig") << endl;
      return true;
  }
  return false;
}

