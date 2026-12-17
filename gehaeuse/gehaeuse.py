"""CO2-Sensor-Gehäuse in CadQuery.

Aufbau (Draufsicht, x = Länge, y = Tiefe):

    +-------------------------------------------------+--------+
    | 18650 im Halter                                 |  SCD4x |  <- Sensorkammer, eigene
    +--------------------------------- Rippe ---------+  steht |     Lüftung (Stirnwand,
    | TP4056 (USB-C -> Außenwand) | XIAO C6 | MAX17048 |  hoch  |     Boden, Deckel, Seiten)
    +-------------------------------------------------+--------+
    ^ USB-C Ladebuchse                       Trennwand ^

Alle Maße in mm. Ursprung = innere Ecke an der USB-Wand vorne, z = 0 Oberseite Boden.
Ausführen: .venv/bin/python gehaeuse.py  -> out/*.stl, out/gehaeuse.step, out/*.png
"""

from pathlib import Path
import sys

import cadquery as cq

OUT = Path(__file__).parent / "out"
REF = Path(__file__).parent / "referenz"

# ---------------------------------------------------------------------------
# Kalibrierung. Quelle je Wert: [ref] = aus Referenzmodell in referenz/ ausgemessen,
# (est.) = aus Fotos geschätzt -> mit Messschieber nachmessen
# ---------------------------------------------------------------------------
BAT_L, BAT_W, BAT_H = 78.0, 21.0, 20.5  # (est.) 1x18650-Halter (MPD-Referenz 77.7 x 20.9), H = bis Oberkante Zelle
BAT_PRELOAD = 0.3                       # deckelrippen drücken die zelle leicht in den halter

TP_L, TP_W, TP_PCB = 28.0, 12.0, 1.0    # [ref tp4056_usbc.stl] platine ohne buchse; foto-proportion passt (0.30 vs 0.28)
TP_USB_W, TP_USB_H = 8.94, 3.26         # USB-C-Buchse, Normmaß Gehäuse
TP_USB_OVH = 0.43                       # [ref] buchse steht über die platinenkante
TP_USB_ZC = 1.77                        # [ref] mitte buchse über platinen-OBERseite
TP_TOP_H = 1.3                          # [ref 1.21] höchstes bauteil außer usb

XIAO_L, XIAO_W, XIAO_PCB = 21.0, 17.8, 1.25  # [ref xiao_esp32c6.step, Seeed] platine inkl. pads
XIAO_TOP_H = 2.05                       # [ref 2.02] schirmblech + label über platinen-oberseite
XIAO_USB_OVH, XIAO_USB_H = 1.53, 3.21   # [ref]

MAX_L, MAX_W, MAX_PCB, MAX_H = 20.32, 25.4, 1.57, 6.37  # [ref Adafruit 5580] gedreht: L in x, W in y, H bis Oberkante JST-PH
MAX_HOLE_X, MAX_HOLE_Y = 2.5, (2.5, 22.9)  # [ref] nur 2 löcher Ø2.5 an der stiftleisten-kante
MAX_PLUG = 7.0                          # platz für JST-PH-stecker an der kante richtung trennwand

SCD_W, SCD_H, SCD_PCB = 22.0, 15.0, 1.6  # (est.) SCD4x-Breakout: Länge (liegt in y), Breite (steht in z)
SCD_SENS = 6.5                          # datenblatt 6.5 (Sensirion-STEP: 6.31)
SCD_GAP = 1.2                           # Luft zwischen Sensoroberseite und Lüftungsgitter

# ---------------------------------------------------------------------------
# Gehäuse
# ---------------------------------------------------------------------------
WALL, FLOOR, LID_T = 2.0, 2.0, 2.5
FIT = 0.3          # Spiel Bauteil <-> Tasche
R_OUT = 4.0
FOOT_H = 2.0       # Füße, damit die Bodenschlitze der Sensorkammer atmen

M3_INSERT, M3_INSERT_D, M3_CLEAR, M3_CSK = 4.0, 6.0, 3.4, 6.6   # Deckel: M3 Senkkopf (DIN 7991) in Einschmelzmutter
M2_INSERT, M2_INSERT_D, M2_CLEAR = 3.2, 4.5, 2.4                # Klemmbügel + MAX17048: M2
BOSS_M3_R, BOSS_M2_R = 3.5, 2.8

