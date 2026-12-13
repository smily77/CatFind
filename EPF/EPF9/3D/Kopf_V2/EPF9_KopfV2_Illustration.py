# Illustration EPF9 Kopf V2 (fest, flach): Explosion, Schnitt, Montage/Ausrichten -> EPF9_KopfV2_Illustration.png
# Aufruf aus diesem Ordner (nach EPF9_KopfV2.py):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely --with matplotlib --with networkx --with scipy --with rtree --with fast-simplification EPF9_KopfV2_Illustration.py
import sys, os, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Circle, Rectangle, Polygon as MPoly, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import EPF9_KopfV2 as k

H = trimesh.load(os.path.join(k.GEH, 'EPF9_Gehaeuse.stl'))
D = trimesh.load('EPF9_V2_Wellenscheibe.stl')
A = k.to_world(trimesh.load('EPF9_V2_Kopfadapter.stl'))
def dec(m, n=25000):
    try: return m.simplify_quadric_decimation(face_count=n) if len(m.faces) > n else m
    except Exception: return m
H, A = dec(H), dec(A)
def zcyl(r, z0, z1, x=0.0, y=0.0):
    m = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=32); m.apply_translation([x, y, (z0 + z1) / 2]); return m
def screw(x, y, z0, L, rh=2.75, hh=3.0):
    return trimesh.util.concatenate([zcyl(1.5, z0 - L, z0, x, y), zcyl(rh, z0, z0 + hh, x, y)])
servo = trimesh.util.concatenate([zcyl(2.96, 0, 6.6), zcyl(5, 0, 2.6), zcyl(7.5, 0, 1.5)])
HOLES = [(k.HOLE_R * np.cos(np.radians(a)), k.HOLE_R * np.sin(np.radians(a))) for a in (0, 90, 180, 270)]

L = np.array([0.4, -0.7, 0.6]); L /= np.linalg.norm(L)
SCENE = []
def draw(m, col):
    if m is not None and len(m.faces): SCENE.append((m, col))
def flush(ax):
    tris, cols = [], []
    for m, col in SCENE:
        sh = 0.4 + 0.6 * np.clip(m.face_normals @ L, 0, 1)
        c = np.array(matplotlib.colors.to_rgb(col))
        tris.append(m.triangles); cols.append(np.c_[sh[:, None] * c, np.ones(len(sh))])
    ax.add_collection3d(Poly3DCollection(np.concatenate(tris), facecolors=np.concatenate(cols), linewidths=0))
    SCENE.clear()
def cut(m, n=(0, 1, 0)):
    try: return m.slice_plane([0, 0, 0], list(n), cap=True)
    except Exception: return m.slice_plane([0, 0, 0], list(n))
def mv(m, d):
    w = m.copy(); w.apply_translation(d); return w
def setup(ax, lim, elev, azim, title):
    (x0, x1), (y0, y1), (z0, z1) = lim
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0)); ax.view_init(elev, azim); ax.set_axis_off()
    ax.set_title(title, fontsize=13)
GH, GD, GA, GV, GS = '#9aa4ad', '#d9534f', '#4caf50', '#7a5cff', '#444444'
Hc = H.slice_plane([0, 0, -20], [0, 0, 1])

fig = plt.figure(figsize=(24, 11))
# 1) Explosion
ax = fig.add_subplot(1, 3, 1, projection='3d')
dz_d, dz_s, dz_a, dz_k = 10, 22, 34, 62
draw(cut(Hc), GH); draw(cut(servo), GV)
draw(cut(mv(D, [0, 0, dz_d])), GD)
draw(screw(0, 0, k.DISC_TOP + dz_s, 8), GS)
for x, y in HOLES:
    if y >= -0.1: draw(screw(x, y, k.DISC_TOP + k.CLAMP + dz_k, 10), '#777777')
draw(cut(mv(A, [0, 0, dz_a])), GA)
flush(ax); setup(ax, ((-40, 45), (-35, 35), (-20, 88)), 15, -70, '1  Teile (aufgeschnitten)')
for txt, p, c in (('Gehaeuse mit Kamin', (-66, 0, 0), 'k'), ('Servowelle 25 Zaehne', (-66, 0, -12), GV),
                  ('V2-Wellenscheibe wie Notscheibe:\nRohr auf der Welle, Scheibe darueber', (-66, 0, 16), GD), ('M3x8 in die Welle', (-66, 0, 32), GS),
                  ('V2-Kopfadapter\n(Sensoren oben)', (-66, 0, 52), GA), ('4x M3x10 von oben', (-66, 0, 80), '#777777')):
    ax.text(*p, txt, fontsize=11, color=c)
