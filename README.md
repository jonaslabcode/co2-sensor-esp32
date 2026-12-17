# CO2 Sensor DIY mit ESP32, ESPHome und Akku

**Anleitung im Video:** [CO2 Sensor DIY mit ESP32: Wann muss ich lüften?](https://youtu.be/a83-mK3MzNY)

Ein CO2-Messgerät mit XIAO ESP32-C6, SCD4x-Sensor und 18650-Akku. Die Firmware ist eine einzige ESPHome-Datei, die Messwerte kommen per WLAN auf dein Handy oder in dein Smart Home.

![Aufbau: Bauteile, Kabel und Werkzeug auf dem Tisch](bilder/aufbau.jpg)

## Was läuft auf dem ESP32?

Im Video läuft **ESPHome**, genau die Datei [`co2-sensor.yaml`](co2-sensor.yaml). Du schreibst keinen Code, du beschreibst in der YAML-Datei nur, welche Sensoren an welchen Pins hängen. ESPHome baut daraus die Firmware und lädt sie auf den ESP32.

Die Datei misst:

| Messwert | Name in ESPHome | Intervall |
|---|---|---|
| CO2 in ppm | `CO2` | 60 s |
| Temperatur | `Temperatur` | 60 s |
| Luftfeuchte | `Luftfeuchte` | 60 s |
| Akkuspannung | `Akku Spannung` | 60 s |
| Akkustand in Prozent | `Akku` | 60 s |
| WLAN-Signal | `WLAN Signal` | 60 s |

Der SCD4x läuft im Modus `low_power_periodic`: alle 30 Sekunden ein neuer Wert, dafür nur etwa 3 mA statt etwa 15 mA. Der WLAN-Energiesparmodus `light` reduziert den Verbrauch des ESP32 zusätzlich. Ohne Energiesparen zog das Gerät etwa 85 bis 100 mA, mit einem 18650-Akku reichte das für rund 29 Stunden.

Ohne ESPHome gibt es zwei kleine Arduino-Sketche, siehe [Alternative ohne ESPHome](#alternative-ohne-esphome-arduino).

## Bauteile

- Seeed Studio XIAO ESP32-C6
- Sensirion SCD4x (SCD40 oder SCD41) als Breakout
- MAX17048 Akkumonitor als Breakout (Adafruit-Bauform mit JST-PH-Buchse)
- TP4056-Lademodul mit USB-C und Schutzschaltung
- 18650-Akku mit Halter
- Lochrasterplatine, dünne Litze, Lötzeug
- SCD4x CO2-Sensor (CO2, Temperatur, Luftfeuchte)*: https://link.amazon/B0bkIzjEz
- MAX17048 LiPo/Li-Ion Batterie-Monitor (Fuel Gauge)*: https://amzn.to/4rfsgQF

*Affiliate-Link: Als Amazon-Partner verdiene ich an qualifizierten Käufen. Für dich ändert sich am Preis nichts.

Für den ersten Test reichen ein Breadboard und Jumper-Kabel, du kannst später fest verlöten.

## Verkabelung

SCD4x und MAX17048 hängen am selben I2C-Bus. Beide haben eine eigene Adresse (SCD4x `0x62`, MAX17048 `0x36`), der ESP32 spricht sie einzeln an.

| Signal | XIAO ESP32-C6 | SCD4x | MAX17048 |
|---|---|---|---|
| SDA | GPIO22 (Beschriftung D4) | SDA | SDA |
| SCL | GPIO23 (Beschriftung D5) | SCL | SCL |
| Versorgung 3,3 V | 3V3 | VCC | VCC |
| Masse | GND | GND | GND |

Stromweg wie im Video: 18650-Akku an das TP4056-Modul (laden per USB-C), vom TP4056 über den MAX17048 an die Akku-Pads des XIAO. Der Akku liefert 3,7 bis 4,2 V, den 3,3V-Regler übernimmt das XIAO selbst. Speist du den ESP stattdessen mit 3,3 V am Akku-Pad ein, kommen am 3V3-Pin nur etwa 2,7 V an und der ESP startet nicht.

![Schaltplan](bilder/schaltplan.png)

Im Plan: Der Akku hängt an B+ und B- des TP4056, dessen OUT+ und OUT- gehen an die Buchse Akku des MAX17048. Die Buchse ESP des MAX17048 führt zu den Akku-Pads BAT+ und BAT- auf der Rückseite des XIAO. Die Pinreihenfolge deines SCD4x-Moduls kann abweichen, richte dich nach der Beschriftung auf der Platine.

## Software installieren

Du brauchst ESPHome auf deinem Computer. Die offizielle Anleitung für Windows, macOS und Linux: [esphome.io/guides/installing_esphome.html](https://esphome.io/guides/installing_esphome.html). Kurzfassung, wenn Python 3 installiert ist:

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install esphome
```

Alternativ gibt es ESPHome als Home-Assistant-Add-on und als Docker-Image, beides steht in der offiziellen Anleitung.

## Flashen und ausprobieren

1. Lade dieses Repo herunter (grüner Knopf "Code", dann "Download ZIP") oder klone es mit `git clone`.
2. Kopiere `secrets.yaml.example` nach `secrets.yaml` und trage dort den Namen und das Passwort deines WLANs ein. Die Datei `secrets.yaml` bleibt auf deinem Rechner, sie wird nie hochgeladen.
3. Verbinde das XIAO per USB-C mit dem Rechner. Nimm ein Datenkabel, reine Ladekabel funktionieren nicht. Wird das Board nicht erkannt, halte den Knopf BOOT gedrückt, stecke das Kabel an und lasse BOOT dann los.
4. Flashe die Firmware:

   ```bash
   esphome run co2-sensor.yaml
   ```

   ESPHome zeigt eine Liste der Anschlüsse, wähle den USB-Anschluss des XIAO. Beim ersten Mal lädt ESPHome Werkzeuge nach, das dauert einige Minuten.
5. Danach zeigt dir das Terminal die Logs. Nach etwa einer halben Minute erscheinen die ersten Werte für CO2, Temperatur und Luftfeuchte.
6. Öffne im Browser im selben WLAN `http://co2-sensor.local`. Dort stehen alle Werte live. Als JSON bekommst du einen Wert zum Beispiel unter `http://co2-sensor.local/sensor/CO2`. Das nutzt du für Smart-Home-Systeme, die Werte per HTTP abfragen. Mit Home Assistant verbindet sich das Gerät direkt über die ESPHome-Integration.
7. Spätere Änderungen lädst du ohne Kabel: `esphome run co2-sensor.yaml --device co2-sensor.local`.

Zum Testen: Atme kurz gegen den Sensor, der CO2-Wert steigt innerhalb weniger Messungen deutlich über 1000 ppm. Draußen liegt der Wert bei etwa 420 bis 480 ppm.

## Wenn etwas nicht klappt

- **Schwaches WLAN-Signal:** Das XIAO ESP32-C6 schaltet seinen Antennenschalter über GPIO3 und wählt die Antenne über GPIO14. Beides setzt `co2-sensor.yaml` im Abschnitt `switch`. Ohne diese Einträge liegt der Empfang bei etwa minus 95 dBm.
- **Sensor wird nicht gefunden:** Mit dem Sketch in `i2c_scanner/` siehst du, welche Adressen am Bus antworten. Erwartet werden `0x36` und `0x62`.
- **Werte nicht plausibel:** Den Sensor nicht neben Wärmequellen oder in Atemhöhe aufstellen. Die Temperatur liest am Gehäuse meist zu hoch, dafür gibt es beim `scd4x` die Option `temperature_offset`.

## Alternative ohne ESPHome (Arduino)

Zwei Sketche für die Arduino IDE ([arduino.cc/en/software](https://www.arduino.cc/en/software), für Windows, macOS und Linux). Installiere dort über den Boardverwalter das Paket "esp32 by Espressif Systems" und wähle das Board "XIAO_ESP32C6".

- [`i2c_scanner/i2c_scanner.ino`](i2c_scanner/i2c_scanner.ino) listet alle Geräte am I2C-Bus auf.
- [`co2_monitor/co2_monitor.ino`](co2_monitor/co2_monitor.ino) liest SCD4x und MAX17048 ohne Zusatzbibliotheken und gibt CO2, Temperatur, Luftfeuchte und Akkustand im Seriellen Monitor aus (115200 Baud).

## Gehäuse zum Drucken

Im Ordner [`gehaeuse/`](gehaeuse/) liegt ein parametrisches CadQuery-Modell, die druckfertigen STL-Dateien stehen in `gehaeuse/out/`. Maße, Druckeinstellungen und Montage stehen in der [Gehäuse-Anleitung](gehaeuse/README.md).

## Lizenz

MIT, siehe [LICENSE](LICENSE). Die Modelle in `gehaeuse/referenz/` haben eigene Lizenzen, siehe dort.
