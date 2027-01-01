"""Увиденное на земле (data/ground.json, пишет tools/fas.py): деревья и заборы по месту, вокруг них условные убраны."""
import json, os, numpy as np, shapely
from shapely.geometry import Polygon
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'ground.json'); J = [o for v in json.load(open(_F, encoding='utf8')).values() for o in v] if os.path.exists(_F) else []
def _again(V):
    """K!: место обмерено заново, прежние записи других точек внутри него не действуют (в файлах остаются)."""
    from shapely.geometry import LineString, Point
    W = [(k, Polygon(o['p']).buffer(0)) for k, L in V.items() for o in L if o['k'] == 'clear' and o.get('all')]; out = []
    for k, L in V.items():
        g = shapely.union_all([p for q, p in W if q != k]) if any(q != k for q, _ in W) else None
        for o in L:
            if g is None or o['k'] not in ('tree', 'pole', 'shed', 'fence', 'area'): out.append(o); continue
            if o['k'] == 'fence': l = LineString(o['p']); out += [o] if not l.intersects(g) else [{**o, 'p': [list(c) for c in q.coords]} for q in shapely.get_parts(l.difference(g)) if q.geom_type == 'LineString' and q.length > .6]
            elif o['k'] == 'area': a = Polygon(o['p']).buffer(0); out += [o] if a.intersection(g).area < .3*a.area else [{**o, 'p': [list(c) for c in q.exterior.coords]} for q in shapely.get_parts(a.difference(g)) if q.geom_type == 'Polygon' and q.area > 1]
            elif not g.contains(Point(*((o['x'], o['y']) if 'x' in o else o['p']))): out.append(o)
    return out


J = _again(json.load(open(_F, encoding='utf8'))) if J else J
KIND = dict(linden=0, birch=1, spruce=2, shrub=3, poplar=4, pine=5, willow=6, rowan=7, weed=8)
CLR = shapely.union_all([Polygon(o['p']).buffer(.3) for o in J if o['k'] == 'clear']) if any(o['k'] == 'clear' for o in J) else Polygon(); shapely.prepare(CLR)
free = lambda P: ~shapely.contains_xy(CLR, P[:, 0], P[:, 1])
CLT = CLR.buffer(4.5); shapely.prepare(CLT)                                             # деревьям с запасом: крона шире ствола


def trees(P, gz):
    """P: x y z высота поворот вид."""
    P = P[~shapely.contains_xy(CLT, P[:, 0], P[:, 1])] if len(P) else P; r = np.random.default_rng(5); T = sorted((o for o in J if o['k'] == 'tree'), key=lambda o: 'top' not in o); seen = []; out = []; TP = [o['p'] for o in T if 'top' in o]
    for o in T:
        if o['t'] == 'weed':
            if HARD and bare(np.array([o['p'][:2]], float))[0]: continue                      # бурьян не растёт на асфальте и дорожках
        elif any((o['p'][0]-a)**2+(o['p'][1]-b)**2 < 2.5 for a, b in seen) or 'top' not in o and any((o['p'][0]-a)**2+(o['p'][1]-b)**2 < 12 for a, b in TP): continue                # одно дерево из двух точек съёмки
        seen.append(o['p']); out.append((*o['p'], gz(*o['p'])-.08, o['h'], r.uniform(0, 6.283), KIND[o['t']]))
    return np.concatenate([P, np.array(out)]) if out else P


def poles(Y, gz):
    """Столбы на увиденных местах; провода перекидываются на соседние."""
    PO, WI, DR = np.array(Y['PO'], float), list(Y['WI']), list(Y['DR']); N = [o for o in J if o['k'] == 'pole']
    if not len(PO) or CLR.is_empty: return Y
    keep = free(PO); ix = np.cumsum(keep)-1; near = PO[keep]; WI = [(int(ix[a]), int(ix[b])) for a, b in WI if keep[a] and keep[b]]; DR = [(int(ix[d[0]]), *d[1:]) for d in DR if keep[d[0]]]; add = []
    for o in N:
        if any(np.hypot(o['p'][0]-a[0], o['p'][1]-a[1]) < 4 for a in add): continue
        j = np.argmin(np.hypot(PO[:, 0]-o['p'][0], PO[:, 1]-o['p'][1])); add.append((*o['p'], gz(*o['p']), PO[j, 3], float(o['t'] == 'wood'), PO[j, 5]))
    if add:
        A = np.concatenate([near, np.array(add)])
        for k in range(len(near), len(A)):
            u = np.array([np.cos(A[k, 3]), np.sin(A[k, 3])]); d = A[:, :2]-A[k, :2]; l = np.hypot(*d.T); s = d@u
            for sg in (1, -1):
                c = np.flatnonzero((s*sg > 8) & (l < 62) & (np.abs(d@[-u[1], u[0]]) < 14))
                if len(c): m = int(c[np.argmin(l[c])]); (min(k, m), max(k, m)) in WI or WI.append((min(k, m), max(k, m)))
        near = A
    return {**Y, 'PO': near, 'WI': WI, 'DR': DR}


