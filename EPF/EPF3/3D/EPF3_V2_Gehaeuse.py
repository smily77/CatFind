# EPF3 Variante 2 "Glocke + Stopfen": Gehaeuse und Boden (Stopfen) als STL.
# Kopfadapter, Kamin, Buchse, Schacht und Befestigung -x wie Rev. 3 (EPF3_Gehaeuse.py).
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF3_V2_Gehaeuse.py
#
# Prinzip:
#  - Das Gehaeuse ist eine Glocke: die Wand geht 1,4 mm unter den Boden hinunter, das
#    Regenwasser tropft an der Gehaeusekante ab und laeuft nie ueber eine Fuge.
#  - Der Boden ist ein Stopfen, der von unten in die Glocke geschoben wird. Gedichtet wird
#    RADIAL mit einem geschlossenen O-Ring 44 x 2 am Stopfenumfang: die Pressung ergibt sich
#    allein aus Bohrung und Nut, nicht aus Schraubenkraft. Die Dichtung traegt nichts.
#  - 4 Senkschrauben M3 waagrecht durch die Glockenwand UNTER dem O-Ring in Einsaetze im
#    Stopfen: ausserhalb der Dichtung, halten den Stopfen und stuetzen die Wand in der Mitte.
#  - Servo: liegt oben flach am Dach (fester Anschlag) und in der Tasche wie bisher. Von unten
#    drueckt ein O-Ring 8 x 2 als Feder auf den Absatz um den Zapfen (direkt unter der Achse).
#    Toleranzen von Servo und Druck nimmt dieser Federring auf, nicht die Dichtung.
#  - Keine Ecksaeulen mehr: Grundflaeche 46,0 x 47,1 statt 59,0 x 58,4 mm.

from build123d import *
import trimesh, numpy as np, os
from shapely.geometry import Polygon, box as sbox
import EPF3_Gehaeuse as v1
from EPF3_Gehaeuse import rr, cyl, tm, HERE

# ---------------------------------------------------------------- Parameter
CLR       = v1.CLR
T_WALL    = 2.4
cx0, cx1, cy0, cy1 = v1.cx0, v1.cx1, v1.cy0, v1.cy1     # Servotasche/Schacht wie Rev. 3 (oberhalb z -40)
A_BORE    = 0.90    # Bohrung unten groesser als die Tasche (-x und beide y-Enden): Servo passt
R_BORE    = 4.5     #   mit seinen R-1,5-Ecken durch die gerundete Bohrung (siehe Pruefung)
BX0, BX1, BY0, BY1 = cx0 - A_BORE, cx1, cy0 - A_BORE, cy1 + A_BORE
ox0, ox1 = v1.ox0, v1.ox1                               # x aussen wie Rev. 3 (-x-Wand 6,7 fuer Befestigung)
oy0, oy1 = BY0 - T_WALL, BY1 + T_WALL
R_OUT     = 2.0
Z_TR      = -40.0   # Unterkante Servotasche = Servo-Unterseite
Z_SKIRT   = -51.6   # Gehaeuse-Unterkante (Tropfkante)
PLUG_CLR  = 0.15    # Luft Stopfen zu Bohrung je Seite
Z_PB, Z_PT = -50.2, -40.3                               # Stopfen unten / oben (0,3 unter dem Servo)
CH_PLUG   = 1.0     # Fase oben am Stopfen
# O-Ring 44 x 2 (radial): Nut 2,7 breit. Rev. b: Nut 0,5 tiefer (Probedruck ging sehr streng),
# Nutgrund jetzt 2,05 unter der Bohrung -> nominal keine Pressung, real kommt sie aus der
# Drucktoleranz (Bohrung druckt kleiner, Stopfen groesser).
GLAND, G_W, G_TOP = 2.05, 2.7, -41.6
# Federring O-Ring 8 x 2 auf dem Absatz um den Zapfen (Servo z -41,5, plane Flaeche r 4,4..5,8)
SPR_Z     = -43.0   # Auflage im Stopfen -> 2,0 auf 1,5 gedrueckt (25 %)
# Senkschrauben M3 x 8 waagrecht, direkt in Kernloecher Oe 3,0 im Stopfen (keine Einsaetze)
Z_SCR     = -47.2
SCREWS    = [((ox1, -10.0), (-1, 0)), ((12.0, oy0), (0, 1)), ((12.0, oy1), (0, -1)),
             ((ox0, -10.0), (1, 0))]       # Rev. c: auch von -x (Wand 5,8 -> Kopf 3,4 versenkt)
SCR_D, INS_L = 2.6, 6.5       # Rev. c: Oe3,0 drehte nach einmal Eindrehen durch
INS_D     = 4.1                                         # Einsatz M3 x 3 x 4,6 (nur Abziehloecher)
PULL      = [(18.0, -22.0), (18.0, 2.0),                # Abziehloecher unten (Einsatz M3, blind)
             ((ox0 + ox1) / 2, (oy0 + oy1) / 2)]       # + Mitte des ganzen Gehaeuses (Rev. c)

