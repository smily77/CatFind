// SprayHead.ino — Sprühkopf am Feetech-Servobus (RP2040-Zero)
//
// Gegenstück zur Klasse FeetechSprayHead (Bibliothek FeetechBusServos >= 1.1.0).
// Konzept: GesamtKonzeptCatFinder.md, Abschnitt "Kupplung und Bus-Köpfe, Sprühkopf".
// Schema:  SprayActor/SprayHead/Schema_SprayHead.svg
//
// Der Kopf antwortet wie 4 Servos:  ID = 16 + 4*B + n
//   n = 0 Sprühen, 1 Laser, 2 Pixel, 3 Kopf-Status;  B = Adressblock aus J1/J2
//
// Register (wie bei Feetech-Servos):
//   0/1  Firmware major/minor        3/4  Modellnummer (little-endian): 0x53 = Sprühkopf,
//                                         tiefes Byte = Kopfart (0x01 Kit 02, 0x02 Kit 01)
//   5    ID                          42   Befehl: Sprühen/Laser 1 Byte (1 = EIN, 0 = AUS),
//                                         Pixel 5 Byte (Nr 0..3 / 255 = alle, R, G, B, Helligkeit)
// Unterstützt: PING (0x01), READ (0x02), WRITE (0x03, nur an eigene IDs, mit Antwort),
//              SYNC WRITE (0x83, ohne Antwort, Not-Aus). WRITE an 0xFE wird ignoriert.
//
// Sicherheit: Beim Start ist alles AUS. Notgrenze im Kopf: Sprühen 20 s, Laser 120 s.
// Zero-LED (GP16): beim Start je 3x rot, grün, blau (nebenher, Bus antwortet sofort);
//   danach aus, rot = Sprühen, gelb = Laser. Kein Warten auf USB beim Start (FW 1.2).
//
// Adresse: Jumper zwischen zwei benachbarten Pins, der zweite Pin ist ein LOW-Ausgang
//   J1: GP5 (Eingang, Pull-up) <-> GP6 (Ausgang LOW)   gesteckt = Bit 0
//   J2: GP7 (Eingang, Pull-up) <-> GP8 (Ausgang LOW)   gesteckt = Bit 1
// Kopfart: J3: GP9 (Eingang, Pull-up) <-> GP10 (Ausgang LOW)
//   offen = Kit-02-Kopf (ZC005, 5 V) -> Modell 0x5301
//   gesteckt = Kit-01-Kopf (ZC004, 7,4 V über Step-down aus 12 V) -> Modell 0x5302
//
// Test ohne Bus über USB (115200): "s1"/"s0" Sprühen, "l1"/"l0" Laser,
//   "p <nr> <r> <g> <b> <hell>" Pixel, "i" Info.
//
// Board: Waveshare RP2040 Zero (rp2040:rp2040:waveshare_rp2040_zero), Core arduino-pico.

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

// ── Version / Modell ─────────────────────────────────────────────────────────
#define FW_MAJOR        1
#define FW_MINOR        3
#define MODEL_CLASS     0x53          // 'S' = Sprühkopf (hohes Byte der Modellnummer)
#define HEAD_KIT02      0x01          // Kopfart, J3 offen
#define HEAD_KIT01      0x02          // Kopfart, J3 gesteckt

// ── Pins ─────────────────────────────────────────────────────────────────────
#define PIN_BUS_TX      0             // UART0 TX, über 1 kΩ auf die Bus-Leitung
#define PIN_BUS_RX      1             // UART0 RX, direkt an die Bus-Leitung
#define PIN_SPRAY       2             // TRIG D4184-Modul (100 kΩ nach GND)
#define PIN_LASER       3             // Gate BS170 über 100 Ω (100 kΩ nach GND)
#define PIN_PIXEL       4             // Daten WS2812B über 330 Ω
#define PIN_J1_IN       5
#define PIN_J1_GND      6
#define PIN_J2_IN       7
#define PIN_J2_GND      8
#define PIN_J3_IN       9
#define PIN_J3_GND      10
#define PIN_ONBOARD_LED 16            // WS2812 auf dem RP2040-Zero (Statusanzeige)

