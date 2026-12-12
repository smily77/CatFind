# Druckbarkeitspruefung einer STL in Druckorientierung (z nach oben, Bett = min z):
#  - Inseln: Flaechen einer Schicht, die keine Verbindung zur Schicht darunter haben (beginnen in der Luft)
#  - Ueberhang: Flaechenanteil einer Schicht, der weiter als OVH ueber die Schicht darunter hinausragt
#  - duenne Stellen: Bereiche schmaler als MINW
# Aufruf: uv run --python 3.12 --with trimesh --with shapely --with networkx --with rtree --with scipy druckpruefung.py teil.stl [flip]
import sys, numpy as np, trimesh
from shapely.ops import unary_union
from shapely.geometry import Polygon, MultiPolygon
m = trimesh.load(sys.argv[1])
if len(sys.argv) > 2 and sys.argv[2] == 'flip':
    m.apply_transform(np.diag([1, -1, -1, 1]))
m.apply_translation([0, 0, -m.bounds[0][2]])
LH, OVH, MINW = 0.2, 5.0, 0.8
zs = np.arange(LH / 2, m.bounds[1][2], LH)
secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs)
prev = None; islands = []; ovh = []; thin = []
for z, s in zip(zs, secs):
    cur = unary_union(s.polygons_full) if s is not None and len(s.polygons_full) else Polygon()
    if prev is not None and not cur.is_empty:
        geoms = cur.geoms if isinstance(cur, MultiPolygon) else [cur]
        for g in geoms:
            if g.area > 0.05 and g.intersection(prev).area < 0.01:
                islands.append((round(z, 2), np.round(g.bounds, 1).tolist(), round(g.area, 2)))
        far = cur.difference(prev.buffer(OVH))
        if far.area > 0.5: ovh.append((round(z, 2), round(far.area, 1), np.round(far.bounds, 1).tolist()))
    if not cur.is_empty:
        t = cur.difference(cur.buffer(-MINW / 2).buffer(MINW / 2 + 0.01))
        if t.area > 0.3: thin.append((round(z, 2), round(t.area, 2), np.round(t.bounds, 1).tolist()))
    prev = cur
print(sys.argv[1].split('/')[-1], 'Hoehe %.1f' % m.bounds[1][2])
print('  Inseln (beginnen in der Luft):', islands[:10] if islands else 'keine')
print('  Ueberhang > %.0f mm ohne Unterbau (Bruecken, z-Bereiche):' % OVH,
      'keiner' if not ovh else '%d Schichten, z %.1f..%.1f, max %.0f mm2' % (len(ovh), ovh[0][0], ovh[-1][0], max(o[1] for o in ovh)))
for o in ovh[:: max(1, len(ovh) // 6)]: print('     ', o)
print('  duenne Stellen < %.1f mm:' % MINW, 'keine' if not thin else '%d Schichten' % len(thin))
seen = set()
for t in thin:
    k = tuple(np.round(t[2], 0))
    if k in seen: continue
    seen.add(k); print('     ', t)
    if len(seen) > 12: break
