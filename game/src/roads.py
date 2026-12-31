"""Дорожная сеть: продольный профиль каждой улицы, ширина, покрытие, полотно на рельефе (насыпь, выемка, обочина, кювет).
Геометрия и покрытие из OpenStreetMap (ODbL). Ширины, если их нет в OSM, приняты по классу дороги."""
import json, math, os, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc
DRIVE = ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'track', 'raceway'); FOOT = ('footway', 'path', 'steps', 'pedestrian', 'cycleway')
#        ширина полотна, обочина, сглаживание профиля м, предельный уклон
CLASS = dict(trunk=(8.0, 1.6, 70, .06), primary=(8.0, 1.2, 60, .07), secondary=(7.5, 1.0, 45, .08), tertiary=(7.0, .9, 40, .08), unclassified=(6.0, .8, 32, .10), residential=(5.2, .7, 26, .11), living_street=(5.0, .4, 26, .11), service=(3.4, .4, 14, .14), track=(2.6, .3, 14, .16), raceway=(5.0, .5, 20, .1), footway=(1.8, .15, 7, .22), path=(1.1, .1, 5, .35), steps=(2.0, .1, 3, .8), pedestrian=(4.0, .2, 14, .12), cycleway=(2.0, .2, 10, .14))
SURF = dict(asphalt='asphalt', concrete='concrete', paving_stones='paving', paved='asphalt', wood='planks', unpaved='gravel', ground='dirt', gravel='gravel', earth='dirt', dirt='dirt', compacted='gravel', sand='sand')
SURF['concrete:lanes'] = 'concrete'
DEF = dict(trunk='asphalt', primary='asphalt', secondary='asphalt', tertiary='asphalt', unclassified='gravel', residential='gravel', living_street='asphalt', service='gravel', track='dirt', raceway='dirt', footway='paving', path='dirt', steps='concrete', pedestrian='paving', cycleway='asphalt')


# улицы центра, как их видно в панорамах: тротуары с обеих сторон, наименьшая густота рядов деревьев
MAIN = {'Красная улица': ('paving', .85), 'Советский проспект': ('paving', .7), 'Красноармейская улица': ('asphalt', .8), 'улица Виноградова': ('asphalt', .85), 'улица Кузнецова': ('asphalt', .7), 'улица Павла Покровского': ('asphalt', .45), 'улица Осипенко': ('dirt', .5), 'улица Луначарского': ('paving', .5), 'улица Шилова': ('paving', .8), 'улица Кирова': ('paving', .6), 'улица Дежнёва': ('asphalt', .75), 'улица Копылова': ('asphalt', .4), 'улица А.Угловского': ('dirt', .55), 'улица Сахарова': ('asphalt', .6), 'улица Васендина': ('dirt', .85), 'улица Энгельса': ('dirt', .5), 'улица Неводчикова': ('asphalt', .7), 'Заовражская улица': ('asphalt', .3), 'Гледенская улица': ('asphalt', .2)}

# густота рядов деревьев по обе стороны, как в панорамах (0..1); остальные улицы по съёмке и по типу
ROWS = {'Рабочая улица': .75, 'Советский проспект': .85, 'улица Шмидта': .15, 'улица Шалаурова': .85, 'улица Атласова': .65, 'улица Победы': .6, 'улица Водников': .8, 'улица Пушкариха': .55, 'улица Нахимова': .85, 'улица Шумилова': .4, 'улица Щелкунова': .55, 'Краснофлотская улица': .3, 'переулок Чехова': .5, 'улица Космонавтов': .5, 'Кооперативная улица': .4, 'Луговая улица': .35, 'Гончарный переулок': .4, 'улица Кузнецова': .75, 'улица Пушкина': .6, 'улица М.Горького': .7, 'улица Горького': .7, 'улица Луначарского': .55, 'Шильниковского улица': .5, 'улица Шильниковского': .5}
SHOULDER = {'Заовражская улица': 2.4, 'улица Неводчикова': 2.7, 'улица Васендина': 1.6, 'улица Энгельса': 1.6, 'улица А.Угловского': 1.6, 'улица Кирова': 2.4, 'улица Дежнёва': 2.7, 'улица Кузнецова': 2.7, 'улица Осипенко': 2.1, 'улица Луначарского': 1.7, 'улица Павла Покровского': 1.7}                          # ширина грунтовой обочины по панорамам, остальные 1.35


