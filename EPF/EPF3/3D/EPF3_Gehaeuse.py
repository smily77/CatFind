# EPF3 Drehturm: Gehaeuse, Boden (Deckel unten) und Kopfadapter als STL.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF3_Gehaeuse.py
#
# Koordinaten (Welt, mm): Servoachse = (0,0), z = 0 = Oberseite Servogehaeuse (ST3020).
# Servo: x +/-10,1, y -30,1..+10,1 (Achse 10,1 mm vom Ende), Gehaeuse z -40..0,
# Zapfen unten Oe6 bis z -45,6, Kragen Oe13 z 0..1, Alu-Horn Oe20 z 2,0..6,5,
# Horn-Gewinde 4x M3 auf r = 7 mm.  +x = Seite mit Servostecker und Elektronikschacht.
#
# Kopfadapter: Oberseite ist ein exakter Ausschnitt der Template-Cover-Oberseite
# (Pogo-Schlitz, Nuten unveraendert), Kopfmitte auf der Drehachse, Pogo hinten (-y).

from build123d import *
import trimesh, numpy as np, os, sys
from shapely.geometry import Point, box as sbox

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', '..', 'Heads', '3D', 'Template', 'TurnBaseHeadTemplateCover.stl')

# ---------------------------------------------------------------- Parameter
CLR      = 0.2      # Luft Servo zu Tasche je Seite
T_WALL   = 2.4      # Wand
T_WALL_MX = 6.7     # Wand -x (Befestigungsseite, Gewindeeinsaetze 5,5 tief + 1,2 Boden)
ROOF     = 1.5      # Dach (Horn-Unterkante liegt 2,0 ueber dem Servo -> 0,5 Luft)
CAV_X    = (-10.1 - CLR, 26.6)          # Innenraum x (Servo + Schacht 16,3 mm fuer Buchse/Elektronik)
CAV_Y    = (-30.1 - CLR, 10.1 + CLR)    # Innenraum y
Z_BOT    = -46.0    # Unterkante Gehaeuse = Oberkante Boden
R_OUT    = 1.0      # Aussenradius Ecken (Ecktuerme decken sie ab)
R_IN     = 0.6
CHIM_RI, CHIM_RO, CHIM_Z = 10.8, 12.2, 8.0     # Kamin um die Achse
CABLE_C, CABLE_R, CABLE_TO, CABLE_Z = (16.0, -4.0), 2.25, 3.45, 6.0   # Kabeldurchgang
LUG_R, LUG_OFF = 4.3, 2.2                       # Schraubsaeulen an den Ecken (volle Hoehe)
INSERT_D, INSERT_DEPTH = 4.1, 8.0               # Gewindeeinsatz M3 x 3 x 4,6 (Boden, M3 x 8)
MOUNT_DEPTH = 5.5                               # Befestigung -x: Einsatz 3 + Schraube 2 + 0,5
MOUNT_Y, MOUNT_Z, MOUNT_A = -10.0, -22.0, 30.0  # Quadrat 30 x 30 mittig auf der -x-Seite
JACK_X, JACK_Z = 18.45, -9.0                    # Buchse L712AS in der -y-Schmalseite, oben
JACK_HOLE, JACK_FLANGE_R, JACK_PANEL = 11.3, 8.3, 2.0   # Loch 11,18 empf., Flansch Oe15,7, Wand max 2,29
LID_T    = 3.0      # Boden
LID_LIP  = 1.2      # Boden steht rundum 1,2 mm ueber (Tropfkante)
GROOVE_W, GROOVE_D = 2.2, 1.5                   # Nut fuer 2-mm-Silikonschnur (25 % Pressung)
TONGUE_H, TONGUE_W, TONGUE_CLR = 3.0, 1.6, 0.25
HORN_TOP = 6.5
HUB_R    = 10.0     # Nabe des Kopfadapters auf dem Horn (EPF2 ueberschreibt)
CLAMP    = 4.0      # Klemmlaenge Hornschrauben im Adapter (EPF2 ueberschreibt)
AD_TOP   = 25.5     # Oberseite Kopfadapter (Welt)
AD_PLATE = 13.5     # Dicke Adapterplatte, massiv: Loecher seitlich/vorne liegen ganz drin;
                    # Unterseite z 12 -> darunter Kabelschlaufe Roehrchen -> Pogo
