#include <Wire.h>

// ponytail: raw I2C instead of Sensirion/SparkFun libs, only 3 SCD4x commands and 2 gauge registers needed
const uint8_t SCD4X_ADDR = 0x62;
const uint8_t GAUGE_ADDR = 0x36;  // MAX17048

uint8_t crc8(const uint8_t *data) {
  uint8_t crc = 0xFF;
  for (int i = 0; i < 2; i++) {
    crc ^= data[i];
    for (int b = 0; b < 8; b++) crc = (crc & 0x80) ? (crc << 1) ^ 0x31 : crc << 1;
  }
  return crc;
}

bool scdCommand(uint16_t cmd) {
  Wire.beginTransmission(SCD4X_ADDR);
  Wire.write(cmd >> 8);
  Wire.write(cmd & 0xFF);
  return Wire.endTransmission() == 0;
}

// reads n words (each 2 bytes + crc) after a command
bool scdRead(uint16_t cmd, uint16_t *words, int n) {
  if (!scdCommand(cmd)) return false;
  delay(1);
  if (Wire.requestFrom(SCD4X_ADDR, (uint8_t)(n * 3)) != n * 3) return false;
  for (int i = 0; i < n; i++) {
    uint8_t buf[3] = {(uint8_t)Wire.read(), (uint8_t)Wire.read(), (uint8_t)Wire.read()};
    if (crc8(buf) != buf[2]) return false;
    words[i] = (buf[0] << 8) | buf[1];
  }
  return true;
}

bool gaugeRead(uint8_t reg, uint16_t &value) {
  Wire.beginTransmission(GAUGE_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(GAUGE_ADDR, (uint8_t)2) != 2) return false;
  value = (Wire.read() << 8) | Wire.read();
  return true;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA, SCL);  // XIAO C6: D4 = GPIO22, D5 = GPIO23
  scdCommand(0x3F86);    // stop periodic measurement, in case it still runs from a previous boot
  delay(500);
  if (!scdCommand(0x21B1)) Serial.println("SCD4x: start fehlgeschlagen");  // start periodic, new value every 5 s
}

void loop() {
  delay(1000);
  uint16_t ready;
  if (!scdRead(0xE4B8, &ready, 1) || (ready & 0x07FF) == 0) return;

  uint16_t m[3];
  if (!scdRead(0xEC05, m, 3)) {
    Serial.println("SCD4x: lesen fehlgeschlagen (CRC/I2C)");
    return;
  }
  float tempC = -45 + 175.0f * m[1] / 65535;
  float rh = 100.0f * m[2] / 65535;

  uint16_t vcell, soc;
  bool gaugeOk = gaugeRead(0x02, vcell) && gaugeRead(0x04, soc);

  Serial.printf("CO2 %u ppm | %.1f °C | %.0f %% rF", m[0], tempC, rh);
  if (gaugeOk) Serial.printf(" | Akku %.2f V, %.0f %%", vcell * 78.125e-6f, soc / 256.0f);
  else Serial.print(" | Gauge: lesen fehlgeschlagen");
  Serial.println();
}