# 2) zusammengebaut, Schnitt durch zwei Schrauben (Ebene y=0)
ax = fig.add_subplot(1, 3, 2, projection='3d')
draw(cut(Hc), GH); draw(cut(servo), GV); draw(cut(D), GD); draw(cut(A), GA)
draw(cut(screw(0, 0, k.DISC_TOP, 8)), GS)
for x, y in HOLES:
    if abs(y) < 0.1: draw(cut(screw(x, y, k.DISC_TOP + k.CLAMP, 10)), '#777777')
flush(ax); setup(ax, ((-40, 40), (-35, 35), (-20, 28)), 12, -80, '2  Zusammengebaut (Schnitt)')
ax.text(-70, 0, 22, 'Scheibe sitzt in einer\nTasche im Kopf', fontsize=11, color=GA)
ax.text(-70, 0, 4, 'Rohr im Kamin, Scheibe\n1 mm ueber dem Kamin', fontsize=11, color=GD)
ax.text(30, 0, 26, 'Gesamthoehe %.1f mm\n(Raste 80,9 / bisher 76,3)' % (k.AD_TOP - k.e9.Z_SKIRT), fontsize=11)
# 3) Montage und Ausrichten (von oben)
ax = fig.add_subplot(1, 3, 3)
ax.add_patch(Rectangle((-24.75, -29.84), 49.5, 59.68, fill=False, lw=2, ec=GA))
ax.add_patch(Circle((0, 0), 12.2, fill=False, ec='k', lw=1, ls='--'))
ax.add_patch(Circle((0, 0), k.DISC_R, fc='#f8d7d6', ec=GD, lw=1.5))
for x, y in HOLES:
    ax.add_patch(Circle((x, y), 1.3, fc='white', ec=GD))
    ax.add_patch(Circle((x, y), 2.75, fill=False, ec='#777777', lw=1.2))
ax.add_patch(MPoly(k.SPL_PTS, fc='white', ec=GV, lw=1.2))
ax.add_patch(Circle((0, 0), 1.5, fc='#dddddd', ec=GS))
ax.annotate('', (0, 35), (0, 29.8), arrowprops=dict(arrowstyle='->', lw=2.5, color=GA))
ax.text(1.5, 32.5, 'Blickrichtung Sensoren', fontsize=10, color=GA)
ax.add_patch(FancyArrowPatch((9, 16), (-9, 16), connectionstyle='arc3,rad=0.4', arrowstyle='<->', mutation_scale=18, lw=2, color='#555'))
ax.text(0, 21, 'Scheibe auf der Verzahnung umstecken:\n25 Zaehne = 14,4-Grad-Schritte', ha='center', fontsize=10)
ax.text(9.5, 9.8, 'Kamin', fontsize=9)
ax.text(-27, -24, '4 Schrauben M3x10\n(Kopf an Scheibe)', fontsize=10, color='#777777')
ax.annotate('Verzahnung 25 Zaehne\n+ M3x8 in die Welle', (2.2, -2.2), (8, -20), fontsize=9, color=GV, arrowprops=dict(arrowstyle='->', color=GV))
ax.set_xlim(-30, 30); ax.set_ylim(-34, 38); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('3  Montage und Ausrichten (von oben)', fontsize=13)
ax.text(-30, -36, '1. Servo auf Mitte fahren, Strom aus.\n2. Scheibe so auf die Welle stecken, dass die Blickrichtung moeglichst passt,\n'
        '    mit M3x8 festschrauben.\n3. Kopf aufsetzen, 4x M3x10 von oben (vor den Sensoren).\n'
        '4. Restwinkel als Heading in die Pose eintragen.', fontsize=11, va='top')
fig.suptitle('EPF9 Kopf V2: feste, flache Verbindung - Wellenscheibe (wie Notscheibe) + Kopfadapter mit 4 Schrauben', fontsize=15)
plt.tight_layout(rect=(0, 0.02, 1, 0.97)); plt.savefig('EPF9_KopfV2_Illustration.png', dpi=75, bbox_inches='tight')