AD_RIM_Z = 4.0      # Schirmrand reicht bis z = 4
RIM_W    = 1.6
FOOT     = (-20.75, 28.75, 4.32, 64.0)          # Cover-Fussabdruck (Template-Koordinaten)
AX_T     = ((FOOT[0] + FOOT[1]) / 2, (FOOT[2] + FOOT[3]) / 2)   # Achse in Template-Koordinaten
SLOT     = (-10.453, 18.453, 8.249, 16.454)     # Pogo-Schlitz im Template
SCREW_HEAD_R = 3.0  # Senkung M3-Zylinderkopf (Kopf ~5,5 mm)
# Loecher fuer Clip/Zubehoer wie TurnBaseUpServo: Oe4 5 tief (Einsatz oder M3), dann Oe3 bis 12 tief.
# Template-Koordinaten, zc = Tiefe unter der Oberseite.
SIDE_HOLES  = [(y, 7.0) for y in (23.93, 34.92, 45.92)]      # beide Seiten (x = FOOT x0/x1)
FRONT_HOLES = [(-6.0, 6.0), (4.0, 10.0), (15.0, 6.0)]        # vorne (y = FOOT y1): Mitte, -10 / +11 daneben
HOLE_D1, HOLE_L1, HOLE_D2, HOLE_L2 = 4.0, 5.0, 3.0, 12.0

def rr(x0, x1, y0, y1, r, z0, z1):
    f = RectangleRounded(x1 - x0, y1 - y0, r) if r > 0 else Rectangle(x1 - x0, y1 - y0)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * extrude(f, z1 - z0)

def cyl(x, y, r, z0, z1):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))

def stadium(x0, x1, y0, y1, z0, z1):
    w, h = x1 - x0, y1 - y0
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * extrude(SlotOverall(w, h), z1 - z0)

cx0, cx1 = CAV_X; cy0, cy1 = CAV_Y
ox0, ox1, oy0, oy1 = cx0 - T_WALL_MX, cx1 + T_WALL, cy0 - T_WALL, cy1 + T_WALL
CORNERS = [(ox0, oy0, -1, -1), (ox1, oy0, 1, -1), (ox1, oy1, 1, 1), (ox0, oy1, -1, 1)]
LUGS = [(x + sx * LUG_OFF, y + sy * LUG_OFF) for x, y, sx, sy in CORNERS]

def tower(x, y, sx, sy, lx, ly, z0, z1, grow=0.0):
    """Eckturm um das Schraubloch: Quadrat, aussen mit LUG_R gerundet, 1,5 mm in beide Waende greifend."""
    r = LUG_R + grow
    t = cyl(lx, ly, r, z0, z1)
    t += rr(*sorted((x - sx * 1.5, lx)), *sorted((y - sy * 1.5, ly + sy * r)), 0, z0, z1)
    t += rr(*sorted((x - sx * 1.5, lx + sx * r)), *sorted((y - sy * 1.5, ly)), 0, z0, z1)
    return t

