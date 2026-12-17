# CO2-Sensor-Gehäuse

Parametrisches CadQuery-Modell: `gehaeuse.py`. Außenmaß 106,0 × 53,2 × 26,5 mm, dazu 2 mm Füße.

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt   # einmalig
.venv/bin/python gehaeuse.py          # Prüfung + STL/STEP + Vorschau-PNGs nach out/ (die druckfertigen STL-Dateien liegen schon in out/)
.venv/bin/python gehaeuse.py --no-render
```

## Was das Skript prüft (bricht sonst ab)

- **Referenzmodelle:** Die echten STEP-Modelle aus `referenz/` (XIAO, SCD4x, MAX17048) dürfen nicht mit Unterteil, Deckel oder Klemmen kollidieren.
- **Platzhalter:** Dasselbe gilt für die Platzhalter aller Bauteile, auch untereinander.
- **Schraubdome:** Jeder Dom mit Einschmelzmutter muss nach allen Taschen und Schnitten vollständig stehen.
- **USB-C:** Ein Stecker muss frei durch die Wand bis zur Buchse kommen.
- **Sensorkammer:**
  - Sensor höchstens 2 mm hinter dem Gitter.
  - Gitterfläche mindestens 2× Sensorfläche. Das ist ein eigenes Mindestmaß, Sensirion nennt keine Zahl.
  - Mindestabstand zu XIAO und TP4056.
- **STL:** Alle Dateien sind geschlossene Volumen.

Aktuelle Ausgabe:

```
Referenzmodelle geprüft: xiao, max17048, scd4x
Prüfung ok: keine Kollisionen, USB-C frei. Außenmaß 106.0 x 53.2 x 26.5 mm (+2.0 Füße)
Sensorkammer: Abstand Sensor-Gitter 1.2 mm, offene Fläche 657 mm² (Stirnwand 336, Boden 115, Deckel 104, Seiten 102)
= 6.4x Sensorfläche, Luftvolumen 11.8 cm³, Abstand XIAO 36 mm, TP4056 61 mm
```

Mit dem echten Sensirion-Modell liegt der Sensor 1,39 mm vor dem Gitter: Das Datenblatt gibt 6,5 mm Höhe an, das Modell hat 6,31 mm.

## Konzept

- **Sensorkammer** an der Stirnseite, durch eine Trennwand vom Rest getrennt. Umgesetzt nach dem [Sensirion Design-in Guide SCD4x v1.1](https://img.dfrobot.com.cn/wiki/5d57611a3416442fa39bffca/c87d61dea475243af819046d17ddca1c.pdf):
  - große Öffnung nah am Sensor
  - von der Gehäuseluft abgetrennt
  - weit weg von Wärmequellen, Sensor unten
  - Sensor steht senkrecht in Nuten, die Oberseite zeigt zum Stirngitter
  - Schlitze zusätzlich in Boden, Deckel und Seitenwänden
  - eine Dichtrippe am Deckel schließt die Trennwand ab
- **TP4056 USB-C** an der gegenüberliegenden Stirnseite. Die Buchse ragt 0,3 mm in die Wandöffnung, außen nimmt eine Tasche den Steckerkörper auf.
- **XIAO ESP32-C6:** Die Antenne zeigt zur Außenwand, die USB-Buchse zum Akku. So stört die Stahlhülle der 18650 die Antenne nicht.
- **Befestigung ohne Bohrungen:** Taschen bzw. Auflagen fixieren XY. Je ein Klemmbügel mit 2× M2 in Einschmelzmuttern drückt von oben, beim TP4056 auf die ICs, beim XIAO auf das Schirmblech. Der Bügel sitzt 0,5 mm über den Domen, damit die Schraube spannt.
- **MAX17048 (Adafruit-5580-Layout):**
  - um 90° gedreht, die JST-PH-Buchsen zeigen zur Trennwand, 7 mm Platz für die Stecker
  - 2 Dome mit M2-Einschmelzmuttern an der Lochkante
  - 2 Auflagen an den freien Ecken
- **Akku:** Ein Rahmen im Boden hält den Halter, zwei Deckelrippen drücken die Zelle mit 0,3 mm Vorspannung.
- **Deckel:** 4× M3-Senkkopf in Einschmelzmuttern der Eckdome, umlaufende Zentrierlippe.

## Vor dem Druck nachmessen

Die Werte stehen oben in `gehaeuse.py`. `[ref]` heißt aus dem Referenzmodell ausgemessen, `(est.)` heißt aus Fotos geschätzt.

| Wert | Quelle | Was messen | Kritisch weil |
|---|---|---|---|
| `BAT_L/W/H` | (est.) | Halter außen; H = Unterseite Halter bis Oberkante eingelegter Zelle | Deckel schließt nicht / Akku klappert |
| `SCD_W/H/SCD_PCB` | (est.) | dein SCD4x-Breakout (W = Seite, die waagerecht liegt) | Nuten |
| `TP_L/W`, `TP_USB_ZC` | [ref], generisches Modell | Platine ohne Buchse; Mitte Buchse über Platinen-Oberseite | Tasche, Buchse in der Wand |
| XIAO, MAX17048 | [ref] | nur prüfen, ob dein MAX-Board wirklich 25,4 × 20,3 mm misst | – |

Klemmt ein Bügel nicht fest genug: 0,5–1 mm Schaumklebeband unter das Pad.

## Erst Prüfstücke drucken (zusammen etwa 1 h)

| Datei | Prüft |
|---|---|
| `out/pruefstueck_usb_xiao.stl` | TP4056-Tasche, USB-C-Öffnung (Kabel einstecken, rastet es voll?), XIAO-Auflage, Klemmdome |
| `out/pruefstueck_sensorkammer.stl` | SCD4x-Nuten, Gitter, Trennwand mit Kabelkerbe |

Passt etwas nicht: Wert in `gehaeuse.py` anpassen, neu erzeugen, erst dann das ganze Unterteil drucken.

## Funktionstest Sensor (nach Sensirion-Guide, Kap. 2)

1. Gerät zusammenbauen, Deckel zu, 15 min laufen lassen.
2. Temperatur mit einem Referenzthermometer vergleichen. Liegt die Abweichung über 0,5 °C: in `../co2-sensor.yaml` beim `scd4x` den Wert `temperature_offset` anpassen.
3. CO2-Rauschen prüfen: Aufeinanderfolgende Werte sollen weniger als 20 ppm auseinanderliegen.
4. Reaktionszeit prüfen: ein paar Mal aus etwa 30 cm gegen das Gitter ausatmen, Anstieg mindestens 1000 ppm. Unter 60 s bis zum Anstieg gilt laut Sensirion als gutes Design-in. Dafür kurz `update_interval: 5s` setzen.

Gerät nicht in direkte Sonne stellen, das Gitter hat keinen Lichtschutz.

## Referenzmodelle

In `referenz/` liegt nur das Adafruit-5580-Modell (MIT-Lizenz). Die Modelle für XIAO (Seeed), SCD4x (Sensirion), TP4056 und 18650-Halter sind hier nicht enthalten, die Quellen stehen in `referenz/README.md`. Lädst du sie dort herunter und legst sie unter den dort genannten Dateinamen in `referenz/`, prüft das Skript zusätzlich gegen die echten Bauteilmodelle. Ohne sie läuft die Prüfung mit den Platzhaltern. Die Ausgabe `out/gehaeuse.step` und die Vorschaubilder erzeugt das Skript bei dir selbst.

Dieselben Bauteile gibt es auf GrabCAD, dort braucht man aber einen Login:

| Bauteil | Link |
|---|---|
| XIAO ESP32C6 | [Seeed Studio XIAO ESP32C6](https://grabcad.com/library/seeed-studio-xiao-esp32c6-1) |
| TP4056 USB-C | [1S 4056 BMS and USB Type C Connector Module](https://grabcad.com/library/1s-4056-bms-and-usb-type-c-connector-module-1) |
| SCD4x | [Sensirion SCD40 / SCD41](https://grabcad.com/library/sensirion-scd40-scd41-1), [SCD4x CO2 sensor module](https://grabcad.com/library/scd4x-co2-sensor-module-1) |
| 18650-Halter | [Single Cell 18650 Battery and Wired Holder](https://grabcad.com/library/single-cell-18650-battery-and-wired-holder-1) |
| MAX17048 | auf GrabCAD keins, daher Adafruit |

## Stückliste

| Teil | Anzahl | Datei / Norm |
|---|---|---|
| Prüfstücke | je 1 | `out/pruefstueck_*.stl` (vorab) |
| Unterteil | 1 | `out/unterteil.stl` (liegt druckfertig) |
| Deckel | 1 | `out/deckel.stl` (Oberseite aufs Bett) |
| Klemmbügel TP4056, XIAO | je 1 | `out/klemme_*.stl` |
| Einschmelzmutter M3 (Ø 4,0 Bohrung, ≤ 6 mm lang) | 4 | Eckdome |
| Einschmelzmutter M2 (Ø 3,2 Bohrung, ≤ 4,5 mm lang) | 6 | 4 Klemmdome, 2 MAX17048 |
| Senkkopfschraube M3×8 (DIN 7991) | 4 | Deckel |
| Zylinderkopfschraube M2×6 | 4 | Klemmbügel |
| Zylinderkopfschraube M2×5 | 2 | MAX17048 |

Material: PETG oder ASA. PLA wird weich, wo der Bügel auf dem warmen TP4056 liegt. 0,2 mm Schicht, 3 Wände, keine Stützen nötig.

## Montage

1. Einschmelzmuttern setzen.
2. Akkuhalter in den Bodenrahmen legen.
3. TP4056 schräg mit der Buchse voran in die Wandöffnung, dann flach in die Tasche, Bügel verschrauben.
4. XIAO einsetzen (USB zum Akku), Bügel verschrauben. Kabel direkt an die Pads löten, keine Stiftleisten oder Dupont-Stecker.
5. MAX17048 mit den PH-Buchsen zur Trennwand auf die Dome schrauben.
6. SCD4x mit angelöteten Kabeln von oben in die Nuten schieben. Kabel durch die Kerbe oben in der Trennwand führen, Kerbe mit Knete oder Heißkleber abdichten.
7. Deckel aufsetzen. Er drückt Akku und SCD4x fest.
