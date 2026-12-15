# Passungspruefung fuer gedruckte Teile. GRUNDREGELN (nach dem EPF9-Fehldruck 2026-12-15):
#  1. Geprueft werden die EXPORTIERTEN STL-Dateien, nie Zwischenmodelle aus dem Konstruktionsskript.
#  2. Teile werden nur BEWEGT (drehen/schieben, Determinante +1). Wer ein Teil "umdreht", indem er nur z -> -z
#     setzt, spiegelt es: im Modell passt es dann, gedruckt nicht. place() bricht bei jeder Spiegelung ab.
#  3. Geprueft wird der ganze Montageweg und jede Stellung, dazu eine Gegenprobe, die durchfallen MUSS.
import numpy as np, trimesh

def load(path):
    m = trimesh.load(path)
    assert m.is_watertight and m.volume > 0, 'STL nicht dicht: %s' % path
    return m

def place(m, T):
    T = np.asarray(T, float)
    R = T[:3, :3]
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9), 'keine starre Bewegung'
    assert np.linalg.det(R) > 0, 'SPIEGELUNG statt Drehung - so laesst sich kein gedrucktes Teil bewegen'
    w = m.copy(); w.apply_transform(T); return w

def turn_over(x0, y0, z_top):
    """Druckdatei mit der Oberseite auf z = 0 umdrehen (180 Grad um die y-Achse): Punkt (x0, y0, 0) -> (0, 0, z_top)."""
    return np.array([[-1, 0, 0, x0], [0, 1, 0, -y0], [0, 0, -1, z_top], [0, 0, 0, 1.0]])

def shift(x=0, y=0, z=0): return trimesh.transformations.translation_matrix([x, y, z])
def rot(deg, axis=(0, 0, 1), point=(0, 0, 0)): return trimesh.transformations.rotation_matrix(np.radians(deg), axis, point)

def inter(a, b):
    return trimesh.boolean.intersection([a, b], engine='manifold').volume

class Report:
    def __init__(self): self.bad = []
    def check(self, name, ok, info=''):
        print('  [%s] %s %s' % ('OK' if ok else 'FEHLER', name, info))
        if not ok: self.bad.append(name)
        return ok
