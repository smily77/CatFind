# EPF2 Drehturm (Feetech ST3215): Gehaeuse (Glocke), Boden (Stopfen) und Kopfadapter als STL.
# Gleiches Prinzip wie EPF3 Variante 2 Rev. c (../../EPF3/3D/EPF3_V2_Gehaeuse.py), nur auf das ST3215.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF2_Gehaeuse.py
# Optional ST3215_DIR = Ordner mit w0..w7.stl (Waveshare-STEP ST3215-3D.zip in Weltkoordinaten)
# fuer die Kollisionspruefung.
#
# Koordinaten (Welt, mm): Servoachse = (0,0), z = 0 = Oberseite Servogehaeuse am Hornende.
# ST3215 (Waveshare-STEP): x +/-12,36, y -35,11..+10,11 (Achse 10,11 vom Ende).
#  Oben:  Hornende flach z 0; ab r 10,8 um die Achse (bzw. y < -9,5) Erhoehung bis z 2,6.
#         Horn Oe19,2: Nabe Oe10,6 z 0,2..2,2, Scheibe z 2,2..4,7, 4 Loecher r 7.
#  Unten: Hornende z -29,0, Ring um den Zapfen z -29,2 (r 3..4,5), Zapfen Oe6 bis z -33,1,
#         Steckerbuchsen y -12,5..-17,5 (eingesenkt z -27,5), Erhoehung y -20,5..-29,5 bis z -32,4,
#         uebriges fernes Ende z -30,5. Stecker samt Kabel stehen nicht unter z -32,4 vor und
#         werden seitlich (+x) in den Elektronikschacht gefuehrt.
#
# Unterschiede zu EPF3:
#  - Dach gestuft: auf dem Hornende liegt das Servo am Dach (z 0..1,5) an; darueber ein Napf
#    (r 10,0) fuer Horn und Adapter-Nabe. Ueber der Erhoehung und dem Schacht ist der Innenraum
#    bis z 2,9 hoch, die Dachoberseite ist ueberall z 4,4. Kamin steht auf dem Dach bis z 10,9.
#  - Stopfen mit Sockel um den Zapfen (4 Andruecknoppen, kein Federring), sonst 0,3 unter der Erhoehung.
#    Zwischen Servo und Stopfen bleibt Platz fuer Stecker und Kabel (Buchsen z -27,5, Stopfen -32,7).
#  - Kopfadapter wie EPF3 (Template-Cover), Nabe Oe19,2 statt 20, um 2,9 mm hoeher (AD_TOP 28,4),
#    damit Schirmrand, Kamin und Kabelroehrchen zum Dach dieselben Abstaende haben.

from build123d import *
import trimesh, numpy as np, os, sys
from shapely.geometry import Polygon, Point, box as sbox

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'EPF3', '3D'))
import EPF3_Gehaeuse as v1
from EPF3_Gehaeuse import rr, cyl, tm, check

# ---------------------------------------------------------------- Parameter
CLR       = 0.2
T_WALL    = 2.4
T_WALL_MX = 6.7     # Wand -x (Befestigung, Einsaetze 5,5 tief)
SX, SY0, SY1 = 12.36, -35.11, 10.11                     # Servo
SHAFT     = 16.3    # Elektronikschacht +x (Buchse L712AS, Stamp, DC-DC) wie EPF3
cx0, cx1  = -SX - CLR, SX + CLR + SHAFT
cy0, cy1  = SY0 - CLR, SY1 + CLR
R_IN      = 0.6
A_BORE, R_BORE = 0.90, 4.5                              # Bohrung unten groesser als die Tasche
BX0, BX1, BY0, BY1 = cx0 - A_BORE, cx1, cy0 - A_BORE, cy1 + A_BORE
ox0, ox1  = cx0 - T_WALL_MX, BX1 + T_WALL
oy0, oy1  = BY0 - T_WALL, BY1 + T_WALL
R_OUT     = 2.0
# oben
Z_HI      = 2.9     # Innenraum ueber Erhoehung (2,6) und Schacht
ROOF_TOP  = 4.4     # Dachoberseite (1,5 ueber Z_HI)
FLOOR_TOP = 1.5     # Napfboden auf dem Hornende (Horn-Scheibe ab 2,2 -> 0,7 Luft)
HI_Y, HI_R = -5.0, 10.6                                 # Erhoehung: y < -5 (Rand ab -5,5) und r > 10,6 + z/3,9
                                                        # (Flanke ST3215: r 10,8 bei z 0, 4:1 steil)
