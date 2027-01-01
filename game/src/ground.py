"""Земля и дороги плитками 256 м: одна поверхность без щелей, граница каждой дороги проходит по рёбрам сетки.
  python ground.py ustyug.json DIR        DIR/relief.npy + net.pkl -> DIR/ground/*.npz (по плитке)"""
import json, math, os, pickle, sys, time
import numpy as np, cv2, shapely
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src'), os.path.join(HERE, '..', '..', 'v3', 'src')]
import build_city as bc, roads as RD, obs
from relief import Grid, X0, Y0, NX, NY, kerbed
from dem import raster
TS = 256; SURFS = ['asphalt', 'concrete', 'paving', 'planks', 'gravel', 'sand', 'dirt']; CLS = ['ground', 'bed']+SURFS+['kerb', 'f_asphalt', 'f_concrete', 'f_paving', 'f_planks', 'f_gravel', 'f_sand', 'f_dirt', 'ballast', 'pad']
U = lambda L, g=.01: shapely.union_all(np.array(L, object), grid_size=g) if len(L) else Polygon()
drive = lambda w: w['drive'] and not w['bridge'] and not w['tunnel']; foot = lambda w: not w['drive'] and not w['bridge'] and not w['tunnel']


def patch():
    """Подробный отрезок проспекта: там своя земля."""
    import street as ST, b101 as Q; from shapely import affinity
    return affinity.affine_transform(ST.PATCH, [Q.T[0], Q.NO[0], Q.T[1], Q.NO[1], *Q.C0]).buffer(0)


def partition(osm, N, hole):
    """Непересекающиеся полигоны: вода, дороги по покрытию, бордюр, тротуары, рельсы, дома."""
    HS = U([b['g'] for b in N['B']], .01); water = U([N['river'], *[g for _, g, _ in N['lakes']]]); L = {'bed': water}; used = unary_union([water, hole]); X, W = N['X'], N['W']
    for dr, pre in ((True, ''), (False, 'f_')):
        for s in SURFS:
            B = [LineString(X[w['i']]).buffer(w['w']/2, quad_segs=3, cap_style=1 if dr else 2) for w in W if w['s'] == s and (drive(w) if dr else foot(w))]
            if not B: continue
            g = U(B); g = g.buffer(2.4, quad_segs=2).buffer(-2.4, quad_segs=2) if dr and s in ('asphalt', 'gravel') else g; g = shapely.set_precision(g.simplify(.04).difference(used if not dr else U([used, HS])), .01); g = unary_union([p for p in bc.polys(g) if p.area > .8]); L[pre+s] = g; used = U([used, g])
        if dr:
            K = U([LineString(X[w['i']]).buffer(w['w']/2+.05, quad_segs=3) for w in W if drive(w) and kerbed(w)]); k = shapely.set_precision(L['asphalt'].buffer(.16, join_style=2).difference(U([used, U([L[q].buffer(.3) for q in ('gravel', 'dirt', 'concrete', 'paving') if q in L])])).intersection(K.buffer(1.5)), .005); L['kerb'] = unary_union([p for p in bc.polys(k) if p.area > .05]); used = U([used, L['kerb']], .005)
    if N.get('REV'):                                                                       # набережная: плиты откоса, смотровая площадка, каменная отсыпка
        for k, g in (('f_concrete', N['REV']['slab']), ('f_paving', N['REV']['pad'])): g = shapely.set_precision(g.difference(used), .01); L[k] = U([L[k], g]) if k in L else g; used = U([used, g])
        stone = shapely.set_precision(N['REV']['stone'].difference(used), .01); used = U([used, stone])
    for q in N.get('LV', []):                                                              # плиты на откосе земляной дамбы и лестница через неё
        if not q['slab'].is_empty: g = shapely.set_precision(q['slab'].difference(used), .01); L['f_concrete'] = U([L['f_concrete'], g]) if 'f_concrete' in L else g; used = U([used, g])
    rg = np.random.default_rng(3); sh = []                                                  # грунтовые обочины главных улиц: полоса 1.5-2.6 м с рваным краем
    for w in W:
        if not drive(w) or w['name'] not in RD.MAIN or w['s'] != 'asphalt' or kerbed(w) or np.hypot(w['p'][:, 0].mean()+100, w['p'][:, 1].mean()-100) > 2100: continue
        so = RD.SHOULDER.get(w['name'], 1.35); l = LineString(X[w['i']]); sh.append(l.buffer(w['w']/2+so, quad_segs=2, cap_style=2)); ss = np.arange(1, l.length-1, 2.6)
        if len(ss) > 1: c = shapely.get_coordinates(shapely.line_interpolate_point(l, ss)); t = np.gradient(c, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]]); sh += [Point(*(q+m*sd*(w['w']/2+so-.3))).buffer(v, quad_segs=2) for sd in (-1, 1) for q, m, v in zip(c, n, rg.uniform(.5, 1.75, len(c)))]
    if sh: g = U(sh).simplify(.12).difference(unary_union([used.buffer(.02), U([b['g'].buffer(.6, quad_segs=1) for b in N['B']], .05)])); g = unary_union([p for p in bc.polys(shapely.set_precision(g, .01)) if p.area > 1.5]); L['dirt'] = U([L['dirt'], g]) if 'dirt' in L else g; used = U([used, g]); print('обочины главных улиц, м2', round(g.area), flush=True)
    r = U([LineString(c[:, :2]).buffer(1.9, cap_style=2) for c in N['rail']]).difference(used) if N['rail'] else Polygon(); L['ballast'] = U([r, stone]) if N.get('REV') else r; used = U([used, r]); L['pad'] = U([b['g'] for b in N['B']]).difference(used)
    soft = U([LineString(X[w['i']]).buffer(w['w']/2, quad_segs=2) for w in W if drive(w) and w['s'] in ('gravel', 'dirt', 'sand') and w['k'] in ('residential', 'unclassified', 'tertiary', 'secondary')]); allr = U([L[k] for k in SURFS if k in L]); block = unary_union([U([b['g'].buffer(2.6, quad_segs=1) for b in N['B']], .05), allr.buffer(.35, quad_segs=1), used]); D = [soft.buffer(d, quad_segs=2).simplify(.08).boundary.difference(block) for d in (.75, 1.5, 2.9)]; hard = U([LineString(X[w['i']]).buffer(w['w']/2, quad_segs=2) for w in W if drive(w) and w['s'] in ('asphalt', 'concrete') and not kerbed(w)]); D.append(hard.buffer(1.9, quad_segs=2).simplify(.08).boundary.difference(block))
    return L, D


