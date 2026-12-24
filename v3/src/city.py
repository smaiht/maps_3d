"""Город на рельефе: земля одним слоем без наложений, вода, мост, посадка домов и деревьев.  Вход: v1 viewer.html (дома, деревья) + ustyug.json + terrain.npz"""
import json, math, os, sys
import numpy as np, shapely
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from kit import tri2, polys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc
import terrain as TR
RIV = -9.0
CLS = ['land', 'green', 'wood', 'road', 'path', 'sand', 'stream', 'hard']
COL = dict(land='#8b9862', green='#7f9e52', wood='#5f7440', road='#8b8b88', path='#b3a37f', sand='#b8a987', stream='#5f7f86', hard='#a9a59b')


def load(npz):
    d = np.load(npz); return float(d['x0']), float(d['y0']), float(d['step']), d['Z'].astype(float), dict(zip(d['lk'].tolist(), d['lv'].tolist()))


def rtin(T, weight, err):
    """Адаптивные треугольники по сетке высот (RTIN): крупные на ровном, мелкие на склонах и у воды."""
    Z = T[3]; n = 1024; G = np.pad(Z, ((0, n+1-Z.shape[0]), (0, n+1-Z.shape[1])), mode='edge'); W = np.pad(weight, ((0, n+1-Z.shape[0]), (0, n+1-Z.shape[1])), mode='constant', constant_values=0); E = np.zeros_like(G); f = G.ravel(); w = W.ravel(); e = E.ravel(); S = n+1
    levels = []; tri = np.array([[0, 0, n, n, n, 0], [n, n, 0, 0, 0, n]])            # a, b (гипотенуза), c
    for lv in range(2*10):
        levels.append(tri); ax, ay, bx, by, cx, cy = tri.T; mx, my = (ax+bx)//2, (ay+by)//2; tri = np.concatenate([np.column_stack([cx, cy, ax, ay, mx, my]), np.column_stack([bx, by, cx, cy, mx, my])])
    for k in range(len(levels)-1, -1, -1):
        ax, ay, bx, by, cx, cy = levels[k].T; mx, my = (ax+bx)//2, (ay+by)//2; m = my*S+mx; er = np.abs((f[ay*S+ax]+f[by*S+bx])/2-f[m])*w[m]
        if k < len(levels)-1:
            l = ((ay+cy)//2)*S+(ax+cx)//2; r = ((by+cy)//2)*S+(bx+cx)//2; er = np.maximum(er, np.maximum(e[l], e[r]))
        np.maximum.at(e, m, er)
    out = []; tri = levels[0]
    for k in range(len(levels)):
        ax, ay, bx, by, cx, cy = tri.T; mx, my = (ax+bx)//2, (ay+by)//2; sp = e[my*S+mx] > err; out.append(tri[~sp]); t = tri[sp]
        if not len(t): break
        ax, ay, bx, by, cx, cy = t.T; mx, my = (ax+bx)//2, (ay+by)//2; tri = np.concatenate([np.column_stack([cx, cy, ax, ay, mx, my]), np.column_stack([bx, by, cx, cy, mx, my])])
    else: out.append(tri)
    t = np.concatenate(out).reshape(-1, 3, 2); P = np.dstack([T[0]+t[:, :, 0]*T[2], T[1]+t[:, :, 1]*T[2], G[t[:, :, 1], t[:, :, 0]]]); return P


def layers(osm):
    """Непересекающиеся слои земли."""
    els = json.load(open(osm))['elements']; P = bc.PLATE; water, green, wood, hard, roads, streams, lakes = [], [], [], [], [], [], []
    for e in els:
        t = e.get('tags', {}); n, lu, le = t.get('natural'), t.get('landuse'), t.get('leisure')
        if 'building' in t or e['type'] == 'node': continue
        if t.get('highway') and t.get('area') != 'yes':
            c = bc.line_of(e.get('geometry', []))
            if len(c) > 1 and t.get('bridge') != 'yes': roads.append((t['highway'], LineString(c)))
            continue
        if t.get('waterway') == 'stream': streams.append(LineString(bc.line_of(e['geometry'])).buffer(1.2)); continue
        if t.get('barrier') or t.get('waterway'): continue
        g = bc.area_of(e)
        if g is None or g.is_empty: continue
        g = g.intersection(P)
        if n == 'water': (water if e['id'] in (915454, 19744253) else lakes).append((e['id'], g))
        elif n in ('wood', 'scrub') or lu == 'forest': wood.append(g)
        elif le in ('park', 'pitch', 'stadium') or lu in ('grass', 'meadow', 'cemetery') or n == 'grassland': green.append(g)
        elif t.get('highway') and t.get('area') == 'yes': hard.append(g)
    WD = dict(trunk=9, primary=9, secondary=8, tertiary=7.5, unclassified=6, residential=5.5, living_street=5, service=3.5, raceway=5); PD = dict(footway=1.8, path=1.2, steps=2, track=2.6, pedestrian=4, cycleway=2)
    river = unary_union([g for _, g in water]); W = unary_union([river, *[g for _, g in lakes]]); U = lambda L: unary_union(L) if L else Polygon()
    R = U([l.buffer(WD[k]/2, quad_segs=3) for k, l in roads if k in WD]).simplify(.08).difference(W); H = U(hard).difference(W).difference(R); D = U([l.buffer(PD[k]/2, cap_style=2, quad_segs=2) for k, l in roads if k in PD]).simplify(.06).difference(unary_union([W, R, H]))
    S = U(streams).difference(unary_union([W, R, H, D])); top = unary_union([R, H, D, S]); wd = U(wood).difference(unary_union([W, top])); gr = U(green).difference(unary_union([W, top, wd])); sand = river.buffer(7, quad_segs=2).difference(unary_union([W, top])).simplify(.2); wd = wd.difference(sand); gr = gr.difference(sand)
    return dict(green=gr, wood=wd, road=R, path=D, sand=sand, stream=S, hard=H), river, lakes, roads


def _cell(a):
    """Разрезать квадрат: рёбра рельефа + границы слоёв -> грани, каждая в одном треугольнике и одном слое."""
    b, tris, lay, hole = a; cell = box(*b); L = [cell.boundary]; tp = [Polygon(t[:, :2]) for t in tris]
    L += [p.boundary for p in tp]+[g.boundary for g in lay.values() if not g.is_empty]
    if not hole.is_empty: L.append(hole.boundary)
    u = shapely.unary_union(shapely.intersection(np.array(L, object), cell), grid_size=.004); F = [f for f in shapely.get_parts(shapely.polygonize([u])) if f.area > 2e-4]
    if not F: return None
    q = shapely.point_on_surface(np.array(F, object)); cls = np.zeros(len(F), int); keep = shapely.contains(cell, q)
    if not hole.is_empty: shapely.prepare(hole); keep &= ~shapely.contains(hole, q)
    for i, nm in enumerate(CLS):
        g = lay.get(nm)
        if g is not None and not g.is_empty: shapely.prepare(g); cls[shapely.contains(g, q)] = i
    tr = shapely.STRtree(tp); fi, ti = tr.query(q, predicate='within'); tri = np.full(len(F), -1); tri[fi] = ti; V, C, I = [], [], []; o = 0
    n = np.cross(tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0])
    for f, c, t, k in zip(F, cls, tri, keep):
        if not k or t < 0: continue
        v, ix = tri2(f); z = tris[t][0, 2]-(n[t, 0]*(v[:, 0]-tris[t][0, 0])+n[t, 1]*(v[:, 1]-tris[t][0, 1]))/n[t, 2]; V.append(np.column_stack([v, z])); C.append(np.full(len(v), c)); I.append(ix+o); o += len(v)
    if not V: return None
    V, C, I = np.concatenate(V), np.concatenate(C), np.concatenate(I); k = np.round(np.column_stack([V*200, C])).astype(np.int64); _, ix, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return V[ix], C[ix], inv.ravel()[I]