// ── Bus ──────────────────────────────────────────────────────────────────────
#define BUS_BAUD        1000000
#define ID_BASE         16
#define REG_CMD         42
#define INST_PING       0x01
#define INST_READ       0x02
#define INST_WRITE      0x03
#define INST_SYNC_WRITE 0x83
#define ID_BROADCAST    0xFE
#define ERR_OK          0x00
#define ERR_RANGE       0x08          // Wert/Adresse nicht erlaubt
#define ERR_INSTRUCTION 0x40          // Befehl nicht unterstützt
#define PACKET_GAP_MS   3             // angefangenes Paket nach dieser Pause verwerfen

// ── Notgrenzen ───────────────────────────────────────────────────────────────
#define SPRAY_LIMIT_MS  20000UL
#define LASER_LIMIT_MS  120000UL

#define NUM_PIXELS      4

enum Func : uint8_t { F_SPRAY = 0, F_LASER = 1, F_PIXEL = 2, F_STATUS = 3 };

Adafruit_NeoPixel pixels(NUM_PIXELS, PIN_PIXEL, NEO_GRB + NEO_KHZ800);
Adafruit_NeoPixel onboard(1, PIN_ONBOARD_LED, NEO_RGB + NEO_KHZ800);   // Zero-LED ist RGB

uint8_t  block = 0;
uint8_t  baseId = ID_BASE;
uint8_t  headType = HEAD_KIT02;
uint16_t modelId = (MODEL_CLASS << 8) | HEAD_KIT02;
bool     sprayOn = false, laserOn = false;
uint32_t sprayOnMs = 0, laserOnMs = 0;
uint8_t  pix[NUM_PIXELS][4];          // R, G, B, Helligkeit (für Lesen + Anzeige)
uint8_t  lastPixelCmd[5] = {0, 0, 0, 0, 0};
uint32_t echoSkip = 0;                // eigene gesendete Bytes, die RX gleich wieder sieht
uint32_t rxLastMs = 0;                // letztes empfangenes Byte

// ── Ausgänge ─────────────────────────────────────────────────────────────────
void showStatus() {
  // Zero-LED: rot = Sprühen, gelb = Laser, sonst aus
  if (sprayOn)      onboard.setPixelColor(0, onboard.Color(60, 0, 0));
  else if (laserOn) onboard.setPixelColor(0, onboard.Color(40, 25, 0));
  else              onboard.setPixelColor(0, 0);
  onboard.show();
}

// Startzeichen: je 3x kurz rot, grün, blau, danach aus.
// Läuft nebenher in loop(), der Bus antwortet sofort. Ein Spray-/Laser-Befehl bricht es ab.
#define BLINK_ON_MS   80
#define BLINK_STEP_MS 200
#define BLINK_STEPS   9                // 3 Farben x 3 Blinks
bool     blinkActive = false;
uint32_t blinkStartMs = 0;
int8_t   blinkShown = -1;              // zuletzt gezeigter Zustand (Schritt*2 + an/aus)

void startBlink() { blinkActive = true; blinkStartMs = millis(); blinkShown = -1; }

void stopBlink() { blinkActive = false; }

void pollBlink() {
  if (!blinkActive) return;
  uint32_t t = millis() - blinkStartMs;
  uint8_t step = t / BLINK_STEP_MS;
  if (step >= BLINK_STEPS) { blinkActive = false; showStatus(); return; }
  bool on = (t % BLINK_STEP_MS) < BLINK_ON_MS;
  int8_t state = step * 2 + (on ? 1 : 0);
  if (state == blinkShown) return;     // nur bei Wechsel neu schreiben
  blinkShown = state;
  const uint32_t colors[3] = { onboard.Color(60, 0, 0), onboard.Color(0, 60, 0), onboard.Color(0, 0, 60) };
  onboard.setPixelColor(0, on ? colors[step / 3] : 0);
  onboard.show();
}

void setSpray(bool on) {
  sprayOn = on;
  if (on) sprayOnMs = millis();
  digitalWrite(PIN_SPRAY, on ? HIGH : LOW);
  stopBlink();
  showStatus();
}