# ---------------------------------------------------------------- Gehaeuse
def housing():
    p = rr(ox0, ox1, oy0, oy1, R_OUT, Z_BOT, ROOF)
    for (x, y, sx, sy), (lx, ly) in zip(CORNERS, LUGS):
        # Saeule ueber die ganze Hoehe, breit an die Ecke angebunden (bricht nicht ab)
        p += tower(x, y, sx, sy, lx, ly, Z_BOT, ROOF)
    # Innenraum
    p -= rr(cx0, cx1, cy0, cy1, R_IN, Z_BOT - 1, 0)
    # Fuehrungsrippen fuer das Servo auf der Schachtseite (an beiden Enden)
    p += rr(10.1 + CLR, 11.8, cy0, cy0 + 1.6, 0, -40, JACK_Z - JACK_FLANGE_R - 0.5)   # unter der Buchse
    p += rr(10.1 + CLR, 11.8, cy1 - 1.6, cy1, 0, -40, 0)
    # Ablage fuer den Stamp (hochkant an der Aussenwand unter der Buchse, Unterkante z -38,5)
    p += rr(cx1 - 2.0, cx1, -29.5, -5.5, 0, -40.0, -38.5)
    # Buchse L712AS: Loch durch die -y-Wand, innen plangesenkt auf 2,0 mm Wandstaerke
    p -= Pos(JACK_X, oy0 + T_WALL / 2, JACK_Z) * Rot(90, 0, 0) * Cylinder(JACK_HOLE / 2, T_WALL + 2)
    p -= Pos(JACK_X, cy0 - (T_WALL - JACK_PANEL) / 2 + 0.01, JACK_Z) * Rot(90, 0, 0) * \
         Cylinder(JACK_FLANGE_R, T_WALL - JACK_PANEL + 0.02)
    # Befestigung: 4 Gewindeeinsaetze in der -x-Wand (Quadrat)
    for dy in (-MOUNT_A / 2, MOUNT_A / 2):
        for dz in (-MOUNT_A / 2, MOUNT_A / 2):
            p -= Pos(ox0 + MOUNT_DEPTH / 2 - 0.01, MOUNT_Y + dy, MOUNT_Z + dz) * Rot(0, 90, 0) * \
                 Cylinder(INSERT_D / 2, MOUNT_DEPTH)
    # Kamin um die Achse + Durchgang fuer den Kragen
    p += cyl(0, 0, CHIM_RO, ROOF - 0.01, CHIM_Z)
    p -= cyl(0, 0, CHIM_RI, ROOF - 0.01, CHIM_Z + 1)
    p -= cyl(0, 0, 6.9, -1, ROOF + 1)                      # Kragen Oe13 + 0,8
    # Kabeldurchgang mit Roehrchen
    p += cyl(*CABLE_C, CABLE_TO, ROOF - 0.01, CABLE_Z)
    p -= cyl(*CABLE_C, CABLE_R, -1, CABLE_Z + 1)
    # Gewindeeinsaetze in den Laschen
    for lx, ly in LUGS:
        p -= cyl(lx, ly, INSERT_D / 2, Z_BOT - 1, Z_BOT + INSERT_DEPTH)
    return p