SLOT_W, SLOT_PITCH = 1.6, 2.8           # Lüftungsschlitze, 1.2 mm Steg = 3 Bahnen bei 0.4er Düse
USB_INTO_WALL = 0.3                     # USB-Buchse ragt so weit in die Wandöffnung (max. = TP_USB_OVH, platine bleibt innen)
USB_WALL_LEFT = 0.8                     # Restwand an der Buchse, außen Tasche für den Steckerkörper
USB_PLUG_W, USB_PLUG_H = 13.0, 7.4      # Tasche für Umspritzung des Kabelsteckers

CLAMP_T, CLAMP_PAD, CLAMP_LIFT = 2.4, 0.6, 0.5  # Bügel sitzt 0.5 über den Domen -> Schraube spannt aufs Bauteil

# --- abgeleitetes Layout ----------------------------------------------------
ROW_W = 26.0                            # Elektronikreihe vorne (MAX17048 gedreht: 25.4)
RIB_T, RIB_H = 1.6, 4.0                 # Rippe Elektronik | Akku
BAT_X0 = 2 * BOSS_M3_R                  # Platz für Eckdom vor dem Akkuhalter
BAT_Y0 = ROW_W + RIB_T

# vordere reihe von links nach rechts aus den bauteilmaßen: tp4056 | xiao mit klemmdomen | max17048 + steckerplatz
TP_CY = 13.0
TP_Z0 = 1.5                             # Platinenunterseite über Boden
TP_X0 = -USB_INTO_WALL + TP_USB_OVH     # Platinenkante (Buchse steckt in der Wand)
TP_USB_Z = TP_Z0 + TP_PCB + TP_USB_ZC
TP_CLAMP_X = TP_X0 + 0.6 * TP_L
TP_FRAME_X1 = TP_X0 + TP_L + FIT + 1.2  # ende des tp4056-sockels

XIAO_Y0, XIAO_Z0 = FIT, 2.0             # Antenne vorne an der Außenwand, USB zeigt zum Akku
XIAO_X0 = TP_FRAME_X1 + 2 * BOSS_M2_R + FIT - 0.4   # dom überlappt den sockel 0.4 (keine tangente)
XIAO_CX = XIAO_X0 + XIAO_W / 2
XIAO_CY = XIAO_Y0 + XIAO_L / 2

MAX_Y0, MAX_Z0 = 0.5, 3.5               # y 0.5: dome nicht tangential an wand/rippe
MAX_X0 = XIAO_X0 + XIAO_W + FIT + 2 * BOSS_M2_R + 0.5 + (BOSS_M2_R - MAX_HOLE_X)

MAIN_L = max(BAT_X0 + BAT_L + 2 * FIT + 0.5, MAX_X0 + MAX_L + MAX_PLUG + 0.5)
PART_T = 1.6
CH_X0 = MAIN_L + PART_T
CH_L = 3.0 + SCD_PCB + SCD_SENS + SCD_GAP + 0.7
IN_L = CH_X0 + CH_L
IN_W = BAT_Y0 + BAT_W + 2 * FIT
IN_H = BAT_H + 1.5
LIP_H, LIP_T, LIP_GAP = 1.2, 1.2, 0.25

SCD_CY = IN_W / 2
SCD_XB = IN_L - SCD_GAP - SCD_SENS - SCD_PCB / 2   # Mitte der stehenden Platine
SCD_SLOT_D = 0.8

GRILLE_Y0 = 2 * BOSS_M3_R + 1.0          # stirngitter endet vor den eckdomen
CORNERS = [(3.0, 3.0), (3.0, IN_W - 3.0), (IN_L - 3.0, 3.0), (IN_L - 3.0, IN_W - 3.0)]


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(x, y, z0, z1, r):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def union_all(shapes):
    result = shapes[0]
    for s in shapes[1:]:
        result = result.union(s)
    return result


def clamp_boss_z(contact_z):
    return contact_z + CLAMP_PAD + CLAMP_LIFT


TP_CONTACT_Z = TP_Z0 + TP_PCB + TP_TOP_H
XIAO_CONTACT_Z = XIAO_Z0 + XIAO_PCB + XIAO_TOP_H
TP_BOSSES = [(TP_CLAMP_X, TP_CY - (TP_W / 2 + FIT + BOSS_M2_R)), (TP_CLAMP_X, TP_CY + (TP_W / 2 + FIT + BOSS_M2_R))]
XIAO_BOSSES = [(XIAO_X0 - FIT - BOSS_M2_R, XIAO_CY), (XIAO_X0 + XIAO_W + FIT + BOSS_M2_R, XIAO_CY)]
MAX_HOLES = [(MAX_X0 + MAX_HOLE_X, MAX_Y0 + y) for y in MAX_HOLE_Y]