void setLaser(bool on) {
  laserOn = on;
  if (on) laserOnMs = millis();
  digitalWrite(PIN_LASER, on ? HIGH : LOW);
  stopBlink();
  showStatus();
}

void showPixels() {
  for (uint8_t i = 0; i < NUM_PIXELS; i++) {
    uint16_t h = pix[i][3];
    pixels.setPixelColor(i, (uint8_t)(pix[i][0] * h / 255),
                            (uint8_t)(pix[i][1] * h / 255),
                            (uint8_t)(pix[i][2] * h / 255));
  }
  pixels.show();
}

// Pixel-Befehl: Nr (0..3, 255 = alle), R, G, B, Helligkeit. false = ungültige Nr.
bool applyPixel(const uint8_t* d) {
  if (d[0] != 255 && d[0] >= NUM_PIXELS) return false;
  for (uint8_t i = 0; i < NUM_PIXELS; i++) {
    if (d[0] == 255 || d[0] == i) {
      pix[i][0] = d[1]; pix[i][1] = d[2]; pix[i][2] = d[3]; pix[i][3] = d[4];
    }
  }
  memcpy(lastPixelCmd, d, 5);
  showPixels();
  return true;
}

// ── Adresse aus den Jumpern ──────────────────────────────────────────────────
uint8_t readBlock() {
  pinMode(PIN_J1_GND, OUTPUT); digitalWrite(PIN_J1_GND, LOW);
  pinMode(PIN_J2_GND, OUTPUT); digitalWrite(PIN_J2_GND, LOW);
  pinMode(PIN_J1_IN, INPUT_PULLUP);
  pinMode(PIN_J2_IN, INPUT_PULLUP);
  delay(5);
  uint8_t b = 0;
  if (digitalRead(PIN_J1_IN) == LOW) b |= 1;
  if (digitalRead(PIN_J2_IN) == LOW) b |= 2;
  return b;
}

// Kopfart aus J3 (wird zusammen mit J1/J2 einmal beim Start gelesen)
uint8_t readHeadType() {
  pinMode(PIN_J3_GND, OUTPUT); digitalWrite(PIN_J3_GND, LOW);
  pinMode(PIN_J3_IN, INPUT_PULLUP);
  delay(1);
  return digitalRead(PIN_J3_IN) == LOW ? HEAD_KIT01 : HEAD_KIT02;
}

// ── Register lesen ───────────────────────────────────────────────────────────
// Ein Byte des virtuellen Registers 'addr' der Funktion 'f'. false = nicht vorhanden.
bool regByte(Func f, uint8_t addr, uint8_t& v) {
  switch (addr) {
    case 0: v = FW_MAJOR; return true;
    case 1: v = FW_MINOR; return true;
    case 3: v = modelId & 0xFF; return true;
    case 4: v = modelId >> 8; return true;
    case 5: v = baseId + f; return true;
  }
  if (f == F_SPRAY && addr == REG_CMD) { v = sprayOn ? 1 : 0; return true; }
  if (f == F_LASER && addr == REG_CMD) { v = laserOn ? 1 : 0; return true; }
  if (f == F_PIXEL && addr >= REG_CMD && addr < REG_CMD + 5) { v = lastPixelCmd[addr - REG_CMD]; return true; }
  return false;
}

// ── Senden ───────────────────────────────────────────────────────────────────
void sendStatus(uint8_t id, uint8_t err, const uint8_t* params, uint8_t n) {
  uint8_t len = n + 2;
  uint16_t sum = id + len + err;
  for (uint8_t i = 0; i < n; i++) sum += params[i];
  uint8_t buf[6 + 64];
  uint8_t k = 0;
  buf[k++] = 0xFF; buf[k++] = 0xFF; buf[k++] = id; buf[k++] = len; buf[k++] = err;
  for (uint8_t i = 0; i < n; i++) buf[k++] = params[i];
  buf[k++] = (uint8_t)(~sum & 0xFF);
  echoSkip += k;                      // RX hört das eigene Senden mit
  rxLastMs = millis();                // Echo-Zeitgrenze ab jetzt
  Serial1.write(buf, k);
  Serial1.flush();
}

