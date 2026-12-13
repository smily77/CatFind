# EPF9: Wellenscheibe + Kopfadapter mit Druckknopf-Raste (Kopf im Feld in 15-Grad-Schritten drehbar).
# Konzept: ../Konzept_Kopfausrichtung.md. Ersetzt Alu-Horn und EPF9_Kopfadapter.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_Kopfausrichtung.py
#
# Welt wie EPF9_Gehaeuse.py: Achse (0,0), z 0 = Servo-Oberseite, Dach z 0..1,5, Kamin r 10,8..12,2 bis 8,6.
# DS-H008-Welle (STEP, vereinfacht ohne Zaehne): Oe5,92, 25 Zaehne, z 2,6..6,6 (Bund r 5 bis 2,6), M3-Loch.
#
# Wellenscheibe: Innenverzahnung 25 Zaehne auf der Welle, M3 x 8 von oben in die Welle. Im Kamin Oe20,6,
#   ueber dem Kamin 45-Grad-Kegel auf einen Rastkranz Oe28 mit 24 Taschen (alle 15 Grad). Oberseite z 17,8
#   = Auflage des Kopfes; der Kopf zentriert sich mit einem Zapfen in der Schraubensenkung der Scheibe.
# Schieber (eigenes Teil, flach gedruckt): Rahmen um den Rastkranz, unter der Kopfplatte. Rechts (+x)
#   3 Zaehne in den Taschen, links (-x) der Druckknopf durch die linke Kopfwand. Eine Druckfeder auf einem
#   Fuehrungsstift rechts drueckt den Rahmen nach links -> Zaehne greifen. Knopf druecken: Rahmen 2 mm nach
#   rechts, Zaehne frei, Kopf drehbar. Gefuehrt wird der Rahmen links im Knopfloch, rechts mit dem Stift in
#   einer Bohrung der rechten Kopfwand.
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
CB_R       = 3.2                  # Senkung Schraubenkopf (M3 Zylinderkopf Oe5,5) + Inbus, = Zentrierloch
DISC_R     = 10.3                 # im Kamin (innen 10,8 -> 0,5 Luft)
CONE_Z0    = e9.CHIM_Z + 0.5      # 9,1: Kegel 45 Grad, an der Kamin-Innenkante 1,0 Luft
BAND_R     = 14.0                 # Rastkranz
BAND_Z0    = CONE_Z0 + (BAND_R - DISC_R)   # 12,8
DISC_TOP   = BAND_Z0 + 5.0        # 17,8
N_POCK, POCK_W, POCK_D = 24, 2.6, 1.6      # Taschen: 15 Grad, 2,6 breit, 1,6 tief (bis r 12,4)
POCK_Z     = (DISC_TOP - 4.1, DISC_TOP - 0.7)   # 13,7..17,1
AD_TOP     = DISC_TOP + v1.AD_PLATE
PEG_R, PEG_L = CB_R - 0.15, 3.0   # Zentrierzapfen am Kopf
# Schieber (Welt)
SL_Z       = (DISC_TOP - 3.8, DISC_TOP - 0.2)  # 14,0..17,6 (0,2 unter der Platte)
SL_T       = 3.0                  # Staerke der Rahmenstaebe
STROKE     = 2.0                  # Knopfweg
XR0        = BAND_R + 0.4         # rechter Steg innen (eingerastet) 14,4
XL1        = -(BAND_R + STROKE + 0.8)          # linker Steg innen -16,8 (gedrueckt noch 0,8 Luft)
YS0        = BAND_R + 0.6         # Seitenstaebe innen 14,6
TOOTH_W    = 1.8
TOOTH_Z    = (SL_Z[0], POCK_Z[1] - 0.3)          # 14,0..16,8 (Zahn beginnt auf dem Druckbett)
TEETH      = [(0.0, 12.6), (BAND_R * 0.94 * np.sin(np.radians(15)), 12.5),
              (-BAND_R * 0.94 * np.sin(np.radians(15)), 12.5)]   # (y Mitte, x Spitze)