def walks(els, W):
    """Тротуары главных улиц, которых нет в OSM: параллельно проезжей части за полосой деревьев, у близких домов прижаты к дороге."""
    B = [g for e in els if e['type'] != 'node' and 'building' in e.get('tags', {}) for g in [bc.area_of(e)] if g is not None and g.area > 12]; tb = shapely.STRtree(B); have = [LineString(w['p']) for w in W if not w['drive'] and w['k'] in ('footway', 'pedestrian', 'steps')]; th = shapely.STRtree(have); road = unary_union([LineString(w['p']).buffer(w['w']/2+.4, cap_style=2) for w in W if w['drive'] and w['k'] not in ('service', 'track')]); out = []; nid = -1
    for w in W:
        if w['name'] not in MAIN or w['bridge'] or w['tunnel'] or w['s'] != 'asphalt' or np.hypot(w['p'][:, 0].mean()+100, w['p'][:, 1].mean()-100) > 2100: continue
        l = LineString(w['p'])
        if l.length < 14: continue
        s = np.arange(3, l.length-2, 5.); c = np.array([l.interpolate(q).coords[0] for q in s]); a = np.array([l.interpolate(max(0, q-2)).coords[0] for q in s]); b = np.array([l.interpolate(min(l.length, q+2)).coords[0] for q in s]); t = (b-a)/np.maximum(np.hypot(*(b-a).T), 1e-6)[:, None]
        for sd in (-1, 1):
            n = np.column_stack([-t[:, 1], t[:, 0]])*sd; o = np.full(len(s), w['w']/2+5.); m = np.ones(len(s), bool)
            for k in range(len(s)):
                ray = LineString([c[k], c[k]+n[k]*(w['w']/2+9)]); j = tb.query(ray, predicate='intersects')
                if len(j): d = min(ray.intersection(B[q]).distance(Point(*c[k])) for q in j); o[k] = min(o[k], max(d-1.3, w['w']/2+1.3)); m[k] = d > w['w']/2+2.
                q = Point(*(c[k]+n[k]*o[k])); j = th.query(q.buffer(4.5), predicate='intersects'); m[k] &= not len(j)
            o = np.minimum(o, np.convolve(np.pad(o, 2, 'edge'), np.ones(5)/5, 'valid')); P = c+n*o[:, None]; k = 0
            while k < len(s):
                e = k
                while e < len(s) and m[e]: e += 1
                if e-k > 2:
                    for g in shapely.get_parts(LineString(P[k:e]).difference(road)):
                        if g.geom_type == 'LineString' and g.length > 8: q = np.array(g.coords); out.append(dict(id=-10**9+nid, k='footway', s=MAIN[w['name']][0], w=2.0, name='', n=list(range(nid-len(q), nid)), p=q, bridge=False, tunnel=False, side=True, drive=False)); nid -= len(q)+1
                k = max(e, k+1)
    return out