def chamber_slots(z0, z1, x_end):
    # schlitze in x-richtung direkt vor der sensoroberseite, kamineffekt boden -> deckel
    return [box(SCD_XB + 1.5, y - SLOT_W / 2, z0, x_end, y + SLOT_W / 2, z1)
            for y in frange(8.0, IN_W - 8.0, SLOT_PITCH)]


def usb_cutouts():
    shell = (cq.Workplane("YZ", origin=(-WALL - 1, TP_CY, TP_USB_Z))
             .rect(TP_USB_W + 2 * FIT, TP_USB_H + 2 * FIT).extrude(WALL + 1.5)
             .edges("|X").fillet((TP_USB_H + 2 * FIT) / 2 - 0.05))
    plug = (cq.Workplane("YZ", origin=(-WALL - 1, TP_CY, TP_USB_Z))
            .rect(USB_PLUG_W, USB_PLUG_H).extrude(1 + WALL - USB_WALL_LEFT)
            .edges("|X").fillet(2.0))
    return shell.union(plug)


def make_base():
    outer = (cq.Workplane("XY").box(IN_L + 2 * WALL, IN_W + 2 * WALL, FLOOR + IN_H, centered=False)
             .edges("|Z").fillet(R_OUT).translate((-WALL, -WALL, -FLOOR)))
    inner = (cq.Workplane("XY").box(IN_L, IN_W, IN_H + 1, centered=False)
             .edges("|Z").fillet(R_OUT - WALL))
    base = outer.cut(inner)

    feet = [cyl(x, y, -FLOOR - FOOT_H, -FLOOR, 4.0)
            for x in (6.0, IN_L - 6.0) for y in (6.0, IN_W - 6.0)]

    add = [
        *[cyl(x, y, 0, IN_H, BOSS_M3_R) for x, y in CORNERS],
        box(MAIN_L, 0, 0, CH_X0, IN_W, IN_H),                                   # trennwand
        box(XIAO_X0 + XIAO_W + 2 * FIT + 2 * BOSS_M2_R, ROW_W, 0, MAIN_L, ROW_W + RIB_T, RIB_H),
        box(BAT_X0 - 1.2, ROW_W, 0, XIAO_X0 - FIT - 2 * BOSS_M2_R, ROW_W + RIB_T, RIB_H),
        # akkuhalter: niedriger rahmen an den stirnseiten
        box(BAT_X0 - 1.2, BAT_Y0, 0, BAT_X0, IN_W, 3.0),
        box(BAT_X0 + BAT_L + 2 * FIT, BAT_Y0, 0, BAT_X0 + BAT_L + 2 * FIT + 1.2, IN_W, 3.0),
        # tp4056: sockel mit tasche
        box(0, TP_CY - TP_W / 2 - FIT - 1.2, 0, TP_X0 + TP_L + FIT + 1.2, TP_CY + TP_W / 2 + FIT + 1.2,
            TP_Z0 + 0.8 * TP_PCB),
        *[cyl(x, y, 0, clamp_boss_z(TP_CONTACT_Z), BOSS_M2_R) for x, y in TP_BOSSES],
        # xiao: auflagen an den stirnseiten (keine castellations dort) + anschlag hinter der usb-buchse
        box(XIAO_X0, 0, 0, XIAO_X0 + XIAO_W, XIAO_Y0 + 2.0, XIAO_Z0),
        box(XIAO_X0, XIAO_Y0 + XIAO_L - 2.0, 0, XIAO_X0 + XIAO_W, XIAO_Y0 + XIAO_L, XIAO_Z0),
        *[box(x0, XIAO_Y0 + XIAO_L + FIT, 0, x0 + 2.7, XIAO_Y0 + XIAO_L + FIT + 1.2, XIAO_Z0 + XIAO_PCB)
          for x0 in (XIAO_CX - 7.5, XIAO_CX + 4.8)],   # zwei anschläge neben der usb-buchse (sie hängt tiefer)
        *[cyl(x, y, 0, clamp_boss_z(XIAO_CONTACT_Z), BOSS_M2_R) for x, y in XIAO_BOSSES],
        # max17048: 2 abstandshalter mit einschmelzmuttern + 2 auflagen an der freien kante (ecken, keine pins dort)
        *[cyl(x, y, 0, MAX_Z0, BOSS_M2_R) for x, y in MAX_HOLES],
        *[box(MAX_X0 + MAX_L - 3.5, MAX_Y0 + y0, 0, MAX_X0 + MAX_L, MAX_Y0 + y0 + 3.5, MAX_Z0)
          for y0 in (0.0, MAX_W - 3.5)],
        # scd4x: zwei pfosten mit nut, platine steht senkrecht vor dem gitter
        *[box(SCD_XB - 2.0, y0, 0, SCD_XB + 2.0, y0 + 3.0, IN_H - 0.2)
          for y0 in (SCD_CY - SCD_W / 2 - FIT - 3.0 + 1.2, SCD_CY + SCD_W / 2 + FIT - 1.2)],
    ]
    base = base.union(union_all(add)).union(union_all(feet))

    cut = [
        # tp4056 tasche
        box(-0.01, TP_CY - TP_W / 2 - FIT, TP_Z0, TP_X0 + TP_L + FIT, TP_CY + TP_W / 2 + FIT, IN_H),
        usb_cutouts(),
        *[cyl(x, y, IN_H - 6.0, IN_H + 1, M3_INSERT / 2) for x, y in CORNERS],
        *[cyl(x, y, clamp_boss_z(TP_CONTACT_Z) - M2_INSERT_D, IN_H, M2_INSERT / 2) for x, y in TP_BOSSES],
        *[cyl(x, y, clamp_boss_z(XIAO_CONTACT_Z) - M2_INSERT_D, IN_H, M2_INSERT / 2) for x, y in XIAO_BOSSES],
        *[cyl(x, y, MAX_Z0 - M2_INSERT_D, IN_H, M2_INSERT / 2) for x, y in MAX_HOLES],
        # scd4x: nuten in den pfosten + schlitz im boden
        box(SCD_XB - SCD_PCB / 2 - 0.2, SCD_CY - SCD_W / 2 - FIT, -SCD_SLOT_D,
            SCD_XB + SCD_PCB / 2 + 0.2, SCD_CY + SCD_W / 2 + FIT, IN_H),
        # kabeldurchführung trennwand (oben offen, nach montage mit knete/heißkleber abdichten)
        box(MAIN_L - 0.1, 8.0, IN_H - 4.0, CH_X0 + 0.1, 14.0, IN_H + 1),
        # lüftung: stirnwand vor dem sensor
        *[box(IN_L - 0.5, y - SLOT_W / 2, 2.0, IN_L + WALL + 1, y + SLOT_W / 2, IN_H - 2.5)
          for y in frange(GRILLE_Y0, IN_W - GRILLE_Y0, SLOT_PITCH)],
        # lüftung: boden der kammer (kamineffekt mit deckelschlitzen)
        *chamber_slots(-FLOOR - 1, 0.5, IN_L - 1.0),
        # lüftung: seitenwände der kammer
        *[box(x - SLOT_W / 2, y0, 3.0, x + SLOT_W / 2, y0 + WALL + 1, IN_H - 3.0)
          for x in frange(CH_X0 + 2.0, IN_L - 7.5, SLOT_PITCH) for y0 in (-WALL - 0.5, IN_W - 0.5)],
    ]
    return base.cut(union_all(cut))


