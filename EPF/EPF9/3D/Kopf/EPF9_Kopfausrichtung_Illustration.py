# Illustration Kopfausrichtung EPF9 (Druckknopf-Raste): Explosion, Schnitt, Funktionsschema
#   -> EPF9_Kopfausrichtung_Illustration.png, dazu Schnitte -> EPF9_Kopfausrichtung_Schnitt.png
# Aufruf aus diesem Ordner (nach EPF9_Kopfausrichtung.py):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely --with matplotlib --with networkx --with scipy --with rtree --with fast-simplification EPF9_Kopfausrichtung_Illustration.py
import sys, os, numpy as np, trimesh, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Circle, Wedge, Rectangle, Polygon as MPoly, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE)
import EPF9_Kopfausrichtung as k

H = trimesh.load(os.path.join(k.GEH, 'EPF9_Gehaeuse.stl')); D = trimesh.load('EPF9_Wellenscheibe.stl')
A = k.to_world(trimesh.load('EPF9_Kopfadapter_Raste.stl'))
S = trimesh.load('EPF9_Rastschieber.stl'); S.apply_translation([0, 0, k.SL_Z[0]])
def dec(m, n=25000):
    try: return m.simplify_quadric_decimation(face_count=n) if len(m.faces) > n else m
    except Exception: return m
H, A = dec(H), dec(A)
def zcyl(r, z0, z1):
    m = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=32); m.apply_translation([0, 0, (z0 + z1) / 2]); return m
def xcyl(r, x0, x1, z, y=0.0):
    m = trimesh.creation.cylinder(radius=r, height=x1 - x0, sections=24)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    m.apply_translation([(x0 + x1) / 2, y, z]); return m
servo = trimesh.util.concatenate([zcyl(2.96, 0, 6.6), zcyl(5, 0, 2.6), zcyl(7.5, 0, 1.5)])
spring_x0 = k.XR0 + k.SL_T - k.SPR_IN
def spring(dx=0.0, x1=k.PIN_TIP):
    return xcyl(2.0, spring_x0 + dx, x1, k.PIN_Z)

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
def cut(m, n=(0, 1, 0), o=(0, 0, 0)):
    try: return m.slice_plane(list(o), list(n), cap=True)
    except Exception: return m.slice_plane(list(o), list(n))
def mv(m, d):
    w = m.copy(); w.apply_translation(d); return w
def setup(ax, lim, elev, azim, title):
    (x0, x1), (y0, y1), (z0, z1) = lim
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0)); ax.view_init(elev, azim); ax.set_axis_off()
    ax.set_title(title, fontsize=13)
GH, GD, GA, GS, GF, GV = '#9aa4ad', '#d9534f', '#4caf50', '#f0ad4e', '#337ab7', '#7a5cff'
Hc = H.slice_plane([0, 0, -20], [0, 0, 1])

fig = plt.figure(figsize=(24, 12))
# 1) Explosion
ax = fig.add_subplot(1, 3, 1, projection='3d')
draw(cut(Hc), GH); draw(cut(servo), GV)
draw(cut(mv(D, [0, 0, 12])), GD)
draw(mv(zcyl(1.5, 0, 8), [0, 0, 9 + 12 + 14]), '#444444')
draw(mv(S, [0, 0, 26]), GS); draw(mv(spring(), [0, 0, 26]), GF)
draw(cut(mv(A, [0, 0, 40])), GA)
flush(ax); setup(ax, ((-40, 45), (-35, 35), (-20, 78)), 15, -70, '1  Teile (Kopf und Scheibe aufgeschnitten)')
for txt, p, c in (('Gehaeuse mit Kamin', (-66, 0, 0), 'k'), ('Servowelle 25 Zaehne', (-66, 0, -12), GV),
                  ('Wellenscheibe: Oe20,6 im Kamin,\n24 Rasttaschen, Rand mit Kerben', (-66, 0, 22), GD), ('M3x8 in die Welle', (-66, 0, 36), '#444444'),
                  ('Rastschieber mit Knopf\nund 3 Zaehnen', (-66, 0, 48), '#b07800'), ('Druckfeder', (34, 0, 50), GF),
                  ('Kopfadapter mit 3 Haken\n(Sensoren oben)', (-66, 0, 74), GA)):
    ax.text(*p, txt, fontsize=11, color=c)
