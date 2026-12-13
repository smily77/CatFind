# EPF9 Drehturm (DSPower DS-H008, 300 Grad, PWM): Gehaeuse (Glocke), Boden (Stopfen) und Kopfadapter.
# Gleiches Prinzip wie EPF3 V2 Rev. c / EPF2: Glocke + Stopfen mit radialem O-Ring, Servo zwischen
# Dach und Andruecknoppen, 4 Senkschrauben waagrecht unter dem O-Ring.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Gehaeuse.py
# Optional H008_DIR = Ordner mit w0..w6.stl (STEP DS-H008_Dafte_3D.stp in Weltkoordinaten)
# fuer die Kollisionspruefung.
#
# Koordinaten (Welt, mm): Servoachse = (0,0), z = 0 = Oberseite Servogehaeuse.
# DS-H008 (STEP + Zeichnung DS-H008_1.pdf): Koerper x +/-10, y -30..+10 (Achse 10 vom Hornende),
#  Boden z -38,6 (flach), Oberseite z 0 (an den Raendern 1,8 tiefer), Bund um die Achse
#  r 7,5 bis z 1,5 und r 5 bis z 2,6, Verzahnung 25T bis z 6,6.
#  Befestigungslaschen z -11..-7 an beiden Enden, je 7,5 lang (Lochabstand 49).
#  Kabel: an der Stirnseite am Hornende (+y), unten, steht nicht weiter vor als die Lasche (y +17,5).
#
# Anordnung wie EPF3/EPF2: Elektronikschacht +x, Buchse L712AS in der -y-Wand, Befestigung -x.
#  - Am Hornende ist der Innenraum bis y +18,0 verlaengert: Platz fuer Kabeltuelle und Kabelbogen
#    (Kabel geht von dort seitlich in den Schacht); die Lasche am Hornende hat darin Platz.
#  - Beide Laschen bleiben dran: Innenraum auch am fernen Ende (-y) bis y -37,8 verlaengert;
#    die Buchse liegt im Schacht daneben (x > 10), die Lasche reicht nur bis x +/-9.
#  - Kein Federring: 4 Andruecknoppen auf dem Stopfen (0,15 Uebermass) halten das Servo am Dach.
#  - Horn: angenommen rundes Alu-Horn 25T wie beim EPF3 (Oe20, 4,5 dick, 4x M3 auf r 7),
#    Unterseite 0,4 ueber dem Bund (z 3,0). Anderes Horn -> HORN_* anpassen.

from build123d import *
import trimesh, numpy as np, os, sys
from shapely.geometry import box as sbox

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'EPF3', '3D'))
import EPF3_Gehaeuse as v1
from EPF3_Gehaeuse import rr, cyl, tm, check

# ---------------------------------------------------------------- Parameter
CLR       = 0.2
T_WALL    = 2.4
T_WALL_MX = 6.7
SX, SY0, SY1 = 10.0, -30.0, 10.0                        # Servokoerper (ohne Laschen)
LUG       = 7.5     # Laschen an beiden Enden bleiben dran (z -11..-7, je 7,5 lang)
CABLE_Y   = 17.5 + 0.3                                  # Kabeltuelle/Lasche Hornende bis 17,5
SHAFT     = 16.3
cx0, cx1  = -SX - CLR, SX + CLR + SHAFT
cy0, cy1  = SY0 - LUG - 0.3, CABLE_Y
R_IN      = 0.6
A_BORE, R_BORE = 0.90, 4.5
BX0, BX1, BY0, BY1 = cx0 - A_BORE, cx1, cy0 - A_BORE, cy1 + A_BORE
ox0, ox1  = cx0 - T_WALL_MX, BX1 + T_WALL
oy0, oy1  = BY0 - T_WALL, BY1 + T_WALL
R_OUT     = 2.0
STOP_X, STOP_CLR = 9.25, 0.1                            # Anschlaege Stirnseiten neben den Laschen
Z_CAB     = -31.0                                       # Kabelweg am Hornende darunter frei
# oben (wie EPF3: Dach z 0..1,5)
ROOF      = 1.5
COLLAR_R  = 8.3     # Loch im Dach fuer den Bund (r 7,5 bis z 1,5, r 5 bis z 2,6)
HORN_BOT, HORN_TOP, HUB_R = 2.6, 7.1, 10.0              # Horn sitzt auf dem Bund (z 2,6); sitzt es hoeher,
                                                        # wird nur der Abstand Schirmrand/Dach groesser