// ── Befehle ausführen ────────────────────────────────────────────────────────
// Schreiben auf eine eigene Funktion. Rückgabe: Fehlerbyte für die Antwort.
uint8_t applyWrite(Func f, uint8_t addr, const uint8_t* d, uint8_t n) {
  if (addr != REG_CMD) return ERR_RANGE;
  switch (f) {
    case F_SPRAY:
      if (n != 1 || d[0] > 1) return ERR_RANGE;
      setSpray(d[0] == 1);
      return ERR_OK;
    case F_LASER:
      if (n != 1 || d[0] > 1) return ERR_RANGE;
      setLaser(d[0] == 1);
      return ERR_OK;
    case F_PIXEL:
      if (n != 5 || !applyPixel(d)) return ERR_RANGE;
      return ERR_OK;
    default:
      return ERR_RANGE;               // Status-ID ist nur lesbar
  }
}

bool ownId(uint8_t id) { return id >= baseId && id < baseId + 4; }

void handlePacket(uint8_t id, uint8_t inst, const uint8_t* p, uint8_t n) {
  if (inst == INST_SYNC_WRITE) {      // Sammelbefehl, nie beantworten
    if (id != ID_BROADCAST || n < 2) return;
    uint8_t addr = p[0], dl = p[1];
    for (uint16_t i = 2; i + 1 + dl <= n; i += 1 + dl) {
      if (ownId(p[i])) (void)applyWrite((Func)(p[i] - baseId), addr, &p[i + 1], dl);
    }
    return;
  }
  if (!ownId(id)) return;             // auch WRITE an 0xFE: absichtlich ignoriert
  Func f = (Func)(id - baseId);

  switch (inst) {
    case INST_PING:
      sendStatus(id, ERR_OK, nullptr, 0);
      break;
    case INST_READ: {
      if (n != 2 || p[1] == 0 || p[1] > 32) { sendStatus(id, ERR_RANGE, nullptr, 0); break; }
      uint8_t out[32];
      for (uint8_t i = 0; i < p[1]; i++) {
        if (!regByte(f, p[0] + i, out[i])) out[i] = 0;
      }
      sendStatus(id, ERR_OK, out, p[1]);
      break;
    }
    case INST_WRITE:
      if (n < 2) { sendStatus(id, ERR_RANGE, nullptr, 0); break; }
      sendStatus(id, applyWrite(f, p[0], &p[1], n - 1), nullptr, 0);
      break;
    default:
      sendStatus(id, ERR_INSTRUCTION, nullptr, 0);
  }
}

// ── Empfang: Paket-Zustandsmaschine ──────────────────────────────────────────
// FF FF ID LEN INST PARAM... CHK     LEN = Anzahl PARAM + 2
uint8_t  rxState = 0, rxId = 0, rxLen = 0, rxInst = 0, rxN = 0;
uint8_t  rxBuf[256];

void rxByte(uint8_t b) {
  switch (rxState) {
    case 0: if (b == 0xFF) rxState = 1; break;
    case 1: rxState = (b == 0xFF) ? 2 : 0; break;
    case 2: if (b == 0xFF) break;     // weitere FF vor der ID überspringen
            rxId = b; rxState = 3; break;
    case 3: rxLen = b; rxN = 0; rxState = (b >= 2) ? 4 : 0; break;
    case 4: rxInst = b; rxState = (rxLen == 2) ? 6 : 5; break;
    case 5: rxBuf[rxN++] = b; if (rxN >= rxLen - 2) rxState = 6; break;
    case 6: {
      uint16_t sum = rxId + rxLen + rxInst;
      for (uint8_t i = 0; i < rxN; i++) sum += rxBuf[i];
      if ((uint8_t)(~sum & 0xFF) == b) handlePacket(rxId, rxInst, rxBuf, rxN);
      rxState = 0;
      break;
    }
  }
}