def frange(a, b, step):
    vals, v = [], a
    while v <= b + 1e-9:
        vals.append(v)
        v += step
    return vals


def make_lid():
    """deckel in einbaulage (unterseite bei z = IN_H)"""
    plate = (cq.Workplane("XY").box(IN_L + 2 * WALL, IN_W + 2 * WALL, LID_T, centered=False)
             .edges("|Z").fillet(R_OUT).translate((-WALL, -WALL, IN_H)))
    lip_outer = box(LIP_GAP, LIP_GAP, IN_H - LIP_H, IN_L - LIP_GAP, IN_W - LIP_GAP, IN_H + 0.01)
    lip_inner = box(LIP_GAP + LIP_T, LIP_GAP + LIP_T, IN_H - LIP_H - 1, IN_L - LIP_GAP - LIP_T,
                    IN_W - LIP_GAP - LIP_T, IN_H + 1)
    lip = lip_outer.cut(lip_inner)
    lip = lip.cut(union_all([cyl(x, y, IN_H - 5, IN_H + 1, BOSS_M3_R + 0.4) for x, y in CORNERS]))
    lip = lip.cut(box(MAIN_L - 0.3, -1, IN_H - 5, CH_X0 + 0.3, IN_W + 1, IN_H + 1))
    lid = plate.union(lip)

    bat_cy = BAT_Y0 + FIT + BAT_W / 2
    ribs = [box(x - 1.5, bat_cy - 4, BAT_H - BAT_PRELOAD, x + 1.5, bat_cy + 4, IN_H + 0.01)
            for x in (BAT_X0 + 0.25 * BAT_L, BAT_X0 + 0.75 * BAT_L)]
    ribs.append(box(SCD_XB - 0.8, SCD_CY - SCD_W / 2 + 2, SCD_H - SCD_SLOT_D, SCD_XB + 0.8,
                    SCD_CY + SCD_W / 2 - 2, IN_H + 0.01))
    # dichtrippe an der kammerseite der trennwand: trennt kammerluft von gehäuseluft (sensirion: totvolumen klein)
    ribs.append(box(CH_X0 + 0.2, 7.0, IN_H - 2.0, CH_X0 + 1.2, IN_W - 7.0, IN_H + 0.01))
    lid = lid.union(union_all(ribs))

    lid = (lid.faces(">Z").workplane(origin=(0, 0, IN_H + LID_T))
           .pushPoints(CORNERS).cskHole(M3_CLEAR, M3_CSK, 90))
    return lid.cut(union_all(chamber_slots(IN_H - 1, IN_H + LID_T + 1, IN_L - 1.6)))



