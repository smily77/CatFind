# EPF9 Kopf V2 (Rueckfallloesung, falls die Druckknopf-Raste zu viel Spiel hat): feste Verbindung, moeglichst flach.
#   EPF9_V2_Wellenscheibe.stl: aufgebaut wie die EPF2-Notscheibe (TurnbaseServoFix): Unterteil Oe20,6 im Kamin (0,5 Luft), Innenverzahnung der Notscheibe
#     auf der Welle, M3 x 8 in die Welle (Kopf versenkt, Senkung Oe5,8 von oben), darueber Scheibe Oe20,6 x 4,6 mit 4 Kernloechern
#     M3 auf r 7. Die Scheibe liegt 1 mm ueber dem Kamin, das Unterteil hat rundum 0,5 Luft zum Kamin.
#   EPF9_V2_Kopfadapter.stl: Template-Cover-Oberseite, Platte ab z 10,6 mit einer Tasche Oe21,2 unten, in der die
#     Scheibe sitzt (Oberseite der Scheibe an der Taschendecke), 4x M3 x 10 von oben (Senkungen) in die Scheibe.
#   Ausrichtung nur ueber die Verzahnung (Scheibe umstecken, 14,4-Grad-Schritte) + Pose-Heading.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely --with matplotlib --with networkx --with scipy --with rtree EPF9_KopfV2.py

from build123d import *
import trimesh, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GEH = os.path.join(HERE, '..', 'Gehaeuse')          # Gehaeuse-Skript und -STL
sys.path.insert(0, GEH)
import EPF9_Gehaeuse as e9
from EPF9_Gehaeuse import v1, cyl, tm, check

SPL_PTS  = np.loadtxt(os.path.join(HERE, '..', 'Wellenverzahnung25_Profil.csv'), delimiter=',')
SPL_ROOT = float(np.hypot(*SPL_PTS.T).max())
SPL_Z0, SPL_Z1 = 3.0, 6.8          # 0,4 ueber dem Bund (r 5 bis 2,6), bis 0,2 ueber die Welle (Welle bis 6,6)
TUBE_R   = 10.3                    # Unterteil Oe20,6 im Kamin (innen 10,8 -> 0,5 Luft)
FLOOR_Z1 = 8.0                     # Boden ueber der Welle 6,8..8,0, Loch Oe3,4
CB_R     = 2.9                     # Senkung Oe5,8 fuer den Schraubenkopf (wie Notscheibe)
DISC_R   = 10.3                    # Scheibe Oe20,6 = Unterteil (Schraubenkreis r 7 wie Notscheibe)
DISC_Z0  = e9.CHIM_Z + 1.0         # 9,6: 1 mm ueber dem Kamin
DISC_TOP = DISC_Z0 + 4.6           # 14,2
HOLE_R, HOLE_D = 7.0, 2.6          # 4 Kernloecher M3 (wie Stopfen), 0/90/180/270 Grad
PLATE_Z0 = e9.CABLE_Z + 4.6        # 10,6: Platte 2,0 ueber dem Kamin, 4,6 ueber dem Kabelroehrchen
AD_TOP   = PLATE_Z0 + v1.AD_PLATE  # 24,1
POCKET_R = DISC_R + 0.3            # Tasche im Kopf fuer die Scheibe
CLAMP    = 6.0                     # Klemmlaenge -> M3 x 10 (4 mm im Kernloch)

