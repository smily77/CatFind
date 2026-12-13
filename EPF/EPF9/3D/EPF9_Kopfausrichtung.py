# EPF9: Wellenscheibe + Kopfadapter mit seitlicher Klemmung (Kopf im Feld drehbar).
# Konzept: ../Konzept_Kopfausrichtung.md (Fassung 2). Ersetzt Alu-Horn und EPF9_Kopfadapter.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Kopfausrichtung.py
#
# Welt wie EPF9_Gehaeuse.py: Achse (0,0), z 0 = Servo-Oberseite, Dach z 0..1,5, Kamin r 10,8..12,2 bis 8,6.
# DS-H008-Welle (STEP, vereinfacht ohne Zaehne): Oe5,92, 25 Zaehne, z 2,6..6,6 (Bund r 5 bis 2,6),
# Gewindeloch M3 in der Welle.
#
# Wellenscheibe: Innenverzahnung 25 Zaehne auf der Welle, M3 x 8 von oben in die Welle (Kopf in der
#   Scheibe versenkt), Zylinder Oe20,6 im Kamin bis z 16,0 (= Auflage des Kopfes).
# Kopf: Bohrung Oe20,9 um die Scheibe, Platte liegt auf der Scheibe auf. Seitlich (+x) eine Madenschraube
#   M3 x 8 (Gewindeeinsatz M3 waagrecht) drueckt die Scheibe gegen die Gegenseite der Bohrung.
#   Bedienung: Inbus 1,5 durch ein Loch in der rechten Kopfwand (+x), keine Loecher mehr oben im Kopf.
# Probe: 3 kleine Naben mit verschieden engen Innenverzahnungen (1/2/3 Kerben = eng/mittel/weit).

from build123d import *
import trimesh, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import EPF9_Gehaeuse as e9
from EPF9_Gehaeuse import v1, rr, cyl, tm, check

# ---------------------------------------------------------------- Parameter
SPL_N      = 25
SPL_ROOT   = 3.10     # Zahngrund der Innenverzahnung (Welle aussen r 2,96)
SPL_TIPS   = (2.80, 2.86, 2.92)   # Zahnspitzen innen: Probe eng / mittel / weit
SPL_TIP    = SPL_TIPS[1]          # fuer die Scheibe (nach der Probe anpassen)
SPL_Z0, SPL_Z1 = 2.8, 6.8         # Scheibe unten 0,2 ueber dem Bund, Verzahnung bis 0,2 ueber die Welle
FLOOR_Z1   = 9.0                  # Boden ueber der Welle (2,2 dick), Loch Oe3,4
CB_R       = 3.2                  # Senkung Schraubenkopf (M3 Zylinderkopf Oe5,5) + Inbus
DISC_R     = 10.3                 # Kamin innen 10,8 -> 0,5 Luft
DISC_TOP   = 16.0
BORE_R     = DISC_R + 0.15        # Bohrung im Kopf
RING_RO    = 12.5                 # Ring um die Bohrung
RING_Z0    = e9.CHIM_Z + 1.0      # 9,6: 1 mm ueber dem Kamin
AD_TOP     = DISC_TOP + v1.AD_PLATE   # Platte liegt auf der Scheibe
SET_Z      = (RING_Z0 + DISC_TOP) / 2  # Hoehe Madenschraube
BOSS_X1, BOSS_W = 17.0, 7.0      # Nocken fuer den Einsatz (+x)
INS_D, INS_L = 4.1, 4.6
ACCESS_R   = 3.0                  # Loch in der Kopfwand (Inbus, Einsatz einpressen)

def spline_profile(r_tip, r_root=SPL_ROOT, n=SPL_N):
    pts = []
    for k in range(n):
        a = 2 * np.pi * k / n
        pts.append((r_tip * np.cos(a), r_tip * np.sin(a)))
        b = a + np.pi / n
        pts.append((r_root * np.cos(b), r_root * np.sin(b)))
    return Polygon(*pts, align=None)

