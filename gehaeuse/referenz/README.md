# Referenzmodelle

`gehaeuse.py` setzt diese Modelle in Einbaulage und prüft sie auf Kollision mit Unterteil, Deckel und Klemmen. Fehlt eine Datei, nutzt das Skript an der Stelle nur den Platzhalter des Bauteils.

Enthalten:

| Datei | Bauteil | Quelle | Lizenz |
|---|---|---|---|
| `max17048_adafruit5580.step` | Adafruit 5580 MAX17048 | [Adafruit_CAD_Parts](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/5580%20MAX17048) | MIT |

Nicht enthalten, selbst laden und unter dem Dateinamen in diesen Ordner legen:

| Dateiname | Bauteil | Quelle | Hinweis |
|---|---|---|---|
| `xiao_esp32c6.step` | Seeed XIAO ESP32-C6 | [Printables 1338408](https://www.printables.com/model/1338408) | CC BY-SA |
| `scd4x_sensirion.step` | Sensirion SCD4x (nur Sensor) | [Sensirion STEP-Datei, gehostet von Seeed](https://files.seeedstudio.com/wiki/Grove-CO2&Temperature&HumiditySensor-SCD4/res/Sensirion_CO2_Sensors_SCD4x_STEP_file.step) | Lizenz nicht angegeben |
| `tp4056_usbc.stl` | TP4056 USB-C mit Schutz (generisch) | [Printables 415657](https://www.printables.com/model/415657) | CC0 |
| `halter_18650_mpd.step` | MPD BH-18650-PC2 (nur Längenvergleich) | [KiCad packages3D](https://gitlab.com/kicad/libraries/kicad-packages3D/-/raw/master/Battery.3dshapes/BatteryHolder_MPD_BH-18650-PC2.step) | CC BY-SA 4.0 mit KiCad-Ausnahme |

Daraus übernommene Maße (`[ref]` in `gehaeuse.py`):

| Bauteil | Werte |
|---|---|
| XIAO | Platine 21 × 17,8 × 1,25 mm, Schirmblech mit Label 2,02 mm über der Platine, USB-C 1,53 mm Überstand und 3,21 mm hoch |
| SCD4x | 10,1 × 10,1 × 6,31 mm |
| MAX17048 | 25,4 × 20,32 × 1,57 mm, JST-PH bis 6,37 mm, Löcher Ø 2,5 bei (2,5 / 2,5) und (22,9 / 2,5) |
| TP4056 | 28 × 12 × 1,0 mm, Buchse 0,43 mm Überstand, Mitte 1,77 mm über der Platine, ICs 1,21 mm hoch |