def make_clamp(bosses, contact_z):
    """klemmbügel in einbaulage: liegt 0.5 über den domen, pad drückt aufs bauteil"""
    (x0, y0), (x1, y1) = bosses
    along_x = abs(x1 - x0) > abs(y1 - y0)
    length = abs(x1 - x0 if along_x else y1 - y0) + 2 * BOSS_M2_R + 1.0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    z_bar = contact_z + CLAMP_PAD
    dims = (length, 5.0) if along_x else (5.0, length)
    pad = (length - 4 * BOSS_M2_R - 2.0, 5.0) if along_x else (5.0, length - 4 * BOSS_M2_R - 2.0)
    bar = cq.Workplane("XY").box(*dims, CLAMP_T).translate((cx, cy, z_bar + CLAMP_T / 2))
    bar = bar.edges("|Z").fillet(1.5)
    bar = bar.union(cq.Workplane("XY").box(*pad, CLAMP_PAD).translate((cx, cy, contact_z + CLAMP_PAD / 2)))
    return bar.cut(union_all([cyl(x, y, contact_z - 1, z_bar + CLAMP_T + 1, M2_CLEAR / 2) for x, y in bosses]))


# ---------------------------------------------------------------------------
# Platzhalter der Bauteile (Referenzgeometrie für Kollisionsprüfung + Rendering)
# ---------------------------------------------------------------------------
def make_dummies():
    d = {}
    d["akku"] = box(BAT_X0 + FIT, BAT_Y0 + FIT, 0, BAT_X0 + FIT + BAT_L, BAT_Y0 + FIT + BAT_W, BAT_H)
    tp_y0 = TP_CY - TP_W / 2
    d["tp4056"] = union_all([
        box(TP_X0, tp_y0, TP_Z0, TP_X0 + TP_L, tp_y0 + TP_W, TP_Z0 + TP_PCB),
        box(TP_X0 + 7.3 - TP_USB_OVH, tp_y0 + 1.5, TP_Z0 + TP_PCB, TP_X0 + TP_L - 1.0, tp_y0 + TP_W - 1.5,
            TP_CONTACT_Z),
        (cq.Workplane("YZ", origin=(-USB_INTO_WALL, TP_CY, TP_USB_Z)).rect(TP_USB_W, TP_USB_H).extrude(7.3)
         .edges("|X").fillet(TP_USB_H / 2 - 0.05)),
    ])
    d["xiao"] = union_all([
        box(XIAO_X0, XIAO_Y0, XIAO_Z0, XIAO_X0 + XIAO_W, XIAO_Y0 + XIAO_L, XIAO_Z0 + XIAO_PCB),
        box(XIAO_X0 + 2.5, XIAO_Y0 + 2.5, XIAO_Z0 + XIAO_PCB, XIAO_X0 + XIAO_W - 2.5, XIAO_Y0 + 14.5,
            XIAO_CONTACT_Z),
        box(XIAO_CX - 4.47, XIAO_Y0 + XIAO_L - 7.35 + XIAO_USB_OVH, XIAO_Z0 + XIAO_PCB, XIAO_CX + 4.47,
            XIAO_Y0 + XIAO_L + XIAO_USB_OVH, XIAO_Z0 + XIAO_PCB + XIAO_USB_H),
    ])
    d["max17048"] = union_all([
        box(MAX_X0, MAX_Y0, MAX_Z0, MAX_X0 + MAX_L, MAX_Y0 + MAX_W, MAX_Z0 + MAX_PCB),
        box(MAX_X0 + 2, MAX_Y0 + 2, MAX_Z0 + MAX_PCB, MAX_X0 + MAX_L + MAX_PLUG, MAX_Y0 + MAX_W - 2,
            MAX_Z0 + MAX_H),
    ])
    sx0 = SCD_XB - SCD_PCB / 2
    d["scd4x"] = union_all([
        box(sx0, SCD_CY - SCD_W / 2, -SCD_SLOT_D, sx0 + SCD_PCB, SCD_CY + SCD_W / 2, SCD_H - SCD_SLOT_D),
        box(sx0 + SCD_PCB, SCD_CY - 5.05, SCD_H / 2 - 5.05, sx0 + SCD_PCB + SCD_SENS, SCD_CY + 5.05,
            SCD_H / 2 + 5.05),
    ])
    return d