void pollBus() {
  while (Serial1.available()) {
    int c = Serial1.read();
    if (c < 0) break;
    if (echoSkip) { echoSkip--; continue; }
    rxLastMs = millis();
    rxByte((uint8_t)c);
  }
  if (rxState != 0 && millis() - rxLastMs > PACKET_GAP_MS) rxState = 0;
  if (echoSkip && millis() - rxLastMs > 20) echoSkip = 0;   // Echo verloren: nicht ewig verwerfen
}

// ── USB-Test ohne Bus ────────────────────────────────────────────────────────
void printInfo() {
  Serial.printf("Spruehkopf FW %d.%d, Modell 0x%04X = %s (J3=%s), Block %u (J1=%s, J2=%s), IDs %u..%u\n",
                FW_MAJOR, FW_MINOR, modelId,
                headType == HEAD_KIT01 ? "Kit 01 (ZC004)" : "Kit 02 (ZC005)",
                headType == HEAD_KIT01 ? "gesteckt" : "offen", block,
                (block & 1) ? "gesteckt" : "offen", (block & 2) ? "gesteckt" : "offen",
                baseId, baseId + 3);
  Serial.printf("  Spruehen %s, Laser %s\n", sprayOn ? "EIN" : "AUS", laserOn ? "EIN" : "AUS");
}

void pollUsb() {
  static char line[48];
  static uint8_t n = 0;
  while (Serial.available()) {
    char c = Serial.read();
    if (c != '\n' && c != '\r') { if (n < sizeof(line) - 1) line[n++] = c; continue; }
    if (n == 0) continue;
    line[n] = 0; n = 0;
    if (!strcmp(line, "s1")) setSpray(true);
    else if (!strcmp(line, "s0")) setSpray(false);
    else if (!strcmp(line, "l1")) setLaser(true);
    else if (!strcmp(line, "l0")) setLaser(false);
    else if (line[0] == 'p') {
      int v[5];
      if (sscanf(line + 1, "%d %d %d %d %d", &v[0], &v[1], &v[2], &v[3], &v[4]) == 5) {
        uint8_t d[5] = {(uint8_t)v[0], (uint8_t)v[1], (uint8_t)v[2], (uint8_t)v[3], (uint8_t)v[4]};
        if (!applyPixel(d)) Serial.println("Pixel-Nr ungueltig (0..3 oder 255)");
      } else Serial.println("p <nr> <r> <g> <b> <hell>");
    }
    else if (strcmp(line, "i")) { Serial.println("Befehle: s1 s0 l1 l0 p i"); continue; }
    printInfo();
  }
}

// ── Setup / Loop ─────────────────────────────────────────────────────────────
void setup() {
  pinMode(PIN_SPRAY, OUTPUT); digitalWrite(PIN_SPRAY, LOW);   // zuerst: alles AUS
  pinMode(PIN_LASER, OUTPUT); digitalWrite(PIN_LASER, LOW);

  block  = readBlock();
  baseId = ID_BASE + 4 * block;
  headType = readHeadType();
  modelId = (MODEL_CLASS << 8) | headType;

  pixels.begin(); pixels.clear(); pixels.show();
  onboard.begin(); onboard.clear(); onboard.show();

  Serial1.setTX(PIN_BUS_TX);
  Serial1.setRX(PIN_BUS_RX);
  Serial1.setFIFOSize(256);
  Serial1.begin(BUS_BAUD);

  Serial.begin(115200);               // kein Warten auf USB: Info kommt beim Öffnen des Terminals
  startBlink();
}

void loop() {
  pollBus();
  pollUsb();
  pollBlink();

  // Terminal geöffnet (DTR): Info einmal zeigen
  static bool usbWasOpen = false;
  bool usbOpen = (bool)Serial;
  if (usbOpen && !usbWasOpen) printInfo();
  usbWasOpen = usbOpen;

  // Notgrenzen
  if (sprayOn && millis() - sprayOnMs > SPRAY_LIMIT_MS) {
    setSpray(false);
    Serial.println("Notgrenze: Spruehen nach 20 s abgeschaltet");
  }
  if (laserOn && millis() - laserOnMs > LASER_LIMIT_MS) {
    setLaser(false);
    Serial.println("Notgrenze: Laser nach 120 s abgeschaltet");
  }
}
