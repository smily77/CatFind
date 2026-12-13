# Illustration Kopfausrichtung EPF9 (Explosion, Schnitt, Funktionsschema) -> EPF9_Kopfausrichtung_Illustration.png
# Aufruf aus diesem Ordner: uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely --with matplotlib --with networkx --with scipy --with rtree --with fast-simplification EPF9_Kopfausrichtung_Illustration.py
import sys, os, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Circle, FancyArrowPatch, Wedge, Rectangle, Polygon as MPoly
sys.path.insert(0, os.getcwd())
import EPF9_Kopfausrichtung as k
H = trimesh.load('EPF9_Gehaeuse.stl'); D = trimesh.load('EPF9_Wellenscheibe.stl')
A = k.to_world(trimesh.load('EPF9_Kopfadapter_Klemmung.stl'))
for m in (H, A): print(len(m.faces))
def dec(m, n=25000):
    try: return m.simplify_quadric_decimation(face_count=n) if len(m.faces) > n else m
    except Exception: return m
H, A = dec(H), dec(A)
cyl = lambda r, h, z0=0, ax=(0,0,1), c=(0,0,0): _cyl(r, h, z0, ax, c)
def _cyl(r, h, z0, ax, c):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=32)
    m.apply_translation([0, 0, z0 + h / 2])
    if ax != (0,0,1): m.apply_transform(trimesh.geometry.align_vectors([0,0,1], ax))
    m.apply_translation(c); return m
servo = trimesh.util.concatenate([cyl(2.96, 6.6), cyl(5, 2.6), cyl(7.5, 1.5)])
# Madenschraube + Einsatz (waagrecht, +x) und Inbus
def xcyl(r, x0, x1, z):
    m = trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=24)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    m.apply_translation([(x0 + x1) / 2, 0, z]); return m
def setparts(dz=0, dx=0):
    s = xcyl(1.5, k.DISC_R + dx, k.DISC_R + 8 + dx, k.SET_Z + dz)
    i = xcyl(2.3, k.BOSS_X1 - k.INS_L + dx * 0.6, k.BOSS_X1 + dx * 0.6, k.SET_Z + dz)
    return s, i
def key(x0, z):
    a = xcyl(0.75, x0, x0 + 30, z)
    b = trimesh.creation.cylinder(radius=0.75, height=12, sections=12); b.apply_translation([x0 + 30, 0, z + 6])
    return trimesh.util.concatenate([a, b])
L = np.array([0.4, -0.7, 0.6]); L /= np.linalg.norm(L)
SCENE = []
def draw(ax, m, col, alpha=1.0):
    if m is None or len(m.faces) == 0: return
    SCENE.append((m, col))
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
def setup(ax, lim, elev, azim, title):
    (x0, x1), (y0, y1), (z0, z1) = lim
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0)); ax.view_init(elev, azim); ax.set_axis_off()
    ax.set_title(title, fontsize=13)
GH, GD, GA, GS, GI, GK, GV = '#9aa4ad', '#d9534f', '#4caf50', '#f0ad4e', '#c8a24a', '#337ab7', '#7a5cff'
fig = plt.figure(figsize=(22, 12))
# 1) Explosion
ax = fig.add_subplot(1, 3, 1, projection='3d')
Hc = H.slice_plane([0, 0, -20], [0, 0, 1])  # nur oberer Teil des Gehaeuses
draw(ax, cut(Hc), GH); draw(ax, cut(servo), GV)
Dx = D.copy(); Dx.apply_translation([0, 0, 14]); draw(ax, cut(Dx), GD)
scr = cyl(1.5, 8, 9.0 - 8 + 14 + 22); draw(ax, scr, '#444444')  # Zentralschraube ueber der Scheibe
Ax = A.copy(); Ax.apply_translation([0, 0, 34]); draw(ax, cut(Ax), GA)
s, i = setparts(dz=34, dx=14); draw(ax, s, GS); draw(ax, i, GI)
flush(ax); setup(ax, ((-40, 45), (-35, 35), (-20, 72)), 15, -70, '1  Teile (Kopf aufgeschnitten)')
for txt, p, c in (('Gehaeuse mit Kamin', (-62, 0, 0), 'k'), ('Servowelle\n25 Zaehne (violett)', (-62, 0, -14), '#7a5cff'),
               ('Wellenscheibe', (-62, 0, 22), GD), ('M3x8 in die Welle', (-62, 0, 34), '#444444'),
               ('Kopfadapter (Sensoren oben)', (-62, 0, 66), GA), ('Madenschraube M3x8\n+ Gewindeeinsatz', (34, 0, 56), '#b07800')):
    ax.text(*p, txt, fontsize=11, color=c)
