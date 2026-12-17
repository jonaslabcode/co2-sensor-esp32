#include <Wire.h>

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA, SCL);  // XIAO C6: D4 = GPIO22, D5 = GPIO23
}

void loop() {
  int found = 0;
  for (uint8_t addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("gefunden: 0x%02X\n", addr);
      found++;
    }
  }
  Serial.printf("%d Geraet(e)\n---\n", found);
  delay(2000);
}
