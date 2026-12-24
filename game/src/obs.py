"""Увиденное на земле (data/ground.json, пишет tools/fas.py): деревья и заборы по месту, вокруг них условные убраны."""
import json, os, numpy as np, shapely
from shapely.geometry import Polygon
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'ground.json'); J = [o for v in json.load(open(_F, encoding='utf8')).values() for o in v] if os.path.exists(_F) else []
KIND = dict(linden=0, birch=1, spruce=2, shrub=3, poplar=4, pine=5, willow=6, rowan=7)
CLR = shapely.union_all([Polygon(o['p']).buffer(.3) for o in J if o['k'] == 'clear']) if any(o['k'] == 'clear' for o in J) else Polygon(); shapely.prepare(CLR)
free = lambda P: ~shapely.contains_xy(CLR, P[:, 0], P[:, 1])


def trees(P, gz):
    """P: x y z высота поворот вид."""
    P = P[free(P)] if len(P) else P; r = np.random.default_rng(5); T = [o for o in J if o['k'] == 'tree']; seen = []; out = []
    for o in T:
        if any((o['p'][0]-a)**2+(o['p'][1]-b)**2 < 2.5 for a, b in seen): continue                # одно дерево из двух точек съёмки
        seen.append(o['p']); out.append((*o['p'], gz(*o['p'])-.08, o['h'], r.uniform(0, 6.283), KIND[o['t']]))
    return np.concatenate([P, np.array(out)]) if out else P


def fences(F):
    """F: (точки, случайное число, вид). Записанные заборы получают четвёртым полем вид, цвет и высоту."""
    from shapely.geometry import LineString
    out = []
    for q in F:
        g = LineString(q[0]).difference(CLR); out += [(np.array(l.coords), *q[1:]) for l in shapely.get_parts(g) if l.geom_type == 'LineString' and l.length > .6] if shapely.intersects(CLR, LineString(q[0])) else [q]
    return out+[(np.array(o['p'], float), 1, 9, (o['t'], tuple(int(o['c'][i:i+2], 16)/255 for i in (1, 3, 5)), o['h'])) for o in J if o['k'] == 'fence']