def make_references():
    """echte step-modelle aus referenz/ in einbaulage (quellen: referenz/README.md).
    xiao + sensor sind exakt, max17048 = Adafruit 5580 (entspricht dem board auf den fotos)."""
    refs = {}
    if (REF / "xiao_esp32c6.step").exists():
        # modell: y = dicke (platine -0.25..1.0), x = länge (usb bei +x), z = breite (-15..2.78)
        # zyklisch (x, y, z) -> (z, x, y): usb zeigt nach +y (akku), antenne nach -y (außenwand)
        xiao = cq.importers.importStep(str(REF / "xiao_esp32c6.step")).rotate((0, 0, 0), (1, 1, 1), 120)
        refs["xiao"] = xiao.translate((XIAO_X0 + 15.0, XIAO_Y0 + 8.67, XIAO_Z0 + 0.25))
    if (REF / "max17048_adafruit5580.step").exists():
        # modell: platine 25.4 x 20.32, jst-ph an der kante y = 20.32 -> um -90° drehen, ph zeigt nach +x
        mx = cq.importers.importStep(str(REF / "max17048_adafruit5580.step")).rotate((0, 0, 0), (0, 0, 1), -90)
        refs["max17048"] = mx.translate((MAX_X0, MAX_Y0 + MAX_W, MAX_Z0))
    if (REF / "scd4x_sensirion.step").exists():
        # modell: 10.1 x 10.1, z -0.83..5.48 -> oberseite (+z) zeigt zum gitter (+x)
        sens = cq.importers.importStep(str(REF / "scd4x_sensirion.step")).rotate((0, 0, 0), (0, 1, 0), 90)
        refs["scd4x"] = sens.translate((SCD_XB + SCD_PCB / 2 + 0.83, SCD_CY, SCD_H / 2))
    return refs


def make_test_pieces(base):
    """kurze probedrucke der kritischen passungen, bevor das ganze unterteil gedruckt wird"""
    return {
        # tp4056-tasche + usb-öffnung + xiao-auflage + beide klemmdome
        "pruefstueck_usb_xiao": base.intersect(box(-WALL - 1, -WALL - 1, -FLOOR - FOOT_H - 1,
                                                   XIAO_BOSSES[1][0] + BOSS_M2_R + 1, ROW_W, 9.0)),
        # sensorkammer mit nuten, gitter und trennwand
        "pruefstueck_sensorkammer": base.intersect(box(MAIN_L - 0.5, -WALL - 1, -FLOOR - FOOT_H - 1,
                                                       IN_L + WALL + 1, IN_W + WALL + 1, IN_H + 1)),
    }