def fences(F):
    """F: (точки, случайное число, вид). Записанные заборы получают четвёртым полем вид, цвет и высоту."""
    from shapely.geometry import LineString
    out = []
    for q in F:
        g = LineString(q[0]).difference(CLR); out += [(np.array(l.coords), *q[1:]) for l in shapely.get_parts(g) if l.geom_type == 'LineString' and l.length > .6] if shapely.intersects(CLR, LineString(q[0])) else [q]
    return out+[(np.array(o['p'], float), 1, 9, (o['t'], tuple(int(o['c'][i:i+2], 16)/255 for i in (1, 3, 5)), o['h'])) for o in J if o['k'] == 'fence']


SHED = [o for o in J if o['k'] == 'shed']
def yard(Y, gz):
    """Увиденные сараи, поленницы, грядки и теплицы (команда B в tools/fas.py) дописываются к условным. У сарая номер -1000-i это строка в SHED."""
    add = dict(SH=[], WP=[], BD=[], GH=[])
    for i, o in enumerate(SHED):
        x, y, a, L, W = o['x'], o['y'], o['a'], o['L'], o['W']; z = gz(x, y)
        if o['t'] == 'wood': add['WP'].append((x, y, z, a, min((2.5, 3.5, 5., 7.), key=lambda q: abs(q-L)), i % 4))
        elif o['t'] == 'bed': add['BD'].append((x, y, z, a, L, W, 100+i))
        elif o['t'] == 'glass': add['GH'].append((x, y, z, a))
        else: add['SH'].append((x, y, z, a, L, W, -1000-i))
    return {**Y, **{k: np.concatenate([np.asarray(Y[k], float).reshape(-1, len(v[0])), np.array(v, float)]) for k, v in add.items() if v}}


AREA = [(o['t'] if o['t'] != 'grass' or not o.get('m') else 'grass!', Polygon(o['p']).buffer(0)) for o in J if o['k'] == 'area']
_O = os.path.join(os.path.dirname(_F), 'osi.json')                                      # трава со спутника не закрывает проезд с обмеренной осью
if os.path.exists(_O): _R = shapely.union_all([shapely.LineString(q['p']).buffer(3.4) for v in json.load(open(_O, encoding='utf8')).values() for q in v]); AREA = [(t, p) for t, g in AREA for p in ([g] if t != 'grass' or not g.intersects(_R) else shapely.get_parts(g.difference(_R)).tolist()) if p.area > 1]
AREA = [('grass' if t == 'grass!' else t, g) for t, g in AREA]                                      # трава из tochki.txt (масштаб 0) подходит вплотную к обведённому асфальту
def hard():
    """Твёрдые площадки без травяных: что записано позже, лежит сверху."""
    out = []; done = Polygon()
    for t, g in AREA[::-1]:
        q = g.difference(done); done = done.union(g)
        if t != 'grass' and not q.is_empty: out.append(q)
    return out
HARD = hard()
def bare(P):
    """Точки земли под площадками: там трава не растёт."""
    m = np.zeros(len(P), bool)
    for g in HARD: m |= shapely.contains_xy(g.buffer(.4), P[:, 0], P[:, 1])
    return m


LUSH = shapely.union_all([g for t, g in AREA if t == 'grass']+[Polygon()]).difference(shapely.union_all(HARD+[Polygon()]).buffer(.5))
LUSH_ = LUSH.buffer(.75)                                                                # вместе с вершинами на самом краю: иначе узкий газон между дорогой и дорожкой выходит сухим
def lush(P):
    """Точки обмеренной травы: сплошная зелень без песчаных и голых пятен."""
    return shapely.contains_xy(LUSH_, P[:, 0], P[:, 1])


def nograss(v, F):
    """Вершины всех граней, которые задевают площадки."""
    m = np.zeros(len(v), bool); b = shapely.box(*v[:, :2].min(0), *v[:, :2].max(0)); G = [g for g in HARD if g.intersects(b)]
    if G: U = shapely.union_all(G); shapely.prepare(U); m[np.unique(F[shapely.intersects(U, shapely.polygons(v[F][:, :, :2]))])] = True
    return m
