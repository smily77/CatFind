# Prueft die fertigen STL-Dateien (Scheibe, Schieber, Kopf) im Zusammenbau. Nur echte Bewegungen, keine Spiegelung.
# Aufruf: uv run --python 3.12 --with trimesh --with manifold3d --with scipy --with networkx EPF9_Passungspruefung.py [Ordner [flach|hoch]]
#   flach = Stand 2026-12-15 (76,8 mm), hoch = Stand 2026-12-13/14 (80,9 mm). Ende mit Fehlercode, wenn etwas nicht passt.
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Hilfsprogramme', '3D'))
from passung import load, place, turn_over, shift, rot, inter, Report
AX = (4.0, 34.16)                                  # Drehachse in der Kopf-Druckdatei
V = dict(flach=dict(top=26.6, sl_z=9.8, mount=3.7, seat=1.0), hoch=dict(top=30.7, sl_z=10.5, mount=3.7, seat=1.0))

def run(folder, kind):
    p = V[kind]; R = Report()
    f = lambda n: load(os.path.join(folder, n))
    D, A, S = f('EPF9_Wellenscheibe.stl'), f('EPF9_Kopfadapter_Raste.stl'), f('EPF9_Rastschieber.stl')
    H = load(os.path.join(HERE, '..', 'Gehaeuse', 'EPF9_Gehaeuse.stl'))
    print('%s (%s): alle Teile aus den STL-Dateien, nur gedreht und geschoben' % (folder, kind))
    W = place(A, turn_over(*AX, p['top']))
    # Schieber wie gedruckt, um 180 Grad um y gewendet -> Knopf zeigt auf die Seite des Knopflochs
    S0 = place(S, np.array([[-1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, p['sl_z'] + 3.0], [0, 0, 0, 1.0]]))
    press = lambda s: place(S0, shift(x=-s))       # druecken = vom Knopf weg
    S1 = press(2.0)
    R.check('Schieber im Kopf, eingerastet / gedrueckt', inter(S0, W) + inter(S1, W) < 0.02)
    # Einbau des Schiebers: es muss ein Weg vom gekippten (Knopf unter dem Wandrand) zum flachen Schieber fuehren
    tip = (-23.9, 0, p['sl_z'] + 1.5); worst = 0; out = None
    for deg in np.arange(0, 17, 1.0):
        best = (9e9,)
        for s in np.arange(2.2, 4.6, 0.1):
            for dz in (0.0, 0.3, 0.6, 0.9, -0.3):
                m = place(S0, shift(-s, 0, dz) @ rot(deg, (0, 1, 0), tip)); v = inter(m, W)
                if v < best[0]: best = (v, s, m.vertices[m.vertices[:, 0] > 20][:, 2].max())
            if best[0] < 1e-4: break
        worst = max(worst, best[0]); out = best[2]
        if out < 3.8: break
    R.check('Schieber laesst sich einsetzen', worst < 0.1 and out < 3.8, '(groesste Beruehrung %.3f mm3, Kippwinkel %d Grad)' % (worst, deg))
    # Aufsetzen: Kopf + gedrueckter Schieber von oben, ueber alle Winkel
    free = []
    for a in np.arange(0, 360, 1.0):
        Da = place(D, rot(a))
        if all(inter(place(W, shift(z=z)), Da) < 0.02 for z in (0.6, 1.2)):
            if all(inter(place(m, shift(z=z)), Da) < 0.02 for m in (W, S1) for z in np.arange(0, 9, 0.5)): free.append(a)
    grid = [a for a in free if a % 15 == 0]
    R.check('Kopf laesst sich aufsetzen', len(free) > 0, '(frei bei Grad: %s)' % [int(x) for x in free])
    R.check('genau eine Montagestellung', len(grid) == 1 and len(free) > 0 and max(min(abs(a - grid[0]), 360 - abs(a - grid[0])) for a in free) < 8)
    a0 = grid[0] if grid else 0.0
    seat = [inter(W, place(D, rot(a0 + a))) + inter(S1, place(D, rot(a0 + a))) for a in np.arange(0, 360, 2.5)]
    R.check('Kopf dreht mit gedruecktem Knopf rundum frei', max(seat) < 0.02, '(max %.3f mm3)' % max(seat))
    lock = [inter(S0, place(D, rot(a0 + a))) for a in range(0, 360, 15)]
    R.check('Schieber rastet in allen 24 Stellungen', max(lock) < 0.02, '(max %.3f mm3)' % max(lock))
    tw = [inter(S0, place(D, rot(a0 + a + d))) for a in range(0, 360, 15) for d in (-3, 3)]
    R.check('Raste sperrt (3 Grad verdreht stoesst an)', min(tw) > 0.05)
    up = [inter(place(W, shift(z=p['seat'])), place(D, rot(a0 + a))) for a in range(15, 360, 15)]
    R.check('Haken halten in den 23 anderen Stellungen', min(up) > 0.5, '(min %.2f mm3)' % min(up))
    dn = inter(place(W, shift(z=-0.2)), place(D, rot(a0)))
    R.check('Kopf sitzt auf der Scheibe auf (0,2 tiefer stoesst an)', dn > 1.0)
    tower = [inter(place(m, rot(a)), H) for m in (W, S0, S1) for a in range(-150, 151, 15)]
    R.check('Kopf + Schieber drehen frei ueber dem Gehaeuse', max(tower) < 0.02)
    R.check('Scheibe frei im Gehaeuse', max(inter(place(D, rot(a)), H) for a in range(0, 360, 15)) < 0.02)
    # Reserve fuer Drucktoleranz: Scheibe samt Kerben rundum 0,15 dicker muss sich immer noch aufsetzen lassen
    if free:
        fat = [place(W, shift(x, y, z)) for x, y in ((.15, 0), (-.15, 0), (0, .15), (0, -.15)) for z in np.arange(0.6, 4, 0.6)]
        R.check('Aufsetzen mit 0,15 Versatz in jede Richtung', max(inter(m, place(D, rot(a0))) for m in fat) < 0.02)
    print('  => %s' % ('ALLES PASST' if not R.bad else 'PASST NICHT: ' + ', '.join(R.bad)))
    return not R.bad

if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(0 if run(a[0] if a else HERE, a[1] if len(a) > 1 else 'flach') else 1)