WALL_IN, WALL_OUT = v1.FOOT[1] - v1.AX_T[0] - v1.RIM_W, v1.FOOT[1] - v1.AX_T[0]   # +x-Wand 23,15..24,75
BTN_W, BTN_OUT = 8.0, 2.0         # Knopf 8 breit, steht eingerastet 2,0 vor
PIN_R = 1.5; PIN_Z = SL_Z[0] + PIN_R  # Fuehrungsstift Oe3 auf z 15,5 (liegt beim Druck auf dem Bett auf)
SPR_R      = 2.3                  # Federtasche Oe4,6 (Feder Da 4)
SPR_IN     = 1.5                  # Federtasche im rechten Steg
PIN_TIP    = WALL_IN + 0.75       # Stiftende eingerastet (Federanlage in der Wand)
BOSS_X0    = 20.0                 # Federnocken an der rechten Wand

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
    h += Pos(0, 0, z0 - 0.01) * Cone(SPL_ROOT + 0.4, SPL_ROOT, 0.41, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h

# ---------------------------------------------------------------- Wellenscheibe
def disc():
    d = cyl(0, 0, DISC_R, SPL_Z0, CONE_Z0 + 0.01)
    d += Pos(0, 0, CONE_Z0) * Cone(DISC_R, BAND_R, BAND_Z0 - CONE_Z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    d += cyl(0, 0, BAND_R, BAND_Z0 - 0.01, DISC_TOP)
    for k in range(N_POCK):
        a = 360.0 * k / N_POCK
        r0 = BAND_R - POCK_D
        d -= Rot(0, 0, a) * Pos((r0 + BAND_R + 1) / 2, 0, (POCK_Z[0] + POCK_Z[1]) / 2) * \
             Box(BAND_R + 1 - r0, POCK_W, POCK_Z[1] - POCK_Z[0])
    d -= spline_hole(SPL_TIP, SPL_Z0, SPL_Z1)
    d -= cyl(0, 0, 1.7, SPL_Z1 - 0.01, FLOOR_Z1 + 0.01)
    d -= cyl(0, 0, CB_R, FLOOR_Z1, DISC_TOP + 1)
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

# ---------------------------------------------------------------- Schieber (Weltlage, eingerastet)
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def slider(shift=0.0):
    z0, z1 = SL_Z
    xr1 = XR0 + SL_T
    xl0 = XL1 - SL_T
    s = box(xl0, xr1, -YS0 - SL_T, YS0 + SL_T, z0, z1) - box(XL1, XR0, -YS0, YS0, z0 - 1, z1 + 1)
    for y, xt in TEETH:
        s += box(xt, XR0 + 0.01, y - TOOTH_W / 2, y + TOOTH_W / 2, *TOOTH_Z)
    # Knopf links durch die Wand
    s += box(-WALL_OUT - BTN_OUT, xl0 + 0.01, -BTN_W / 2, BTN_W / 2, z0, z1)
    # Federtasche + Fuehrungsstift rechts
    s -= Solid.make_cylinder(SPR_R, SPR_IN + 0.01, Plane(origin=(xr1 + 0.01, 0, PIN_Z), z_dir=(-1, 0, 0)))
    s += Solid.make_cylinder(PIN_R, PIN_TIP - (xr1 - SPR_IN) + 0.01, Plane(origin=(xr1 - SPR_IN - 0.01, 0, PIN_Z), z_dir=(1, 0, 0)))
    return Pos(shift, 0, 0) * s

# ---------------------------------------------------------------- Kopfadapter
def to_t(zw):
    return AD_TOP - zw

def adapter_body():
    ax, ay = v1.AX_T
    fx0, fx1, fy0, fy1 = v1.FOOT
    b = rr(fx0, fx1, fy0, fy1, 2.0, 3.5 - 0.01, v1.AD_PLATE)               # Platte unter der Haut
    b += rr(-16.0, 24.0, fy0 + 1.0, fy1 - 2.0, 0, 1.9, 3.6)                # Haut innen auffuellen
    b += rr(fx0, fx1, fy0, fy1, 2.0, v1.AD_PLATE - 0.01, to_t(e9.AD_RIM_Z)) \
       - rr(fx0 + v1.RIM_W, fx1 - v1.RIM_W, fy0 + v1.RIM_W, fy1 - v1.RIM_W, 0.6, v1.AD_PLATE, to_t(e9.AD_RIM_Z) + 1)
    sx0, sx1, sy0, sy1 = v1.SLOT
    b -= v1.stadium(sx0 - 1, sx1 + 1, sy0 - 1, sy1 + 1, 1.0, v1.AD_PLATE + 0.01)  # Loetraum unter dem Pogo
    # Zentrierzapfen
    b += cyl(ax, ay, PEG_R, v1.AD_PLATE - 0.01, v1.AD_PLATE + PEG_L)
    # Federnocken an der rechten Wand (+x), Federtasche + Stiftbohrung durch die Wand
    b += rr(ax + BOSS_X0, ax + WALL_IN + 0.01, ay - 4.0, ay + 4.0, 0, v1.AD_PLATE - 0.01, to_t(SL_Z[0] - 1.0))
    pl = Plane(origin=(ax + BOSS_X0 - 0.01, ay, to_t(PIN_Z)), z_dir=(1, 0, 0))
    b -= Solid.make_cylinder(SPR_R, PIN_TIP - BOSS_X0 + 0.01, pl)
    b -= Solid.make_cylinder(PIN_R + 0.2, WALL_OUT - BOSS_X0 + 1, pl)
    # Knopfloch in der linken Wand (-x)
    zb0, zb1 = SL_Z[0] - 0.2, SL_Z[1] + 0.2
    b -= rr(ax - WALL_OUT - 1, ax - WALL_IN + 0.5, ay - BTN_W / 2 - 0.25, ay + BTN_W / 2 + 0.25, 0, to_t(zb1), to_t(zb0))
    return b

def adapter():
    cover = trimesh.load(v1.TEMPLATE)
    clip = trimesh.creation.box(bounds=[[-40, -10, -1], [50, 80, 3.5]])
    skin = trimesh.boolean.intersection([cover, clip], engine='manifold')
    m = trimesh.boolean.union([skin, tm(adapter_body(), 'adbody9')], engine='manifold')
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
    return trimesh.boolean.difference([m, tm(holes, 'adholes9')], engine='manifold')

def to_world(m):
    ax, ay = v1.AX_T
    w = m.copy()
    w.apply_transform(np.array([[1, 0, 0, -ax], [0, 1, 0, -ay], [0, 0, -1, AD_TOP], [0, 0, 0, 1]]))
    return w

def rotz(m, deg):
    w = m.copy(); w.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), [0, 0, 1])); return w