def spline_hole(z0, z1):
    h = Pos(0, 0, z0) * extrude(Polygon(*[tuple(p) for p in SPL_PTS], align=None), z1 - z0)
    h += Pos(0, 0, z0 - 0.01) * Cone(SPL_ROOT + 0.4, SPL_ROOT, 0.41, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h

def disc():
    d = cyl(0, 0, TUBE_R, SPL_Z0, DISC_Z0 + 0.01) + cyl(0, 0, DISC_R, DISC_Z0, DISC_TOP)
    d -= spline_hole(SPL_Z0, SPL_Z1)
    d -= cyl(0, 0, 1.7, SPL_Z1 - 0.01, FLOOR_Z1 + 0.01)
    d -= cyl(0, 0, CB_R, FLOOR_Z1, DISC_TOP + 1)
    for a in (0, 90, 180, 270):
        d -= cyl(HOLE_R * np.cos(np.radians(a)), HOLE_R * np.sin(np.radians(a)), HOLE_D / 2, DISC_Z0 + 0.4, DISC_TOP + 1)
    return d

def to_t(zw):
    return AD_TOP - zw

def adapter_body():
    ax, ay = v1.AX_T
    fx0, fx1, fy0, fy1 = v1.FOOT
    b = v1.rr(fx0, fx1, fy0, fy1, 2.0, 3.5 - 0.01, v1.AD_PLATE)               # Platte unter der Haut
    b += v1.rr(-16.0, 24.0, fy0 + 1.0, fy1 - 2.0, 0, 1.9, 3.6)                # Haut innen auffuellen
    b += v1.rr(fx0, fx1, fy0, fy1, 2.0, v1.AD_PLATE - 0.01, to_t(e9.AD_RIM_Z)) \
       - v1.rr(fx0 + v1.RIM_W, fx1 - v1.RIM_W, fy0 + v1.RIM_W, fy1 - v1.RIM_W, 0.6, v1.AD_PLATE, to_t(e9.AD_RIM_Z) + 1)
    sx0, sx1, sy0, sy1 = v1.SLOT
    b -= v1.stadium(sx0 - 1, sx1 + 1, sy0 - 1, sy1 + 1, 1.0, v1.AD_PLATE + 0.01)  # Loetraum unter dem Pogo
    b -= cyl(ax, ay, POCKET_R, to_t(DISC_TOP), v1.AD_PLATE + 1)               # Tasche fuer die Scheibe
    b -= cyl(ax, ay, 3.25, -1, to_t(DISC_TOP) + 0.01)                         # Zugang Zentralschraube
    for a in (0, 90, 180, 270):
        hx, hy = ax + HOLE_R * np.cos(np.radians(a)), ay + HOLE_R * np.sin(np.radians(a))
        b -= cyl(hx, hy, 1.7, -1, to_t(DISC_TOP) + 0.01)                      # M3 durch
        b -= cyl(hx, hy, v1.SCREW_HEAD_R, -1, to_t(DISC_TOP + CLAMP))         # Senkung
    return b

def adapter():
    cover = trimesh.load(v1.TEMPLATE)
    clip = trimesh.creation.box(bounds=[[-40, -10, -1], [50, 80, 3.5]])
    skin = trimesh.boolean.intersection([cover, clip], engine='manifold')
    m = trimesh.boolean.union([skin, tm(adapter_body(), 'v2body')], engine='manifold')
    ax, ay = v1.AX_T
    fx0, fx1, fy0, fy1 = v1.FOOT
    def bore(p, d):
        p, d = Vector(*p), Vector(*d)
        out = None
        for dia, l0, l1 in ((v1.HOLE_D1, -1.0, v1.HOLE_L1), (v1.HOLE_D2, v1.HOLE_L1 - 0.01, v1.HOLE_L2)):
            c = Solid.make_cylinder(dia / 2, l1 - l0, Plane(origin=p + d * l0, z_dir=d))
            out = c if out is None else out + c
        return out
    holes = cyl(ax, ay, 3.25, -1, v1.AD_PLATE + 0.5)                          # Zugang durch die Haut
    for a in (0, 90, 180, 270):
        hx, hy = ax + HOLE_R * np.cos(np.radians(a)), ay + HOLE_R * np.sin(np.radians(a))
        holes += cyl(hx, hy, v1.SCREW_HEAD_R, -1, to_t(DISC_TOP + CLAMP))
    for y, z in v1.SIDE_HOLES:
        holes += bore((fx0, y, z), (1, 0, 0)) + bore((fx1, y, z), (-1, 0, 0))
    for x, z in v1.FRONT_HOLES:
        holes += bore((x, fy1, z), (0, -1, 0))
    return trimesh.boolean.difference([m, tm(holes, 'v2holes')], engine='manifold')

def to_world(m):
    ax, ay = v1.AX_T
    w = m.copy()
    w.apply_transform(np.array([[1, 0, 0, -ax], [0, 1, 0, -ay], [0, 0, -1, AD_TOP], [0, 0, 0, 1]]))
    return w

if __name__ == '__main__':
    D, A = tm(disc(), 'v2disc'), adapter()
    D.export(os.path.join(HERE, 'EPF9_V2_Wellenscheibe.stl'))
    A.export(os.path.join(HERE, 'EPF9_V2_Kopfadapter.stl'))
    check('EPF9_V2_Wellenscheibe', D); check('EPF9_V2_Kopfadapter', A)
    W = to_world(A)
    H = trimesh.load(os.path.join(GEH, 'EPF9_Gehaeuse.stl'))
    shaft = tm(cyl(0, 0, 2.96, 0, 6.6) + cyl(0, 0, 5.0, 0, 2.6) + cyl(0, 0, 7.5, 0, 1.5), 'v2shaft')
    I = lambda a, b: trimesh.boolean.intersection([a, b], engine='manifold').volume
    rz = lambda m, d: (lambda w: (w.apply_transform(trimesh.transformations.rotation_matrix(np.radians(d), [0, 0, 1])), w)[1])(m.copy())
    print('Ueberschneidung (Soll 0): Kopf/Gehaeuse %.3f, Scheibe/Gehaeuse %.3f, Kopf/Scheibe %.3f' % (I(W, H), I(D, H), I(W, D)))
    print('Kopf dreht mit dem Servo: Kopf um 150 Grad gedreht / Gehaeuse %.3f, um -150 Grad %.3f' % (I(rz(W, 150), H), I(rz(W, -150), H)))
    print('Scheibe/Welle (nur Zahnspitzen) %.3f' % I(D, shaft))
    print('Kopf z %.1f..%.1f, Platte unten %.1f (Kamin %.1f, Kabelroehrchen %.1f)' %
          (W.bounds[0][2], W.bounds[1][2], PLATE_Z0, e9.CHIM_Z, e9.CABLE_Z))
    print('Gesamthoehe %.1f (EPF9 bisher %.1f, Raste 80,9)' % (AD_TOP - e9.Z_SKIRT, e9.AD_TOP - e9.Z_SKIRT))
    print('Schrauben: Senkung endet z %.1f, Klemmlaenge %.1f -> M3 x 10: %.1f im Kernloch (Tiefe %.1f)' %
          (DISC_TOP + CLAMP, CLAMP, 10 - CLAMP, DISC_TOP - DISC_Z0 - 0.4))
    print('Abstaende Scheibe/Gehaeuse: Scheibe %.1f ueber dem Kamin, Rohr r %.1f zum Kamin innen r %.1f, '
          'Rohr unten %.1f ueber dem Bund, Scheibe in der Tasche radial %.1f' %
          (DISC_Z0 - e9.CHIM_Z, TUBE_R, e9.CHIM_RI, SPL_Z0 - 2.6, POCKET_R - DISC_R))

def schnittbild():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    H = trimesh.load(os.path.join(GEH, 'EPF9_Gehaeuse.stl')); D = trimesh.load(os.path.join(HERE, 'EPF9_V2_Wellenscheibe.stl'))
    W = to_world(trimesh.load(os.path.join(HERE, 'EPF9_V2_Kopfadapter.stl')))
    S = tm(cyl(0, 0, 2.96, 0, 6.6) + cyl(0, 0, 5.0, 0, 2.6) + cyl(0, 0, 7.5, 0, 1.5), 'v2s')
    fig, axs = plt.subplots(1, 2, figsize=(15, 6))
    for ax, (n, idx, lab) in zip(axs, (([0, 1, 0], 0, 'Schnitt y=0 (x nach rechts), durch 2 Schrauben'),
                                       ([1, 0, 0], 1, 'Schnitt x=0 (y nach rechts)'))):
        for m, col in ((H, 'k'), (S, 'm'), (D, 'r'), (W, 'g')):
            s = m.section(plane_origin=[0, 0, 0], plane_normal=n)
            if s is None: continue
            for e in [s.vertices[l.points] for l in s.entities]: ax.plot(e[:, idx], e[:, 2], color=col, lw=0.8)
        ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(lab); ax.set_xlim(-32, 32); ax.set_ylim(-6, 27)
    fig.suptitle('EPF9 Kopf V2 (fest, flach): Gehaeuse (schwarz), Welle (magenta), V2-Wellenscheibe (rot), V2-Kopfadapter (gruen)')
    plt.tight_layout(); plt.savefig(os.path.join(HERE, 'EPF9_KopfV2_Schnitt.png'), dpi=75)

if __name__ == '__main__':
    schnittbild()