def chamber_report(parts):
    """kennzahlen der sensorkammer gegen den sensirion scd4x design-in guide v1.1"""
    base, lid = parts["unterteil"], parts["deckel"]
    open_end = sum(SLOT_W * (IN_H - 2.5 - 2.0) for _ in frange(GRILLE_Y0, IN_W - GRILLE_Y0, SLOT_PITCH))
    open_floor = sum(SLOT_W * (IN_L - 1.0 - SCD_XB - 1.5) for _ in frange(8.0, IN_W - 8.0, SLOT_PITCH))
    open_lid = sum(SLOT_W * (IN_L - 1.6 - SCD_XB - 1.5) for _ in frange(8.0, IN_W - 8.0, SLOT_PITCH))
    open_side = 2 * sum(SLOT_W * (IN_H - 6.0) for _ in frange(CH_X0 + 2.0, IN_L - 7.5, SLOT_PITCH))
    chamber = box(CH_X0, 0, 0, IN_L, IN_W, IN_H)
    dead = volume(chamber) - volume(chamber.intersect(base)) - volume(chamber.intersect(lid))
    total = open_end + open_floor + open_lid + open_side
    sensor_face = 10.1 * 10.1
    assert SCD_GAP <= 2.0, "sensor zu weit vom gitter"
    # eigenes mindestmaß (sensirion nennt keine zahl, nur "große öffnung nah am sensor")
    assert open_end >= 2 * sensor_face, "gitter vor dem sensor zu klein"
    assert XIAO_X0 + XIAO_W < CH_X0 - 30 and TP_X0 + TP_L < CH_X0 - 50, "wärmequellen zu nah an der kammer"
    print(f"Sensorkammer: Abstand Sensor-Gitter {SCD_GAP} mm, offene Fläche {total:.0f} mm² "
          f"(Stirnwand {open_end:.0f}, Boden {open_floor:.0f}, Deckel {open_lid:.0f}, Seiten {open_side:.0f}) "
          f"= {total / sensor_face:.1f}x Sensorfläche, Luftvolumen {dead / 1000:.1f} cm³, "
          f"Abstand XIAO {CH_X0 - XIAO_X0 - XIAO_W:.0f} mm, TP4056 {CH_X0 - TP_X0 - TP_L:.0f} mm")


def build():
    return {
        "unterteil": make_base(),
        "deckel": make_lid(),
        "klemme_tp4056": make_clamp(TP_BOSSES, TP_CONTACT_Z),
        "klemme_xiao": make_clamp(XIAO_BOSSES, XIAO_CONTACT_Z),
    }


def volume(wp):
    return sum(s.Volume() for s in wp.solids().vals())


def check(parts, dummies, refs=None):
    """kollisionen + usb-flucht. bewusste kontakte: deckelrippen auf akku (BAT_PRELOAD)."""
    problems = []
    for pname, part in parts.items():
        assert part.val().isValid(), f"{pname}: ungültiger Solid"
        for dname, dummy in dummies.items():
            v = volume(part.intersect(dummy))
            allowed = 3 * 8 * BAT_PRELOAD * 2 + 0.5 if (pname, dname) == ("deckel", "akku") else 1e-3
            if v > allowed:
                problems.append(f"{pname} <-> {dname}: {v:.2f} mm³")
    names = list(dummies)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = volume(dummies[a].intersect(dummies[b]))
            if v > 1e-3:
                problems.append(f"{a} <-> {b}: {v:.2f} mm³")
    for rname, ref in (refs or {}).items():
        for pname, part in parts.items():
            v = volume(part.intersect(ref))
            if v > 1e-3:
                problems.append(f"{pname} <-> Referenzmodell {rname}: {v:.2f} mm³")
    # jeder schraubdom muss nach allen taschen/schnitten vollständig stehen (ring um die einschmelzmutter)
    base = parts["unterteil"]
    domes = [(x, y, 0, IN_H, BOSS_M3_R, M3_INSERT, "Eckdom") for x, y in CORNERS]
    domes += [(x, y, 0, clamp_boss_z(TP_CONTACT_Z), BOSS_M2_R, M2_INSERT, "Dom TP4056") for x, y in TP_BOSSES]
    domes += [(x, y, 0, clamp_boss_z(XIAO_CONTACT_Z), BOSS_M2_R, M2_INSERT, "Dom XIAO") for x, y in XIAO_BOSSES]
    domes += [(x, y, 0, MAX_Z0, BOSS_M2_R, M2_INSERT, "Dom MAX17048") for x, y in MAX_HOLES]
    for x, y, z0, z1, r, hole, label in domes:
        ring = cyl(x, y, z0, z1, r).cut(cyl(x, y, z0 - 1, z1 + 1, hole / 2))
        missing = volume(ring) - volume(ring.intersect(base))
        if missing > 0.05:
            problems.append(f"{label} bei ({x:.1f}, {y:.1f}) angeschnitten: {missing:.2f} mm³ fehlen")
    # ein usb-c-stecker (8.4 x 2.6) muss frei durch die wand bis zur buchse kommen
    plug = (cq.Workplane("YZ", origin=(-WALL - 5, TP_CY, TP_USB_Z)).rect(8.4, 2.6).extrude(WALL + 5 - USB_INTO_WALL)
            .edges("|X").fillet(1.25))
    v = volume(parts["unterteil"].intersect(plug))
    if v > 1e-3:
        problems.append(f"USB-Stecker stößt an Wand: {v:.2f} mm³")
    assert not problems, "\n".join(problems)
    print(f"Referenzmodelle geprüft: {', '.join(refs) if refs else 'keine'}")
    print(f"Prüfung ok: keine Kollisionen, USB-C frei. Außenmaß {IN_L + 2 * WALL:.1f} x {IN_W + 2 * WALL:.1f} x "
          f"{FLOOR + IN_H + LID_T:.1f} mm (+{FOOT_H} Füße)")