def lines_of(g):
    if g.is_empty: return []
    g = g.boundary if g.geom_type in ('Polygon', 'MultiPolygon', 'GeometryCollection') and g.geom_type != 'GeometryCollection' else g
    return [q for q in shapely.get_parts(g) if q.geom_type in ('LineString', 'LinearRing') and q.length > .02]


def zfun(G, F, W):
    kb = np.array([kerbed(w) for w in W]); sf = np.array([w['s'] in ('gravel', 'dirt', 'sand') and w['k'] in ('residential', 'unclassified', 'tertiary', 'secondary') for w in W])
    def z(x, y):
        h = G(x, y); hr, e, dc, s = F(x, y, k=8, r=22); wi = s[:, 8].astype(int); hr = hr-np.where(sf[wi], .03, .02)*np.clip(dc, 0, 5); near = (dc < 1e5) & (e < .6) & ~shapely.dwithin(HOLE[0], shapely.points(x, y), 17); up = np.where(kb[wi], np.where(e > .1, .12, 0), -.03*np.clip(e, 0, .6)); return np.where(near, hr+up, h), near, wi, np.clip(dc, 0, 30), np.clip(e, -30, 30)
    return z


def moved(d):
    """Дома с новым контуром или снесённые (data/outlines.json): прежние места и новые."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'outlines.json'); J = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {}; B = {str(b['id']): b['g'] for b in pickle.load(open(d+'/net.pkl', 'rb'))['B']}
    J = {i: o for i, o in J.items() if ('p' in o or 'gone' in o) and not ('p' in o and i in B and not o.get('gone') and B[i].equals(Polygon(o['p']).buffer(0)))}      # что рельеф уже знает, то не переезжает
    return [B[i] for i in J if i in B], [Polygon(o['p']).buffer(0) for o in J.values() if 'p' in o and not o.get('gone')]


def shift(parts, d):
    """Пятна под домами переезжают вместе с домами, на прежнем месте земля."""
    old, new = moved(d)
    if not old and not new: return parts
    A, B = shapely.union_all(old), shapely.union_all(new); ch = A.union(B); out = {}
    poly = lambda q: (q := shapely.get_parts(q))[(shapely.get_type_id(q) == 3) & (shapely.area(q) > .05)]
    for k, a in parts.items(): j = shapely.STRtree(a).query(ch, 'intersects'); out[k] = np.concatenate([np.delete(a, j), poly(shapely.difference(a[j], ch if k == 'pad' else B))])
    under = shapely.union_all(parts['pad'][shapely.STRtree(parts['pad']).query(A, 'intersects')]) if 'pad' in parts else Polygon(); free = under.intersection(A).difference(B); rest = under.difference(ch)
    out['pad'] = np.concatenate([out.get('pad', np.array([], object)), poly(shapely.set_precision(B, .01))]); out['ground'] = np.concatenate([out.get('ground', np.array([], object)), poly(shapely.set_precision(free.difference(rest), .01))]); return out


def lay(parts, d):
    """Увиденные площадки (data/ground.json) вырезаются из прежних покрытий: записанное позже сверху, дома и вода не тронуты."""
    parts = shift(parts, d)
    if not obs.AREA: return parts
    done = Polygon(); top = {}
    for t, g in obs.AREA[::-1]: top.setdefault('ground' if t == 'grass' else 'f_'+t, []).append(g.difference(done)); done = done.union(g)
    near = lambda k: [parts[k][j] for j in shapely.STRtree(parts[k]).query(done, 'intersects')] if k in parts else []; keep = shapely.union_all(near('bed')+near('pad')); out = {}
    for k, a in parts.items():
        if k in ('bed', 'pad'): out[k] = a; continue
        j = shapely.STRtree(a).query(done, 'intersects'); q = shapely.get_parts(shapely.difference(a[j], done)); out[k] = np.concatenate([np.delete(a, j), q[(shapely.get_type_id(q) == 3) & (shapely.area(q) > .05)]])
    for k, a in top.items(): q = shapely.get_parts(shapely.set_precision(shapely.union_all(a).difference(keep), .01)); out[k] = np.concatenate([out.get(k, np.array([], object)), q[(shapely.get_type_id(q) == 3) & (shapely.area(q) > .05)]])
    return {k: a for k, a in out.items() if len(a)}


def opory(Z):
    """Земля по высотам, снятым с панорамы (data/opory.json: точки x, y, высота над морем): внутри набора по треугольникам, к краю плавно в прежний рельеф. Нужно там, где съёмка дала горб от машины или кроны."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'opory.json')
    if not os.path.exists(f): return Z
    from scipy.interpolate import LinearNDInterpolator
    for o in json.load(open(f, encoding='utf8')):
        q = np.array(o['p'], float); h = shapely.MultiPoint(q[:, :2]).convex_hull; x0, y0, x1, y1 = (int(c) for c in h.bounds); i, j = np.mgrid[y0-Y0-1:y1-Y0+3, x0-X0-1:x1-X0+3]; P = np.column_stack([j.ravel()+X0, i.ravel()+Y0]).astype(float)
        z = LinearNDInterpolator(q[:, :2], q[:, 2])(P); k = np.clip(shapely.distance(h.boundary, shapely.points(P))/1.5, 0, 1)*~np.isnan(z); k = (k*k*(3-2*k)).reshape(i.shape); Z[i, j] = Z[i, j]*(1-k)+np.nan_to_num(z).reshape(i.shape)*k
    return Z


