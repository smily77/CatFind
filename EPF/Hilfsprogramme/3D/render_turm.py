# Visualisierung Drehturm (EPF2/EPF3/EPF9): 3D-Schnittansichten + Schnittbilder als PNG.
# Aufruf: uv run --python 3.12 --with fast-simplification --with trimesh --with matplotlib --with shapely --with networkx --with rtree --with scipy \
#   render_turm.py <Ordner mit STLs> <Praefix z.B. EPF9> <Servo-Ordner mit w*.stl> <Servo-Teile z.B. 0,1,2,4,5> <Achse-Adapter z_top>
import sys, os, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

D, PRE, SD, SPARTS, ADTOP = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
L = lambda n: trimesh.load(os.path.join(D, '%s_%s.stl' % (PRE, n)))
H, P, A = L('Gehaeuse'), L('Boden'), L('Kopfadapter')
ax_t = ((-20.75 + 28.75) / 2, (4.32 + 64.0) / 2)
A.apply_transform(np.array([[1, 0, 0, -ax_t[0]], [0, 1, 0, -ax_t[1]], [0, 0, -1, ADTOP], [0, 0, 0, 1]]))
S = trimesh.util.concatenate([trimesh.load(os.path.join(SD, 'w%s.stl' % i)) for i in SPARTS.split(',')])

def cut(m, o, n):
    try: return m.slice_plane(o, n, cap=True)
    except Exception: return m.slice_plane(o, n)

def draw(ax, m, col, alpha=1.0, light=np.array([0.4, -0.6, 0.7])):
    if m is None or len(m.faces) == 0: return
    m = m.copy()
    if len(m.faces) > 60000: m = m.simplify_quadric_decimation(face_count=60000) if hasattr(m, 'simplify_quadric_decimation') else m
    sh = 0.45 + 0.55 * np.clip(m.face_normals @ (light / np.linalg.norm(light)), 0, 1)
    c = np.array(matplotlib.colors.to_rgb(col))
    pc = Poly3DCollection(m.triangles, facecolors=np.c_[sh[:, None] * c, np.full(len(sh), alpha)], linewidths=0)
    ax.add_collection3d(pc)

def view(fn, parts, elev, azim, title, lim):
    fig = plt.figure(figsize=(10, 10)); ax = fig.add_subplot(111, projection='3d')
    for m, c, a in parts: draw(ax, m, c, a)
    (x0, x1), (y0, y1), (z0, z1) = lim
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0)); ax.view_init(elev, azim)
    ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('z'); ax.set_title(title)
    plt.tight_layout(); plt.savefig(os.path.join(D, fn), dpi=90); plt.close()

b = H.bounds; pad = 3
lim = ((b[0][0] - pad, b[1][0] + pad), (b[0][1] - pad, b[1][1] + pad), (b[0][2] - pad, ADTOP + 2))
# 1) Schnitt laengs (Ebene x = 0, Blick von +x): Gehaeuse, Stopfen, Adapter, Servo
Hc, Pc, Ac = cut(H, [0, 0, 0], [-1, 0, 0]), cut(P, [0, 0, 0], [-1, 0, 0]), cut(A, [0, 0, 0], [-1, 0, 0])
view('%s_3D_Laengsschnitt.png' % PRE, [(Hc, '#9aa4ad', 1), (Pc, '#3b7dd8', 1), (Ac, '#4caf50', 1), (S, '#d9534f', 1)],
     15, 10, '%s Laengsschnitt x=0 (grau Gehaeuse, blau Stopfen, gruen Adapter, rot Servo)' % PRE, lim)
# 2) Gehaeuse von unten offen, schraeg (Innenleben: Fuehrungen, Schacht, Buchse)
view('%s_3D_Innen_unten.png' % PRE, [(H, '#9aa4ad', 1)], -55, -60, '%s Gehaeuse von unten (ohne Stopfen)' % PRE, lim)
# 3) Gehaeuse mit Servo, Schnitt quer durch den Schacht (Ebene z = -20 von oben weg)
Hz = cut(H, [0, 0, -20], [0, 0, -1]); Sz = cut(S, [0, 0, -20], [0, 0, -1])
view('%s_3D_Draufsicht_Schnitt.png' % PRE, [(Hz, '#9aa4ad', 1), (P, '#3b7dd8', 1), (Sz, '#d9534f', 1)],
     60, -60, '%s Schnitt z=-20 mit Servo und Stopfen' % PRE, (lim[0], lim[1], (b[0][2] - pad, -20)))
# 4) 2D-Schnittbilder
fig, axs = plt.subplots(1, 3, figsize=(22, 8))
for axx, (o, n, ix, t) in zip(axs, (([0, 0, 0], [1, 0, 0], (1, 2), 'Schnitt x=0 (y-z)'),
                                     ([0, 0, 0], [0, 1, 0], (0, 2), 'Schnitt y=0 Achse (x-z)'),
                                     ([0, 0, -20], [0, 0, 1], (0, 1), 'Schnitt z=-20 (x-y)'))):
    for m, c in ((H, 'k'), (P, 'b'), (A, 'g'), (S, 'r')):
        s = m.section(plane_origin=o, plane_normal=n)
        if s is None: continue
        for e in s.discrete: axx.plot(e[:, ix[0]], e[:, ix[1]], c, lw=.8)
    axx.set_aspect('equal'); axx.grid(1, alpha=.3); axx.set_title('%s %s (schwarz Gehaeuse, blau Stopfen, gruen Adapter, rot Servo)' % (PRE, t), fontsize=9)
plt.tight_layout(); plt.savefig(os.path.join(D, '%s_Schnitte.png' % PRE), dpi=80); plt.close()
print('ok')