def spline_hole(r_tip, z0, z1):
    h = Pos(0, 0, z0) * extrude(spline_profile(r_tip), z1 - z0)
    # Einfuehrfase 0,4 unten (gegen Elefantenfuss)
    h += Pos(0, 0, z0 - 0.01) * Cone(SPL_ROOT + 0.4, SPL_ROOT, 0.41, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h

# ---------------------------------------------------------------- Wellenscheibe
def disc():
    d = cyl(0, 0, DISC_R, SPL_Z0, DISC_TOP)
    d -= spline_hole(SPL_TIP, SPL_Z0, SPL_Z1)
    d -= cyl(0, 0, 1.7, SPL_Z1 - 0.01, FLOOR_Z1 + 0.01)
    d -= cyl(0, 0, CB_R, FLOOR_Z1, DISC_TOP + 1)
    # Fase oben aussen 0,5 (Kopf schiebt sich leichter drueber)
    d -= Pos(0, 0, DISC_TOP - 0.5) * (Cylinder(DISC_R + 1, 1, align=(Align.CENTER, Align.CENTER, Align.MIN)) -
                                      Cone(DISC_R, DISC_R - 0.5, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return d

def probe():
    p = None
    for i, t in enumerate(SPL_TIPS):
        x = (i - 1) * 15.0
        h = cyl(x, 0, 6.0, 0, 6.0) - (Pos(x, 0, 0) * spline_hole(t, 0, 4.0)) - cyl(x, 0, 1.7, 3.99, 6.01)
        for k in range(i + 1):   # Kerben am Rand: 1 = eng, 2 = mittel, 3 = weit
            h -= Pos(x + 6.0, (k - i / 2) * 2.0, 3.0) * Box(1.6, 0.8, 7)
        p = h if p is None else p + h
    return p

# ---------------------------------------------------------------- Kopfadapter
def adapter_body():
    ax, ay = v1.AX_T
    zc = lambda zw: AD_TOP - zw
    fx0, fx1, fy0, fy1 = v1.FOOT
    b = rr(fx0, fx1, fy0, fy1, 2.0, 3.5 - 0.01, v1.AD_PLATE)               # Platte unter der Haut
    b += rr(-16.0, 24.0, fy0 + 1.0, fy1 - 2.0, 0, 1.9, 3.6)                # Haut innen auffuellen
    b += rr(fx0, fx1, fy0, fy1, 2.0, v1.AD_PLATE - 0.01, zc(e9.AD_RIM_Z)) \
       - rr(fx0 + v1.RIM_W, fx1 - v1.RIM_W, fy0 + v1.RIM_W, fy1 - v1.RIM_W, 0.6, v1.AD_PLATE, zc(e9.AD_RIM_Z) + 1)
    # Ring um die Scheibe + Nocken fuer den Einsatz (+x)
    b += cyl(ax, ay, RING_RO, v1.AD_PLATE - 0.01, zc(RING_Z0))
    b += rr(ax + RING_RO - 1.0, ax + BOSS_X1, ay - BOSS_W / 2, ay + BOSS_W / 2, 0, v1.AD_PLATE - 0.01, zc(RING_Z0))
    b -= cyl(ax, ay, BORE_R, v1.AD_PLATE, zc(RING_Z0) + 1)
    # Einfuehrfase der Bohrung
    b -= Pos(ax, ay, zc(RING_Z0) - 0.8) * Cone(BORE_R, BORE_R + 0.8, 0.81, align=(Align.CENTER, Align.CENTER, Align.MIN))
    sx0, sx1, sy0, sy1 = v1.SLOT
    b -= v1.stadium(sx0 - 1, sx1 + 1, sy0 - 1, sy1 + 1, 1.0, v1.AD_PLATE + 0.01)  # Loetraum unter dem Pogo
    # Gewindeeinsatz waagrecht (von aussen), Durchgang zur Scheibe
    pl = Plane(origin=(ax + BOSS_X1 + 0.01, ay, zc(SET_Z)), z_dir=(-1, 0, 0))
    b -= Solid.make_cylinder(INS_D / 2, INS_L + 0.01, pl)
    b -= Solid.make_cylinder(1.7, BOSS_X1 - BORE_R + 0.5, pl)
    return b

def adapter():
    cover = trimesh.load(v1.TEMPLATE)
    clip = trimesh.creation.box(bounds=[[-40, -10, -1], [50, 80, 3.5]])
    skin = trimesh.boolean.intersection([cover, clip], engine='manifold')
    m = trimesh.boolean.union([skin, tm(adapter_body(), 'adbody9')], engine='manifold')
    ax, ay = v1.AX_T
    fx0, fx1, fy0, fy1 = v1.FOOT
    def bore(p, d):
        p, d = Vector(*p), Vector(*d)
        out = None
        for dia, l0, l1 in ((v1.HOLE_D1, -1.0, v1.HOLE_L1), (v1.HOLE_D2, v1.HOLE_L1 - 0.01, v1.HOLE_L2)):
            c = Solid.make_cylinder(dia / 2, l1 - l0, Plane(origin=p + d * l0, z_dir=d))
            out = c if out is None else out + c
        return out
    holes = None
    for y, z in v1.SIDE_HOLES:
        h = bore((fx0, y, z), (1, 0, 0)) + bore((fx1, y, z), (-1, 0, 0))
        holes = h if holes is None else holes + h
    for x, z in v1.FRONT_HOLES:
        holes += bore((x, fy1, z), (0, -1, 0))
    # Zugang Madenschraube durch die rechte Kopfwand (+x)
    holes += Solid.make_cylinder(ACCESS_R, 6, Plane(origin=(fx1 + 1, ay, AD_TOP - SET_Z), z_dir=(-1, 0, 0)))
    return trimesh.boolean.difference([m, tm(holes, 'adholes9')], engine='manifold')

def to_world(m):
    ax, ay = v1.AX_T
    w = m.copy()
    w.apply_transform(np.array([[1, 0, 0, -ax], [0, 1, 0, -ay], [0, 0, -1, AD_TOP], [0, 0, 0, 1]]))
    return w

if __name__ == '__main__':
    D, P, A = tm(disc(), 'disc9'), tm(probe(), 'probe9'), adapter()
    D.export(os.path.join(HERE, 'EPF9_Wellenscheibe.stl'))
    P.export(os.path.join(HERE, 'EPF9_Probe_Wellennabe.stl'))
    A.export(os.path.join(HERE, 'EPF9_Kopfadapter_Klemmung.stl'))
    for n, m in (('EPF9_Wellenscheibe', D), ('EPF9_Probe_Wellennabe', P), ('EPF9_Kopfadapter_Klemmung', A)):
        check(n, m)
    W = to_world(A)
    H = trimesh.load(os.path.join(HERE, 'EPF9_Gehaeuse.stl'))
    shaft = tm(cyl(0, 0, 2.96, 0, 6.6) + cyl(0, 0, 5.0, 0, 2.6) + cyl(0, 0, 7.5, 0, 1.5), 'shaft9')
    for a, b, na in ((W, H, 'Kopf/Gehaeuse'), (D, H, 'Scheibe/Gehaeuse'), (W, D, 'Kopf/Scheibe'),
                     (D, shaft, 'Scheibe/Welle (Soll: nur Zahnspitzen)')):
        print('Ueberschneidung %s: %.3f mm3' % (na, trimesh.boolean.intersection([a, b], engine='manifold').volume))
    print('Kopf Welt z %.2f..%.2f, Ring unten %.1f (Kamin %.1f), Schirmrand unten %.1f (Dach %.1f)' %
          (W.bounds[0][2], W.bounds[1][2], RING_Z0, e9.CHIM_Z, e9.AD_RIM_Z, e9.ROOF))
    print('Gesamthoehe %.1f (bisher %.1f)' % (AD_TOP - e9.Z_SKIRT, e9.AD_TOP - e9.Z_SKIRT))
    print('Madenschraube z %.1f, Einsatz x %.1f..%.1f, Scheibe bei x %.1f -> M3 x 8 ragt %.1f ueber den Nocken'
          % (SET_Z, BOSS_X1 - INS_L, BOSS_X1, DISC_R, DISC_R + 8 - BOSS_X1))
    print('Kabelraum: Roehrchen bis %.1f, Ring ab %.1f; Platte unten %.1f' % (e9.CABLE_Z, RING_Z0, DISC_TOP))
    print('Zentralschraube: Boden %.1f..%.1f, M3 x 8 -> %.1f in der Welle (ab z %.1f)' %
          (SPL_Z1, FLOOR_Z1, 8 - (FLOOR_Z1 - 6.6), 6.6))