WELL_R    = 10.0    # Napf/Kamin innen (Horn r 9,6, Nabe r 9,6 -> 0,4 Luft)
HUB_HOLE  = 5.8     # Loch fuer die Hornnabe Oe10,6
CHIM_RO, CHIM_Z = 11.4, 10.9
CABLE_C, CABLE_R, CABLE_TO, CABLE_Z = (17.5, -4.0), 2.25, 3.45, 8.9
JACK_X    = (SX + CLR + cx1) / 2
JACK_Z    = Z_HI - 0.7 - v1.JACK_FLANGE_R
MOUNT_Y, MOUNT_Z, MOUNT_A = (oy0 + oy1) / 2, -15.0, 30.0   # Befestigung -x: Quadrat 30, Einsaetze M3
# unten (Offsets wie EPF3 V2 Rev. c)
Z_TR      = -32.4   # Unterkante Servotasche = tiefster Servopunkt ausser Zapfen (Erhoehung)
Z_PT      = Z_TR - 0.3                                  # Stopfen oben
G_TOP     = Z_PT - 1.3
GLAND, G_W = 2.05, 2.7                                  # O-Ring 50 x 2 radial (Nut wie EPF3 Rev. b)
Z_SCR     = G_TOP - 5.6
Z_PB      = G_TOP - 8.6
Z_SKIRT   = G_TOP - 10.0
PLUG_CLR, CH_PLUG = 0.15, 1.0
# Sockel um den Zapfen, kein Federring: 4 Andruecknoppen auf dem Sockel druecken mit 0,15 Uebermass
# gegen den flachen Boden am Hornende (z -29,0, r 6,5); Ring um den Zapfen (r 4,5, z -29,2) und
# Zapfen (Oe6 bis -33,1) liegen frei in einer Tasche.
BOSS_R, BOSS_TOP = 8.5, -29.3
PIN_R, PIN_Z = 4.8, -33.1 - 0.5
BUMPS     = [(6.5 * np.cos(a), 6.5 * np.sin(a)) for a in np.radians([45, 135, 225, 315])]
BUMP_TOP, BUMP_R0, BUMP_R1 = -29.0 + 0.15, 1.5, 0.6
# Schrauben: 4x M3 x 8 Senkkopf waagrecht, Kernloch Oe2,6 im Stopfen (Rev. c)
XM, YM    = (ox0 + ox1) / 2, (oy0 + oy1) / 2
SCREWS    = [((ox1, YM), (-1, 0)), ((ox0, YM), (1, 0)), ((XM, oy0), (0, 1)), ((XM, oy1), (0, -1))]
SCR_D, INS_L, INS_D = 2.6, 6.5, 4.1
PULL      = [(JACK_X, YM - 12.0), (JACK_X, YM + 12.0), (XM, YM)]   # Einsaetze M3 unten, blind 5
# Kopfadapter (Funktionen aus EPF3, Hoehen hier)
HORN_TOP  = 4.7
AD_RIM_Z  = ROOF_TOP + 2.5
AD_TOP    = CHIM_Z + 0.5 + 3.5 + v1.AD_PLATE
HUB_R     = 9.6
CLAMP     = 8.0     # Senkung erst im Kegel (Nabe Oe19,2 waere sonst seitlich offen) -> Hornschrauben M3 x 10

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
    p = rr(ox0, ox1, oy0, oy1, R_OUT, Z_SKIRT, ROOF_TOP)
    # Servotasche + Schacht bis z 0, ueber Erhoehung und Schacht bis Z_HI
    p -= rr(cx0, cx1, cy0, cy1, R_IN, Z_TR - A_BORE - 0.01, 0)
    hi = rr(cx0, cx1, cy0, cy1, R_IN, -0.01, Z_HI)
    # Hornende (y > HI_Y) bleibt auf ganzer Breite bis zur +x-Aussenwand auf z 0: der duenne Dachboden
    # liegt so beidseitig auf (Bruecke), statt zum Schacht hin frei auszukragen.
    hi -= rr(cx0 - 1, cx1 + 1, HI_Y, cy1 + 1, 0, -1, Z_HI + 1)
    # Grenze folgt der Flanke der Erhoehung (r 10,8 + z/3,9) mit HI_GAP Luft -> Ring unten 0,6, oben 1,3 dick
    hi -= Pos(0, 0, -0.5) * Cone(HI_R - 0.5 / 3.9, HI_R + (Z_HI + 0.5) / 3.9, Z_HI + 1.0,
                                 align=(Align.CENTER, Align.CENTER, Align.MIN))
    p -= hi
    # Bohrung fuer den Stopfen, 45-Grad-Uebergang, Einfuehrfase
    p -= rr(*BORE, R_BORE, Z_SKIRT - 1, Z_TR - A_BORE)
    p -= chamfer_loft(BORE, R_BORE, A_BORE, Z_TR - A_BORE - 0.001, Z_TR)
    p -= chamfer_loft(off(BORE, -1.0), R_BORE + 1.0, 1.0, Z_SKIRT - 0.001, Z_SKIRT + 1.0)
    # Fuehrungsrippen im Schacht an beiden Enden, Ablage Stamp an der Aussenwand (+y-Ende)
    rx = (SX + CLR, SX + CLR + 1.7)
    p += rr(*rx, cy0, cy0 + 1.6, 0, Z_TR, JACK_Z - v1.JACK_FLANGE_R - 0.5)
    p += rr(*rx, cy1 - 1.6, cy1, 0, Z_TR, Z_HI)
    p += rr(cx1 - 2.0, cx1, cy1 - 0.8 - 24.0, cy1 - 0.8, 0, Z_TR, Z_TR + 1.5)
    # Buchse L712AS in der -y-Wand, innen plan auf 2,0 gesenkt
    wall_y = cy0 - oy0
    p -= Pos(JACK_X, oy0 + wall_y / 2, JACK_Z) * Rot(90, 0, 0) * Cylinder(v1.JACK_HOLE / 2, wall_y + 2)
    p -= Pos(JACK_X, cy0 - (wall_y - v1.JACK_PANEL) / 2 + 0.01, JACK_Z) * Rot(90, 0, 0) * \
         Cylinder(v1.JACK_FLANGE_R, wall_y - v1.JACK_PANEL + 0.02)
    # Befestigung -x
    for dy in (-MOUNT_A / 2, MOUNT_A / 2):
        for dz in (-MOUNT_A / 2, MOUNT_A / 2):
            p -= Pos(ox0 + v1.MOUNT_DEPTH / 2 - 0.01, MOUNT_Y + dy, MOUNT_Z + dz) * Rot(0, 90, 0) * \
                 Cylinder(v1.INSERT_D / 2, v1.MOUNT_DEPTH)
    # Kamin + Napf + Loch fuer die Hornnabe
    p += cyl(0, 0, CHIM_RO, ROOF_TOP - 0.01, CHIM_Z)
    p -= cyl(0, 0, WELL_R, FLOOR_TOP, CHIM_Z + 1)
    p -= cyl(0, 0, HUB_HOLE, -1, FLOOR_TOP + 1)
    # Kabelroehrchen
    p += cyl(*CABLE_C, CABLE_TO, ROOF_TOP - 0.01, CABLE_Z)
    p -= cyl(*CABLE_C, CABLE_R, -1, CABLE_Z + 1)
    # 4 Senkschrauben M3 waagrecht; in der dicken -x-Wand Kopf versenkt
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
    # Sockel um den Zapfen mit Tasche fuer Ring und Zapfen, Andruecknoppen
    s += cyl(0, 0, BOSS_R, Z_PT - 0.01, BOSS_TOP)
    s -= cyl(0, 0, PIN_R, PIN_Z, BOSS_TOP + 1)
    for x, y in BUMPS:
        s += Pos(x, y, BOSS_TOP - 0.01) * Cone(BUMP_R0, BUMP_R1, BUMP_TOP - BOSS_TOP + 0.01,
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
    for k in ('HORN_TOP', 'AD_RIM_Z', 'AD_TOP', 'HUB_R', 'CHIM_Z', 'CLAMP'):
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
    """Je Spalte (x, y) die z-Intervalle, in denen das Netz liegt (Strahl von unten)."""
    o = np.c_[XY, np.full(len(XY), -80.0)]
    loc, idx, _ = m.ray.intersects_location(o, np.tile([0, 0, 1.0], (len(XY), 1)), multiple_hits=True)
    out = [[] for _ in XY]
    for z, i in zip(loc[:, 2], idx): out[i].append(z)
    return [sorted(set(np.round(v, 4))) for v in out]

def servo_check(parts):
    d = os.environ.get('ST3215_DIR')
    if not d: return
    W = {i: trimesh.load(os.path.join(d, 'w%d.stl' % i)) for i in range(8)}
    body = trimesh.util.concatenate([W[i] for i in (0, 1, 2)])
    g = np.mgrid[-12.3:12.31:0.25, -35.05:10.06:0.25].reshape(2, -1).T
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
        v = trimesh.boolean.intersection([W[6], m], engine='manifold').volume
        print('  Horn/%s: %.3f mm3' % (n, v))
    # Servo-Umriss (Spalten) muss durch die Bohrung
    from shapely.geometry import MultiPoint
    pts = MultiPoint([tuple(p) for p in g]).buffer(0.13, quad_segs=2)
    bore = rpoly(BORE, R_BORE)
    print('Servo passt durch Bohrung: min Luft %.2f mm' % (-bore.exterior.distance(pts) if not bore.contains(pts)
                                                          else bore.exterior.distance(pts)))
    # Luft zwischen Servo-Unterseite und Stopfen (Stecker/Kabel), Spalten y -12,5..-17,5
    pc = columns(parts[1][1], g)
    gaps = [z0 - hz[-1] for (x, y), (z0, z1), hz in zip(g, sc, pc) if hz and -17.5 < y < -12.5]
    print('Raum unter den Steckerbuchsen bis Stopfen: %.1f..%.1f mm' % (min(gaps), max(gaps)))

if __name__ == '__main__':
    H, P = tm(housing(), 'h2'), tm(plug(), 'p2')
    A = adapter()
    H.export(os.path.join(HERE, 'EPF2_Gehaeuse.stl'))
    P.export(os.path.join(HERE, 'EPF2_Boden.stl'))
    A.export(os.path.join(HERE, 'EPF2_Kopfadapter.stl'))
    T = trimesh.boolean.intersection([H, trimesh.creation.box(bounds=[[-40, -50, Z_SKIRT - 1], [40, 30, Z_TR + 1.6]])],
                                     engine='manifold')
    T.export(os.path.join(HERE, 'EPF2_Probe_Glockenrand.stl'))
    for n, m in (('EPF2_Gehaeuse', H), ('EPF2_Boden', P), ('EPF2_Kopfadapter', A), ('EPF2_Probe_Glockenrand', T)):
        check(n, m)
    print('Aussen x %.2f..%.2f (%.1f)  y %.2f..%.2f (%.1f)  z %.1f..%.1f (Kamin), Adapter bis %.1f' %
          (ox0, ox1, ox1 - ox0, oy0, oy1, oy1 - oy0, Z_SKIRT, CHIM_Z, AD_TOP))
    gp = perim(off(BORE, GLAND), R_BORE - GLAND)
    print('Nutgrund-Umfang %.1f mm -> O-Ring 50 x 2 (Umfang %.1f) Dehnung %.1f %%' %
          (gp, 50 * np.pi, (gp / (50 * np.pi) - 1) * 100))
    print('Wand Glocke: y %.2f, +x %.2f, -x %.2f; -y oberhalb Z_TR %.2f' % (BY0 - oy0, ox1 - BX1, BX0 - ox0, cy0 - oy0))
    print('Napfwand zur Erhoehung: z 1,5 %.2f mm, z %.1f %.2f mm' % (HI_R + 1.5 / 3.9 - WELL_R, Z_HI, HI_R + Z_HI / 3.9 - WELL_R))
    zk = CHIM_Z + 0.5
    print('Adapter: Wand um Hornschrauben-Senkung unten %.2f mm (Nabe r %.2f bei z %.1f)' %
          (HUB_R + max(0, HORN_TOP + CLAMP - zk) - 10.0, HUB_R + max(0, HORN_TOP + CLAMP - zk), HORN_TOP + CLAMP))
    print('Buchse z %.2f..%.2f, Innenraum bis %.1f; Raum unter Buchse bis Z_TR: %.1f' %
          (JACK_Z - v1.JACK_FLANGE_R, JACK_Z + v1.JACK_FLANGE_R, Z_HI, JACK_Z - v1.JACK_FLANGE_R - Z_TR))
    print('Befestigung z %.1f / %.1f, Bohrung ab %.1f' % (MOUNT_Z - 15, MOUNT_Z + 15, Z_TR - A_BORE))
    servo_check((('Gehaeuse', H), ('Stopfen', P)))
    print('Ueberschneidung Gehaeuse/Stopfen: %.3f mm3' %
          trimesh.boolean.intersection([H, P], engine='manifold').volume)