# ---------------------------------------------------------------- Boden
def lid():
    l = rr(ox0 - LID_LIP, ox1 + LID_LIP, oy0 - LID_LIP, oy1 + LID_LIP, R_OUT + LID_LIP, Z_BOT - LID_T, Z_BOT)
    for (x, y, sx, sy), (lx, ly) in zip(CORNERS, LUGS):
        l += tower(x, y, sx, sy, lx, ly, Z_BOT - LID_T, Z_BOT, grow=0.7)
    # Nut fuer die Silikonschnur, mittig unter der Wand
    g0, g1 = 0.1, 0.1 + GROOVE_W
    groove = rr(cx0 - g1, cx1 + g1, cy0 - g1, cy1 + g1, R_IN + g1, Z_BOT - GROOVE_D, Z_BOT + 1) \
           - rr(cx0 - g0, cx1 + g0, cy0 - g0, cy1 + g0, R_IN + g0, Z_BOT - GROOVE_D - 1, Z_BOT + 2)
    l -= groove
    # Zentrierkragen innen
    t0, t1 = TONGUE_CLR, TONGUE_CLR + TONGUE_W
    l += rr(cx0 + t0, cx1 - t0, cy0 + t0, cy1 - t0, max(R_IN - t0, 0.3), Z_BOT - 0.01, Z_BOT + TONGUE_H) \
       - rr(cx0 + t1, cx1 - t1, cy0 + t1, cy1 - t1, 0.3, Z_BOT - 1, Z_BOT + TONGUE_H + 1)
    # Auflage Servo: Ring um den Zapfen + zwei Stuetzen am fernen Ende
    # Unterseite ST3020 (Waveshare-STEP): Koerper z -40, Absatz Oe12,9 (Fase) bis z -41,5
    # mit planer Flaeche r 4,4..5,8, darin Ring r 3,2..3,6 bis z -41,8, Zapfen Oe6 bis -45,7.
    # Ring drueckt auf den Absatz (r 4,1..6,5), nicht auf den Koerper.
    l += cyl(0, 0, 6.5, Z_BOT - 0.01, -41.5) - cyl(0, 0, 4.1, Z_BOT - 1, -39)
    for x in (-6.0, 6.0):
        l += cyl(x, -25.0, 2.5, Z_BOT - 0.01, -40.0)
    # Senkschrauben M3 (90 Grad)
    for lx, ly in LUGS:
        l -= cyl(lx, ly, 1.7, Z_BOT - LID_T - 1, Z_BOT + 1)
        l -= Pos(lx, ly, Z_BOT - LID_T - 0.01) * Cone(3.25, 1.7, 1.56, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return l

# ---------------------------------------------------------------- Kopfadapter
# Aufgebaut in Template-Koordinaten (X, Y, Zc), Zc = 0 Oberseite = Druckbett.
def adapter_body():
    ax, ay = AX_T
    zc = lambda zw: AD_TOP - zw
    fx0, fx1, fy0, fy1 = FOOT
    b = rr(fx0, fx1, fy0, fy1, 2.0, 3.5 - 0.01, AD_PLATE)                  # Platte unter der Haut
    b += rr(-16.0, 24.0, fy0 + 1.0, fy1 - 2.0, 0, 1.9, 3.6)                # Haut innen auffuellen
    b += rr(fx0, fx1, fy0, fy1, 2.0, AD_PLATE - 0.01, zc(AD_RIM_Z)) \
       - rr(fx0 + RIM_W, fx1 - RIM_W, fy0 + RIM_W, fy1 - RIM_W, 0.6, AD_PLATE, zc(AD_RIM_Z) + 1)
    # Nabe auf dem Horn: Oe20 bis 0,5 ueber den Kamin, darueber Kegel 45 Grad zur Platte
    # (Wand um die Senkungen, kein Ueberhang: Druck Oberseite unten)
    zk = CHIM_Z + 0.5
    b += cyl(ax, ay, HUB_R, zc(zk) - 0.01, zc(HORN_TOP))
    hcone = AD_TOP - AD_PLATE - zk
    b += Pos(ax, ay, AD_PLATE - 0.01) * Cone(HUB_R + hcone, HUB_R, hcone + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
    sx0, sx1, sy0, sy1 = SLOT
    b -= stadium(sx0 - 1, sx1 + 1, sy0 - 1, sy1 + 1, 1.0, zc(HORN_TOP))  # Loetraum unter dem Pogo
    b -= cyl(ax, ay, 3.25, -1, zc(HORN_TOP) + 1)                           # Zugang Hornschraube
    for a in (0, 90, 180, 270):
        hx, hy = ax + 7 * np.cos(np.radians(a)), ay + 7 * np.sin(np.radians(a))
        b -= cyl(hx, hy, 1.7, -1, zc(HORN_TOP) + 1)                        # M3 durch (Oe3,4)
        b -= cyl(hx, hy, SCREW_HEAD_R, -1, zc(HORN_TOP + CLAMP))           # Senkung Kopf, Klemmlaenge CLAMP
    return b

def tm(part, name):
    path = os.path.join(HERE, '_tmp_' + name + '.stl')
    export_stl(part, path, tolerance=0.01, angular_tolerance=0.1)
    m = trimesh.load(path); os.remove(path); return m

def adapter():
    cover = trimesh.load(TEMPLATE)
    clip = trimesh.creation.box(bounds=[[-40, -10, -1], [50, 80, 3.5]])
    skin = trimesh.boolean.intersection([cover, clip], engine='manifold')
    body = tm(adapter_body(), 'adbody')
    m = trimesh.boolean.union([skin, body], engine='manifold')
    # Schraubenzugang durch die Haut (Hornschraube + 4x M3 Senkungen)
    ax, ay = AX_T
    holes = cyl(ax, ay, 3.25, -1, AD_PLATE + 0.5)
    for a in (0, 90, 180, 270):
        hx, hy = ax + 7 * np.cos(np.radians(a)), ay + 7 * np.sin(np.radians(a))
        holes += cyl(hx, hy, SCREW_HEAD_R, -1, AD_TOP - HORN_TOP - CLAMP)
    fx0, fx1, fy0, fy1 = FOOT
    def bore(p, d):     # Stufenloch von der Aussenflaeche p in Richtung d
        p, d = Vector(*p), Vector(*d)
        out = None
        for dia, l0, l1 in ((HOLE_D1, -1.0, HOLE_L1), (HOLE_D2, HOLE_L1 - 0.01, HOLE_L2)):
            c = Solid.make_cylinder(dia / 2, l1 - l0, Plane(origin=p + d * l0, z_dir=d))
            out = c if out is None else out + c
        return out
    for y, z in SIDE_HOLES:
        holes += bore((fx0, y, z), (1, 0, 0)) + bore((fx1, y, z), (-1, 0, 0))
    for x, z in FRONT_HOLES:
        holes += bore((x, fy1, z), (0, -1, 0))
    return trimesh.boolean.difference([m, tm(holes, 'adholes')], engine='manifold')

def check(name, m):
    print('%-28s watertight=%s  volume=%.1f cm3  bounds=%s' % (name, m.is_watertight, m.volume / 1000,
          np.round(m.bounds, 2).tolist()))

if __name__ == '__main__':
    h, l = housing(), lid()
    H, L = tm(h, 'h'), tm(l, 'l')
    A = adapter()
    # Druckorientierung: Gehaeuse offen nach unten, Boden flach, Adapter Oberseite unten (wie Cover)
    H.export(os.path.join(HERE, 'EPF3_Gehaeuse.stl'))
    L.export(os.path.join(HERE, 'EPF3_Boden.stl'))
    A.export(os.path.join(HERE, 'EPF3_Kopfadapter.stl'))
    for n, m in (('EPF3_Gehaeuse', H), ('EPF3_Boden', L), ('EPF3_Kopfadapter', A)):
        check(n, m)
    # Pruefung Nut zu Einsatzloch
    g = sbox(cx0 - 2.3, cy0 - 2.3, cx1 + 2.3, cy1 + 2.3)
    print('min Abstand Einsatzloch-Rand zu Nut: %.2f mm' %
          min(Point(x, y).distance(g) - INSERT_D / 2 for x, y in LUGS))
    print('Aussenmasse Gehaeuse x %.1f..%.1f  y %.1f..%.1f' % (ox0, ox1, oy0, oy1))
    print('Restwand hinter Befestigungseinsatz: %.2f mm' % (T_WALL_MX - MOUNT_DEPTH))
    print('Buchse: Flansch x %.2f..%.2f (Innenraum %.1f..%.1f, Rippe bis 11,8), z %.2f..%.2f (Dach 0)' %
          (JACK_X - 7.85, JACK_X + 7.85, cx0, cx1, JACK_Z - 7.85, JACK_Z + 7.85))