CHIM_RI, CHIM_RO, CHIM_Z = 10.8, 12.2, HORN_TOP + 1.5
AD_RIM_Z  = ROOF + 2.5
AD_TOP    = CHIM_Z + 0.5 + 3.5 + v1.AD_PLATE
CABLE_C, CABLE_R, CABLE_TO, CABLE_Z = (16.0, -4.0), 2.25, 3.45, 6.0
JACK_X    = (SX + CLR + cx1) / 2
JACK_Z    = -0.7 - v1.JACK_FLANGE_R
# unten (Offsets wie EPF3 V2 Rev. c)
Z_TR      = -38.6   # Servoboden
Z_PT      = Z_TR - 0.3
G_TOP     = Z_PT - 1.3
GLAND, G_W = 2.05, 2.7
Z_SCR     = G_TOP - 5.6
Z_PB      = G_TOP - 8.6
Z_SKIRT   = G_TOP - 10.0
PLUG_CLR, CH_PLUG = 0.15, 1.0
# Andruecknoppen statt Federring: 4 Kegel auf dem Stopfen um die Achse, 0,15 in den Servoboden
# (z -38,6) -> werden beim Schliessen angedrueckt, gleichen Druck-/Servotoleranzen aus.
BUMPS     = [(sx * 6.0, sy * 6.0) for sx in (-1, 1) for sy in (-1, 1)]
BUMP_TOP, BUMP_R0, BUMP_R1 = -38.6 + 0.15, 1.5, 0.6
MOUNT_Y, MOUNT_Z, MOUNT_A = (oy0 + oy1) / 2, -21.5, 30.0
XM, YM    = (ox0 + ox1) / 2, (oy0 + oy1) / 2
SCREWS    = [((ox1, YM), (-1, 0)), ((ox0, YM), (1, 0)), ((XM, oy0), (0, 1)), ((XM, oy1), (0, -1))]
SCR_D, INS_L, INS_D = 2.6, 6.5, 4.1
PULL      = [(JACK_X, YM - 12.0), (JACK_X, YM + 12.0), (XM, YM)]

def web(x0, x1, yw, ye, zb, zt):
    """Steg x0..x1, an der Wand y = yw angebunden, reicht bis ye; Unterkante z zb an der Wand,
    steigt zum freien Ende mit 45 Grad an; oben bis zt."""
    d = abs(ye - yw)
    pts = [(yw, zb), (ye, zb + d), (ye, zt), (yw, zt)]
    if ye < yw: pts = pts[::-1]
    f = Plane.YZ * Polygon(*pts, align=None)
    return Pos(x0, 0, 0) * extrude(f, x1 - x0)

def rrect(x0, x1, y0, y1, r, z):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z) * RectangleRounded(x1 - x0, y1 - y0, r)

def off(b, d):
    x0, x1, y0, y1 = b
    return (x0 + d, x1 - d, y0 + d, y1 - d)

BORE = (BX0, BX1, BY0, BY1)

def chamfer_loft(b, r, d, z0, z1):
    return loft([rrect(*b, r, z0), rrect(*off(b, d), r - d, z1)])