def verge(Z, N):
    """Обочина увиденных мест идёт вровень с дорогой: без ступеньки у края асфальта. Площадки ровняются общим размытием, и земля у дороги выходила на 0,2-0,3 м выше проезжей части."""
    Z = opory(Z)
    if not obs.AREA: return Z
    from relief import around
    W, X = N['W'], N['X']; kb = np.array([kerbed(w) for w in W]); sf = np.array([w['s'] in ('gravel', 'dirt', 'sand') and w['k'] in ('residential', 'unclassified', 'tertiary', 'secondary') for w in W]); F = RD.Field(N['S'])
    A = shapely.union_all([g for _, g in obs.AREA]).buffer(1.2); iy, ix = around([X[w['i']] for w in W if drive(w)], 13); x, y = ix+X0, iy+Y0; k = shapely.dwithin(N['hole'], shapely.points(x, y), 17); shapely.prepare(A); k = ~k & shapely.contains_xy(A, x, y); iy, ix, x, y = iy[k], ix[k], x[k], y[k]
    for a in range(0, len(x), 500000):
        q = slice(a, a+500000); hr, e, dc, s = F(x[q], y[q], k=8, r=22); wi = s[:, 8].astype(int); z = Z[iy[q], ix[q]]; hr = hr-np.where(sf[wi], .03, .02)*np.clip(dc, 0, 5); up = np.where(kb[wi], .12, 0.); t = np.clip(e, 0, 8); d = .05*t+.022*t*t
        Z[iy[q], ix[q]] = np.where((dc > 1e5) | (e > 8), z, np.where(e <= 0, hr, np.clip(z, hr+up-.04-.05*t-.15*t*t, hr+up+.05+d)))
    return Z