def river_all(osm): return unary_union([bc.area_of(e) for e in json.load(open(osm))['elements'] if e.get('id') in (915454, 19744253) and e['type'] == 'relation'])


def ground(osm, T, hole):
    lay, river, lakes, roads = layers(osm); x0, y0, s, Z = T[:4]; ny, nx = Z.shape; X, Y = np.meshgrid(x0+np.arange(nx)*s, y0+np.arange(ny)*s); pt = shapely.points(X.ravel(), Y.ravel())
    w = np.ones(Z.size); d = np.hypot(X.ravel()+100, Y.ravel()); w[d < 900] = 1.6; rb = river.boundary; shapely.prepare(rb); w[shapely.dwithin(pt, rb, 45)] = 3; big = unary_union([hole.buffer(60)]); shapely.prepare(big); w[shapely.contains(big, pt)] = 30; shapely.prepare(river); inr = river.buffer(-25); shapely.prepare(inr); w[shapely.contains(inr, pt)] = 0; t = rtin(T, w.reshape(Z.shape), .30)
    lo, hi = t[:, :, :2].min(1), t[:, :, :2].max(1); X0, Y0, X1, Y1 = bc.PLATE.bounds; t = t[(hi[:, 0] > X0) & (lo[:, 0] < X1) & (hi[:, 1] > Y0) & (lo[:, 1] < Y1)]; tp = shapely.polygons(t[:, :, :2]); print('рельеф: треугольников', len(t), flush=True)
    W = unary_union([river, *[g for _, g in lakes]]); hw = unary_union([W, hole]); tr = shapely.STRtree(tp); N = 12; J = []; gx, gy = np.linspace(X0, X1, N+1), np.linspace(Y0, Y1, N+1)
    names = list(lay); parts = {k: shapely.get_parts(lay[k]) for k in names}; st = {k: shapely.STRtree(parts[k]) for k in names}
    for i in range(N):
        for j in range(N):
            b = (gx[i], gy[j], gx[i+1], gy[j+1]); c = box(*b); L = {k: shapely.unary_union(shapely.intersection(parts[k][st[k].query(c)], c)) for k in names}; J.append((b, t[tr.query(c)], L, hw.intersection(c)))
    J.sort(key=lambda a: -sum(shapely.get_num_coordinates(g) for g in a[2].values()))
    with ProcessPoolExecutor(4) as ex: R = [r for r in ex.map(_cell, J) if r is not None]
    V, C, I = [], [], []; o = 0
    for v, c, ix in R: V.append(v); C.append(c); I.append(ix+o); o += len(v)
    V, C, I = np.concatenate(V), np.concatenate(C), np.concatenate(I); gyy, gxx = np.gradient(Z, s); g = (x0, y0, s); N_ = np.column_stack([-TR.sample((*g, gxx), V[:, 0], V[:, 1]), -TR.sample((*g, gyy), V[:, 0], V[:, 1]), np.ones(len(V))]); N_ /= np.linalg.norm(N_, axis=1)[:, None]
    wt = []                                                                                  # вода: плоские листы, край уходит под берег
    for q, z in [(river.buffer(3, quad_segs=2).intersection(bc.PLATE), RIV)]+[(g.buffer(2.5, quad_segs=2), T[4].get(i, 0)) for i, g in lakes]:
        for p in polys(q.simplify(.1)): v, ix = tri2(p); wt.append((np.column_stack([v, np.full(len(v), z)]), ix))
    o = 0; WV, WI = [], []
    for v, ix in wt: WV.append(v); WI.append(ix+o); o += len(v)
    return dict(V=V, C=C, I=I, N=N_), dict(V=np.concatenate(WV), I=np.concatenate(WI)), river_all(osm)