def inter(a, b):
    return trimesh.boolean.intersection([a, b], engine='manifold').volume

if __name__ == '__main__':
    D, P, A = tm(disc(), 'disc9'), tm(probe(), 'probe9'), adapter()
    S0, S1, S2 = tm(slider(), 'sl0'), tm(slider(STROKE), 'sl1'), tm(slider(3.6), 'sl2')
    D.export(os.path.join(HERE, 'EPF9_Wellenscheibe.stl'))
    P.export(os.path.join(HERE, 'EPF9_Probe_Wellennabe.stl'))
    A.export(os.path.join(HERE, 'EPF9_Kopfadapter_Raste.stl'))
    Sp = S0.copy(); Sp.apply_translation([0, 0, -SL_Z[0]])                 # flach aufs Bett
    Sp.export(os.path.join(HERE, 'EPF9_Rastschieber.stl'))
    for n, m in (('EPF9_Wellenscheibe', D), ('EPF9_Probe_Wellennabe', P), ('EPF9_Kopfadapter_Raste', A),
                 ('EPF9_Rastschieber', Sp)):
        check(n, m)
    W = to_world(A)
    H = trimesh.load(os.path.join(HERE, 'EPF9_Gehaeuse.stl'))
    shaft = tm(cyl(0, 0, 2.96, 0, 6.6) + cyl(0, 0, 5.0, 0, 2.6) + cyl(0, 0, 7.5, 0, 1.5), 'shaft9')
    print('Ueberschneidungen (mm3, Soll 0):')
    for na, a, b in (('Kopf/Gehaeuse', W, H), ('Scheibe/Gehaeuse', D, H), ('Kopf/Scheibe', W, D),
                     ('Schieber eingerastet/Kopf', S0, W), ('Schieber gedrueckt/Kopf', S1, W),
                     ('Schieber eingerastet/Scheibe', S0, D), ('Schieber gedrueckt/Scheibe', S1, D),
                     ('Schieber gedrueckt/Scheibe 7,5 Grad gedreht', S1, rotz(D, 7.5)),
                     ('Schieber eingerastet/Gehaeuse', S0, H)):
        print('  %-44s %.3f' % (na, inter(a, b)))
    print('  Scheibe/Welle (nur Zahnspitzen):            %.3f' % inter(D, shaft))
    print('Montage: Schieber 3,6 nach rechts -> Knopf innerhalb der Wand? Knopfende x %.2f, Wand innen %.2f; '
          'Feder dann %.1f lang' % (-WALL_OUT - BTN_OUT + 3.6, -WALL_IN, PIN_TIP - (XR0 + SL_T - SPR_IN) - 3.6))
    print('Feder eingerastet %.1f, gedrueckt %.1f (Feder Da 4, L0 10, Blocklaenge < 4)' %
          (PIN_TIP - (XR0 + SL_T - SPR_IN), PIN_TIP - (XR0 + SL_T - SPR_IN) - STROKE))
    print('Knopf steht eingerastet %.1f vor, gedrueckt %.1f' % (BTN_OUT, BTN_OUT - STROKE))
    print('Gesamthoehe %.1f (bisher %.1f), Kopf z %.1f..%.1f' % (AD_TOP - e9.Z_SKIRT, e9.AD_TOP - e9.Z_SKIRT,
          W.bounds[0][2], W.bounds[1][2]))
    tau = 2.3 / ((BAND_R - POCK_D / 2) / 1000)
    print('Zahnlast bei 2,3 Nm: %.0f N auf 3 Zaehne %.1f x %.1f -> %.0f MPa Scherung' %
          (tau, TOOTH_W, TOOTH_Z[1] - TOOTH_Z[0], tau / (3 * TOOTH_W * (TOOTH_Z[1] - TOOTH_Z[0]))))