def flat(d, fresh=False):
    """Рельеф под увиденными площадками ровный: съёмка со спутника даёт там бугры до метра от деревьев и домов. relief0.npy исходный, relief.npy с правкой."""
    a, b = d+'/relief0.npy', d+'/relief.npy'
    if fresh or not os.path.exists(a): Z = np.load(b); np.save(a, Z)
    else: Z = np.load(a)
    N = pickle.load(open(d+'/net.pkl', 'rb')); old = set(N.get('AREA', ())); np.save(d+'/relief_.npy', verge(level(Z, [g for t, g in obs.AREA if t != 'grass' and g.wkt not in old], [q['g'] for q in N['B']]), {'hole': patch(), **N})); os.replace(d+'/relief_.npy', b)


def level(Z, P, HB):
    """Земля под площадками P ровная, под домами HB съёмке не верим."""
    if not len(P): return Z
    H = shapely.STRtree(HB); A = shapely.union_all(P); S = 6.
    for g in shapely.get_parts(A.buffer(4)):                             # каждое пятно своим окном
        x0, y0, x1, y1 = (int(q) for q in g.bounds); i0, j0, i1, j1 = max(0, y0-Y0-20), max(0, x0-X0-20), min(NY, y1-Y0+21), min(NX, x1-X0+21); W = Z[i0:i1, j0:j1].astype('f8'); xs, ys = np.meshgrid(np.arange(j0, j1)+X0, np.arange(i0, i1)+Y0); near = [HB[k].buffer(1.) for k in H.query(box(x0-20, y0-20, x1+20, y1+20))]; ok = np.ones(W.shape) if not near else 1.-shapely.contains_xy(shapely.union_all(near), xs, ys)
        B = lambda q: cv2.GaussianBlur(q, (0, 0), S, borderType=cv2.BORDER_REPLICATE); den = B(ok); sm = np.where(den > .03, B(W*ok)/np.maximum(den, .03), W); inn = shapely.contains_xy(A, xs, ys).astype('f8'); w = np.clip(cv2.GaussianBlur(cv2.dilate(inn, np.ones((3, 3))), (0, 0), 1.6)*1.3, 0, 1); w = w*w*(3-2*w); Z[i0:i1, j0:j1] = W*(1-w)+sm*w
    return Z