def bridge(T):
    """Автомобильный мост: плита, балки, опоры, перила. Высота по концам на рельефе."""
    a, b = map(np.array, TR.BRIDGE); h0 = float(TR.sample(T, *a)); h1 = TR.DECK_W; L = np.hypot(*(b-a)); t = (b-a)/L; n = np.array([-t[1], t[0]]); M = bc.Mesh(); z = lambda s: h0+(h1-h0)*s/L+1.1*math.sin(math.pi*min(1, max(0, s/L)))
    P = lambda s, u, dz: (*(a+t*s+n*u), z(s)+dz); S = np.linspace(-6, L+6, 25)
    def q(A, B, C, D, c): M.tris([[A, B, C], [A, C, D]], bc.rgb(c)); M.tris([[A, C, B], [A, D, C]], bc.rgb(c))
    for s0, s1 in zip(S[:-1], S[1:]):
        q(P(s0, -4.7, .03), P(s1, -4.7, .03), P(s1, 4.7, .03), P(s0, 4.7, .03), '#8b8b88')
        for u in (-6.2, 6.2):
            v = u*.76; q(P(s0, v, .22), P(s1, v, .22), P(s1, u, .22), P(s0, u, .22), '#b9b5aa'); q(P(s0, u, -.35), P(s1, u, -.35), P(s1, u, .24), P(s0, u, .24), '#a8a59c'); q(P(s0, u*.7, -2.6), P(s1, u*.7, -2.6), P(s1, u*.7, 0), P(s0, u*.7, 0), '#6f7f8a')
            for y in (.62, 1.0, 1.32): q(P(s0, u*.98, y-.03), P(s1, u*.98, y-.03), P(s1, u*.98, y+.03), P(s0, u*.98, y+.03), '#8f9aa0')
        q(P(s0, -4.4, -2.6), P(s1, -4.4, -2.6), P(s1, 4.4, -2.6), P(s0, 4.4, -2.6), '#5d6b75')
    for s in np.linspace(L*.12, L*.88, 7):
        c = a+t*s; r = Polygon([tuple(c+t*x+n*u) for x, u in ((-1.4, -4.4), (0, -6), (1.4, -4.4), (1.4, 4.4), (0, 6), (-1.4, 4.4))]); bc.extrude(M, r, RIV-3, z(s)-2.6, bc.rgb('#b3afa3'), bc.rgb('#b3afa3'))
    for s in np.arange(0, L, 4.0):
        for u in (-6.08, 6.08): q(P(s, u, .2), P(s+.12, u, .2), P(s+.12, u, 1.35), P(s, u, 1.35), '#8f9aa0')
    p, _, c, _ = M.arrays(); return p, np.round(c*255).astype('u1')