# ---------------------------------------------------------------- Gehaeuse (Glocke)
def housing():
    p = rr(ox0, ox1, oy0, oy1, R_OUT, Z_SKIRT, ROOF)
    p -= rr(cx0, cx1, cy0, cy1, R_IN, Z_TR - A_BORE - 0.01, 0)
    p -= rr(*BORE, R_BORE, Z_SKIRT - 1, Z_TR - A_BORE)
    p -= chamfer_loft(BORE, R_BORE, A_BORE, Z_TR - A_BORE - 0.001, Z_TR)   # 45 Grad, druckt ohne Stuetzen
    p -= chamfer_loft(off(BORE, -1.0), R_BORE + 1.0, 1.0, Z_SKIRT - 0.001, Z_SKIRT + 1.0)
    # Fuehrungen: alle an einer Wand angebunden, Unterkanten 45 Grad (druckbar, Gehaeuse offen nach unten).
    # Laschen (x +/-8,97) gehen beim Einschieben an den Anschlaegen vorbei (x ab +/-STOP_X).
    #  -y: Steg an der -y-Wand unter der Buchse, +x-Seite: Anschlag Stirnseite (x STOP_X..10,2) +
    #      Seitenfuehrung (x 10,2..11,9, bis 1,8 neben das Servo). -x-Seite: Leiste an der -x-Wand.
    #  +y: dasselbe an der +y-Wand, aber erst ueber dem Kabelweg (Kabel unten, z < -32).
    gx = (SX + CLR, SX + CLR + 1.7)
    zj = JACK_Z - v1.JACK_FLANGE_R - 0.5
    p += web(STOP_X, gx[0], cy0, SY0 - STOP_CLR, Z_TR, zj)
    p += web(*gx, cy0, SY0 + 1.8, Z_TR, zj)
    p += rr(cx0, -STOP_X, cy0, SY0 - STOP_CLR, 0, Z_TR, 0)
    p += web(STOP_X, gx[0], cy1, SY1 + STOP_CLR, Z_CAB, 0)
    p += web(*gx, cy1, SY1 - 1.8, Z_CAB, 0)
    p += rr(cx0, -STOP_X, SY1 + STOP_CLR, cy1, 0, Z_CAB, 0)
    # Ablage Stamp an der +x-Wand unter der Buchse (wie EPF3)
    p += rr(cx1 - 2.0, cx1, cy0 + 0.8, cy0 + 24.8, 0, Z_TR, Z_TR + 1.5)
    # Buchse L712AS in der -y-Wand
    wall_y = cy0 - oy0
    p -= Pos(JACK_X, oy0 + wall_y / 2, JACK_Z) * Rot(90, 0, 0) * Cylinder(v1.JACK_HOLE / 2, wall_y + 2)
    p -= Pos(JACK_X, cy0 - (wall_y - v1.JACK_PANEL) / 2 + 0.01, JACK_Z) * Rot(90, 0, 0) * \
         Cylinder(v1.JACK_FLANGE_R, wall_y - v1.JACK_PANEL + 0.02)
    for dy in (-MOUNT_A / 2, MOUNT_A / 2):
        for dz in (-MOUNT_A / 2, MOUNT_A / 2):
            p -= Pos(ox0 + v1.MOUNT_DEPTH / 2 - 0.01, MOUNT_Y + dy, MOUNT_Z + dz) * Rot(0, 90, 0) * \
                 Cylinder(v1.INSERT_D / 2, v1.MOUNT_DEPTH)
    # Kamin, Loch fuer den Bund, Kabelroehrchen
    p += cyl(0, 0, CHIM_RO, ROOF - 0.01, CHIM_Z)
    p -= cyl(0, 0, CHIM_RI, ROOF - 0.01, CHIM_Z + 1)
    p -= cyl(0, 0, COLLAR_R, -1, ROOF + 1)
    p += cyl(*CABLE_C, CABLE_TO, ROOF - 0.01, CABLE_Z)
    p -= cyl(*CABLE_C, CABLE_R, -1, CABLE_Z + 1)
    for (x, y), (dx, dy) in SCREWS:
        rec = (BX0 - ox0 - T_WALL) if dx > 0 else 0.0
        pl = Plane(origin=(x - dx * 0.01, y - dy * 0.01, Z_SCR), z_dir=(dx, dy, 0))
        p -= Solid.make_cylinder(1.7, 8 + rec, pl)
        if rec: p -= Solid.make_cylinder(3.4, rec + 0.01, pl)
        p -= Solid.make_cone(3.25, 1.7, 1.56, Plane(origin=(x + dx * (rec - 0.01), y + dy * (rec - 0.01), Z_SCR),
                                                     z_dir=(dx, dy, 0)))
    return p

# ---------------------------------------------------------------- Stopfen (Boden)
def plug():
    pb = off(BORE, PLUG_CLR)
    s = rr(*pb, R_BORE - PLUG_CLR, Z_PB, Z_PT - CH_PLUG)
    s += chamfer_loft(pb, R_BORE - PLUG_CLR, CH_PLUG, Z_PT - CH_PLUG - 0.001, Z_PT)
    gb = off(BORE, GLAND)
    s -= rr(*off(pb, -1), R_BORE, G_TOP - G_W, G_TOP) - rr(*gb, R_BORE - GLAND, G_TOP - G_W - 1, G_TOP + 1)
    for x, y in BUMPS:
        s += Pos(x, y, Z_PT - 0.01) * Cone(BUMP_R0, BUMP_R1, BUMP_TOP - Z_PT + 0.01,
                                            align=(Align.CENTER, Align.CENTER, Align.MIN))
    for (x, y), (dx, dy) in SCREWS:
        if dx: x = pb[1] if dx < 0 else pb[0]
        else:  y = pb[2] if dy > 0 else pb[3]
        s -= Solid.make_cylinder(SCR_D / 2, INS_L + 1, Plane(origin=(x - dx, y - dy, Z_SCR), z_dir=(dx, dy, 0)))
    for x, y in PULL:
        s -= cyl(x, y, INS_D / 2, Z_PB - 1, Z_PB + 5.0)
    return s

# ---------------------------------------------------------------- Kopfadapter
def adapter():
    for k in ('HORN_TOP', 'AD_RIM_Z', 'AD_TOP', 'HUB_R', 'CHIM_Z'):
        setattr(v1, k, globals()[k])
    return v1.adapter()

# ---------------------------------------------------------------- Pruefungen
def rpoly(b, r, n=16):
    x0, x1, y0, y1 = b
    return sbox(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=n)

def perim(b, r):
    x0, x1, y0, y1 = b
    return 2 * (x1 - x0 + y1 - y0) - 8 * r + 2 * np.pi * r

