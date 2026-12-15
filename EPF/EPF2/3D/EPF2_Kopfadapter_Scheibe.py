# EPF2 Kopfadapter fuer die Rettungsscheibe (EPF2_Rettungsscheibe.stl, vom User konstruiert).
# Hintergrund: im ersten Druck war der Kragen (Kamin) zu eng fuer den Adapter und das Horn sass hoeher
# als im Modell. Der User hat den Kragen abgerissen und eine eigene Scheibe aufs Horn gesetzt:
#   Scheibe Oe19,8 x 4,6, Oberkante 6,7 mm ueber der Dachoberseite (gemessen) -> Welt z 11,1,
#   4 Gewindeloecher M3 auf r 7,1 (0/90/180/270 Grad), Mittelzapfen Oe6,96 bis 6,9 ueber der Scheibe,
#   darin Loch Oe3,2 (Zentralschraube).
# Adapter wie EPF2_Kopfadapter (Template-Cover-Oberseite), aber: Nabe Oe19,8 sitzt auf der Scheibe,
# Loch Oe7,6 fuer den Zapfen bis 0,5 ueber dessen Spitze, darueber das bisherige Zugangsloch Oe6,5
# (Zentralschraube von oben erreichbar). Die Senkungen der 4 Schrauben beginnen erst ueber dem Zapfen
# (sonst nur 0,2 mm Wand zum Zapfenloch): Klemmlaenge 8,5 -> Schrauben M3 x 12, 3,5 im Gewinde der Scheibe.
#
# Aufruf (aus diesem Ordner):
#   uv run --python 3.12 --with build123d --with trimesh --with manifold3d --with shapely EPF2_Kopfadapter_Scheibe.py

import os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Hilfsprogramme', '3D'))
from passung import place, turn_over
import EPF2_Gehaeuse as e2
from EPF2_Gehaeuse import v1, cyl, tm, check, HERE

DISC_TOP  = e2.ROOF_TOP + 6.7       # 11,1
DISC_H, DISC_R = 4.6, 9.9
PEG_R, PEG_H = 3.48, 6.9
PEG_HOLE_R = PEG_R + 0.32           # Oe7,6

P = dict(HORN_TOP=DISC_TOP,
         CHIM_Z=DISC_TOP,           # Nabe 0,5 hoch, darueber Kegel 45 Grad zur Platte
         HUB_R=DISC_R,
         CLAMP=8.5,
         AD_RIM_Z=e2.AD_RIM_Z)      # Schirmrand 2,5 ueber dem Dach wie bisher
AD_TOP = P['CHIM_Z'] + 0.5 + 3.5 + v1.AD_PLATE

def adapter():
    for k, v in P.items(): setattr(v1, k, v)
    v1.AD_TOP = AD_TOP
    a = v1.adapter()
    ax, ay = v1.AX_T
    zc0 = AD_TOP - (DISC_TOP + PEG_H + 0.5)
    return trimesh.boolean.difference([a, tm(cyl(ax, ay, PEG_HOLE_R, zc0, AD_TOP + 1), 'peg')], engine='manifold')

def to_world(m):
    return place(m, turn_over(*v1.AX_T, AD_TOP))      # echte Drehung, keine Spiegelung

if __name__ == '__main__':
    A = adapter()
    A.export(os.path.join(HERE, 'EPF2_Kopfadapter_Scheibe.stl'))
    check('EPF2_Kopfadapter_Scheibe', A)
    W = to_world(A)
    # Scheibe in Weltlage (vereinfacht als Zylinder + Zapfen) und Gehaeuse gegen den Adapter pruefen
    D = tm(cyl(0, 0, DISC_R, DISC_TOP - DISC_H, DISC_TOP) + cyl(0, 0, PEG_R, DISC_TOP - 0.01, DISC_TOP + PEG_H), 'disc')
    H = trimesh.load(os.path.join(HERE, 'EPF2_Gehaeuse.stl'))
    for n, m in (('Scheibe', D), ('Gehaeuse', H)):
        print('Ueberschneidung Adapter/%s: %.3f mm3' % (n, trimesh.boolean.intersection([W, m], engine='manifold').volume))
    # Abstaende: Adapter-Unterkante ueber dem Dach, Nabe auf der Scheibe, Zapfen im Loch
    print('Adapter Welt z %.2f..%.2f, Nabe sitzt auf der Scheibe z %.2f' % (W.bounds[0][2], W.bounds[1][2], DISC_TOP))
    zs = W.vertices[:, 2]
    r = np.hypot(W.vertices[:, 0], W.vertices[:, 1])
    print('tiefster Adapterpunkt innerhalb r 12: z %.2f; Schirmrand unten z %.2f (Dach %.1f)' %
          (zs[r < 12].min(), zs.min(), e2.ROOF_TOP))
    print('Luft Zapfen/Loch radial %.2f, Zapfen oben z %.1f' % (PEG_HOLE_R - PEG_R, DISC_TOP + PEG_H))
    print('Senkung Schrauben ab z %.1f (Zapfenloch bis %.1f); Schraube M3 x 12: %.1f im Gewinde (Scheibe %.1f)' %
          (DISC_TOP + P['CLAMP'], DISC_TOP + PEG_H + 0.5, 12 - P['CLAMP'], DISC_H))
    print('Plattenunterseite z %.1f, Kabelroehrchen bis %.1f -> %.1f mm Kabelraum' %
          (AD_TOP - v1.AD_PLATE, e2.CABLE_Z, AD_TOP - v1.AD_PLATE - e2.CABLE_Z))
    print('Hoehe gesamt %.1f (vorher %.1f)' % (AD_TOP - e2.Z_SKIRT, e2.AD_TOP - e2.Z_SKIRT))