def signs(d):
    """Плитка -> отпечаток её площадок: пересчитывать только изменившиеся."""
    import hashlib; S = {}
    old, new = moved(d)
    for t, g in [*obs.AREA, *(('old', g) for g in old), *(('new', g) for g in new)]:
        x0, y0, x1, y1 = g.buffer(7).bounds if not g.is_empty else (0, 0, -1, -1)
        for i in range(int((y0-Y0)//TS), int((y1-Y0)//TS)+1):
            for j in range(int((x0-X0)//TS), int((x1-X0)//TS)+1): S.setdefault(f'{i},{j}', []).append((t, g.wkt))
    return {k: hashlib.md5(repr(v).encode()).hexdigest() for k, v in S.items()}


G_ = {}; HOLE = [Polygon()]
def init(d, osm):
    N = pickle.load(open(d+'/net.pkl', 'rb')); Z = np.load(d+'/relief.npy', mmap_mode='r'); L, D = pickle.load(open(d+'/part.pkl', 'rb')); parts = lay({k: shapely.get_parts(L[k]) for k in L if not L[k].is_empty}, d); ln = np.array([q for k in sorted(parts, key=lambda k: k == 'pad') for q in shapely.get_parts(shapely.boundary(parts[k])) if q.length > .02], object); dl = np.array([q for q in shapely.get_parts(D) for q in shapely.get_parts(q)], object)
    HOLE[0] = N['hole']; shapely.prepare(HOLE[0]); G_.update(N=N, Z=Z, G=Grid(Z), F=RD.Field(N['S']), parts={k: (p, shapely.STRtree(p)) for k, p in parts.items()}, ln=ln, lt=shapely.STRtree(ln), dl=dl, dt=shapely.STRtree(dl), hole=N['hole'], cov=np.load(d+'/cover.npy', mmap_mode='r'))
    c = np.concatenate([np.column_stack([N['X'][w['i']], np.zeros(len(w['i']))]) for w in N['W'] if drive(w)]); G_['cl'] = c[:, :2]; G_['ax'] = np.array([LineString(N['X'][w['i']]) for w in N['W'] if drive(w) and len(w['i']) > 1], object); G_['at'] = shapely.STRtree(G_['ax']); G_['z'] = zfun(G_['G'], G_['F'], N['W'])


def tile(a):
    import bpy; from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    d, ti, tj = a; x0, y0 = X0+tj*TS, Y0+ti*TS; b = box(x0, y0, x0+TS, y0+TS); Z = np.asarray(G_['Z'][ti*TS:(ti+1)*TS+1, tj*TS:(tj+1)*TS+1], float); hole = G_['hole']
    if hole.contains(b): return ti, tj, 0
    V, E = [], []; nv = 0
    def poly(L, seg):
        nonlocal nv
        for q in L:
            for r in shapely.get_parts(shapely.clip_by_rect(q, x0, y0, x0+TS, y0+TS)):
                if r.geom_type != 'LineString' or r.length < .02: continue
                c = shapely.get_coordinates(shapely.segmentize(r, seg)); V.append(c); E.append(np.column_stack([np.arange(len(c)-1), np.arange(1, len(c))])+nv); nv += len(c)
    poly(G_['ln'][G_['lt'].query(b)], 7.); poly(G_['dl'][G_['dt'].query(b)], 7.); poly(G_['ax'][G_['at'].query(b)], 12.); poly([q for q in lines_of(hole.intersection(b.buffer(1)))], 7.) if hole.intersects(b) else None
    t = np.arange(0, TS+1, 8.); s = np.concatenate([np.column_stack([x0+t, y0+0*t]), np.column_stack([x0+t, y0+TS+0*t]), np.column_stack([x0+0*t, y0+t]), np.column_stack([x0+TS+0*t, y0+t])]); V.append(s); nv += len(s); c = [(x0, y0), (x0+TS, y0), (x0+TS, y0+TS), (x0, y0+TS)]; V.append(np.array(c, float)); E.append(np.array([[0, 1], [1, 2], [2, 3], [3, 0]])+nv); nv += 4
    cov = np.asarray(G_['cov'][ti*TS//4:(ti+1)*TS//4, tj*TS//4:(tj+1)*TS//4]); town = cov[..., 0].mean() > 20; tol = np.where(cov[..., 1] > 128, .30, .09 if town else .16); near = np.asarray(G_['cov'][ti*TS//4:(ti+1)*TS//4, tj*TS//4:(tj+1)*TS//4, 4]) > 0; P = []
    act = np.ones((8, 8), bool); st = 32
    while st >= 2:                                                                        # дробим клетку, пока ошибка больше допуска
        n = TS//st; C = Z[::st, ::st]; f = np.arange(st+1)/st; K = act.nonzero(); 
        if not len(K[0]): break
        i, j = K; B = (C[i, j][:, None, None]*(1-f)[None, :, None]*(1-f)[None, None]+C[i, j+1][:, None, None]*(1-f)[None, :, None]*f[None, None]+C[i+1, j][:, None, None]*f[None, :, None]*(1-f)[None, None]+C[i+1, j+1][:, None, None]*f[None, :, None]*f[None, None]); ii = i[:, None, None]*st+np.arange(st+1)[None, :, None]; jj = j[:, None, None]*st+np.arange(st+1)[None, None]; er = np.abs(Z[ii, jj]-B).max((1, 2)); q = max(1, st//4); tl = tol[(i*st+st//2)//4, (j*st+st//2)//4]; nr = near[(i*st+st//2)//4, (j*st+st//2)//4] & (st <= 8); sp = (er > tl*(1 if st > 4 else 1.7)) & ~nr
        P.append(np.column_stack([j*st, i*st])[~sp]); P.append(np.column_stack([j*st+st/2, i*st+st/2])[~sp & (er > .05)]) if st > 2 else None
        if st == 2: P.append(np.column_stack([j*st, i*st])); break
        nx = np.zeros((n*2, n*2), bool)
        for u in (0, 1):
            for v in (0, 1): nx[i[sp]*2+u, j[sp]*2+v] = True
        act = nx; st //= 2
    p = np.unique(np.concatenate(P), axis=0)+[x0, y0]; p = p[(p[:, 0] > x0+1) & (p[:, 0] < x0+TS-1) & (p[:, 1] > y0+1) & (p[:, 1] < y0+TS-1)]; fe = G_['F'](p[:, 0], p[:, 1], k=6, r=20)[1]; p = p[(fe > 3.2) | (fe < -9)]
    if len(V) > 2: tr = shapely.STRtree(shapely.points(np.concatenate(V))); _, dd = tr.query_nearest(shapely.points(p), return_distance=True, all_matches=False); p = p[dd > .8]
    cl = G_['cl']; cl = cl[(cl[:, 0] > x0+.5) & (cl[:, 0] < x0+TS-.5) & (cl[:, 1] > y0+.5) & (cl[:, 1] < y0+TS-.5)]; V += [p, cl]; V = np.concatenate(V); E = np.concatenate(E)
    o = V-[x0, y0]; r = delaunay_2d_cdt([Vector(q) for q in o], E.tolist(), [], 0, 2e-3, False); v = np.array([tuple(q) for q in r[0]])+[x0, y0]; f = np.array(r[2]); cen = v[f].mean(1); cls = np.zeros(len(f), 'u1'); pt = shapely.points(cen)
    for k, (prt, tre) in G_['parts'].items():
        c = tre.query(b)
        if not len(c): continue
        g = cut_(prt[c], x0, y0) if len(c) < 400 or k != 'pad' else shapely.multipolygons(prt[c]); shapely.prepare(g); cls[shapely.contains(g, pt)] = CLS.index(k)
    keep = np.ones(len(f), bool)
    if hole.intersects(b): h = hole.intersection(b.buffer(1)); shapely.prepare(h); keep = ~shapely.contains(h, pt)
    f, cls = f[keep], cls[keep]; a_, b_ = v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]; ar = a_[:, 0]*b_[:, 1]-a_[:, 1]*b_[:, 0]; f[ar < 0] = f[ar < 0][:, ::-1]; f, cls = f[np.abs(ar) > 1e-5], cls[np.abs(ar) > 1e-5]; z, nr, wi, dc_, e_ = G_['z'](v[:, 0], v[:, 1])
    bed = np.zeros(len(v), bool); bed[f[cls == 1]] = True; z = np.where(bed, G_['G'](v[:, 0], v[:, 1]), z); s = 1.; G = G_['G']; nx = (G(v[:, 0]-s, v[:, 1])-G(v[:, 0]+s, v[:, 1]))/2; ny = (G(v[:, 0], v[:, 1]-s)-G(v[:, 0], v[:, 1]+s))/2; n = np.column_stack([nx, ny, np.ones(len(v))]); n /= np.linalg.norm(n, axis=1)[:, None]
    ci = np.clip(((v[:, 1]-Y0)/4).astype(int), 0, G_['cov'].shape[0]-1), np.clip(((v[:, 0]-X0)/4).astype(int), 0, G_['cov'].shape[1]-1); np.savez(f'{d}/ground/{ti:02d}_{tj:02d}.npz', v=np.column_stack([v, z]).astype('f8'), n=n.astype('f4'), f=f.astype('i4'), c=cls, w=np.asarray(G_['cov'])[ci][:, :4], r=np.column_stack([dc_, e_]).astype('f4')); return ti, tj, len(f)


def cut_(p, x0, y0):
    """Обрезка по плитке: быстрая, а если она даёт битый контур, то точная."""
    try: return shapely.union_all(shapely.clip_by_rect(p, x0-.5, y0-.5, x0+TS+.5, y0+TS+.5))
    except shapely.errors.GEOSException: return shapely.union_all(shapely.intersection(shapely.make_valid(p), box(x0-.5, y0-.5, x0+TS+.5, y0+TS+.5)))


def cover(osm, N):
    """Что растёт: доли огород, лес, песок, луг на сетке 4 м (плавные переходы) + близость дорог."""
    els = json.load(open(osm))['elements']; sh = (NY//4, NX//4); M = {k: [] for k in ('yard', 'wood', 'sand', 'meadow', 'lawn')}
    for e in els:
        t = e.get('tags', {}); n, lu, le = t.get('natural'), t.get('landuse'), t.get('leisure')
        if e['type'] == 'node' or 'building' in t: continue
        k = 'wood' if n in ('wood', 'scrub') or lu in ('forest', 'cemetery') else 'yard' if lu in ('residential', 'garages', 'industrial', 'commercial', 'retail') else 'sand' if n in ('beach', 'sand') else 'lawn' if le in ('park', 'pitch', 'stadium', 'garden') or lu == 'grass' else 'meadow' if lu in ('meadow', 'farmland') or n == 'grassland' else None
        if k: g = bc.area_of(e); M[k].append(g) if g is not None and not g.is_empty else None
    R = lambda L, b=0: raster(unary_union(L).buffer(b), X0+2, Y0+2, 4., sh).astype('f4') if L else np.zeros(sh, 'f4'); B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); Z = np.load(N['d']+'/relief.npy', mmap_mode='r')[2:NY:4, 2:NX:4]; rv = cv2.distanceTransform((R([N['river']]) < .5).astype('u1'), cv2.DIST_L2, 5)*4
    lawn = R(M['lawn']); wood = R(M['wood']); yard = R(M['yard'])*(1-lawn); bl = B(R([U([b['g'] for b in N['B']], .1)]), 5); yard = np.clip(yard*(.25+bl*3.2), 0, 1)*(1-wood); low = np.clip((56.2-cv2.dilate(np.asarray(Z, 'f4'), np.ones((21, 21), 'u1')))/1.5, 0, 1); sand = np.clip(np.maximum(R(M['sand'])*np.maximum(low, .35), low*np.clip((26-rv)/14, 0, 1)*np.clip((53.6-np.asarray(Z))/1.2, 0, 1)), 0, 1); mead = np.clip(1-lawn-R(M['yard']), 0, 1)*(1-wood)
    rd = R([U([LineString(N['X'][w['i']]).buffer(w['w']/2+3.4) for w in N['W'] if drive(w)], .1)]); return np.dstack([B(yard, 1.2)*255, B(wood, 1.)*255, B(sand, .8)*255, B(mead, 1.5)*255, rd*255]).astype('u1')


def main():
    t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True); osm, d = sys.argv[1:3]; only = [tuple(map(int, q.split(','))) for q in sys.argv[3:] if ',' in q]; os.makedirs(d+'/ground', exist_ok=True); os.environ['USTYUG_OSM'] = osm; S1 = signs(d); sf = d+'/ground/obs.json'
    if '--flat' in sys.argv: return flat(d, True)
    if '--obs' in sys.argv:                                                                # только плитки, где изменились площадки
        S0 = json.load(open(sf)) if os.path.exists(sf) else {}; only = [tuple(map(int, k.split(','))) for k in {*S0, *S1} if S0.get(k) != S1.get(k)]
        if not only: return
        flat(d)
        if len(only) < 5: init(d, osm); [tile((d, *k)) for k in only]; json.dump(S1, open(sf, 'w')); say('земля заново, плиток', len(only)); return
    if '--reuse' not in sys.argv and '--obs' not in sys.argv:
        N = pickle.load(open(d+'/net.pkl', 'rb')); N['d'] = d; N['hole'] = patch(); L, D = partition(osm, N, N['hole']); pickle.dump((L, D), open(d+'/part.pkl', 'wb')); say('полигоны', {k: round(v.area) for k, v in L.items()}); np.save(d+'/cover.npy', cover(osm, N)); pickle.dump(N, open(d+'/net.pkl', 'wb')); say('покрытие')
    J = [(d, i, j) for i in range(NY//TS) for j in range(NX//TS) if not only or (i, j) in only]; n = 0
    with ProcessPoolExecutor(int(os.environ.get('USTYUG_JOBS', 4)), mp_context=__import__('multiprocessing').get_context('spawn'), initializer=init, initargs=(d, osm)) as ex:
        for k, r in enumerate(ex.map(tile, J, chunksize=1 if only else 3)):
            n += r[2]; print(r, round(time.time()-t0, 1), flush=True) if only else None
            if k % 100 == 99: say(k+1, 'плиток, треугольников', n)
    if not only or '--obs' in sys.argv: json.dump(S1, open(sf, 'w'))
    say('готово, треугольников', n)


if __name__ == '__main__': main()