def seat(P, bid, T):
    """Дома: пол по высоте чуть выше середины пятна, нижняя кромка уходит в землю."""
    n = int(bid.max())+1; H = TR.sample(T, P[:, 0], P[:, 1]); low = P[:, 2] < .02; b = bid.astype(int); hi = np.full(n, -99.); lo = np.full(n, 99.); np.maximum.at(hi, b[low], H[low]); np.minimum.at(lo, b[low], H[low]); base = np.where(hi > -90, np.minimum(lo+.68*(hi-lo), lo+2.2), 0); z = P[:, 2]+base[b]; z[low] = np.minimum(H[low], base[b[low]])-.45
    Q = P.copy(); Q[:, 2] = z; return Q, base


def trees_v1(P, T):
    """Точки деревьев первой версии: x, y, высота, хвойное?, высота земли."""
    t = P.reshape(-1, 3, 3); up = t[:, 2, 2] > t[:, 0, 2]; a = t[up]; k = np.round(a[:, 2]*8).astype(int); _, i = np.unique(k, axis=0, return_index=True); a = a[i]; h = a[:, 2, 2]; con = a[:, 0, 2]/h < .3; return np.column_stack([a[:, 2, :2], h, con, TR.sample(T, a[:, 2, 0], a[:, 2, 1])])


def woods(osm, tr, T):
    """Большие леса гуще: ель, берёза, осина вперемешку, шаг около 13 м, просеки и дороги остаются."""
    lay, *_ = layers(osm); big = [p for p in polys(lay['wood']) if p.area > 2.5e4]; U = unary_union(big); shapely.prepare(U); tr = tr[~((tr[:, 3] > 0) & shapely.contains_xy(U, tr[:, 0], tr[:, 1]))]; r = np.random.default_rng(4); Q = []
    for p in big:
        q = p.buffer(-2.5); x0, y0, x1, y1 = p.bounds; gx, gy = np.meshgrid(np.arange(x0, x1, 13.), np.arange(y0, y1, 13.)); c = np.column_stack([gx.ravel(), gy.ravel()])+r.uniform(-5.5, 5.5, (gx.size, 2)); shapely.prepare(q); c = c[shapely.contains_xy(q, c[:, 0], c[:, 1]) & (r.random(len(c)) < .93)]; m = np.sin(c[:, 0]*.011+c[:, 1]*.007)+np.sin(c[:, 0]*.004-c[:, 1]*.013)+r.normal(0, .55, len(c)); Q.append(np.column_stack([c, r.uniform(11, 18, len(c)), m > -.35, TR.sample(T, c[:, 0], c[:, 1])]))
    return np.concatenate([tr, *Q])