def export(parts, dummies, refs):
    OUT.mkdir(exist_ok=True)
    print_pose = {
        "unterteil": lambda w: w,
        "deckel": lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180),
        "klemme_tp4056": lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180),
        "klemme_xiao": lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180),
    }
    for name, part in parts.items():
        cq.exporters.export(print_pose[name](part), str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    for name, piece in make_test_pieces(parts["unterteil"]).items():
        cq.exporters.export(piece, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    # tangentiale berührungen erzeugen nicht-mannigfaltige kanten -> slicer-probleme
    import trimesh
    leaky = [f.name for f in sorted(OUT.glob("*.stl")) if not trimesh.load(f).is_watertight]
    assert not leaky, f"STL nicht geschlossen: {leaky}"
    assy = cq.Assembly(name="co2_gehaeuse")
    colors = {"unterteil": (0.85, 0.85, 0.82), "deckel": (0.7, 0.7, 0.68), "klemme_tp4056": (0.9, 0.5, 0.1),
              "klemme_xiao": (0.9, 0.5, 0.1), "akku": (0.2, 0.7, 0.2), "tp4056": (0.15, 0.3, 0.7),
              "xiao": (0.1, 0.1, 0.1), "max17048": (0.1, 0.1, 0.1), "scd4x": (0.1, 0.25, 0.45)}
    for name, wp in {**parts, **dummies, **refs}.items():   # echte modelle ersetzen platzhalter
        assy.add(wp, name=name, color=cq.Color(*colors[name]))
    assy.export(str(OUT / "gehaeuse.step"))


def render(parts, dummies, refs):
    """vorschau-pngs (vtk, offscreen)"""
    import numpy as np
    import pyvista as pv

    colors = {"unterteil": "#d8d6cc", "deckel": "#bdbab0", "klemme_tp4056": "#e08020", "klemme_xiao": "#e08020",
              "akku": "#33aa33", "tp4056": "#2050b0", "xiao": "#303030", "max17048": "#505050", "scd4x": "#2a4a7a"}

    def mesh(wp, dz):
        pts, faces, n = [], [], 0
        for solid in wp.solids().vals():
            verts, tris = solid.tessellate(0.05, 0.2)
            pts += [(v.x, v.y, v.z + dz) for v in verts]
            faces += [(3, a + n, b + n, c + n) for a, b, c in tris]
            n += len(verts)
        return pv.PolyData(np.array(pts), np.array(faces).ravel())

    everything = {**parts, **dummies, **refs}
    inside = ["klemme_tp4056", "klemme_xiao", *dummies]
    views = {
        "ansicht_offen": (["unterteil", *inside], {}, (1, -1.3, 1.6)),
        "ansicht_draufsicht": (["unterteil", *inside], {}, "xy"),
        "ansicht_explosion": (["unterteil", "deckel", *inside], {"deckel": 35}, (1, -1.6, 1.0)),
        "ansicht_usb_seite": (["unterteil", "deckel"], {}, (-1.6, -1.0, 0.6)),
        "ansicht_sensor_seite": (["unterteil", "deckel"], {}, (1.6, 1.0, 0.7)),
        "ansicht_deckel_unten": (["deckel"], {}, (0.6, -0.8, -1.4)),
    }
    for fname, (names, lift, cam) in views.items():
        pl = pv.Plotter(off_screen=True, window_size=(1400, 1000))
        pl.set_background("white")
        for n in names:
            pl.add_mesh(mesh(everything[n], lift.get(n, 0.0)), color=colors[n], smooth_shading=False,
                        specular=0.2)
        if cam == "xy":
            pl.view_xy()
        else:
            pl.view_vector(cam, viewup=(0, 0, 1))
        pl.enable_parallel_projection()
        pl.reset_camera()
        pl.camera.zoom(1.25)
        pl.screenshot(str(OUT / f"{fname}.png"))
        pl.close()


if __name__ == "__main__":
    parts, dummies, refs = build(), make_dummies(), make_references()
    check(parts, dummies, refs)
    chamber_report(parts)
    export(parts, dummies, refs)
    if "--no-render" not in sys.argv:
        render(parts, dummies, refs)
    print(f"geschrieben: {OUT}")