def osi(W):
    """Ось улицы, снятая со спутника и панорам точнее OSM (data/osi.json): узлы в 9 м от неё садятся на ломаную, между ними добавлены её вершины."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'osi.json')
    if not os.path.exists(f): return W
    nid = -2*10**9; mv = {}
    for name, L in json.load(open(f, encoding='utf8')).items():
        for o in L:
            l = LineString(o['p']); V = np.array(o['p'], float); vs = np.array([l.project(shapely.Point(v)) for v in V])
            for w in W:
                if w['name'] != name or not w['drive'] or w['side']: continue
                n, p, prev = [], [], None
                for a, q in zip(w['n'], w['p']):
                    pt = shapely.Point(q); s = l.project(pt); on = l.distance(pt) < o.get('r', 9) and .5 < s < l.length-.5; z = np.array(l.interpolate(s).coords[0]) if on else q
                    if on: mv[a] = z
                    if p and abs(s-prev) > 1:                                                 # вершины ломаной, лежащие вдоль этого отрезка улицы
                        g = LineString([p[-1], z]); k = [j for j in range(len(V)) if min(prev, s)-.01 <= vs[j] <= max(prev, s)+.01 and g.distance(shapely.Point(V[j])) < o.get('r', 9) and min(np.hypot(*(V[j]-p[-1])), np.hypot(*(V[j]-z))) > .8]
                        for j in (k if s > prev else k[::-1]): n.append(nid); p.append(V[j]); nid -= 1
                    n.append(a); p.append(z); prev = s
                w['n'], w['p'] = n, np.array(p)
    for w in W: w['p'] = np.array([mv.get(a, q) for a, q in zip(w['n'], w['p'])])
    return W


def load(osm):
    els = json.load(open(osm))['elements']; W = []
    for e in els:
        t = e.get('tags', {}); k = t.get('highway')
        if e['type'] != 'way' or k not in CLASS or t.get('area') == 'yes' or 'geometry' not in e: continue
        p = np.array(bc.line_of(e['geometry']))
        if len(p) < 2: continue
        s = SURF.get(t.get('surface'), DEF[k]); w = CLASS[k][0]
        if k in ('residential', 'unclassified') and s != 'asphalt': w -= .6
        if t.get('width'):
            try: w = float(t['width'])
            except ValueError: pass
        elif t.get('lanes') and k in ('trunk', 'primary', 'secondary', 'tertiary'): w = max(w, 3.6*float(t['lanes']))
        if e['id'] == 973257777: s, w = 'gravel', 4.4                                     # по дамбе, за деревянной загородкой у дома 13 асфальта нет
        elif e['id'] == 798808282: w = 5.
        elif 'абереж' in t.get('name', '') and s == 'asphalt' and np.hypot(*p.mean(0)) < 1300: w = 9.       # по панораме набережная шире обычной улицы
        W.append(dict(id=e['id'], k=k, s=s, w=w, name=t.get('name', ''), n=e['nodes'], p=p, bridge='bridge' in t, tunnel=t.get('tunnel') == 'yes', side=t.get('footway') == 'sidewalk', drive=k in DRIVE))
    # набережная у музея: на панораме дорога идёт по бровке откоса, в OSM её ось прижата к домам; сдвиг 13 м к реке, плавно сходит на нет к концам
    sh = {}
    for w in W:
        if w['id'] in (978533138, 978533139):
            w['w'] = 9.; w['name'] = w['name'] or 'Набережная улица'; l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(w['p'], axis=0).T))]); k = np.clip((l[-1]-l)/45, 0, 1) if w['id'] == 978533138 else np.clip(l/(l[-1]*.8), 0, 1); [sh.__setitem__(n, max(sh.get(n, 0), v)) for n, v in zip(w['n'], k)]
    for w in W: w['p'] = np.array([q+np.array([-8.05, -10.3])*sh.get(n, 0) for n, q in zip(w['n'], w['p'])])
    sh_ = shore()
    if sh_ is not None:                                                                  # дорожка по дамбе прижата к верхней кромке плит, в OSM она местами идёт по откосу
        E, n = sh_['E'], sh_['n']; tr = cKDTree(E); done = {}
        for w in W:
            if w['id'] != sh_['path']: continue
            for k, nid in enumerate(w['n']):
                d, j = tr.query(w['p'][k])
                if d < 25: f = min(1., np.hypot(*(w['p'][k]-w['p'][0]))/40); done[nid] = w['p'][k]*(1-f)+(E[j]-n[j]*(w['w']/2+.25))*f
        for w in W: w['p'] = np.array([done.get(a_, q) for a_, q in zip(w['n'], w['p'])])
    for q in levees():                                                                   # колея по гребню дамбы
        if q['track']: p = q['E'][4:-4:4]; W.append(dict(id=q['id'], k='path', s='dirt', w=q['track'], name='', n=[q['id']*1000-j for j in range(len(p))], p=p, bridge=False, tunnel=False, side=False, drive=False))
    W = osi(W); W += walks(els, W); return els, W


def shore():
    """Кромка дамбы из data/shore.json через 1.5 м: E точки, n к реке, z верх, foot низ плит, wd урез."""
    f = os.path.join(HERE, '..', 'data', 'shore.json')
    if not os.path.exists(f): return None
    from scipy.ndimage import gaussian_filter1d as g1
    J = json.load(open(f, encoding='utf8')); A = np.array(J['edge'], float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(A[:, :2], axis=0).T))]; s = np.arange(0, l[-1], 1.5); B = np.column_stack([np.interp(s, l, A[:, k]) for k in range(5)]); pad = lambda v: g1(np.r_[2*v[0]-v[60:0:-1], v, 2*v[-1]-v[-2:-62:-1]], 10)[60:-60]
    E = np.column_stack([pad(B[:, 0]), pad(B[:, 1])]); t = np.gradient(E, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.column_stack([t[:, 1], -t[:, 0]]); m = n[len(n)//2]; n = n if m[0] < 0 else -n                      # река к юго-западу
    return dict(E=E, n=n, z=pad(B[:, 2]), foot=pad(B[:, 3]), wd=pad(B[:, 4]), path=J['path'], north=J['north'], quay=J['quay'])


def levees():
    """Дамбы из data/levees.json: ось гребня через 2 м, нормаль влево по ходу, полигоны подошвы, плит и лестниц. Высоты кладёт relief.py."""
    f = os.path.join(HERE, '..', 'data', 'levees.json'); out = []
    if not os.path.exists(f): return out
    from scipy.ndimage import gaussian_filter1d as g1
    for q in json.load(open(f, encoding='utf8')):
        A = np.array(q['line'], float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))]; s = np.arange(0, l[-1], 2.); E = np.column_stack([np.interp(s, l, A[:, k]) for k in (0, 1)]); pad = lambda v: g1(np.r_[2*v[0]-v[20:0:-1], v, 2*v[-1]-v[-2:-22:-1]], 4)[20:-20]; E = np.column_stack([pad(E[:, 0]), pad(E[:, 1])]); t = np.gradient(E, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]]); half = q['crest']/2; T = cKDTree(E); d = dict(E=E, t=t, n=n, top=q['top'], half=half, slope=q['slope'], track=q.get('track', 0), slab=Polygon(), id=-900000-len(out))
        if q.get('slab'):
            b = q['slab']; i0, i1 = sorted(T.query([b['from'], b['to']])[1]); sg = 1 if b['side'] == 'L' else -1; e, m = E[i0:i1+1], n[i0:i1+1]*sg; d['slab'] = Polygon(np.concatenate([e+m*half, (e+m*(half+b['run']))[::-1]])).buffer(0); d['slabs'] = dict(E=e, n=m, run=b['run'])
        for c in q.get('steps', []): k = T.query(c['at'])[1]; w = half+(q['top']-54.)*q['slope']; d['slab'] = unary_union([d['slab'], LineString([E[k]-n[k]*w, E[k]+n[k]*w]).buffer(c['w']/2, cap_style=2)])
        out.append(d)
    return out


def network(W, step=8.):
    """Общие узлы, вставка точек через step метров. -> X (м), список путей с индексами."""
    idx, X = {}, []
    for w in W:
        I = [];
        for a, (nid, q) in enumerate(zip(w['n'], w['p'])):
            if nid not in idx: idx[nid] = len(X); X.append(q)
            j = idx[nid]
            if I:
                L = np.hypot(*(X[j]-X[I[-1]])); m = int(L//step); i0 = I[-1]
                for c in range(1, m+1): X.append(X[i0]+(X[j]-X[i0])*c/(m+1)); I.append(len(X)-1)
            if not I or I[-1] != j: I.append(j)
        w['i'] = np.array(I)
    return np.array(X)


def aside(X, W, H, gap=.5, cap=4.):
    """Ось улицы, которая по карте идёт сквозь дом или впритык, отходит от него: контуры сверху точнее осей OSM. Сдвиг не больше cap, вдоль улицы плавно."""
    T = shapely.STRtree(H); on = [w for w in W if w['drive'] and not w['bridge'] and not w['tunnel']]; r = np.zeros(len(X))
    for w in on: r[w['i']] = np.maximum(r[w['i']], w['w']/2+gap)
    a, b = (np.concatenate([w['i'][k] for w in on]) for k in (slice(None, -1), slice(1, None))); ok = r > 0; D = np.zeros_like(X)
    for it in range(14):
        P = X+D; c = np.nonzero(ok)[0]; pt = shapely.points(P[c]); j, h = T.query(pt, 'dwithin', distance=r[c])
        F = np.zeros_like(X)
        if len(j):
            ln = shapely.get_coordinates(shapely.shortest_line(pt[j], shapely.boundary(np.array(H, object)[h]))).reshape(-1, 2, 2); v = ln[:, 0]-ln[:, 1]; d = np.hypot(*v.T); ins = shapely.contains(np.array(H, object)[h], pt[j]); need = np.where(ins, r[c][j]+d, r[c][j]-d); u = v/np.maximum(d, 1e-6)[:, None]*np.where(ins, -1, 1)[:, None]; np.add.at(F, c[j], u*need[:, None])
        S, n = np.zeros_like(X), np.zeros(len(X)); np.add.at(S, a, D[b]); np.add.at(S, b, D[a]); np.add.at(n, a, 1); np.add.at(n, b, 1); m = S/np.maximum(n, 1)[:, None]; hit = np.hypot(*F.T) > 1e-6; D = np.where(hit[:, None], D+F*.8, D*.45+m*.55); l = np.hypot(*D.T); D *= (np.minimum(l, cap)/np.maximum(l, 1e-9))[:, None]
    return X+D, int((np.hypot(*D.T) > .3).sum())


def profile(X, W, z, fixed=None, it=7):
    """Высоты узлов: близко к земле, плавно вдоль пути, уклон не круче предельного. Мост висит между берегами."""
    n = len(X); I, J, V, B = [], [], [], []; r = 0; dw = np.zeros(n)
    for w in W:
        q = X[w['i']]; d = np.hypot(*np.diff(q, axis=0).T); c = np.zeros(len(q)); c[:-1] += d/2; c[1:] += d/2; g = {'trunk': 2., 'secondary': 1.5, 'tertiary': 1.5}.get(w['k'], 1. if w['drive'] else .3); np.add.at(dw, w['i'], c*g*(0 if w['bridge'] else 1))
        Ls = 90 if w['bridge'] else CLASS[w['k']][2]
        if len(q) > 2:
            a, b = d[:-1], d[1:]; ok = (a > .05) & (b > .05); i = w['i']; m = ok.sum(); s = np.sqrt((a+b)/2)[ok]*Ls**2*2/(a+b)[ok]*math.sqrt(g); R = r+np.arange(m)
            for col, v in ((i[:-2][ok], s/a[ok]), (i[1:-1][ok], -s*(1/a[ok]+1/b[ok])), (i[2:][ok], s/b[ok])): I.append(R); J.append(col); V.append(v)
            B.append(np.zeros(m)); r += m
    sw = np.sqrt(np.maximum(dw, 1e-4)); zz = z.copy()
    if fixed is not None: f, fz = fixed; sw[f] = 300; zz[f] = fz
    I.append(r+np.arange(n)); J.append(np.arange(n)); V.append(sw); B.append(zz*sw); r += n
    E = [np.concatenate(q) for q in zip(*[(w['i'][:-1], w['i'][1:], np.full(len(w['i'])-1, CLASS[w['k']][3])) for w in W])]; e0, e1, gm = E[0].astype(int), E[1].astype(int), E[2]; L = np.hypot(*(X[e1]-X[e0]).T); ok = L > .3; e0, e1, gm, L = e0[ok], e1[ok], gm[ok], L[ok]; pen = np.zeros(len(L)); tgt = np.zeros(len(L)); h = None
    A0 = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (r, n)); b0 = np.concatenate(B)
    for k in range(it):
        m = pen > 0; c = m.sum(); wg = pen[m]; G = sp.csr_matrix((np.concatenate([-wg/L[m], wg/L[m]]), (np.tile(np.arange(c), 2), np.concatenate([e0[m], e1[m]]))), (c, n)); A = sp.vstack([A0, G]).tocsc(); b = np.concatenate([b0, tgt[m]*wg]); h = sl.spsolve((A.T @ A).tocsc(), A.T @ b); g = (h[e1]-h[e0])/L; over = np.abs(g) > gm*1.02; new = over & (pen == 0); pen[over] = np.where(pen[over] == 0, 60, pen[over]*2.2); tgt[over] = np.sign(g[over])*gm[over]
        if not over.any(): break
    return h, (np.abs(g)/gm).max()


def samples(X, h, W, flt, st=1.0):
    """Частые точки вдоль путей: x, y, z, уклон, касательная, полуширина, обочина, класс, покрытие, путь, расстояние."""
    P = []
    for wi, w in enumerate(W):
        if not flt(w): continue
        i = w['i']; q = X[i]; z = h[i]; d = np.hypot(*np.diff(q, axis=0).T); s = np.concatenate([[0], np.cumsum(d)]); keep = np.concatenate([[True], d > .01]); q, z, s = q[keep], z[keep], s[keep]
        if len(s) < 2: continue
        m = max(2, int(s[-1]/st)+1); u = np.linspace(0, s[-1], m); x, y, zz = np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1]), np.interp(u, s, z); tx, ty, g = np.gradient(x, u), np.gradient(y, u), np.gradient(zz, u); l = np.maximum(np.hypot(tx, ty), 1e-6)
        P.append(np.column_stack([x, y, zz, g, tx/l, ty/l, np.full(m, w['w']/2), np.full(m, CLASS[w['k']][1]), np.full(m, wi), u]))
    return np.concatenate(P)


class Field:
    """Поверхность полотна в любой точке: по ближайшим осям, на перекрёстках плавная смесь."""
    def __init__(s, S): s.S = S; s.t = cKDTree(S[:, :2])
    def __call__(s, x, y, k=10, r=40.):
        q = np.column_stack([x, y]); d, i = s.t.query(q, k=k, distance_upper_bound=r, workers=4); bad = ~np.isfinite(d); i = np.where(bad, 0, i); S = s.S[i]; dx, dy = q[:, None, 0]-S[..., 0], q[:, None, 1]-S[..., 1]; al = np.clip(dx*S[..., 4]+dy*S[..., 5], -1, 1); lat = np.abs(dx*S[..., 5]-dy*S[..., 4]); dd = np.where(bad, 1e6, np.hypot(np.maximum(np.abs(dx*S[..., 4]+dy*S[..., 5])-1, 0), lat)); z = S[..., 2]+S[..., 3]*al; w = 1/(dd**2+.3)**2; w /= w.sum(1)[:, None]
        e = np.where(bad, 1e6, dd-S[..., 6]); j = e.argmin(1); rr = np.arange(len(q)); return (z*w).sum(1), e[rr, j], dd.min(1), S[rr, j]


def polygons(W, X, cut):
    """Непересекающиеся полигоны по покрытиям: сначала проезжая часть, потом тротуары и тропы."""
    out = {}; used = None; order = [('asphalt', True), ('concrete', True), ('paving', True), ('planks', True), ('gravel', True), ('sand', True), ('dirt', True), ('asphalt', False), ('concrete', False), ('paving', False), ('planks', False), ('gravel', False), ('sand', False), ('dirt', False)]
    for s, dr in order:
        L = [LineString(X[w['i']]).buffer(w['w']/2, quad_segs=3, cap_style=1 if dr else 2, join_style=1) for w in W if w['s'] == s and w['drive'] == dr and not w['bridge'] and not w['tunnel']]
        if not L: continue
        g = shapely.union_all(np.array(L, object), grid_size=.01)
        if dr: g = g.buffer(2.2, quad_segs=3).buffer(-2.2, quad_segs=3)                       # скругление углов перекрёстков
        g = g.simplify(.05); g = g if used is None else g.difference(used); used = g if used is None else shapely.union_all([used, g], grid_size=.01); g = g.difference(cut) if cut is not None else g; g = g.buffer(-.03).buffer(.03); out[(s, dr)] = g
    return out