# 2) zusammengebaut, Schnitt durch die Achse (x-z), Blick von -y
ax = fig.add_subplot(1, 3, 2, projection='3d')
draw(cut(Hc), GH); draw(cut(servo), GV); draw(cut(D), GD); draw(cut(S), GS); draw(cut(spring()), GF); draw(cut(A), GA)
flush(ax); setup(ax, ((-45, 45), (-35, 35), (-20, 34)), 12, -80, '2  Zusammengebaut (Schnitt)')
ax.text(-62, 0, 20, 'Knopf\n(linke Kopfseite)', fontsize=11, color='#b07800')
ax.text(30, 0, 30, 'Feder drueckt den\nSchieber nach links\nHaken greifen unter den Rand', fontsize=11, color=GF)
ax.text(-75, 0, 4, 'Scheibe sitzt fest\nauf der Welle', fontsize=11, color=GD)

# 3) Funktion von oben, zwei Zustaende
def schema(ax, shift, title):
    ax.add_patch(Rectangle((-24.75, -29.84), 49.5, 59.68, fill=False, lw=2, ec=GA))
    # Schieber
    z = shift
    xl0, xl1, xr0, xr1 = k.XL1 - k.SL_T + z, k.XL1 + z, k.XR0 + z, k.XR0 + k.SL_T + z
    y0, y1, n0, n1 = k.YS0, k.YS0 + k.SL_T, k.YSN, k.YSN + k.SL_T
    outer = Rectangle((xl0, -n1), xr1 - xl0, n1 + y1, fc='#fbe3bf', ec='#b07800', lw=1.2)
    ax.add_patch(outer)
    ax.add_patch(Rectangle((xl1, -n0), xr0 - xl1, n0 + y0, fc='white', ec='none', zorder=2))
    ax.add_patch(Circle((0, 0), k.BAND_R, fc='#f8d7d6', ec=GD, lw=1.2, zorder=3))
    for i in range(k.N_POCK):
        a = 2 * np.pi * i / k.N_POCK; c, s = np.cos(a), np.sin(a)
        r0, r1, w = k.BAND_R - k.POCK_D, k.BAND_R + 0.05, k.POCK_W / 2
        ax.add_patch(MPoly([(r0 * c + w * s, r0 * s - w * c), (r1 * c + w * s, r1 * s - w * c),
                            (r1 * c - w * s, r1 * s + w * c), (r0 * c - w * s, r0 * s + w * c)], fc='white', ec=GD, lw=0.6, zorder=4))
    ax.add_patch(Circle((0, 0), 2.96, fc=GV, ec=GV, zorder=5))
    # Rahmen-Innenraum ausserhalb der Scheibe "leer" zeichnen: nur Kontur
    ax.add_patch(Rectangle((xl1, -n0), xr0 - xl1, n0 + y0, fc='none', ec='#b07800', lw=1.2, zorder=6))
    for a in k.CLAW_A:                                   # Haken des Kopfes
        h = np.degrees(k.CLAW_W / 2 / 13.5)
        ax.add_patch(Wedge((0, 0), k.CLAW_RO, a - h, a + h, width=k.CLAW_RO - k.CLAW_RI, fc=GA, ec='k', lw=0.6, zorder=7))
    for y, xt in k.TEETH:
        ax.add_patch(Rectangle((xt + z, y - k.TOOTH_W / 2), xr0 - xt, k.TOOTH_W, fc='#f0ad4e', ec='#b07800', zorder=7))
    ax.add_patch(Rectangle((-k.WALL_OUT - k.BTN_OUT + z, -k.BTN_W / 2), k.WALL_OUT + k.BTN_OUT + xl0, k.BTN_W, fc='#f0ad4e', ec='#b07800', zorder=7))
    ax.add_patch(Rectangle((xr1 - k.SPR_IN, -0.4), k.PIN_TIP + z - xr1 + k.SPR_IN, 0.8, fc='#b07800', ec='#b07800', zorder=7))
    xs = np.linspace(xr1 - k.SPR_IN, k.PIN_TIP, 60)
    ax.plot(xs, 2.0 * np.sign(np.sin((xs - xs[0]) / (xs[-1] - xs[0]) * 7 * 2 * np.pi)), color=GF, lw=1.5, zorder=8)
    ax.set_xlim(-34, 34); ax.set_ylim(-34, 36); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=12)

