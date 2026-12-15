# EPF9: passende Scheibe + Schieber fuer den bereits gedruckten HOHEN Kopf (80,9 mm, Stand 2026-12-13/14).
# Der Kopf bleibt wie gedruckt. Scheibe: Kerben an die wirkliche Lage der Haken gesetzt (vorher gespiegelt).
# Schieber: rechter Steg 1,9 statt 3,0 dick, Knopf 0,6 kuerzer, damit er beim Einsetzen am Federnocken vorbeikommt.
# Probe: nur Nut und Rand der Scheibe (2,8 mm hoch), in Minuten gedruckt -> zuerst damit am Kopf testen.
# Aufruf: uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely --with scipy --with networkx EPF9_Rettung_hoher_Kopf.py

from build123d import *
import trimesh, numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GEH = os.path.join(HERE, '..', '..', 'Gehaeuse')          # Gehaeuse-Skript und -STL
sys.path.insert(0, GEH)
import EPF9_Gehaeuse as e9
from EPF9_Gehaeuse import v1, rr, cyl, tm, check

# ---------------------------------------------------------------- Parameter
SPL_PTS    = np.loadtxt(os.path.join(HERE, '..', '..', 'Wellenverzahnung25_Profil.csv'), delimiter=',')   # r 2,81..3,07
SPL_ROOT   = float(np.hypot(*SPL_PTS.T).max())
SPL_Z0, SPL_Z1 = 2.8, 6.8         # Scheibe unten 0,2 ueber dem Bund, Verzahnung bis 0,2 ueber die Welle
TUBE_R     = 10.3                 # Unterteil Oe20,6 im Kamin (innen 10,8 -> 0,5 Luft)
PLATE_Z0   = e9.CHIM_Z + 1.0      # 9,6: Scheibe 1 mm ueber dem Kamin
PLATE_T    = 7.6                  # Notscheibe 4,6 + 3
FLOOR_Z1   = PLATE_Z0             # Boden ueber der Welle 6,8..9,6 (2,8 dick), Loch Oe3,4
CB_R       = 3.2                  # Senkung Schraubenkopf (M3 Zylinderkopf Oe5,5) + Inbus, = Zentrierloch
BAND_R     = 14.0                 # Scheibe Oe28
DISC_TOP   = PLATE_Z0 + PLATE_T   # 17,2
N_POCK, POCK_W, POCK_D = 24, 2.6, 1.6      # Taschen: 15 Grad, 2,6 breit, 1,6 tief (bis r 12,4)
POCK_Z     = (PLATE_Z0 + 0.7, PLATE_Z0 + 4.0)  # 10,3..13,6
GROOVE_R, GROOVE_Z = 12.5, (DISC_TOP - 2.8, DISC_TOP - 1.2)   # Nut r 12,5..14, z 14,4..16,0; Rand oben 1,2
CLAW_A     = (60.0, 165.0, 285.0) # Haken (Kopf) und Kerben (Scheibe), ungleich verteilt
DISC_A     = tuple((180.0 - a) % 360 for a in CLAW_A)   # umgedrehter Kopf: Winkel a -> 180 - a
CLAW_W, NOTCH_W = 4.0, 5.8        # Breite Haken / Kerbe (mm auf r 13,5)
CLAW_RI, CLAW_RO = 12.8, 15.8     # Haken: Lippe ab r 12,8, Steg r 14,3..15,8
CLAW_Z     = (GROOVE_Z[0] + 0.2, GROOVE_Z[1] - 0.2)  # Lippe 14,6..15,8
AD_TOP     = DISC_TOP + v1.AD_PLATE
PEG_R, PEG_L = CB_R - 0.15, 3.0   # Zentrierzapfen am Kopf
# Schieber (Welt)
SL_Z       = (POCK_Z[0] + 0.2, POCK_Z[0] + 3.2)  # 10,5..13,5 (auf Hoehe der Taschen)
SL_T       = 3.0                  # Staerke der Rahmenstaebe
STROKE     = 2.0                  # Knopfweg
XR0        = BAND_R + 0.4         # rechter Steg innen (eingerastet) 14,4
XL1        = -(BAND_R + STROKE + 0.8)          # linker Steg innen -16,8 (gedrueckt noch 0,8 Luft)
YS0        = BAND_R + 0.6         # Seitenstaebe innen 14,6
TOOTH_W    = 1.8
TOOTH_Z    = (SL_Z[0], POCK_Z[1] - 0.3)          # 10,5..13,3 (Zahn beginnt auf dem Druckbett)
TEETH      = [(0.0, 12.6), (BAND_R * 0.94 * np.sin(np.radians(15)), 12.5),
              (-BAND_R * 0.94 * np.sin(np.radians(15)), 12.5)]   # (y Mitte, x Spitze)