def columns(m, XY):
    o = np.c_[XY, np.full(len(XY), -80.0)]
    loc, idx, _ = m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(XY), 1)), multiple_hits=True)
    out = [[] for _ in XY]
    for z, i in zip(loc[:, 2], idx): out[i].append(z)
    return [sorted(set(np.round(v, 4))) for v in out]

def servo_check(parts):
    d = os.environ.get('H008_DIR')
    if not d: return
    W = [trimesh.load(os.path.join(d, 'w%d.stl' % i)) for i in (0, 1, 2, 4, 5)]
    body = trimesh.util.concatenate(W)
    horn = cyl(0, 0, 10.0, HORN_BOT, HORN_TOP)
    H = tm(horn, 'horn')
    g = np.mgrid[-9.95:9.96:0.25, -37.45:17.46:0.25].reshape(2, -1).T
    sc = columns(body, g)
    keep = [i for i, v in enumerate(sc) if len(v) >= 2]
    g, sc = g[keep], [(sc[i][0], sc[i][-1]) for i in keep]
    for n, m in parts:
        hc = columns(m, g)
        worst, where = 0.0, None
        for (x, y), (z0, z1), hz in zip(g, sc, hc):
            for k in range(0, len(hz) - 1, 2):
                ov = min(z1, hz[k + 1]) - max(z0, hz[k])
                if ov > worst: worst, where = ov, (round(x, 2), round(y, 2), round(max(z0, hz[k]), 2))
        print('Servo/%s: groesste Ueberschneidung %.3f mm%s' % (n, worst, '' if where is None else ' bei %s' % (where,)))
        print('  Horn/%s: %.3f mm3' % (n, trimesh.boolean.intersection([H, m], engine='manifold').volume))
    from shapely.geometry import MultiPoint
    pts = MultiPoint([tuple(p) for p in g if -30.0 <= p[1] < 10.0]).buffer(0.13, quad_segs=2)
    bore = rpoly(BORE, R_BORE)
    print('Servo (ohne Laschen) passt durch Bohrung: %s, Luft %.2f mm' % (bore.contains(pts), bore.exterior.distance(pts)))
    lug = MultiPoint([tuple(p) for p in g if p[1] >= 10.0 or p[1] < -30.0]).buffer(0.13, quad_segs=2)
    print('Laschen passen durch Bohrung: %s, Luft %.2f mm' % (bore.contains(lug), bore.exterior.distance(lug)))

if __name__ == '__main__':
    H, P = tm(housing(), 'h9'), tm(plug(), 'p9')
    A = adapter()
    H.export(os.path.join(HERE, 'EPF9_Gehaeuse.stl'))
    P.export(os.path.join(HERE, 'EPF9_Boden.stl'))
    A.export(os.path.join(HERE, 'EPF9_Kopfadapter.stl'))
    T = trimesh.boolean.intersection([H, trimesh.creation.box(bounds=[[-40, -50, Z_SKIRT - 1], [40, 40, Z_TR + 1.6]])],
                                     engine='manifold')
    T.export(os.path.join(HERE, 'EPF9_Probe_Glockenrand.stl'))
    for n, m in (('EPF9_Gehaeuse', H), ('EPF9_Boden', P), ('EPF9_Kopfadapter', A), ('EPF9_Probe_Glockenrand', T)):
        check(n, m)
    print('Aussen x %.2f..%.2f (%.1f)  y %.2f..%.2f (%.1f)  z %.1f..%.1f (Kamin), Adapter bis %.1f' %
          (ox0, ox1, ox1 - ox0, oy0, oy1, oy1 - oy0, Z_SKIRT, CHIM_Z, AD_TOP))
    gp = perim(off(BORE, GLAND), R_BORE - GLAND)
    d = gp / np.pi
    print('Nutgrund-Umfang %.1f mm (Oe %.1f) -> O-Ring 53 x 2 Dehnung %.1f %%' % (gp, d, (gp / (53 * np.pi) - 1) * 100))
    print('Wand Glocke: y %.2f, +x %.2f, -x %.2f' % (BY0 - oy0, ox1 - BX1, BX0 - ox0))
    zk = CHIM_Z + 0.5
    print('Adapter: Wand um Hornschrauben-Senkung unten %.2f mm; Horn 0,4 hoeher -> Schirmrand %.1f ueber Dach' %
          (HUB_R + max(0, HORN_TOP + v1.CLAMP - zk) - 10.0, AD_RIM_Z + 0.4 - ROOF))
    print('Befestigung z %.1f / %.1f (Rand %.2f), Bohrung ab %.1f' %
          (MOUNT_Z - 15, MOUNT_Z + 15, MOUNT_Z - 15 - v1.INSERT_D / 2, Z_TR - A_BORE))
    servo_check((('Gehaeuse', H), ('Stopfen', P)))
    print('Ueberschneidung Gehaeuse/Stopfen: %.3f mm3' %
          trimesh.boolean.intersection([H, P], engine='manifold').volume)
