# EPF9 Kopf V2 (Rueckfallloesung, falls die Druckknopf-Raste zu viel Spiel hat): feste Verbindung, moeglichst flach.
#   EPF9_V2_Wellenscheibe.stl: Scheibe Oe20,6 im Kamin direkt auf der Welle (Innenverzahnung der EPF2-Notscheibe),
#     M3 x 8 in die Welle, 4 Kernloecher M3 (Oe2,6) auf r 7.
#   EPF9_V2_Kopfadapter.stl: Template-Cover-Oberseite, Nabe Oe20,6 reicht in den Kamin bis auf die Scheibe,
#     Platte direkt darueber (kein Kegel), 4x M3 x 10 von oben (Senkungen) in die Scheibe.
#   Ausrichtung nur ueber die Verzahnung (Scheibe umstecken, 14,4-Grad-Schritte) + Pose-Heading.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF9_KopfV2.py

from build123d import *
import trimesh, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GEH = os.path.join(HERE, '..', 'Gehaeuse')          # Gehaeuse-Skript und -STL
sys.path.insert(0, GEH)
import EPF9_Gehaeuse as e9
from EPF9_Gehaeuse import v1, cyl, tm, check

SPL_PTS  = np.loadtxt(os.path.join(HERE, '..', 'Wellenverzahnung25_Profil.csv'), delimiter=',')
SPL_ROOT = float(np.hypot(*SPL_PTS.T).max())
SPL_Z0, SPL_Z1 = 2.8, 6.8          # 0,2 ueber dem Bund, bis 0,2 ueber die Welle (Welle bis 6,6)
DISC_R   = 10.3                    # Kamin innen 10,8 -> 0,5 Luft
DISC_TOP = 8.0                     # Boden ueber der Welle 6,8..8,0 (1,2 dick, Notscheibe 1,0)
HOLE_R, HOLE_D = 7.0, 2.6          # 4 Kernloecher M3 (wie Stopfen), 0/90/180/270 Grad
PLATE_Z0 = e9.CABLE_Z + 4.6        # 10,6: Platte 2,0 ueber dem Kamin, 4,6 ueber dem Kabelroehrchen
AD_TOP   = PLATE_Z0 + v1.AD_PLATE  # 24,1
CLAMP    = 6.0                     # Klemmlaenge -> M3 x 10 (4 mm im Kernloch)

def spline_hole(z0, z1):
    h = Pos(0, 0, z0) * extrude(Polygon(*[tuple(p) for p in SPL_PTS], align=None), z1 - z0)
    h += Pos(0, 0, z0 - 0.01) * Cone(SPL_ROOT + 0.4, SPL_ROOT, 0.41, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h

def disc():
    d = cyl(0, 0, DISC_R, SPL_Z0, DISC_TOP)
    d -= spline_hole(SPL_Z0, SPL_Z1)
    d -= cyl(0, 0, 1.7, SPL_Z1 - 0.01, DISC_TOP + 1)
    for a in (0, 90, 180, 270):
        d -= cyl(HOLE_R * np.cos(np.radians(a)), HOLE_R * np.sin(np.radians(a)), HOLE_D / 2, SPL_Z0 + 0.6, DISC_TOP + 1)
    return d

def adapter():
    # EPF3-Adapter mit EPF9-V2-Hoehen: Nabe von der Scheibe bis 1 mm unter die Platte, dann 1 mm Kegel 45 Grad
    for k_, v in dict(HORN_TOP=DISC_TOP, CHIM_Z=PLATE_Z0 - 1.5, AD_TOP=AD_TOP, HUB_R=DISC_R,
                      CLAMP=CLAMP, AD_RIM_Z=e9.AD_RIM_Z).items():
        setattr(v1, k_, v)
    return v1.adapter()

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
          (DISC_TOP + CLAMP, CLAMP, 10 - CLAMP, DISC_TOP - SPL_Z0 - 0.6))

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