def rrect(x0, x1, y0, y1, r, z):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z) * RectangleRounded(x1 - x0, y1 - y0, r)

def off(b, d):
    x0, x1, y0, y1 = b
    return (x0 + d, x1 - d, y0 + d, y1 - d)

BORE = (BX0, BX1, BY0, BY1)

def chamfer_loft(b, r, d, z0, z1):
    """Uebergang: Rechteck b (Radius r) bei z0 auf b um d eingezogen bei z1."""
    return loft([rrect(*b, r, z0), rrect(*off(b, d), r - d, z1)])

# ---------------------------------------------------------------- Gehaeuse (Glocke)
def housing():
    p = rr(ox0, ox1, oy0, oy1, R_OUT, Z_SKIRT, v1.ROOF)
    # Servotasche + Schacht wie Rev. 3, unten Bohrung fuer den Stopfen
    p -= rr(cx0, cx1, cy0, cy1, v1.R_IN, Z_TR - A_BORE - 0.01, 0)
    p -= rr(*BORE, R_BORE, Z_SKIRT - 1, Z_TR - A_BORE)
    p -= chamfer_loft(BORE, R_BORE, A_BORE, Z_TR - A_BORE - 0.001, Z_TR)   # 45 Grad, druckt ohne Stuetzen
    # Einfuehrfase fuer den O-Ring an der Unterkante
    p -= chamfer_loft(off(BORE, -1.0), R_BORE + 1.0, 1.0, Z_SKIRT - 0.001, Z_SKIRT + 1.0)
    # Fuehrungsrippen, Ablage Stamp (wie Rev. 3)
    p += rr(10.1 + CLR, 11.8, cy0, cy0 + 1.6, 0, -40, v1.JACK_Z - v1.JACK_FLANGE_R - 0.5)
    p += rr(10.1 + CLR, 11.8, cy1 - 1.6, cy1, 0, -40, 0)
    p += rr(cx1 - 2.0, cx1, -29.5, -5.5, 0, -40.0, -38.5)
    # Buchse L712AS in der -y-Wand (hier 3,3 dick), innen plan auf 2,0 gesenkt
    wall_y = cy0 - oy0
    p -= Pos(v1.JACK_X, oy0 + wall_y / 2, v1.JACK_Z) * Rot(90, 0, 0) * Cylinder(v1.JACK_HOLE / 2, wall_y + 2)
    p -= Pos(v1.JACK_X, cy0 - (wall_y - v1.JACK_PANEL) / 2 + 0.01, v1.JACK_Z) * Rot(90, 0, 0) * \
         Cylinder(v1.JACK_FLANGE_R, wall_y - v1.JACK_PANEL + 0.02)
    # Befestigung -x (wie Rev. 3)
    for dy in (-v1.MOUNT_A / 2, v1.MOUNT_A / 2):
        for dz in (-v1.MOUNT_A / 2, v1.MOUNT_A / 2):
            p -= Pos(ox0 + v1.MOUNT_DEPTH / 2 - 0.01, v1.MOUNT_Y + dy, v1.MOUNT_Z + dz) * Rot(0, 90, 0) * \
                 Cylinder(v1.INSERT_D / 2, v1.MOUNT_DEPTH)
    # Kamin, Kragen, Kabelroehrchen (wie Rev. 3)
    p += cyl(0, 0, v1.CHIM_RO, v1.ROOF - 0.01, v1.CHIM_Z)
    p -= cyl(0, 0, v1.CHIM_RI, v1.ROOF - 0.01, v1.CHIM_Z + 1)
    p -= cyl(0, 0, 6.9, -1, v1.ROOF + 1)
    p += cyl(*v1.CABLE_C, v1.CABLE_TO, v1.ROOF - 0.01, v1.CABLE_Z)
    p -= cyl(*v1.CABLE_C, v1.CABLE_R, -1, v1.CABLE_Z + 1)
    # 4 Senkschrauben M3 (90 Grad) waagrecht durch die Glockenwand
    for (x, y), (dx, dy) in SCREWS:
        rec = (BX0 - ox0 - T_WALL) if dx > 0 else 0.0      # dicke -x-Wand: Kopf versenkt, M3 x 8 bleibt
        pl = Plane(origin=(x - dx * 0.01, y - dy * 0.01, Z_SCR), z_dir=(dx, dy, 0))
        p -= Solid.make_cylinder(1.7, 8 + rec, pl)
        if rec: p -= Solid.make_cylinder(3.4, rec + 0.01, pl)
        p -= Solid.make_cone(3.25, 1.7, 1.56, Plane(origin=(x + dx * (rec - 0.01), y + dy * (rec - 0.01), Z_SCR), z_dir=(dx, dy, 0)))
    return p