# 2) zusammengebaut, Schnitt
ax = fig.add_subplot(1, 3, 2, projection='3d')
draw(ax, cut(Hc), GH); draw(ax, cut(servo), GV); draw(ax, cut(D), GD); draw(ax, cut(A), GA)
s, i = setparts(); draw(ax, s, GS); draw(ax, i, GI); draw(ax, key(26, k.SET_Z), GK)
flush(ax); setup(ax, ((-45, 60), (-35, 35), (-20, 36)), 12, -80, '2  Zusammengebaut (Schnitt)')
ax.text(28, 0, k.SET_Z + 16, 'Inbus 1,5\ndurch die Kopfwand', fontsize=11, color=GK)
ax.text(-62, 0, 30, 'Kopfplatte liegt\nauf der Scheibe', fontsize=11, color=GA)
ax.text(-62, 0, 4, 'Scheibe sitzt fest\nauf der Welle', fontsize=11, color=GD)
# 3) Funktionsschema von oben
ax = fig.add_subplot(1, 3, 3)
ax.add_patch(Wedge((0, 0), 32, 240, 300, color='#dddddd'))
ax.text(0, -27, 'tote Zone 60 Grad\n(nach hinten legen)', ha='center', fontsize=11)
ax.add_patch(Rectangle((-24.75, -29.84), 49.5, 59.68, fill=False, lw=2, ec=GA))
ax.add_patch(Circle((0, 0), k.RING_RO, fc='#e8f5e9', ec=GA, lw=1.5))
ax.add_patch(Rectangle((k.RING_RO - 1, -3.5), k.BOSS_X1 - k.RING_RO + 1, 7, fc='#e8f5e9', ec=GA))
ax.add_patch(Circle((0, 0), k.BORE_R, fc='white', ec=GA))
ax.add_patch(Circle((-0.15, 0), k.DISC_R, fc='#f8d7d6', ec=GD, lw=1.5))
ax.add_patch(Circle((-0.15, 0), 2.96, fc=GV, ec=GV))
ax.add_patch(Rectangle((k.DISC_R, -1.5), 8, 3, fc=GS, ec='k'))
ax.add_patch(Rectangle((k.BOSS_X1 - k.INS_L, -2.05), k.INS_L, 4.1, fill=False, ec=GI, lw=2))
ax.add_patch(Rectangle((k.DISC_R + 8, -0.75), 14, 1.5, fc=GK, ec=GK))
ax.annotate('', (k.DISC_R + 0.2, 5.5), (k.DISC_R + 6, 5.5), arrowprops=dict(arrowstyle='->', lw=2, color='k'))
ax.text(k.DISC_R + 0.5, 6.5, 'drueckt', fontsize=10)
ax.annotate('', (-k.DISC_R - 2.5, 2.5), (-k.DISC_R - 0.3, 0.3), arrowprops=dict(arrowstyle='<-', lw=2, color='k'))
ax.text(-k.DISC_R - 9.5, 3.5, 'Gegenlager', fontsize=10)
ax.add_patch(FancyArrowPatch((15, 18), (-15, 18), connectionstyle='arc3,rad=0.45', arrowstyle='<->', mutation_scale=22, lw=2, color='#555'))
ax.text(0, 24.5, 'Schraube lose: Kopf frei drehbar', ha='center', fontsize=11)
ax.annotate('', (0, 29.8 + 6), (0, 29.8), arrowprops=dict(arrowstyle='->', lw=2.5, color=GA))
ax.text(1.5, 33, 'Blickrichtung Sensoren = 0 Grad', fontsize=11, color=GA)
ax.text(25.5, -4, 'Inbus 1,5\n(rechte Seite)', fontsize=10, color=GK)
ax.set_xlim(-34, 44); ax.set_ylim(-34, 40); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('3  Funktion (von oben, Hoehe Madenschraube)', fontsize=13)
ax.text(-34, -40, '1. Einschalten: Servo faehrt auf Mitte.\n2. Madenschraube 1-2 Umdrehungen loesen (Inbus von rechts).\n'
        '3. Kopf drehen, bis die tote Zone nach hinten zeigt.\n4. Festziehen, Richtung als Heading in die Pose eintragen.',
        fontsize=11, va='top')
fig.suptitle('EPF9: Kopf im Feld ausrichten - Wellenscheibe + seitliche Madenschrauben-Klemmung', fontsize=15)
plt.tight_layout(); plt.savefig('EPF9_Kopfausrichtung_Illustration.png', dpi=80, bbox_inches='tight')
