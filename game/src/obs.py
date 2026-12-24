"""Увиденное на земле (data/ground.json, пишет tools/fas.py): деревья и заборы по месту, вокруг них условные убраны."""
import json, os, numpy as np, shapely
from shapely.geometry import Polygon
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'ground.json'); J = [o for v in json.load(open(_F, encoding='utf8')).values() for o in v] if os.path.exists(_F) else []
KIND = dict(linden=0, birch=1, spruce=2, shrub=3, poplar=4, pine=5, willow=6, rowan=7)
CLR = shapely.union_all([Polygon(o['p']).buffer(.3) for o in J if o['k'] == 'clear']) if any(o['k'] == 'clear' for o in J) else Polygon(); shapely.prepare(CLR)
free = lambda P: ~shapely.contains_xy(CLR, P[:, 0], P[:, 1])
CLT = CLR.buffer(4.5); shapely.prepare(CLT)                                             # деревьям с запасом: крона шире ствола


def trees(P, gz):
    """P: x y z высота поворот вид."""
    P = P[~shapely.contains_xy(CLT, P[:, 0], P[:, 1])] if len(P) else P; r = np.random.default_rng(5); T = [o for o in J if o['k'] == 'tree']; seen = []; out = []
    for o in T:
        if any((o['p'][0]-a)**2+(o['p'][1]-b)**2 < 2.5 for a, b in seen): continue                # одно дерево из двух точек съёмки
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


AREA = [(o['t'], Polygon(o['p']).buffer(0)) for o in J if o['k'] == 'area']
def bare(P):
    """Точки земли под площадками: там трава не растёт."""
    m = np.zeros(len(P), bool)
    for _, g in AREA: m |= shapely.contains_xy(g.buffer(.4), P[:, 0], P[:, 1])
    return m


def nograss(v, F):
    """Вершины всех граней, которые задевают площадки."""
    m = np.zeros(len(v), bool); b = shapely.box(*v[:, :2].min(0), *v[:, :2].max(0)); G = [g for _, g in AREA if g.intersects(b)]
    if G: U = shapely.union_all(G); shapely.prepare(U); m[np.unique(F[shapely.intersects(U, shapely.polygons(v[F][:, :, :2]))])] = True
    return m


def patches(gz, step=1.5):
    """Площадки кусочками по сетке, чтобы лежали по рельефу. -> вид, вершины, треугольники"""
    import mapbox_earcut as ec; done = Polygon()
    for t, g in AREA[::-1]:                                                                 # позже записанное сверху
        g = g.difference(done); done = done.union(g); V, F, n, low = [], [], 0, []; x0, y0, x1, y1 = g.bounds if not g.is_empty else (0, 0, 0, 0)
        for x in np.arange(x0, x1, step):
            for y in np.arange(y0, y1, step):
                for p in shapely.get_parts(shapely.clip_by_rect(g, x, y, x+step, y+step)):
                    if p.geom_type != 'Polygon' or p.area < 1e-3: continue
                    v = np.asarray(shapely.geometry.polygon.orient(Polygon(p.exterior)).exterior.coords)[:-1, :2]; ix = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3); a, b = v[ix[:, 1]]-v[ix[:, 0]], v[ix[:, 2]]-v[ix[:, 0]]; s = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; ix[s < 0] = ix[s < 0][:, ::-1]; V.append(v); F.append(ix+n); n += len(v)
        for p in shapely.get_parts(g) if V else []:                                          # край уходит в землю
            for q in (p.exterior, *p.interiors) if p.geom_type == 'Polygon' else ():
                c = shapely.get_coordinates(shapely.segmentize(q, step)); SK = np.concatenate([c, c]); m = len(c); V.append(SK); F.append(np.concatenate([[(n+j, n+m+j, n+m+j+1), (n+j, n+m+j+1, n+j+1)] for j in range(m-1)])); low.append((n+m, n+2*m)); n += 2*m
        if V:
            V = np.concatenate(V); Zv = np.array([gz(*q)+.06 for q in V])
            for a_, b_ in low: Zv[a_:b_] -= .4
            yield t, np.column_stack([V, Zv]), np.concatenate(F); continue
        if 0: yield t, np.column_stack([V, [gz(*q)+.06 for q in V]]), np.concatenate(F)