gs = fig.add_gridspec(2, 3)
ax = fig.add_subplot(gs[0, 2]); schema(ax, 0.0, '3a  eingerastet: 3 Zaehne in den Taschen, Kopf fest')
ax.annotate('', (-15, 31), (15, 31), arrowprops=dict(arrowstyle='-', lw=0))
ax.annotate('', (0, 35), (0, 29.8), arrowprops=dict(arrowstyle='->', lw=2.5, color=GA))
ax.text(1.5, 32.5, 'Blickrichtung Sensoren = 0 Grad', fontsize=10, color=GA)
ax.annotate('Feder', (21, 2), (24, 10), fontsize=10, color=GF, arrowprops=dict(arrowstyle='->', color=GF))
ax.text(-33, -33, 'Knopf steht 2 mm vor', fontsize=10, color='#b07800')
ax = fig.add_subplot(gs[1, 2]); schema(ax, k.STROKE, '3b  Knopf gedrueckt: Zaehne frei, Kopf drehbar')
ax.annotate('', (-22.5, 0), (-31, 0), arrowprops=dict(arrowstyle='->', lw=3, color='k'))
ax.text(-34, 3, 'druecken', fontsize=11)
ax.add_patch(FancyArrowPatch((12, 22.5), (-12, 22.5), connectionstyle='arc3,rad=0.45', arrowstyle='<->', mutation_scale=20, lw=2, color='#555'))
ax.text(0, 31, 'in 15-Grad-Schritten drehen', ha='center', fontsize=10)
fig.text(0.68, 0.015, 'Montage: Kopf in der einzigen Stellung, in der die 3 Haken ueber den Kerben stehen, mit gedruecktem Knopf aufsetzen und drehen.\n1. Einschalten: Servo faehrt auf Mitte.   2. Knopf links druecken und halten.   '
         '3. Kopf drehen, bis die tote Zone nach hinten zeigt.\n4. Loslassen: rastet in der naechsten Tasche ein '
         '(evtl. etwas hin und her drehen).   5. Richtung als Heading in die Pose eintragen.', fontsize=11, ha='center')
fig.suptitle('EPF9: Kopf im Feld ausrichten - Wellenscheibe mit 24 Rasttaschen + Druckknopf-Rastschieber', fontsize=15)
plt.tight_layout(rect=(0, 0.05, 1, 0.97)); plt.savefig('EPF9_Kopfausrichtung_Illustration.png', dpi=75, bbox_inches='tight')
plt.close()

# Schnitte (Linien)
servo2 = servo
fig, axs = plt.subplots(1, 3, figsize=(21, 7))
cfg = (([0, 1, 0], [0, 0, 0], 0, 'Schnitt y=0 (x nach rechts): Knopf links, Feder rechts'),
       ([1, 0, 0], [0, 0, 0], 1, 'Schnitt x=0 (y nach rechts)'),
       ([0, 0, 1], [0, 0, (k.TOOTH_Z[0] + k.TOOTH_Z[1]) / 2], None, 'Draufsicht Schnitt z=%.1f (Hoehe Zaehne)' % ((k.TOOTH_Z[0] + k.TOOTH_Z[1]) / 2)))
for ax, (n, o, idx, lab) in zip(axs, cfg):
    for m, col in ((H, 'k'), (servo2, 'm'), (D, 'r'), (A, 'g'), (S, '#d58512')):
        s = m.section(plane_origin=o, plane_normal=n)
        if s is None: continue
        for e in [s.vertices[l.points] for l in s.entities]:
            if idx is None: ax.plot(e[:, 0], e[:, 1], color=col, lw=0.8)
            else: ax.plot(e[:, idx], e[:, 2], color=col, lw=0.8)
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(lab)
    if idx is None: ax.set_xlim(-32, 32); ax.set_ylim(-32, 32)
    else: ax.set_xlim(-32, 32); ax.set_ylim(-6, 34)
fig.suptitle('EPF9 Druckknopf-Raste: Gehaeuse (schwarz), Welle (magenta), Wellenscheibe (rot), Kopfadapter (gruen), Rastschieber (orange)')
plt.tight_layout(); plt.savefig('EPF9_Kopfausrichtung_Schnitt.png', dpi=75)