# ---------------------------------------------------------------- Stopfen (Boden)
def plug():
    pb = off(BORE, PLUG_CLR)
    s = rr(*pb, R_BORE - PLUG_CLR, Z_PB, Z_PT - CH_PLUG)
    s += chamfer_loft(pb, R_BORE - PLUG_CLR, CH_PLUG, Z_PT - CH_PLUG - 0.001, Z_PT)
    # Nut O-Ring 44 x 2
    gb = off(BORE, GLAND)
    s -= rr(*off(pb, -1), R_BORE, G_TOP - G_W, G_TOP) - rr(*gb, R_BORE - GLAND, G_TOP - G_W - 1, G_TOP + 1)
    # Tasche Absatz + Zapfen, Auflage Federring
    s -= cyl(0, 0, 6.7, SPR_Z, Z_PT + 1)
    s -= cyl(0, 0, 3.7, -46.4, Z_PT + 1)
    # Kernloecher fuer die Senkschrauben (waagrecht, M3 direkt eingeschraubt)
    for (x, y), (dx, dy) in SCREWS:
        if dx: x = pb[1] if dx < 0 else pb[0]
        else:  y = pb[2] if dy > 0 else pb[3]
        s -= Solid.make_cylinder(SCR_D / 2, INS_L + 1, Plane(origin=(x - dx, y - dy, Z_SCR), z_dir=(dx, dy, 0)))
    # Abziehloecher unten (blind, ausserhalb der Dichtung)
    for x, y in PULL:
        s -= cyl(x, y, INS_D / 2, Z_PB - 1, Z_PB + 5.0)
    return s

# ---------------------------------------------------------------- Pruefungen
def servo_meshes():
    d = os.environ.get('ST3020_DIR')
    if not d: return None
    S = []
    for i in (0, 1, 2, 3, 7):
        m = trimesh.load(os.path.join(d, 'tmp_%d.stl' % i)); m.apply_translation([3.1, -10.13, -59.36]); S.append(m)
    return S

def rpoly(b, r, n=16):
    x0, x1, y0, y1 = b
    return sbox(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=n)

def perim(b, r):
    x0, x1, y0, y1 = b
    return 2 * (x1 - x0 + y1 - y0) - 8 * r + 2 * np.pi * r

if __name__ == '__main__':
    H, P = tm(housing(), 'h2'), tm(plug(), 'p2')
    H.export(os.path.join(HERE, 'EPF3_V2_Gehaeuse.stl'))
    P.export(os.path.join(HERE, 'EPF3_V2_Boden.stl'))
    # Probe-Ring: nur die Glocke unterhalb z -38 (O-Ring-Sitz und Schrauben testen, ~10 min Druck)
    T = trimesh.boolean.intersection([H, trimesh.creation.box(bounds=[[-40, -40, -60], [40, 40, -38]])],
                                     engine='manifold')
    T.export(os.path.join(HERE, 'EPF3_V2_Probe_Glockenrand.stl'))
    for n, m in (('EPF3_V2_Gehaeuse', H), ('EPF3_V2_Boden', P), ('EPF3_V2_Probe_Glockenrand', T)):
        v1.check(n, m)
    print('Aussen x %.2f..%.2f (%.1f)  y %.2f..%.2f (%.1f)  z %.1f..%.1f' %
          (ox0, ox1, ox1 - ox0, oy0, oy1, oy1 - oy0, Z_SKIRT, v1.CHIM_Z))
    # Servo (20,2 x 40,2, Ecken R 1,5) muss durch die Bohrung (0,25 Luft)
    servo = rpoly((-10.1, 10.1, -30.1, 10.1), 1.5)
    print('Servo passt durch Bohrung (0,25 Luft):', rpoly(BORE, R_BORE).buffer(-0.25).contains(servo))
    gp = perim(off(BORE, GLAND), R_BORE - GLAND)
    print('Nutgrund-Umfang %.1f mm -> O-Ring 44x2 (Umfang %.1f) Dehnung %.1f %%, Pressung %.1f %%' %
          (gp, 44 * np.pi, (gp / (44 * np.pi) - 1) * 100, (2 - GLAND) / 2 * 100))
    print('Wand Glocke: y %.2f, +x %.2f, -x %.2f; Wand y oberhalb z -40: %.2f' %
          (BY0 - oy0, ox1 - BX1, BX0 - ox0, cy0 - oy0))
    o = rpoly((ox0, ox1, oy0, oy1), R_OUT)
    print('min Wand Ecken: Tasche %.2f, Bohrung %.2f' %
          (o.exterior.distance(rpoly((cx0, cx1, cy0, cy1), v1.R_IN).exterior),
           o.exterior.distance(rpoly(BORE, R_BORE).exterior)))
    srv = servo_meshes()
    if srv is not None:
        for n, m in (('Gehaeuse', H), ('Boden', P)):
            v = 0.0
            for part in srv:
                try: v += trimesh.boolean.intersection([part, m], engine='manifold').volume
                except ValueError: pass   # Servo-Teil nicht geschlossen
            print('Ueberschneidung Servo/%s: %.3f mm3' % (n, v))
        print('Ueberschneidung Gehaeuse/Boden: %.3f mm3' %
              trimesh.boolean.intersection([H, P], engine='manifold').volume)