WALL_IN, WALL_OUT = v1.FOOT[1] - v1.AX_T[0] - v1.RIM_W, v1.FOOT[1] - v1.AX_T[0]   # +x-Wand 23,15..24,75
BTN_W, BTN_OUT = 8.0, 1.4         # Knopf 8 breit, steht eingerastet 2,0 vor
PIN_R = 1.5; PIN_Z = SL_Z[0] + PIN_R  # Fuehrungsstift Oe3 auf z 12,0 (liegt beim Druck auf dem Bett auf)
SPR_R      = 2.3                  # Federtasche Oe4,6 (Feder Da 4)
SPR_IN     = 0.4                  # Federtasche im rechten Steg
PIN_TIP    = WALL_IN + 0.75       # Stiftende eingerastet (Federanlage in der Wand)
BOSS_X0    = 20.0                 # Federnocken an der rechten Wand

def spline_hole(z0, z1):
    h = Pos(0, 0, z0) * extrude(Polygon(*[tuple(p) for p in SPL_PTS], align=None), z1 - z0)
    h += Pos(0, 0, z0 - 0.01) * Cone(SPL_ROOT + 0.4, SPL_ROOT, 0.41, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return h

# ---------------------------------------------------------------- Wellenscheibe
def sector(r0, r1, a, w, z0, z1):
    """Ringausschnitt r0..r1 um Winkel a (Grad), Breite w (mm, gemessen auf r 13,5), z0..z1."""
    h = np.degrees(w / 2 / 13.5)
    pts = [(r0 * np.cos(np.radians(t)), r0 * np.sin(np.radians(t))) for t in np.linspace(a - h, a + h, 9)]
    pts += [(r1 * np.cos(np.radians(t)), r1 * np.sin(np.radians(t))) for t in np.linspace(a + h, a - h, 9)]
    return Pos(0, 0, z0) * extrude(Polygon(*pts[::-1], align=None), z1 - z0)   # gegen den Uhrzeiger -> Normale +z

def disc():
    d = cyl(0, 0, TUBE_R, SPL_Z0, PLATE_Z0 + 0.01)
    d += cyl(0, 0, BAND_R, PLATE_Z0, DISC_TOP)
    d -= cyl(0, 0, BAND_R + 1, GROOVE_Z[0], GROOVE_Z[1]) - cyl(0, 0, GROOVE_R, GROOVE_Z[0] - 1, GROOVE_Z[1] + 1)
    for a in DISC_A:
        d -= sector(GROOVE_R - 0.2, BAND_R + 1, a, NOTCH_W, GROOVE_Z[1] - 0.01, DISC_TOP + 1)
    for k in range(N_POCK):
        a = 360.0 * k / N_POCK
        r0 = BAND_R - POCK_D
        d -= Rot(0, 0, a) * Pos((r0 + BAND_R + 1) / 2, 0, (POCK_Z[0] + POCK_Z[1]) / 2) * \
             Box(BAND_R + 1 - r0, POCK_W, POCK_Z[1] - POCK_Z[0])
    d -= spline_hole(SPL_Z0, SPL_Z1)
    d -= cyl(0, 0, 1.7, SPL_Z1 - 0.01, FLOOR_Z1 + 0.01)
    d -= cyl(0, 0, CB_R, FLOOR_Z1, DISC_TOP + 1)
    return d

# ---------------------------------------------------------------- Schieber (Weltlage, eingerastet)
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

BAR_R = 1.9                       # rechter Steg duenner

def slider(shift=0.0):
    z0, z1 = SL_Z
    xr1 = XR0 + BAR_R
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

if __name__ == '__main__':
    D, S0 = tm(disc(), 'rd'), tm(slider(), 'rs')
    P = tm(disc() & Pos(0, 0, GROOVE_Z[0]) * Cylinder(40, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)), 'rp')
    S0.apply_translation([0, 0, -SL_Z[0]])
    for n, m in (('EPF9_Wellenscheibe', D), ('EPF9_Rastschieber', S0), ('EPF9_Probe_Scheibenrand', P)):
        m.export(os.path.join(HERE, n + '.stl')); check(n, m)
    sys.path.insert(0, os.path.join(HERE, '..'))
    import EPF9_Passungspruefung as pp
    sys.exit(0 if pp.run(HERE, 'hoch') else 1)