def outskirts(osm, T, river):
    """Местность за краем плана: рельеф продлён, только луг, лес и река, чтобы не было обрыва."""
    X0, Y0, X1, Y1 = bc.PLATE.bounds; M = 7000; r = np.random.default_rng(2); A = box(X0-M, Y0-M, X1+M, Y1+M).difference(bc.PLATE); V, C, I = [], [], []; o = 0; W = river.intersection(A); g1 = np.unique(np.concatenate([np.linspace(X0-M, X0, 15), np.linspace(X0, X1, 27), np.linspace(X1, X1+M, 15)])); g2 = np.unique(np.concatenate([np.linspace(Y0-M, Y0, 15), np.linspace(Y0, Y1, 27), np.linspace(Y1, Y1+M, 15)]))
    def h(x, y):
        x, y = np.asarray(x), np.asarray(y); cx, cy = np.clip(x, X0, X1), np.clip(y, Y0, Y1); d = np.hypot(x-cx, y-cy); e = np.maximum(TR.sample(T, cx, cy), -5.5); far = 6+9*np.sin(x*.0009+1)*np.cos(y*.0011)+6*np.sin(x*.0021+y*.0017); w = np.clip(d/3500, 0, 1); return np.where(d < 1, e, e*(1-w)+np.maximum(far, -4)*w)
    shore = W.buffer(1)
    for a, b in zip(g1[:-1], g1[1:]):
        for c, d in zip(g2[:-1], g2[1:]):
            q = box(a, c, b, d).intersection(A)
            if q.area < 1: continue
            for p in polys(q.difference(W)):
                v, ix = tri2(p); z = h(v[:, 0], v[:, 1]); wd = math.sin(a*.0013+c*.0007)+math.sin(a*.0006-c*.0011) > -.2; s = shapely.contains_xy(shore, v[:, 0], v[:, 1]); z = np.where(s, RIV-.1, z); V.append(np.column_stack([v, z])); C.append(np.full(len(v), 2 if wd else 0)); I.append(ix+o); o += len(v)
    V, C, I = np.concatenate(V), np.concatenate(C), np.concatenate(I); f = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); f /= np.linalg.norm(f, axis=1)[:, None]; P = V[I].reshape(-1, 3); wv, wi = [], []; o = 0
    for p in polys(W.simplify(2)): v, ix = tri2(p); wv.append(np.column_stack([v, np.full(len(v), RIV)])); wi.append(ix+o); o += len(v)
    far = []                                                                                 # лес у горизонта: редкие деревья в ближних двух километрах
    for _ in range(9000):
        x, y = r.uniform(X0-2600, X1+2600), r.uniform(Y0-2600, Y1+2600)
        if (X0-8 < x < X1+8 and Y0-8 < y < Y1+8) or math.sin(x*.0013+y*.0007)+math.sin(x*.0006-y*.0011) < -.2: continue
        far.append((x, y))
    far = np.array(far); shapely.prepare(W); far = far[~shapely.contains_xy(W, far[:, 0], far[:, 1])]; tr = np.column_stack([far, r.uniform(12, 19, len(far)), r.random(len(far)) < .6, h(far[:, 0], far[:, 1])]); return dict(P=P, C=np.repeat(C[I[:, 0]], 3), wV=np.concatenate(wv), wI=np.concatenate(wi)), tr


if __name__ == '__main__':
    import time, street as ST, b101 as Q; from shapely import affinity
    t0 = time.time(); T = load(sys.argv[2]); hole = affinity.affine_transform(ST.PATCH, [Q.T[0], Q.NO[0], Q.T[1], Q.NO[1], *Q.C0]); g, w, _ = ground(sys.argv[1], T, hole); print('земля', len(g['V']), len(g['I']), np.bincount(g['C'][g['I'][:, 0]], minlength=8), 'вода', len(w['I']), round(time.time()-t0, 1), 'с'); p, c = bridge(T); print('мост', len(p)//3, TR.sample(T, -2045, 1207), TR.sample(T, -2499, 868))
