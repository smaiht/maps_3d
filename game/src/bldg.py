"""Каждый дом города отдельным мешем: стены с проёмами, рамы, крыша, труба, крыльцо, цоколь. Три подробности: 0 полная, 1 упрощённая, 2 замкнутый объём.
  python houses.py ustyug.json DIR   ->  DIR/houses.pkl
Контуры OSM. Что осмотрено по панорамам, берётся из src/observed.json и landmarks.py; у остальных тип, цвет, окна и крыша условные."""
import json, math, os, pickle, sys, time
import numpy as np, shapely, mapbox_earcut as earcut
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import LineString, Point, Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src')]; sys.path.append(os.path.join(HERE, '..', '..', 'v3', 'src'))
import build_city as bc, proemy
rgb = lambda h: tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))


class Mesh:
    """Грани по материалам: вершины, четырёх- и треугольники, развёртка в метрах, оттенок."""
    def __init__(s): s.v, s.f, s.uv, s.m, s.c = [], [], [], [], []; s.n = 0
    def face(s, mat, P, col=(1, 1, 1), uv=None):
        P = [tuple(map(float, p)) for p in P]; k = len(P)
        if uv is None:
            a, b, c = np.array(P[0]), np.array(P[1]), np.array(P[2]); n = np.cross(b-a, c-a); l = np.linalg.norm(n)
            if l < 1e-9: return
            n /= l; t = np.array([-n[1], n[0], 0.]) if abs(n[2]) < .95 else np.array([1., 0, 0]); t /= np.linalg.norm(t); u = np.cross(n, t); uv = [(np.dot(p, t), np.dot(p, u)) for p in np.array(P)]
        s.v += P; s.f.append(tuple(range(s.n, s.n+k))); s.uv += list(uv); s.m.append(mat); s.c.append(col); s.n += k
    def box(s, mat, o, t, n, x0, x1, z0, z1, d0, d1, col=(1, 1, 1), back=False, bottom=True, top=True, ends=True):
        """Брус в осях стены: x вдоль, z вверх, d наружу."""
        P = lambda x, d, z: (o[0]+t[0]*x+n[0]*d, o[1]+t[1]*x+n[1]*d, z); A, B, C, D = P(x0, d1, z0), P(x1, d1, z0), P(x1, d1, z1), P(x0, d1, z1); a, b, c, e = P(x0, d0, z0), P(x1, d0, z0), P(x1, d0, z1), P(x0, d0, z1)
        s.face(mat, (A, B, C, D), col, ((x0, z0), (x1, z0), (x1, z1), (x0, z1))); 
        if ends: s.face(mat, (B, b, c, C), col); s.face(mat, (a, A, D, e), col)
        if top: s.face(mat, (D, C, c, e), col)
        if bottom: s.face(mat, (a, b, B, A), col)
        if back: s.face(mat, (b, a, e, c), col)
    def notch(s, k0, w, x0, x1, d0=-.02, d1=4.):
        """Вырезать из граней с номера k0 отвесный колодец над стеной w: по x от x0 до x1, наружу от d0 до d1. Свес крыши прерывается на мезонине."""
        F = [(s.v[f[0]:f[-1]+1], s.uv[f[0]:f[-1]+1], m, c) for f, m, c in zip(s.f[k0:], s.m[k0:], s.c[k0:])]
        if not F: return
        n0 = s.f[k0][0]; del s.v[n0:], s.uv[n0:], s.f[k0:], s.m[k0:], s.c[k0:]; s.n = n0
        for V, U, m, c in F:
            Q = [np.array([*p, *u]) for p, u in zip(V, U)]
            for g in (lambda q: (q[:2]-w.o) @ w.t-x0, lambda q: x1-(q[:2]-w.o) @ w.t, lambda q: (q[:2]-w.o) @ w.n-d0, lambda q: d1-(q[:2]-w.o) @ w.n):
                inn, out = [], []
                for a, b in zip(Q, Q[1:]+Q[:1]):
                    ga, gb = g(a), g(b); (inn if ga > 0 else out).append(a)
                    if (ga > 0) != (gb > 0): t = a+(b-a)*(ga/(ga-gb)); inn.append(t); out.append(t)
                if len(out) > 2: s.face(m, [q[:3] for q in out], c, [q[3:] for q in out])
                Q = inn
                if len(Q) < 3: break
    def poly(s, mat, g, z, col=(1, 1, 1), up=True):
        for p in bc.polys(g):
            for t in bc.flat_tris(p, (lambda x, y: z) if not callable(z) else z, up): s.face(mat, t, col, [(q[0], q[1]) for q in t])


BOARD = ['#7a5f3e', '#6b5a47', '#8a6b3f', '#5b564e', '#7b5142', '#6f675c', '#b5893a', '#9fc0bd', '#7a5a33', '#6b4a35', '#7fb596', '#3f6b4a', '#c9a45c', '#8e8a80', '#a9b7a0', '#6e4526', '#8a7a66', '#3f3a33']  # по панорамам: больше некрашеных бурых досок, изредка охра, голубой, зелёный
SIDING = ['#e6dcc3', '#cfd8c2', '#d9c9a5', '#c4d2d8', '#efe9da', '#d7b98f']; LOGC = ['#8b7a65', '#7a6a58', '#9a8266', '#6f665b', '#a58a68']
PLASTER = ['#efe3c4', '#f1e9da', '#e9cfa2', '#e8d3c8', '#dfe3d5', '#e6d9b8', '#f3efe6', '#d9cdb6']; BRICK = ['#e9e4da', '#a4604a', '#b06a50', '#dcd3c6', '#97584a']; PROF = ['#4d6b52', '#7a3b34', '#5b4636', '#3f5f78', '#8a8f93', '#6b2f2c', '#2f5a48', '#2f5a48', '#35604f', '#3d6a55', '#74302c']; CASE = ['#f3f1ea', '#f3f1ea', '#f3f1ea', '#dfe6ea', '#c9d8cf', '#e9dcb8']


class Wall:
    def __init__(s, a, b): d = np.subtract(b, a); s.L = float(np.hypot(*d)); s.o = np.array(a, float); s.t = d/max(s.L, 1e-9); s.n = np.array([s.t[1], -s.t[0]])


def walls_of(p): r = bc.ccw(bc.ring(p.exterior.coords)); return [Wall(a, b) for a, b in zip(r, np.roll(r, -1, 0)) if np.hypot(*(b-a)) > .05]


def wall(M, w, z0, z1, cols, rows, ww, mat, col):
    """Стена с сеткой проёмов: cols центры, rows [(низ, высота)]."""
    P = lambda x, z: (w.o[0]+w.t[0]*x, w.o[1]+w.t[1]*x, z)
    def q(x0, x1, a, b):
        if x1-x0 > .01 and b-a > .01: M.face(mat, (P(x0, a), P(x1, a), P(x1, b), P(x0, b)), col, ((x0, a), (x1, a), (x1, b), (x0, b)))
    z = z0
    if len(cols):
        for y, h in rows:
            q(0, w.L, z, y); x = 0
            for c in cols: q(x, c-ww/2, y, y+h); x = c+ww/2
            q(x, w.L, y, y+h); z = y+h
    q(0, w.L, z, z1)


def window(M, w, x, y, ww, h, st, r, lod=0):
    """st: depth откос, frame цвет рамы, case: None | wood | trim, cc цвет наличника, sill, div деление."""
    P = lambda a, z, d=0.: (w.o[0]+w.t[0]*a+w.n[0]*d, w.o[1]+w.t[1]*a+w.n[1]*d, z); a, b, c, e = x-ww/2, x+ww/2, y, y+h; d = -st['depth']; g = (0, 1, 3, 4, 4, 6, 0, 1, 7, 5, 4)[int(r.integers(0, 11))]; u0, v0 = (g % 4)/4, (g//4)/2; fc = st['frame']; W_ = st.get('rev', (.86, .85, .82))
    M.face('glass', (P(a, c, d), P(b, c, d), P(b, e, d), P(a, e, d)), (1, 1, 1), ((u0+.01, v0+.01), (u0+.24, v0+.01), (u0+.24, v0+.49), (u0+.01, v0+.49)))
    for q in ((P(a, c), P(b, c), P(b, c, d), P(a, c, d)), (P(b, c), P(b, e), P(b, e, d), P(b, c, d)), (P(b, e), P(a, e), P(a, e, d), P(b, e, d)), (P(a, e), P(a, c), P(a, c, d), P(a, e, d))): M.face('paint', q, W_)
    if lod: return
    f = .06; z = d+.035; fl = lambda x0, x1, y0, y1: M.face('frame', (P(x0, y0, z), P(x1, y0, z), P(x1, y1, z), P(x0, y1, z)), fc)
    fl(a, a+f, c, e); fl(b-f, b, c, e); fl(a+f, b-f, c, c+f); fl(a+f, b-f, e-f, e); dv = st.get('div', 'T')
    if dv == 'B': yt = c+h*.24; fl(a+f, b-f, yt-.03, yt+.03); fl(x-.035, x+.035, yt+.03, e-f)
    elif ww > .75 or dv == 'T':
        m = x if dv != 'L' else x+ww*.16
        if dv == 'T': yt = e-h*.3; fl(a+f, b-f, yt-.03, yt+.03); fl(m-.035, m+.035, c+f, yt-.03)
        elif dv in ('I', 'L'): fl(m-.04, m+.04, c+f, e-f)
        elif dv == '6': yt = e-h*.27; fl(a+f, b-f, yt-.03, yt+.03); fl(m-.04, m+.04, c+f, e-f)
    if st.get('sill'): M.box('zinc', w.o, w.t, w.n, a-.04, b+.04, c-.05, c, 0, .09, (.8, .82, .83), bottom=False, ends=False)
    cs = st.get('case')
    if cs:
        k, t_ = (.13, .04) if cs == 'wood' else (.14, .05); k = st.get('cw', k); cc = st['cc']; B = lambda x0, x1, y0, y1, dd: M.box('paint', w.o, w.t, w.n, x0, x1, y0, y1, 0, dd, cc, top=y1 > e, bottom=y1 > e or y0 < c-.1)
        B(a-k, a, c-.02, e, t_); B(b, b+k, c-.02, e, t_); B(a-k-.03, b+k+.03, e, e+.2, t_+.03); B(a-k-.03, b+k+.03, c-.14, c-.02, t_+.02)
        if st.get('carve'): M.face('paint', (P(a-k, e+.25, .03), P(b+k, e+.25, .03), P(x, e+.25+ww*.22, .03)), cc)


CHK = [None]                                                                               # чешуя ромбами: (ширина ромба, цвета)
def rhombs(M, a, t, u, n):
    """Ромбовая чешуя трёх цветов поверх ската a: t вдоль карниза, u вверх по скату."""
    w, cs = CHK[0]; h = w*1.25; Q = np.array([[p@t, p@u] for p in a]); S = Polygon(Q); o = a[0]-t*Q[0, 0]-u*Q[0, 1]+n*.02
    if S.area < .3: return
    x0, y0, x1, y1 = S.bounds; j0, j1 = int(y0/(h/2))-1, int(y1/(h/2))+2
    for j in range(j0, j1):
        for i in range(int(x0/w)-2, int(x1/w)+2):
            x, y = (i+.5*(j % 2))*w, j*h/2; q = Polygon([(x-w/2, y), (x, y-h/2), (x+w/2, y), (x, y+h/2)]).intersection(S)
            if q.is_empty or q.geom_type != 'Polygon' or q.area < .004: continue
            c = np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]; M.face('paint', [o+t*c_[0]+u*c_[1] for c_ in c], cs[(i+(j % 4)//2*1+j % 2*1) % len(cs)] if len(cs) > 2 else cs[j % 2])


def roof_slope(M, mat, col, P, th=.1, under=(.55, .5, .44)):
    """Скат с толщиной: P по кругу сверху видимой стороны, P[0]-P[1] карниз."""
    a = np.array(P, float); n = np.cross(a[1]-a[0], a[2]-a[0]); n /= np.linalg.norm(n); a = a if n[2] > 0 else a[::-1]; n = n if n[2] > 0 else -n; t = np.array([-n[1], n[0], 0.]); l = np.linalg.norm(t); t = t/l if l > 1e-6 else np.array([1., 0, 0]); u = np.cross(n, t); M.face(mat, a, col, [(np.dot(p, t), np.dot(p, u)) for p in a])
    if CHK[0]: rhombs(M, a, t, u, n)
    if th: b = a-[0, 0, th]; M.face('soffit', b[::-1], under); k = len(a); [M.face('soffit', (b[i], b[(i+1) % k], a[(i+1) % k], a[i]), under) for i in range(k)]


ROT = [False]                                                                            # конёк поперёк длинной стороны, если так видно в панораме
def mrr(p):
    c, u, L, W = bc.mrr(p); v = np.array([-u[1], u[0]]); return (c, v, -u, W, L) if ROT[0] else (c, u, v, L, W)


def gable(M, p, z, pitch, mat, col, wmat, wcol, o=.45, win=None, r=None, lod=0, z_in=None):
    """Двускатная по описанному прямоугольнику, фронтоны зашиты."""
    c, u, v, L, W = mrr(p); h = W/2*pitch; dz = o*pitch; Q = lambda a, b, zz: (*(c+u*a+v*b), zz); a, b = L/2+o, W/2+o; th = 0 if lod else .1; R0, R1 = Q(-a, 0, z+h+.08), Q(a, 0, z+h+.08); e = z-dz+.08
    roof_slope(M, mat, col, (Q(-a, -b, e), Q(a, -b, e), R1, R0), th); roof_slope(M, mat, col, (Q(a, b, e), Q(-a, b, e), R0, R1), th)
    for s in (-1, 1):
        A, B, T = Q(s*L/2, -W/2*s, z), Q(s*L/2, W/2*s, z), Q(s*L/2, 0, z+h); w = Wall(A[:2], B[:2]); M.face(wmat, (A, B, T), wcol, ((0, z), (W, z), (W/2, z+h)))
        if win and h > 1.5 and not lod: window_box(M, w, W/2, z+h*.22, .7, min(.9, h*.42), win, r)
        if not lod: [M.box('paint', (T[0], T[1]), np.array([0., 0.]), w.n, 0, 0, 0, 0, 0, 0) for _ in ()]
    return h


def mez(o):
    """Середины окон мезонина с арками от его середины."""
    n = int(str(o.get('s', '')).replace('a', '').rstrip('-') or 0) or max(1, int(round(o['w']/1.75))); k = min(o['w']/n, 2.2); return [k*(j-(n-1)/2) for j in range(n)]


def arch(M, w, x0, x1, y0, y1, st, mat, col, lod=0):
    """Верх проёма дугой: углы закрыты стеной, вокруг белая обводка."""
    P = lambda x, z, d=0.: (*(w.o+w.t*x+w.n*d), z); c, R_ = (x0+x1)/2, (x1-x0)/2; ri = min(R_, (y1-y0)*.4); T = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 9 if not lod else 5)]; d = -st['depth']; kw = st.get('av') or .16; c_ = st.get('cc', (.95, .94, .92)); at = lambda q, k=0.: (c+(R_+k)*q[0], y1-ri+(ri+k)*q[1])
    for p, q in zip(T, T[1:]):
        (a0, b0), (a1, b1), (e0, f0), (e1, f1) = at(p), at(q), at(p, kw), at(q, kw); M.face(mat, (P(x1 if p[0]+q[0] > 0 else x0, y1), P(a1, b1), P(a0, b0)), col); M.face('paint', (P(a0, b0), P(a1, b1), P(a1, b1, d), P(a0, b0, d)), (.86, .85, .82))
        if not lod: M.face('paint', (P(a0, b0, .06), P(e0, f0, .06), P(e1, f1, .06), P(a1, b1, .06)), c_); M.face('paint', (P(e0, f0, .06), P(e0, f0), P(e1, f1), P(e1, f1, .06)), c_)
    if not lod: [M.box('paint', w.o, w.t, w.n, a, b, y0-.05, y1-ri, 0, .06, c_) for a, b in ((x0-kw, x0), (x1, x1+kw))]


def measured(M, w, H, ops, mat, col, st, r, lod, z0=0., low=None):
    """Стена с проёмами по обмеру панорамы (data/facades.json, пишет tools/fas.py). ops: (x вдоль стены, запись)."""
    hole = []; C = lambda o, d: rgb(o['c']) if 'c' in o else d
    for x, o in ops:
        if o['k'] in 'wWane' and not (o['k'] == 'W' and o.get('d', 0) > .3): hole.append((max(.03, x-o['w']/2), min(w.L-.03, x+o['w']/2), max(z0+.05, o['y']), min(H-.05, o['y']+o['h'])))
    hole += [(x+j-.5, x+j+.5, o['y']+.1, H) for x, o in ops if o['k'] == 'M' and o['w'] >= 2.8 and 'a' in str(o.get('s', '')) and o["y"] < H-.1 for j in mez(o)]      # окна мезонина начинаются ниже карниза
    hole = [q for q in hole if q[1]-q[0] > .2 and q[3]-q[2] > .2]; ys = sorted({z0, H, *[q[2] for q in hole], *[q[3] for q in hole], *([low[0]] if low else [])}); P = lambda x, z, d=0.: (*(w.o+w.t*x+w.n*d), z)
    for a, b in zip(ys, ys[1:]):
        x = 0.; mt, cl = low[1:] if low and (a+b)/2 < low[0] else (mat, col)
        for x0, x1 in [*sorted((q[0], q[1]) for q in hole if q[2] < b-1e-6 and q[3] > a+1e-6), (w.L, w.L)]:
            if x0-x > .005: M.face(mt, (P(x, a), P(x0, a), P(x0, b), P(x, b)), cl, ((x, a), (x0, a), (x0, b), (x, b)))
            x = max(x, x1)
    if st.get('rust') and low and not lod:                                               # руст низа: цветные швы между белыми рядами, прерваны у проёмов
        cut = sorted([(q[0]-.32, q[1]+.32, q[2]-.1, q[3]+.4) for q in hole]+[(x-o['w']/2-.3, x+o['w']/2+.3, o['y']-.1, o['y']+o['h']+.35) for x, o in ops if o['k'] in 'dDG'])
        for j in range(12):
            z = .02+.46*j; a = .08
            if z > low[0]-.75: break
            for q in [q for q in cut if q[2] < z < q[3]]+[(w.L-.08, w.L, 0, 0)]:
                if q[0]-a > .1: M.box('paint', w.o, w.t, w.n, a, q[0], z, z+.06, 0, .012, st['rust'], ends=False)
                a = max(a, q[1])
    if st.get('karn') and not lod:                                                       # над окнами верхнего этажа щит и полка на выносе, под окном филёнка
        for x, o in ops:
            e, k_ = o['y']+o['h'], st.get('cw', .14)+.06; a, b = x-o['w']/2-k_, x+o['w']/2+k_
            if o['k'] == 'a' and st['karn'] == 2 and not (low and o['y'] < low[0]-.2) and e+.5 < H:      # karn=2: полка на кронштейнах над арками верхнего этажа
                k_ = .34; a, b = max(.05, x-o['w']/2-k_), min(w.L-.05, x+o['w']/2+k_); [M.box('paint', w.o, w.t, w.n, *q, st['cc']) for q in ((a-.04, b+.04, e+.36, e+.5, 0, .2), (a, b, e+.26, e+.36, 0, .13), (a, a+.17, e-.2, e+.26, 0, .13), (b-.17, b, e-.2, e+.26, 0, .13))]; continue
            if o['k'] != 'w' or low and o['y'] < low[0]-.2 or e+1.05 > H: continue
            [M.box('paint', w.o, w.t, w.n, a-q, b+q, e+z_, e+z1_, 0, d_, st['cc']) for q, z_, z1_, d_ in ((0, .2, .72, .05), (.05, .72, .82, .13), (.1, .82, .92, .21))]; M.box('paint', w.o, w.t, w.n, a+.12, b-.12, e+.36, e+.6, .05, .075, tuple(.93*v for v in st['cc']))
            if (o['y']-(low[0] if low else 0)) > .5: M.box('paint', w.o, w.t, w.n, a, b, max(o['y']-.95, low[0] if low else 0), o['y']-.13, 0, .05, st['cc'])
    for x, o in ops:
        k, ww, y, h = o['k'], o['w'], o['y'], o['h']
        if k in 'wWan':
            x0, x1, y0, y1 = max(.03, x-ww/2), min(w.L-.03, x+ww/2), max(z0+.05, y), min(H-.05, y+h)
            if y >= H-.15 and not lod: window_box(M, w, x, y, ww, h, {**st, 'cc': st.get('cc', (.94, .93, .9))}, r); continue      # окно во фронтоне
            if x1-x0 < .2 or y1-y0 < .2: continue
            if k == 'W' and o.get('d', 0) > .3:                                          # остеклённый балкон: короб на выносе, по стеклу на каждые метр с небольшим
                d = o['d']; v = Wall(P(x0, 0, d)[:2], P(x1, 0, d)[:2]); cl = C(o, (.93, .93, .91)); n_ = max(1, int(round((x1-x0)/1.25))) if not lod else 1; s = (x1-x0)/n_; M.box('paint', w.o, w.t, w.n, x0, x1, y0-.05, y1+.05, 0, d-.03, cl)
                for j in range(n_): window(M, v, s*(j+.5), y0, s-.06, y1-y0, {**st, 'frame': cl, 'rev': cl, 'depth': .02, 'case': None, 'sill': False, 'div': 'I' if j % 2 else 'O'}, r, lod)
                continue
            s = {**st, 'frame': C(o, st['frame'])}; s = {**s, 'cc': st['c1']} if 'c1' in st and y0 < 2.2 else s; s = {**s, 'div': o.get('div', 'B' if k == 'W' else s.get('div', 'T'))}; window(M, w, (x0+x1)/2, y0, x1-x0, y1-y0, {**s, 'case': None} if k == 'a' else s, r, lod)
            if k == 'a':                                                                 # углы над аркой закрыты стеной
                c, R_ = (x0+x1)/2, (x1-x0)/2; ri = min(R_, (y1-y0)*.4); T = [(c+R_*math.cos(t), y1-ri+ri*math.sin(t)) for t in np.linspace(0, math.pi, 9 if not lod else 5)]; d = -st['depth']
                for (a0, b0), (a1, b1) in zip(T, T[1:]):
                    cx = x1 if (a0+a1)/2 > c else x0; mt, cl = low[1:] if low and y1 < low[0]+.1 else (mat, col); M.face(mt, (P(cx, y1), P(a1, b1), P(a0, b0)), cl); M.face('paint', (P(a0, b0), P(a1, b1), P(a1, b1, d), P(a0, b0, d)), (.86, .85, .82))
                if st.get('av') and not lod:                                                 # белая обводка окна с аркой
                    kw = st['av']; TT = [(c+(R_+kw)*math.cos(t), y1-ri+(ri+kw)*math.sin(t)) for t in np.linspace(0, math.pi, 9)]; c_ = st['cc']
                    for (a0, b0), (a1, b1), (e0, f0), (e1, f1) in zip(T, T[1:], TT, TT[1:]): M.face('paint', (P(a0, b0, .06), P(e0, f0, .06), P(e1, f1, .06), P(a1, b1, .06)), c_); M.face('paint', (P(e0, f0, .06), P(e0, f0), P(e1, f1), P(e1, f1, .06)), c_); M.face('paint', (P(a1, b1, .06), P(a1, b1), P(a0, b0), P(a0, b0, .06)), c_)
                    M.box('paint', w.o, w.t, w.n, x0-kw, x0, y0-.05, y1-ri, 0, .06, c_); M.box('paint', w.o, w.t, w.n, x1, x1+kw, y0-.05, y1-ri, 0, .06, c_); M.box('paint', w.o, w.t, w.n, x0-kw-.05, x1+kw+.05, y0-.17, y0-.05, 0, .1, c_)
        elif k in 'dDG':
            u_ = o.get('d', 0.); c = C(o, rgb('#5b3a28') if k == 'd' else (.93, .93, .91) if k == 'D' else rgb('#5a4a40')); M.box('paint', w.o, w.t, w.n, x-ww/2-.1, x+ww/2+.1, y, y+h+.1, u_, u_+.07, (.93, .92, .89)); M.box('wood' if k == 'd' else 'paint' if k == 'D' else 'iron', w.o, w.t, w.n, x-ww/2, x+ww/2, y, y+h, u_+.07, u_+.1, c)
            if k == 'D' and not lod:                                                     # двойная остеклённая
                for s in (-1, 1): a, b = sorted((x+s*.09, x+s*(ww/2-.1))); M.face('glass', (P(a, y+h*.3, .105), P(b, y+h*.3, .105), P(b, y+h*.92, .105), P(a, y+h*.92, .105)), (1, 1, 1), ((.02, .02), (.23, .02), (.23, .48), (.02, .48)))
        elif k == 'R' and not lod:                                                         # кованые перила на выносе d
            d = o.get('d', 1.1); c = C(o, (.05, .05, .05)); n_ = max(2, int(ww/.16)); [M.box('iron', w.o, w.t, w.n, x-ww/2+ww*j/n_-.009, x-ww/2+ww*j/n_+.009, y, y+h, d-.02, d, c, back=True) for j in range(n_+1)]
            for z in (y+.04, y+h-.04): M.box('iron', w.o, w.t, w.n, x-ww/2, x+ww/2, z, z+.04, d-.04, d, c, back=True); [M.box('iron', w.o, w.t, w.n, x+s-.02, x+s+.02, z, z+.04, 0, d, c, back=True) for s in (-ww/2, ww/2)]
            for s in (-ww/2, ww/2): [M.box('iron', w.o, w.t, w.n, x+s-.009, x+s+.009, y, y+h, q, q+.018, c, back=True) for q in np.arange(.1, d-.05, .16)]
        elif k == 'M':                                                                     # домик на крыше над стеной: чердачное окно, мезонин
            if ww >= 2.8:                                              # мезонин: стена вровень с нижней, без свеса под ней, свои окна и двускатная крыша
                ar = 'a' in str(o.get('s', '')); o = {**o, 's': str(o.get('s', '')).replace('a', '')}; no = o['s'].rstrip('-') == '0'; t_ = max(y+h, H+(.15 if no else .6)); g_ = ww*.22; ph = t_-H; cm = C(o, col); off = .65*str(o.get('s', '')).count('-'); P = lambda x, z, d=0., P=P, off=off: P(x, z, d-off); dp = min(st.get('dep', 9.)-off, o.get('d') or max(3.2, (ph+g_)/max(st.get('pitch', .4), .25)-.4)); w2 = Wall(P(x-ww/2, 0)[:2], P(x+ww/2, 0)[:2]); nw = int(str(o.get('s', '')).rstrip('-') or 0) or max(1, int(round(ww/1.75))); cw = min(.95, ww/nw-.55) if nw > 1 or ww < 3.4 else min(1.6, ww*.36); wy, wh = H+ph*.2, ph*.56; nw = 0 if no else nw                       # M=0 фронтон без окон
                xs = [ww*(j+.5)/nw for j in range(nw)]; low_ = ar and y < H-.1; (xs, cw, wy, wh, r0_) = ([ww/2+j for j in mez(o)], 1., y+.1, min(1.4, t_-y-.4), H-.02) if low_ else (xs, cw, wy, wh, wy); wall(M, w2, H-.02, t_, xs, [(r0_, wy+wh-r0_)] if nw else [], cw, mat, st.get('mc', cm) if low_ else cm); [window(M, w2, xw, wy, cw, wh, st, r, lod) for xw in xs]; [arch(M, w2, xw-cw/2, xw+cw/2, wy, wy+wh, st, mat, cm, lod) for xw in xs if ar]; M.face(mat, (P(x-ww/2, t_), P(x+ww/2, t_), P(x, t_+g_)), cm)
                for e, (a, b) in ((-1, (-dp, 0)), (1, (0, -dp))): X_ = x+e*ww/2; M.face(mat, (P(X_, H-.4, a), P(X_, H-.4, b), P(X_, t_, b), P(X_, t_, a)), cm)
                M.face(mat, (P(x+ww/2, H-.4, -dp), P(x-ww/2, H-.4, -dp), P(x-ww/2, t_, -dp), P(x, t_+g_, -dp), P(x+ww/2, t_, -dp)), cm); sl = g_/(ww/2); q = .42; rm = st.get('roofm', ('seam', (.8, .84, .88))); T, T2 = P(x, t_+g_+.03, q), P(x, t_+g_+.03, -dp-.3)
                roof_slope(M, *rm, (P(x-ww/2-q, t_-q*sl+.03, -dp-.3), P(x-ww/2-q, t_-q*sl+.03, q), T, T2), .1 if not lod else 0); roof_slope(M, *rm, (P(x+ww/2+q, t_-q*sl+.03, q), P(x+ww/2+q, t_-q*sl+.03, -dp-.3), T2, T), .1 if not lod else 0)
                if not lod: [M.box('paint', w2.o, w2.t, w2.n, q0, q1, H, t_, 0, .04, st.get('cc', (.95, .94, .92))) for tq in [.75 if low_ else .16] for q0, q1 in ((-.02, tq), (ww-tq, ww+.02))]
                if o.get('ok') is None and not no and ww > 4 and not lod: M.face('glass', [P(x+.3*math.cos(t), t_+g_*.36+.3*math.sin(t), .03) for t in np.linspace(0, 2*math.pi, 12, endpoint=False)], (.25, .25, .27), [(.02, .02)]*12); [M.face('paint', [P(x+R_*math.cos(t), t_+g_*.36+R_*math.sin(t), .025) for R_, t in ((.3, t0), (.4, t0), (.4, t1), (.3, t1))], st.get('cc', (.95, .94, .92))) for t0, t1 in zip(np.linspace(0, 2*math.pi, 13), np.linspace(0, 2*math.pi, 13)[1:])]
                continue
            ar = 'a' in str(o.get('s', '')); o = {**o, 's': str(o.get('s', '')).replace('a', '')}      # M=1a: окно с аркой
            if '--' in str(o.get('s', '')): kd = .65*str(o['s']).count('-'); P = lambda x, z, d=0., P=P, kd=kd: P(x, z, d-kd); w0, H0, y0_ = w, H, y; w = Wall(w.o-w.n*kd, w.o-w.n*kd+w.t*w.L); H = H+kd*st.get('pitch', .4); y = max(y, H)      # домик на скате: каждый минус отодвигает его от карниза на 0,65 м
            t_ = max(y+h, H+.6); g_ = ww*st.get('mg', .22); M.box(mat, w.o, w.t, w.n, x-ww/2, x+ww/2, H-.4, t_, -(o.get('d') or 3.2), -.25, C(o, col), bottom=False); A, B, T = P(x-ww/2-.2, t_, -.05), P(x+ww/2+.2, t_, -.05), P(x, t_+g_, -.05); A2, B2, T2 = P(x-ww/2-.2, t_, -(o.get('d') or 3.2)-.8), P(x+ww/2+.2, t_, -(o.get('d') or 3.2)-.8), P(x, t_+g_, -(o.get('d') or 3.2)-.8); rm = st.get('roofm', ('seam', (.8, .84, .88))); roof_slope(M, *rm, (A, A2, T2, T), .06); roof_slope(M, *rm, (B2, B, T, T2), .06); M.face(mat, (P(x-ww/2, t_, -.25), P(x+ww/2, t_, -.25), P(x, t_+g_, -.25)), C(o, col))
            nw = int(str(o["s"]).rstrip("-") or 1) if o.get("s") else 1 if ww < 3.2 else int(round(ww/1.75))                                      # широкий домик это мезонин: окон несколько
            for xw in [x+ww*((j+.5)/nw-.5) for j in range(nw)] if not lod else (): hw = min(ww*.24, .55) if nw > 1 else ww*.24; a, b, za, zb = xw-hw, xw+hw, H+(t_-H)*.3, t_-.12; ri = min(hw, (zb-za)*.45) if ar else 0.; zq = zb-ri; M.box('paint', w.o, w.t, w.n, a-.07, b+.07, za-.07, zq+.07*(not ar), -.25, -.2, (.94, .93, .9)); M.face('glass', (P(a, za, -.19), P(b, za, -.19), P(b, zq, -.19), P(a, zq, -.19)), (1, 1, 1), ((.02, .02), (.23, .02), (.23, .48), (.02, .48))); ar and [M.face('paint', [P(xw+(hw+.07)*math.cos(t), zq+(ri+.07)*math.sin(t), -.2) for t in np.linspace(0, math.pi, 11)], (.94, .93, .9)), M.face('glass', [P(xw+hw*math.cos(t), zq+ri*math.sin(t), -.19) for t in np.linspace(0, math.pi, 11)], (1, 1, 1), [(.12+.1*math.cos(t), .3+.18*math.sin(t)) for t in np.linspace(0, math.pi, 11)])]; [M.box('paint', w.o, w.t, w.n, *q, -.19, -.165, (.94, .93, .9)) for q in ((xw-.03, xw+.03, za, zb), (a, b, zb-(zb-za)*.32, zb-(zb-za)*.32+.05))]
            if '--' in str(o.get('s', '')): w, H, y = w0, H0, y0_; P = lambda x, z, d=0.: (*(w.o+w.t*x+w.n*d), z)
        elif k == 'e':                                                                     # пустой проём стройки или заброшенного дома
            a, b, c, e = max(.03, x-ww/2), min(w.L-.03, x+ww/2), max(z0+.05, y), min(H-.05, y+h); d = -max(.38, o.get('d', 0)); M.face(*(('soil', (P(a, c, d), P(b, c, d), P(b, e, d), P(a, e, d)), (.05, .05, .05)) if d > -.6 else (mat, (P(a, c, d), P(b, c, d), P(b, e, d), P(a, e, d)), tuple(.75*v for v in col)))); d < -.6 and not lod and window_box(M, Wall(P(a, 0, d)[:2], P(b, 0, d)[:2]), (b-a)*.4, c+.15, 1.7, min(1.9, e-c-.3), {**st, 'cc': st.get('frame', (.9, .9, .88))}, r); [M.face(mat, q, tuple(.7*v for v in col)) for q in ((P(a, c), P(b, c), P(b, c, d), P(a, c, d)), (P(b, c), P(b, e), P(b, e, d), P(b, c, d)), (P(b, e), P(a, e), P(a, e, d), P(b, e, d)), (P(a, e), P(a, c), P(a, c, d), P(a, e, d)))]
        elif k == 't' and not lod:                                                         # надпись
            import kit; g_ = kit.glyphs(o['s'], o.get('f', 'sans'), h)
            if g_.is_empty: continue
            a, b, c, e = g_.bounds; kx = min(1.25, ww/max(c-a, .01)); u_ = o.get('d', .06)+.012
            for p_ in kit.polys(g_):
                v_, ix = kit.tri2(p_); [M.face('paint', [P(x+(v_[j, 0]-(a+c)/2)*kx, y+v_[j, 1]-b, u_) for j in f], C(o, (.95, .95, .95))) for f in ix]
        elif k in 'AV':                                                                    # аттик над карнизом: A дугой, V треугольником; стоит на плечах в четверть высоты
            d = o.get('d', .3); c = C(o, (.93, .93, .9)); k0 = y+h*(.3 if k == 'A' else .12); T = [(x+ww/2*math.cos(t), k0+(y+h-k0)*math.sin(t)) for t in np.linspace(0, math.pi, 13 if not lod else 7)] if k == 'A' else [(x+ww/2, k0), (x, y+h), (x-ww/2, k0)]; T = [(x+ww/2, y), *T, (x-ww/2, y)]; q0, q1 = (.02, d) if d > 0 else (d, 0)
            M.face('paint', [P(a, b, q1) for a, b in T], c); M.face('paint', [P(a, b, q0-.25) for a, b in T[::-1]], c)
            for (a0, b0), (a1, b1) in zip(T, T[1:]): M.face('seam' if b0 != b1 and a0 != a1 else 'paint', (P(a0, b0, q1), P(a0, b0, q0-.25), P(a1, b1, q0-.25), P(a1, b1, q1)), (.8, .82, .84) if a0 != a1 else c)
        elif k == 'U':                                                                     # барабан с куполом: рамка от верха купола до низа барабана, ^отступ центра внутрь дома
            R_, d = ww/2, -o.get('d', 3.); c = C(o, col); sq = .2 if str(o.get('s', '')) == '-' else .95; zc = y+h-R_*sq; G = lambda t, q, z: P(x+R_*q*math.cos(t), z, d+R_*q*math.sin(t)); n_ = 20 if not lod else 10; an = np.linspace(0, 2*math.pi, n_+1); lat = np.linspace(0, math.pi/2, 6 if not lod else 4)
            cd = rgb('#'+str(o['s'])) if len(str(o.get('s', ''))) == 6 else (.8, .84, .88)      # U#барабан=цвет_купола
            for t0_, t1_ in zip(an, an[1:]):
                M.face('plaster', (G(t1_, 1, y), G(t0_, 1, y), G(t0_, 1, zc), G(t1_, 1, zc)), c); M.face('paint', (G(t1_, 1.08, zc-.25), G(t0_, 1.08, zc-.25), G(t0_, 1.08, zc), G(t1_, 1.08, zc)), c); M.face('paint', (G(t1_, 1.08, zc), G(t0_, 1.08, zc), G(t0_, 1, zc), G(t1_, 1, zc)), c); M.face('paint', (G(t0_, 1.08, zc-.25), G(t1_, 1.08, zc-.25), G(t1_, 1, zc-.25), G(t0_, 1, zc-.25)), c)
                for a, b in zip(lat, lat[1:]): q0, q1, h0, h1 = math.cos(a), math.cos(b), zc+R_*sq*math.sin(a), zc+R_*sq*math.sin(b); M.face('seam', (G(t1_, q0, h0), G(t0_, q0, h0), G(t0_, q1, h1), G(t1_, q1, h1)) if q1 > 1e-6 else (G(t1_, q0, h0), G(t0_, q0, h0), G(t0_, 0, h1)), cd)
        elif k == 'I': d = o.get('d', .3); q = min(ww, .3)/2; c = C(o, (.42, .38, .34)); M.box('paint', w.o, w.t, w.n, x-q, x+q, y, y+h*.55, d-q, d+q, c, back=True); M.box('paint', w.o, w.t, w.n, x-q*.5, x+q*.5, y+h*.55, y+h, d-q*.5, d+q*.5, c, back=True)      # шпиль, флагшток
        elif k == 's' and str(o.get('s', '')) == 'о':                                       # козырёк или маркиза четвертью купола: s#цвет=о^вынос, рамка по ширине и высоте купола
            d = o.get('d', .8); c = C(o, (.2, .3, .28)); G = lambda t, a: P(x+ww/2*math.cos(a)*math.cos(t), y+h*math.sin(a), d*math.cos(a)*math.sin(t)); an = np.linspace(0, math.pi, 13 if not lod else 7); lat = np.linspace(0, math.pi/2, 6 if not lod else 4); c1 = tuple(min(1., q*1.25+.05) for q in c)
            for t0_, t1_ in zip(an, an[1:]):
                for a, b in zip(lat, lat[1:]): M.face('seam', (G(t1_, a), G(t0_, a), G(t0_, b), G(t1_, b)) if math.cos(b) > 1e-6 else (G(t1_, a), G(t0_, a), G(t0_, b)), c)
                V_ = lambda t, z: P(x+ww/2*math.cos(t), z, d*math.sin(t)); M.face('paint', (V_(t1_, y-.14), V_(t0_, y-.14), V_(t0_, y), V_(t1_, y)), c1)
            M.face('soffit', [G(t, 0) for t in an[::-1]], (.6, .58, .54))
        elif k == 's':                                                                     # отлив: скатный козырёк вдоль стены, верх рамки у стены, низ на выносе d; за угол стены не дальше выноса (край ближе к камере, на плоскости стены он кажется шире)
            d = o.get('d', .55); a, b = max(x-ww/2, .1-d), min(x+ww/2, w.L+d-.1); c = C(o, (.5, .3, .26)); e = min(d, .5); gx = (max(0., y+h-H)+.12)/max(st.get('pitch', .6), .2) if st.get('gab') and y+h > H-.1 else -9.; ga_ = (max(0., y-H)+.02)/max(st.get('pitch', .6), .2)-.1 if gx > 0 else -9.      # под фронтоном козырёк сходится к скатам, а не торчит сквозь крышу
            a, b = max(a, ga_), min(b, w.L-ga_); roof_slope(M, 'seam', c, (P(a-.1, y, d), P(b+.1, y, d), P(min(b-e*.4, w.L-gx), y+h), P(max(a+e*.4, gx), y+h)), .05 if not lod else 0); not lod and M.face('soffit', (P(a, y+.0, .0), P(b, y+.0, .0), P(b, y-.02, d), P(a, y-.02, d))[::-1], (.6, .56, .5))
        elif k == 'P':                                                                     # крыльцо: площадка с выносом d, верх по обмеру, ступени вниз до земли
            d = o.get('d', 1.2); c = C(o, (.66, .64, .6)); top = y+h; n_ = max(1, int(round(h/.16)));
            if o.get('s') == 'п':                                                        # P=п: площадка за сплошным парапетом, ступени с обоих концов вдоль стены, низ парапета цвета цоколя
                L_ = min(.28*n_, ww*.3); g = (.62, .6, .57); a, b = x-ww/2, x+ww/2; M.box('concrete', w.o, w.t, w.n, a+L_, b-L_, z0-1.4, top, 0, d-.2, g, bottom=False); [M.box('concrete', w.o, w.t, w.n, *sorted((e-s_*L_*j/n_, e-s_*L_)), z0-1.4, top-.16*(n_-j), 0, d-.2, g, bottom=False) for e, s_ in ((a, -1), (b, 1)) for j in range(n_ if not lod else 0)]
                for k_, dz, cl in ((.0, .0, c), (.015, -.62, st.get('pc', (.6, .56, .62)))):
                    T = [(a, top-h+.95+dz), (a+L_, top+.3+dz), (b-L_, top+.3+dz), (b, top-h+.95+dz)]; q = d+k_; z_ = top-h-1.2
                    for (x0, e0), (x1, e1) in zip(T, T[1:]):
                        M.face('paint', (P(x0, z_, q), P(x1, z_, q), P(x1, e1, q), P(x0, e0, q)), cl)
                        if not k_: M.face('paint', (P(x1, z_, d-.2), P(x0, z_, d-.2), P(x0, e0, d-.2), P(x1, e1, d-.2)), cl); M.face('paint', (P(x0, e0, d), P(x1, e1, d), P(x1, e1, d-.2), P(x0, e0, d-.2)), cl)
                    if not k_: M.face('paint', (P(a, z_, d-.2), P(a, z_, d), P(a, T[0][1], d), P(a, T[0][1], d-.2)), cl); M.face('paint', (P(b, z_, d), P(b, z_, d-.2), P(b, T[3][1], d-.2), P(b, T[3][1], d)), cl)
                continue
            [M.box('concrete', w.o, w.t, w.n, x-ww/2-.28*j*(ww < 4), x+ww/2+.28*j*(ww < 4), z0-1.4, top-.16*j, 0, d+.3*j, c, bottom=False) for j in range(n_ if not lod else 1)]
        elif k == 'b':
            R_ = [(x-ww/2, x+ww/2, y, y+h)]
            for a0, a1, b0, b1 in hole if o.get('d', .06) <= .06 else ():                    # тонкая обшивка обходит проёмы
                R_ = [q for x0, x1, y0, y1 in R_ for q in ([(x0, x1, y0, y1)] if a1 <= x0 or a0 >= x1 or b1 <= y0 or b0 >= y1 else [(x0, a0, y0, y1), (a1, x1, y0, y1), (max(x0, a0), min(x1, a1), y0, b0), (max(x0, a0), min(x1, a1), b1, y1)]) if q[1]-q[0] > .01 and q[3]-q[2] > .01]
            for x0, x1, y0, y1 in R_: M.box(o.get('m', 'paint'), w.o, w.t, w.n, x0, x1, y0, y1, o['d']-.06 if str(o.get('s', '')) == '-' else 0, o.get('d', .06), C(o, (.93, .93, .9)))


def window_box(M, w, x, y, ww, h, st, r):
    """Окошко накладкой, без проёма (чердак)."""
    P = lambda a, z, d: (w.o[0]+w.t[0]*a+w.n[0]*d, w.o[1]+w.t[1]*a+w.n[1]*d, z); a, b, c, e = x-ww/2, x+ww/2, y, y+h; cc = st.get('cc', (.95, .94, .92)); k = .1
    for q in ((a-k, a, c-k, e+k), (b, b+k, c-k, e+k), (a, b, e, e+k), (a, b, c-k, c), (x-.03, x+.03, c, e)): M.box('paint', w.o, w.t, w.n, *q, 0, .05, cc)
    M.face('glass', (P(a, c, .02), P(b, c, .02), P(b, e, .02), P(a, e, .02)), (1, 1, 1), ((.02, .02), (.2, .02), (.2, .45), (.02, .45)))


def rects(p):
    """Разложить почти прямоугольный контур на крупные прямоугольники по главной оси."""
    c, u, v, L, W = mrr(p); q = p.simplify(.35); X = np.array(q.exterior.coords)[:-1]; a, b = (X-c) @ u, (X-c) @ v
    def uniq(t): t = np.sort(t); o = [t[0]]; [o.append(k) for k in t[1:] if k-o[-1] > .9]; o[-1] = max(o[-1], t[-1]); return np.array(o)
    A, B = uniq(a), uniq(b)
    if len(A) > 14 or len(B) > 14 or len(A) < 2 or len(B) < 2: return None
    loc = Polygon([((k-c) @ u, (k-c) @ v) for k in X]); loc = loc if loc.is_valid else loc.buffer(0); K = np.array([[loc.contains(Point((A[i]+A[i+1])/2, (B[j]+B[j+1])/2)) for j in range(len(B)-1)] for i in range(len(A)-1)]); left = K.copy(); out = []
    while left.any() and len(out) < 7:
        best = None
        for i0 in range(len(A)-1):
            for i1 in range(i0+1, len(A)):
                for j0 in range(len(B)-1):
                    for j1 in range(j0+1, len(B)):
                        if K[i0:i1, j0:j1].all() and left[i0:i1, j0:j1].any():
                            s = (A[i1]-A[i0])*(B[j1]-B[j0])*(.5+.5*left[i0:i1, j0:j1].mean())
                            if best is None or s > best[0]: best = (s, i0, i1, j0, j1)
        if best is None: break
        _, i0, i1, j0, j1 = best; left[i0:i1, j0:j1] = False; out.append((A[i0], A[i1], B[j0], B[j1]))
    ar = sum((x1-x0)*(y1-y0) for x0, x1, y0, y1 in out); un = shapely.union_all([box(x0, y0, x1, y1) for x0, x1, y0, y1 in out]).area
    if not out or abs(un-p.area)/p.area > .14: return None
    return [Polygon([tuple(c+u*x+v*y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]) for x0, x1, y0, y1 in out if min(x1-x0, y1-y0) > 1.6]


def gambrel(M, p, z, pitch, mat, col, wmat, wcol, o=.45, lod=0, bx=.58, bz=.66):
    """Ломаная мансардная крыша: крутой скат до bx полуширины и bz высоты, дальше пологий."""
    c, u, v, L, W = mrr(p); h = W/2*pitch; Q = lambda a, b, zz: (*(c+u*a+v*b), zz); a, b = L/2+o, W/2; th = 0 if lod else .1; k = b*bx; zk = z+h*bz
    for s in (-1, 1): E0, E1, K0, K1, R0, R1 = Q(-a*s, -(b+o*.8)*s, z-.12), Q(a*s, -(b+o*.8)*s, z-.12), Q(-a*s, -(k+.1)*s, zk+.08), Q(a*s, -(k+.1)*s, zk+.08), Q(-a*s, 0, z+h+.08), Q(a*s, 0, z+h+.08); roof_slope(M, mat, col, (E0, E1, K1, K0), th); roof_slope(M, mat, col, (K0, K1, R1, R0), th)
    for s in (-1, 1):
        A, B, K1, T, K0 = Q(s*L/2, -b*s, z), Q(s*L/2, b*s, z), Q(s*L/2, k*s, zk), Q(s*L/2, 0, z+h), Q(s*L/2, -k*s, zk); M.face(wmat, (A, B, K1, T, K0), wcol, ((0, z), (W, z), (b+k, zk), (b, z+h), (b-k, zk)))
    return h


def skewed(M, body, z, shape, pitch, mat, col, wmat, wcol, o=.45, bx=.58, bz=.66):
    """Двускатная, ломаная или односкатная над косым контуром: скаты режутся по самому дому, стены подняты до них. Раньше такой дом получал чужую крышу мимо стен."""
    c, u, v, L, W = MONO[0] if shape == 'mono' else mrr(body); h = W/2*pitch; k = W/2*bx; s_ = lambda p: float((np.asarray(p[:2])-c)@v)
    if shape == 'mono': f, cuts, h = (lambda p: (s_(p)+W/2)*pitch), [], W*pitch
    elif shape == 'gable': f, cuts = (lambda p: (W/2-abs(s_(p)))*pitch), [0.]
    else: f, cuts = (lambda p: h*bz*(W/2-abs(s_(p)))/(W/2-k) if abs(s_(p)) > k else h*bz+h*(1-bz)*(k-abs(s_(p)))/k), [-k, 0., k]
    P = [body.buffer(o, join_style=2)]
    for q in cuts: l = LineString([c+v*q-u*200, c+v*q+u*200]); P = [e for g in P for e in shapely.get_parts(shapely.ops.split(g, l)) if e.area > .01]
    for g in P:
        m = np.array(g.representative_point().coords[0]); e = .05*v; lin = lambda p, m=m, e=e: f(m)+(f(m+e)-f(m-e))/.1*(s_(p)-s_(m)); R = np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]      # продолжение своей плоскости, без излома на границе
        if g.convex_hull.area-g.area < .02: roof_slope(M, mat, col, [(*q, z+lin(q)+.08) for q in R], .1)
        else: [roof_slope(M, mat, col, [(*q[:2], z+lin(q)+.08) for q in t], 0) for t in bc.flat_tris(g, lambda x, y: 0., True)]
    for w in walls_of(body):
        a, b = s_(w.o), s_(w.o+w.t*w.L); X = sorted({0., w.L, *[(q-a)/(b-a)*w.L for q in cuts if (q-a)*(q-b) < -1e-9]}); T = [(x, max(0., f(w.o+w.t*x))) for x in X]
        if max(t for _, t in T) > .03: P_ = [(0., 0.), (w.L, 0.)]+[(x, t) for x, t in T[::-1] if t > .001]; len(P_) > 2 and M.face(wmat, [(*(w.o+w.t*x), z+t) for x, t in P_], wcol, P_)
    return h


def hip(M, p, z, pitch, mat, col, o=.5, lod=0):
    c, u, v, L, W = mrr(p); Q = lambda a, b, zz: (*(c+u*a+v*b), zz); a, b = L/2+o, W/2+o; h = b*pitch; k = max(0, a-b); th = 0 if lod else .1; e = z+.02
    roof_slope(M, mat, col, (Q(-a, -b, e), Q(a, -b, e), Q(k, 0, e+h), Q(-k, 0, e+h)) if k > .05 else (Q(-a, -b, e), Q(a, -b, e), Q(0, 0, e+h)), th); roof_slope(M, mat, col, (Q(a, b, e), Q(-a, b, e), Q(-k, 0, e+h), Q(k, 0, e+h)) if k > .05 else (Q(a, b, e), Q(-a, b, e), Q(0, 0, e+h)), th); roof_slope(M, mat, col, (Q(a, -b, e), Q(a, b, e), Q(k, 0, e+h)), th); roof_slope(M, mat, col, (Q(-a, b, e), Q(-a, -b, e), Q(-k, 0, e+h)), th); return h


def skeleton(p, n=56):
    """Вальма на любом контуре: контур сжимается шагами, полоса у каждой стороны собирается в один плоский скат. -> [(скат, точка на стороне, нормаль внутрь)], наибольшее удаление от края."""
    from shapely.geometry.polygon import orient; p = orient(Polygon(p.simplify(.25).exterior)); X = np.array(p.exterior.coords); E = []
    for a, b in zip(X[:-1], X[1:]): t = (b-a)/np.hypot(*(b-a)); E.append((a, t, np.array([-t[1], t[0]])))
    lo, hi = 0., 60.
    for _ in range(22): m = (lo+hi)/2; lo, hi = (m, hi) if not p.buffer(-m, join_style=2, mitre_limit=40).is_empty else (lo, m)
    segs = lambda g: [(np.array(c[:2]), np.array(d[:2])) for q in map(orient, bc.polys(g)) for c, d in zip(q.exterior.coords, q.exterior.coords[1:])]; got = [[] for _ in E]; ds = np.linspace(0, lo*.997, n+1); prev = segs(p)
    def own(S, d):                                                                          # стороны сжатого контура по исходным: та же прямая, то же направление
        o = [[] for _ in E]
        for a, b in S:
            l = np.hypot(*(b-a))
            if l < 1e-4: continue
            k = min(range(len(E)), key=lambda i: abs((a-E[i][0])@E[i][2]-d)+abs((b-E[i][0])@E[i][2]-d)+9*(1-(b-a)@E[i][1]/l)); o[k].append((a, b))
        return o
    live = [[([a], [b]) for a, b in q] for q in own(prev, 0.)]                             # цепочка: левый и правый край ската снизу вверх
    done = lambda i, L, R, top=(): got[i].append(Polygon([*L, *top, *R[::-1]][::-1])) if len({tuple(np.round(q, 3)) for q in [*L, *top, *R]}) > 2 else None
    for d in ds[1:]:
        B = own(segs(p.buffer(-d, join_style=2, mitre_limit=40)), d)
        for i, (a0, t, nn) in enumerate(E):
            nxt = []; used = set()
            for L, R in live[i]:
                a, b = L[-1], R[-1]; near = sorted((k for k, (c, e) in enumerate(B[i]) if k not in used and c@t < b@t+.02 and e@t > a@t-.02), key=lambda k: B[i][k][0]@t)
                if len(near) == 1: c, e = B[i][near[0]]; used.add(near[0]); nxt.append((L+[c], R+[e]))
                elif near: c, e = B[i][near[0]][0], B[i][near[-1]][1]; done(i, L, R, (c, e)); used.update(near); nxt += [([B[i][k][0]], [B[i][k][1]]) for k in near]
                else: done(i, L, R, ((a+b)/2+nn*min(np.hypot(*(b-a))/2, ds[1]),))
            live[i] = nxt
    [done(i, L, R) for i in range(len(E)) for L, R in live[i]]
    return [(q, E[i][0], E[i][2]) for i, g in enumerate(got) for h in g for q in bc.polys(h.buffer(0).simplify(.012)) if q.area > .02], lo


def skel_roof(M, p, z, pitch, mat, col):
    S, d = skeleton(p)
    for q, a, nn in S:
        for T in np.array(bc.flat_tris(q, lambda x, y: 0.), float).reshape(-1, 3, 3):
            T[:, 2] = z+np.clip((T[:, :2]-a)@nn, 0, d)*pitch
            if np.linalg.norm(np.cross(T[1]-T[0], T[2]-T[0])) > 1e-5: roof_slope(M, mat, col, T, 0)
    return d*pitch


def chimney(M, x, y, z0, z1, w=.5, mat='brick', col=(.66, .4, .31)):
    o, t, n = np.array([x-w/2, y+w/2]), np.array([1., 0]), np.array([0, -1.]); M.box(mat, o, t, n, 0, w, z0, z1, 0, w, col, back=True, bottom=False); M.box(mat, o, t, n, -.05, w+.05, z1-.18, z1-.05, -.05, w+.05, col, back=True); M.box('iron', o, t, n, .1, w-.1, z1, z1+.06, .1, w-.1, (.1, .1, .1))


MONO = [None]                                                                                # односкатная крыша: центр, вдоль, вверх по скату, длина, ширина
def mono_axes(body, ga=None):
    """ga: азимут, куда падает скат (стена этой стороны ниже). Без него скат падает поперёк длинной стороны."""
    c, u, v, L, W = mrr(body)
    if ga is None: return c, u, v, L, W
    g = np.array([math.sin(math.radians(ga)), math.cos(math.radians(ga))]); s = np.sign(u[0]*v[1]-u[1]*v[0]); lo, a, b = max(((v, L, W), (-v, L, W), (u, W, L), (-u, W, L)), key=lambda q: float(q[0]@g)); v = -lo; return c, np.array([v[1], -v[0]])*s, v, a, b


def closed(p, body, shape, z0, H, pitch, rh):
    """Замкнутый объём с общими вершинами: коробка с двускатной или вальмовой крышей, иначе выдавленный контур."""
    M = Mesh(); W_, R_ = (.8, .78, .74), (.5, .45, .42); shape = 'gable' if shape == 'gambrel' else shape
    if shape == 'mono' and MONO[0]:
        c, u, v, L, W = MONO[0]; Q = lambda a, b, z: (*(c+u*a+v*b), z); a, b = L/2, W/2; C = [(-a, -b), (a, -b), (a, b), (-a, b)]; C = C if u[0]*v[1]-u[1]*v[0] > 0 else C[::-1]; B, T = [Q(*q, z0) for q in C], [Q(*q, H+(rh if q[1] > 0 else 0)) for q in C]; M.face('wall', B[::-1], W_); M.face('roof', T, R_)
        for j in range(4): M.face('wall', (B[j], B[(j+1) % 4], T[(j+1) % 4], T[j]), W_)
        return M
    if shape in ('gable', 'hip'):
        c, u, v, L, W = mrr(body); v = v if u[0]*v[1]-u[1]*v[0] > 0 else -v; Q = lambda a, b, z: (*(c+u*a+v*b), z); a, b = L/2, W/2; C = [(-a, -b), (a, -b), (a, b), (-a, b)]; B, T = [Q(*q, z0) for q in C], [Q(*q, H) for q in C]; h = H+b*pitch; k = a if shape == 'gable' else max(0., a-b); M.face('wall', B[::-1], W_)
        for j in range(4): M.face('wall', (B[j], B[(j+1) % 4], T[(j+1) % 4], T[j]), W_)
        if k > .05: r0, r1 = Q(-k, 0, h), Q(k, 0, h); M.face('roof', (T[0], T[1], r1, r0), R_); M.face('roof', (T[2], T[3], r0, r1), R_); m = 'wall' if shape == 'gable' else 'roof'; M.face(m, (T[1], T[2], r1), W_ if m == 'wall' else R_); M.face(m, (T[3], T[0], r0), W_ if m == 'wall' else R_)
        else: r0 = Q(0, 0, h); [M.face('roof', (T[j], T[(j+1) % 4], r0), R_) for j in range(4)]
        return M
    import mapbox_earcut as ec
    z1 = H+rh*.5 if shape == 'multi' else H+.1
    for q in bc.polys(shapely.set_precision(p.simplify(.05), .01)):
        if q.area < .5: continue
        q = shapely.geometry.polygon.orient(q); R = [np.asarray(r.coords)[:-1, :2] for r in (q.exterior, *q.interiors)]; v = np.concatenate(R); ix = ec.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
        for t in ix:
            a, b, c = v[t]; t = t if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) > 0 else t[::-1]; M.face('roof', [(*v[k], z1) for k in t], R_); M.face('wall', [(*v[k], z0) for k in t[::-1]], W_)
        for r in R:
            for k in range(len(r)): a, b = r[k], r[(k+1) % len(r)]; M.face('wall', ((*a, z0), (*b, z0), (*b, z1), (*a, z1)), W_)
    return M


def solid(p, z0, z1, rf):
    """Замкнутый объём: стены, дно, крыша rf(M)."""
    M = Mesh()
    for q in bc.polys(p):
        for w in walls_of(q): M.face('wall', ((*w.o, z0), (*(w.o+w.t*w.L), z0), (*(w.o+w.t*w.L), z1), (*w.o, z1)), (.8, .78, .74))
        M.poly('wall', q, z0, (.5, .5, .5), up=False)
    rf(M); return M


def roofing(c, q, kind):
    """Крыша по виду сверху (data/roofs.json, записано на глаз): буква -> материал, цвет, плоская ли."""
    k = .86+.28*q; m = lambda h: ('prof', tuple(v*k for v in rgb(h)), False)
    if c[0] == '#': return 'prof', rgb(c), False
    if c == 's': return 'slate', (k*.97, k*.95, k*.92), False
    if c == 'g': return ('seam', (.95*k, .97*k, k), False) if q < .62 or kind != 'house' else ('slate', (1.16, 1.18, 1.2), False)
    if c == 'v': return 'slate', (.92*k, 1.02*k, .93*k), False
    if c in 'fw': return 'bitumen', (1, 1, 1) if c == 'f' else (2., 2., 2.), True
    return m(dict(r='#a2433f', d='#6f2d2f', o='#b0573d', n='#2f6650', b='#33497c', t='#3f9590', k='#74594c')[c])


def by_height(t, g, hg, fl0):
    """Этажи по измеренной высоте (heights.py). Маленькие дома съёмка занижает, пороги выверены по домам, осмотренным в панорамах."""
    h, m = hg; S = g.area; k = bc.style(t, g, fl0)[0]
    if m < .4: return fl0
    if k in ('house', 'town'): return (2 if h > 5.2 else 1.5 if h > 3.9 else 1) if S < 150 else (2 if h > 5.4 else 1.5 if h > 4.6 else 1) if S < 260 else (3 if h > 10.2 and S > 450 else 2 if h > 5. else 1)
    if k == 'block': return int(np.clip(round((h-1)/2.9), 2, 5)) if h > 5 else fl0
    return fl0


def build(b, ctx):
    """b: запись дома, z пола = 0 местных координат. -> (вид, [LOD0, LOD1, LOD2], сведения)"""
    t, g = b['t'], b['g']; i = b['id']; r = np.random.default_rng(i % (2**31)); ky = b.get('key', str(i)); part = '/' in ky; ob = ctx['OBS'].get(str(i), {}) if not part else {}; sv = ctx['SV'].get(ky) or ctx['SV'].get(str(i), {}); seen = 'fl' in ob; lv = bc.levels_tag(t); hg = ctx['HG'].get(str(i)); fl = ob.get('fl') or lv or bc.guess_floors(t, g); fl = sv['fl'] if 'fl' in sv else by_height(t, g, hg, fl) if hg and not seen and not lv else fl; n = max(1, int(fl)); kind, *_ = bc.style(t, g, fl); near = math.hypot(g.centroid.x, g.centroid.y) < 950; pick = lambda L: rgb(L[int(r.integers(0, len(L)))]); base = -(b['z']-b['lo'])-.6; c0 = np.array(g.centroid.coords[0]); g = shapely.affinity.translate(g, -c0[0], -c0[1]); p = max(bc.polys(g), key=lambda q: q.area); p = Polygon(p.exterior) if kind != 'block' else p
    if seen: kind = 'town' if kind in ('shed', 'ind', 'big', 'house') else kind
    if t['building'] in ('garage', 'garages'): kind = 'garage'
    if sv.get('kind'): kind = sv['kind']
    elif sv and kind in ('shed', 'house') and fl >= 2: kind = 'town'
    elif sv and kind == 'shed': kind = 'house'
    p = p.simplify(.12) if p.simplify(.12).is_valid else p; c, u, v, L, W = mrr(p); rect = p.area/max(L*W, 1e-6) > .88 and not b.get('poly'); pr = p.minimum_rotated_rectangle if rect else p; pr = Polygon(bc.ccw(bc.ring(pr.exterior.coords)))
    # --- стиль
    fh = 3.0; st = dict(depth=.1, frame=(.93, .93, .91), sill=False); wmat, wcol = 'plaster', (.9, .88, .82); rmat, rcol = 'slate', (1, 1, 1); shape, pitch, ov = 'hip', .5, .5; plinth = rgb('#a9a49a'); ww, wh, sill0, step = 1.05, 1.5, .85, 2.7
    q = r.random()
    if kind == 'house':
        fh = 2.75; two = n > 1; wmat, wcol = ('boards', pick(BOARD)) if q < .46 else ('logs', pick(LOGC)) if q < .68 else ('siding', pick(SIDING)) if q < .84 else ('brick', pick(BRICK)) if q < .94 else ('plaster', pick(PLASTER)); shape = 'gable' if rect else 'multi'; pitch = r.uniform(.62, .95); q2 = r.random(); rmat, rcol = ('slate', (1, 1, 1)) if q2 < .38 else ('prof', pick(PROF)) if q2 < .84 else ('seam', (.95, .97, 1)); ww, wh, sill0, step = .85, 1.25, .75, 2.1; st.update(case='wood' if wmat != 'siding' or r.random() < .4 else None, cc=pick(CASE), carve=r.random() < .3, div='T' if r.random() < .75 else 'I', depth=.07); plinth = rgb('#9c968b')
    elif kind == 'town':
        wood = not seen and r.random() < (.35 if near else .55) and p.area < 700; fh = 3.2 if near or seen else 3.0; wmat, wcol = ('boards', pick(BOARD)) if wood else (('plaster', pick(PLASTER)) if r.random() < .72 else ('brick', pick(BRICK))); shape = 'hip' if rect else 'multi'; pitch = .5; q2 = r.random(); rmat, rcol = ('seam', (.95, .97, 1)) if q2 < .5 else ('slate', (1, 1, 1)) if q2 < .74 else ('prof', pick(PROF)); ww, wh, sill0, step = 1.05, 1.6, .8, 2.6; st.update(depth=.09 if wood else .17, case='wood' if wood else ('trim' if near and r.random() < .5 else None), cc=rgb('#f3f1ea'), sill=not wood, div='T')
    elif kind == 'block':
        fh = 2.8; q2 = r.random(); wmat, wcol = ('brick', rgb('#e4dfd4')) if q2 < .55 else ('panel', rgb('#d9d6cc')) if q2 < .8 else ('brick', rgb('#a86a52')); shape = 'flat'; ww, wh, sill0, step = 1.4, 1.5, .85, 3.1; st.update(depth=.13, div='L', sill=True, frame=(.95, .95, .95) if r.random() < .6 else (.45, .30, .20))
    elif kind == 'ind': fh = 5.4/n if n < 2 else 3.4; wmat, wcol = ('brick', pick(BRICK)) if r.random() < .5 else ('prof', rgb('#b9c2c4')) if r.random() < .5 else ('panel', rgb('#cfccc2')); shape = 'gable' if rect and W < 24 else 'flat'; pitch = .25; rmat, rcol = ('prof', rgb('#9aa3a6')); ww, wh, sill0, step = 2.2, 1.3, 2.4, 4.6; st.update(depth=.12, div='I'); ov = .3
    elif kind == 'big': fh = 3.5; shape = 'flat'; wmat, wcol = ('plaster', pick(PLASTER)); ww, wh, sill0, step = 1.8, 1.7, .9, 3.2; st.update(depth=.14, div='L', sill=True)
    elif kind in ('shed', 'garage'): fh = 2.3; wmat, wcol = ('boards', rgb(['#8f877b', '#7d766b', '#a08f76', '#9b9488'][int(r.integers(0, 4))])) if kind == 'shed' else ('brick', pick(BRICK)); shape = 'gable' if rect and p.area < 90 and kind == 'shed' else 'flat' if not rect or p.area > 90 else 'mono'; pitch = r.uniform(.45, .75); rmat, rcol = ('slate', (.95, .95, .95)) if r.random() < .6 else ('bitumen', (.5, .5, .5)); ov = .25
    if seen: wmat, wcol = 'plaster', rgb(ob['wall']); shape = 'hip' if rect else 'multi'; pitch = 1. if ob.get('shape') == 'mans' else .42; st.update(depth=.18, case='trim', cc=rgb(ob.get('frame', '#f4f1ea')), sill=True, frame=rgb(ob.get('frame', '#f1efe8'))); step = ob.get('step', 2.7); rmat, rcol = 'seam', (.95, .97, 1)
    if 'roof' in ob: rr = rgb(ob['roof']); grey = max(rr)-min(rr) < .12; rmat, rcol = ('seam', (.95, .97, 1)) if grey else ('prof', tuple(k*.8 for k in rr))
    if sv:                                                                                # осмотрено в панорамах: материал и цвет стен
        if 'mat' in sv: wmat = sv['mat']; wood_ = wmat in ('boards', 'logs', 'siding'); st.update(case=sv.get('case', 'wood' if wood_ and wmat != 'siding' else None if wmat != 'plaster' else 'trim'), sill=not wood_, depth=.08 if wood_ else .17, cc=rgb(sv.get('cc', '#f1eee6')))
        if 'wall' in sv: wcol = rgb(sv['wall'])
        if 'frame' in sv: st['frame'] = rgb(sv['frame'])
        if 'step' in sv: step = float(sv['step'])
        if 'pl' in sv: plinth = rgb(sv['pl'])
        if 'shape' in sv: shape = sv['shape'] if rect or sv['shape'] == 'flat' else 'multi'
        if 'pitch' in sv: pitch = float(sv['pitch'])
        if sv.get('case') in ('none', '0'): st['case'] = None
        if 'div' in sv: st['div'] = sv['div']
        if 'c1' in sv: st['c1'] = rgb(sv['c1'])                                            # наличники первого этажа другого цвета
        if 'rust' in sv: st['rust'] = rgb('#'+sv['rust'].strip('#'))                       # цвет швов руста на низе (w1)
        if 'pl' in sv: st['pc'] = rgb('#'+sv['pl'].strip('#'))
        if 'rust' in sv: st['mc'] = wcol                                                   # стена мезонина цвета дома, фронтон белый
        if 'mg' in sv: st['mg'] = float(sv['mg'])                                          # высота щипца домиков на крыше в долях их ширины
        if 'karn' in sv: st['karn'] = int(sv['karn'])                                                    # полка и щит над окнами верхнего этажа
        if 'av' in sv: st['av'] = float(sv['av'])                                          # ширина белой обводки у окон с аркой
        if 'ov' in sv: ov = float(sv['ov'])
        if 'cw' in sv: st['cw'] = float(sv['cw'])                                          # ширина обрамления окна
        if 'ww' in sv: ww = float(sv['ww'])
        if 'wh' in sv: wh = float(sv['wh'])
    rc = sv.get('roof') or (ctx['ROOF'].get(str(i)) if 'roof' not in ob else None); q9 = np.random.default_rng(i % (2**31)+99).random(3)
    if rc is None and 'roof' not in ob and kind in ('house', 'town') and not seen:           # где сверху не смотрел, доли как в осмотренных кварталах
        cut = (.60, .78) if kind == 'house' else (.45, .80); rc = 's' if q9[0] < cut[0] else 'g' if q9[0] < cut[1] else 'krdnbkdo'[int(q9[1]*8)]
    if rc: rmat, rcol, flat_ = roofing(rc, q9[2], kind); shape = 'flat' if flat_ and kind not in ('house',) else ('hip' if rect else 'multi') if shape == 'flat' and not flat_ and kind in ('block', 'big') and rc in 'grdnbkto' else shape; pitch = min(pitch, .38) if kind in ('block', 'big') else pitch; ov = .5 if kind in ('block', 'big') and shape != 'flat' else ov
    skew = not rect and sv.get('shape') in ('gable', 'gambrel', 'mono', 'none') and (p.area/max(L*W, 1e-6) > .78 or sv['shape'] in ('mono', 'none')); shape = sv['shape'] if skew else shape      # форма крыши, увиденная в панораме, важнее кривизны контура
    st['roofm'] = (rmat, rcol)
    if hg and hg[1] > .72 and p.area > 240 and hg[0] > 4.4*max(1, n-.6):                    # высота этажа по съёмке
        if kind in ('town', 'house') and n > 1: fh = .35*fh+.65*float(np.clip((hg[0]-.8-.17*pitch*min(W, 16))/n, 2.7, 4.0))
        elif kind in ('ind', 'big'): fh = float(np.clip(hg[0]-.4, 3.2, 15))/n
    fh = float(sv['fh']) if 'fh' in sv else fh; ROT[0] = bool(int(sv.get('rot', 0)))
    H = n*fh+(.35 if kind in ('house', 'town') else .5 if kind == 'block' else .2); rows = [(sill0+k*fh, wh) for k in range(n)]
    if kind == 'house' and fl % 1: H += 1.
    tree, G0 = ctx['tree'], ctx['geoms']; free = lambda w: not any((ctx['ids'][j] != i or part) and G0[j].contains(Point(*(w.o+w.t*w.L/2+w.n*.9+c0))) for j in tree.query(Point(*(w.o+w.t*w.L/2+w.n*.9+c0))))
    body = pr; WS = walls_of(body); LV = []
    # уличная сторона
    best = None
    for k, w in enumerate(WS):
        if w.L < 3: continue
        m = Point(*(w.o+w.t*w.L/2+w.n*3+c0)); j = ctx['st'].nearest(m); dd = ctx['st'].geometries[j].distance(m)-.3*w.L
        if best is None or dd < best[0]: best = (dd, k)
    front = best[1] if best else 0
    if 'fr' in sv: front = min((k for k, w in enumerate(WS) if w.L > 3), key=lambda k: abs((math.degrees(math.atan2(*WS[k].n[:2]))-float(sv['fr'])+180) % 360-180))      # fr=224: лицевая стена та, что глядит на этот азимут
    if 'gd' in sv: ROT[0] = False; par = abs(float(mrr(body)[1] @ WS[front].n)) > .7; ROT[0] = par != (str(sv['gd']) == '1')      # gd=1 фронтон на улицу, gd=0 конёк вдоль улицы
    if 'ga' in sv: ROT[0] = False; g_ = math.radians(float(sv['ga'])); ROT[0] = abs(float(mrr(body)[1] @ np.array([math.sin(g_), math.cos(g_)]))) < .7      # ga=48 фронтон глядит на азимут 48, для угловых домов
    fc = ctx['FAC'].get(ky, {}); MS = {}; H = float(fc.get('H', H))
    if shape in ('gable', 'gambrel') and 'ga' not in sv and 'gd' not in sv and (g_ := proemy.facing(fc.get('o', []), H)) is not None: ROT[0] = False; g_ = math.radians(g_); ROT[0] = abs(float(mrr(body)[1] @ np.array([math.sin(g_), math.cos(g_)]))) < .7      # фронтон там, где чердачное окно
    for o in fc.get('o', []):                                                              # обмер по панораме: каждая запись к своей стене
        q = np.array([o['X'], o['Y']])-c0; an = math.radians(o['a']); nv = np.array([math.sin(an), math.cos(an)]); k = min(range(len(WS)), key=lambda k: abs((q-WS[k].o)@WS[k].n)+max(0, -((q-WS[k].o)@WS[k].t), (q-WS[k].o)@WS[k].t-WS[k].L)+20*(WS[k].n@nv < .8)); MS.setdefault(k, []).append((float((q-WS[k].o)@WS[k].t), o))
    MONO[0] = mono_axes(body, float(sv['ga']) if 'ga' in sv else None) if shape == 'mono' else None
    okna = []; tp = lambda H: proemy.roof_top(shape, body, H, pitch, mrr, MONO[0])
    if MS:
        MS, okna = proemy.one_view(MS, WS, H, tp(H), c0); H1 = proemy.taller(MS, WS, H, tp(H), 'H' in fc); okna += [('карниз поднят', '', round(H1-H, 2))] if H1 > H+.02 else []; H = H1
        MS, q_ = proemy.inside(MS, WS, H, tp(H)); okna += q_
    fh, rows = (H/n, [(sill0+k*H/n, min(wh, H/n-sill0-.35)) for k in range(n)]) if 'H' in fc or any(q[0] == 'карниз поднят' for q in okna) else (fh, rows)
    info = dict(kind=kind, fl=fl, seen=seen, lv=bool(lv), okna=okna, shape=shape); zp = min(0., base+.6+float(sv['ph'])) if 'ph' in sv else 0.      # ph: видимая высота цоколя над землёй
    low1 = (min(float(sv.get('h1', fh)), H), sv.get('m1', wmat), rgb(sv['w1'])) if 'w1' in sv and (n > 1 or 'h1' in sv) else None      # низ другой: каменный этаж под деревянным
    st.update(pitch=pitch, dep=float(mrr(body)[4]), gab=shape == 'gable')
    for lod in (0, 1):
        M = Mesh(); r = np.random.default_rng(i % (2**31)+7)
        for k, w in enumerate(WS):
            P = lambda x, z, d=0.: (*(w.o+w.t*x+w.n*d), z); fr = free(w); win = kind not in ('shed', 'garage') and fr and w.L > (2.2 if kind == 'house' else 2.6); N = max(1, int(round((w.L-.5)/step))) if win else 0; cols = [w.L*(a+.5)/N for a in range(N)] if N else []; rw = rows
            if sv.get('n') == '0': cols = []                                                 # n=0: глухие стены со всех сторон, самому окон не придумывать
            if k == front and 'n' in sv and fr and w.L > 2.4: N = int(sv['n']); cols = [w.L*(a+.5)/N for a in range(N)] if N else []
            if kind == 'house' and k != front and len(cols) > 3: cols = cols[::2]
            if kind == 'ind' and k == front and len(cols) > 1: cols = cols[1:]
            cw = min(ww, w.L/max(N, 1)-.35) if N else ww
            if N and cw < .5: cols = []
            wm_, wc_ = (sv.get('sm', wmat), rgb(sv['sw'])) if 'sw' in sv and k != front else (wmat, wcol); low_ = low1 if k == front or 'lf' not in sv else None      # sw sm: бока другого цвета; lf=1: низ другой только с улицы
            if k in MS: cols = []; measured(M, w, H, MS[k], wm_, wc_, st, r, lod, zp, low_)
            elif low_: wall(M, w, zp, low1[0], cols, [q for q in rw if q[0] < low1[0]-.5], cw, *low1[1:]); wall(M, w, low1[0], H, cols, [q for q in rw if q[0] >= low1[0]-.5], cw, wm_, wc_)
            else: wall(M, w, zp, H, cols, rw, cw, wm_, wc_)
            M.box('concrete', w.o, w.t, w.n, -.05, w.L+.05, base, zp, -.02, .06, plinth, bottom=False) if kind not in ('garage',) else M.face('concrete', (P(0, base), P(w.L, base), P(w.L, 0), P(0, 0)), plinth)
            for y, h in rw:
                for x in cols: window(M, w, x, y, cw, h, st, r, lod)
            if lod: continue
            if wmat in ('boards', 'logs', 'siding') and kind in ('house', 'town'): cc = tuple(min(1, q*1.12) for q in wcol) if wmat != 'siding' else (.95, .95, .92); M.box('paint', w.o, w.t, w.n, -.06, .1, 0, H, 0, .035, cc); M.box('paint', w.o, w.t, w.n, w.L-.1, w.L+.06, 0, H, 0, .035, cc)
            if wmat == 'logs' and w.L > 3:                                                # выпуски сруба
                for x in (0., w.L): M.box('logs', w.o, w.t, w.n, x-.13, x+.13, 0, H-.1, 0, .16, wcol)
            if kind == 'town' and wmat != 'boards' and str(sv.get('kar', 1)) != '0':
                M.box('paint', w.o, w.t, w.n, -.22, w.L+.22, H-.34, H-.02, 0, .22, (.95, .94, .9)); [M.box('paint', w.o, w.t, w.n, -.08, w.L+.08, zb_, zb_+.16, 0, .08, (.95, .94, .9)) for zb_ in ([float(sv['kb'])] if 'kb' in sv else [low1[0]-.04] if low1 and 'rust' in sv else [q*fh+.18 for q in range(1, n)])] if near or seen else None
            if kind == 'block':
                M.box('concrete', w.o, w.t, w.n, -.02, w.L+.02, H, H+.55, -.25, .02, (.8, .8, .78), back=True)
                if w.L > 24: 
                    for a, x in enumerate(cols):
                        if a % 4 in (1, 2) and fl >= 4: [balcony(M, w, x, y-.85, r) for y, h in rw[1:]]
        # крыльцо, входы, ворота
        w = WS[front]; P = lambda x, z, d=0.: (*(w.o+w.t*x+w.n*d), z)
        if not lod:
            if MS and any(o['k'] in 'dDG' for q in MS.values() for _, o in q): pass           # двери уже есть в обмере
            elif 'por' in sv and w.L > 4: porch(M, w, w.L*float(sv['por']), base, wmat, wcol, rmat, rcol, r)
            elif 'dr' in sv: float(sv['dr']) > 0 and door(M, w, float(sv['dr']), base, r, kind)      # dr=0: двери с улицы нет
            elif kind == 'house': side = WS[(front+1) % len(WS)] if len(WS) > 3 else w; porch(M, side, min(side.L*.5, side.L-1.2), base, wmat, wcol, rmat, rcol, r)
            elif kind == 'town': door(M, WS[(front+(0 if seen else len(WS)//2)) % len(WS)], .5, base, r, kind)
            elif kind == 'block': back = WS[(front+len(WS)//2) % len(WS)]; [door(M, back, (a+.5)/max(1, round(back.L/24)), base, r, kind) for a in range(max(1, round(back.L/24)))]
            elif kind in ('ind', 'garage', 'shed'): m = max(1, int(w.L//3.6)) if kind == 'garage' else 1; gw = 2.6 if kind != 'shed' else 1.; gh = 3.2 if kind == 'ind' else 2.05; [M.box('iron' if kind != 'shed' else 'boards', w.o, w.t, w.n, x-gw/2, x+gw/2, base*.3 if kind != 'ind' else 0, gh, 0, .05, pick(PROF) if kind != 'shed' else (.5, .46, .4)) for x in [w.L*(a+.5)/m for a in range(m)]]
        # крыша
        def roof(M, lod):
            if skew and shape != 'none': return skewed(M, body, H, shape, pitch if shape != 'mono' or 'pitch' in sv else .15, rmat, rcol, wmat, wcol, ov, float(sv.get('bx', .58)), float(sv.get('bz', .66)))
            if shape == 'gable': return gable(M, body, H, pitch, rmat, rcol, wmat if kind != 'ind' else 'prof', wcol, ov, st if kind == 'house' and sv.get('gw') != '0' and not (MS and any(o['k'] in 'wWan' and o['y'] >= H-.5 for q in MS.values() for _, o in q)) else None, r, lod)
            if shape == 'gambrel': return gambrel(M, body, H, pitch, rmat, rcol, wmat, wcol, ov, lod, float(sv.get('bx', .58)), float(sv.get('bz', .66)))      # bx, bz: где излом мансарды, доли полуширины и высоты
            if shape == 'hip': return hip(M, body, H, pitch, rmat, rcol, ov, lod)
            if shape == 'mono': c_, u_, v_, L_, W_ = MONO[0]; k_ = pitch if 'pitch' in sv else .15; Q = lambda a, b_, z: (*(c_+u_*a+v_*b_), z); a, b_ = L_/2+ov, W_/2+ov; roof_slope(M, rmat, rcol, (Q(-a, -b_, H-.05), Q(a, -b_, H-.05), Q(a, b_, H+W_*(k_+.01)), Q(-a, b_, H+W_*(k_+.01))), .12 if not lod else 0); [M.face(wmat, f, wcol) for f in ((Q(L_/2, -W_/2, H), Q(L_/2, W_/2, H), Q(L_/2, W_/2, H+W_*k_)), (Q(-L_/2, W_/2, H), Q(-L_/2, -W_/2, H), Q(-L_/2, W_/2, H+W_*k_)), (Q(L_/2, W_/2, H), Q(-L_/2, W_/2, H), Q(-L_/2, W_/2, H+W_*k_), Q(L_/2, W_/2, H+W_*k_)))]; return W_*.16
            if shape == 'multi':
                R = rects(body); R = R if R and (shapely.union_all(R).symmetric_difference(body).area < .06*body.area and shapely.union_all(R).difference(body.buffer(.3, join_style=2)).area < .3) else None        # косой угол прямоугольниками не покрыть
                if R:
                    [M.poly(rmat, q.buffer(.3, join_style=2), H+.06, rcol) for q in bc.polys(body.difference(shapely.union_all(R).buffer(.05, join_style=2))) if q.area > .05]      # уголок, не попавший в прямоугольники, тоже накрыт
                    return max(hip(M, q, H, pitch, rmat, rcol, ov, lod) if kind != 'house' else gable(M, q, H, pitch*.85, rmat, rcol, wmat, wcol, ov, None, r, lod) for q in R)
                M.poly('soffit', body.buffer(ov, join_style=2), H, (.6, .57, .5), up=False); return skel_roof(M, body.buffer(ov, join_style=2), H+.02, pitch, rmat, rcol)
            if shape == 'none':                                                          # сгоревший дом без крыши: внутри чернота, сверху обугленные балки
                M.poly('soil', body, H-2.4, (.25, .22, .2)); c_, u_, v_, L_, W_ = mrr(body); [M.box('soffit', c_+u_*x_-v_*W_/2, v_, u_, 0, W_, H-.05, H+.17, -.09, .09, (.12, .1, .09), back=True) for x_ in np.arange(-L_/2+1.2, L_/2-1, 1.9)] if not lod else None; return 0
            M.poly('bitumen', body, H+.02, (1, 1, 1)); return 0
        MONO[0] = mono_axes(body, float(sv['ga']) if 'ga' in sv else None) if shape == 'mono' else None
        CHK[0] = (.44, [rgb('#'+q.strip('#')) for q in sv['chk'].split('/')]) if 'chk' in sv and not lod else None      # chk=2a4a9a/f0f0ee/8a94a4: крыша ромбами
        k0_ = len(M.f); rh = roof(M, lod); CHK[0] = None
        for k, Q_ in MS.items():                                                           # свес крыши обрывается на мезонине
            for x_, o in Q_: M.notch(k0_, WS[k], x_-o['w']/2, x_+o['w']/2) if o['k'] == 'M' and o['w'] >= 2.8 and not str(o.get('s', '')).endswith('-') else None
        if not lod and shape != 'flat' and kind in ('house', 'town') and sv.get('tr') != '0':      # tr=0: труб на крыше не видно
            for a in range(1 if kind == 'house' else max(1, min(4, int(L/11)))): x, y = c+u*(L*(-.22+.28*a if kind == 'house' else (a+.5)/max(1, min(4, int(L/11)))-.5)*.8)+v*W*.1; chimney(M, x, y, H+max(0, rh*.45), H+rh+(.7 if kind == 'house' else .9), .5 if kind == 'house' else .7, 'brick', rgb('#a8654e') if r.random() < .6 else rgb('#e4dfd3'))
        if not lod and kind == 'block': [M.box('concrete', c+u*x, u, -v, -.6, .6, H, H+1.3, -.4, .4, (.75, .74, .7), back=True) for x in np.linspace(-L*.38, L*.38, max(2, int(L/16)))]
        ex_ = {k_: sv[k_] for k_ in ('low', 'ped', 'att', 'mez') if k_ in sv}
        if (seen and not MS or ex_) and not lod: extras(M, {**(ob if not MS else {}), **ex_, 'wm': wmat if ex_ else 'plaster'}, body, H, fh, n, WS[front], wcol, rmat, rcol, c0, ctx, r, st)
        LV.append(M)
    LV.append(closed(p, body, 'multi' if skew else shape, base, H, pitch, rh)); info.update(h=round(H+rh, 1), skew=bool(skew)); return kind, LV, info, c0


def balcony(M, w, x, z, r):
    M.box('concrete', w.o, w.t, w.n, x-1.5, x+1.5, z, z+.12, 0, 1.05, (.75, .74, .7)); q = r.random(); col = rgb(['#d9d4c6', '#8fa8b5', '#c9b48a', '#b9c4b0', '#a9a9a6'][int(r.integers(0, 5))]); M.box('prof' if q < .5 else 'paint', w.o, w.t, w.n, x-1.5, x+1.5, z+.12, z+1.1, .98, 1.05, col, back=True); [M.box('paint', w.o, w.t, w.n, a, a+.05, z+.12, z+1.1, 0, 1.0, col) for a in (x-1.5, x+1.45)]
    if q > .45:                                                                          # застеклён
        P = lambda a, zz, d: (*(w.o+w.t*a+w.n*d), zz); M.face('glass', (P(x-1.5, z+1.1, 1.0), P(x+1.5, z+1.1, 1.0), P(x+1.5, z+2.6, 1.0), P(x-1.5, z+2.6, 1.0)), uv=((.26, .52), (.49, .52), (.49, .98), (.26, .98))); [M.box('frame', w.o, w.t, w.n, a, a+.06, z+1.1, z+2.6, .97, 1.04, (.94, .94, .94)) for a in np.linspace(x-1.5, x+1.44, 5)]; M.box('frame', w.o, w.t, w.n, x-1.5, x+1.5, z+2.55, z+2.65, 0, 1.08, (.94, .94, .94))


def door(M, w, f, base, r, kind):
    x = w.L*f; col = rgb(['#5b3a28', '#3b4a44', '#6a6f73', '#7a3b2e'][int(r.integers(0, 4))]); n = max(1, int(-(base+.6)/.17)+1); M.box('paint', w.o, w.t, w.n, x-.75, x+.75, 0, 2.35, 0, .05, (.93, .92, .88)); M.box('wood', w.o, w.t, w.n, x-.55, x+.55, 0, 2.15, .05, .09, col); M.box('concrete', w.o, w.t, w.n, x-1.2, x+1.2, base, -.02, 0, 1.3, (.72, .7, .66)); [M.box('concrete', w.o, w.t, w.n, x-1.2, x+1.2, base, -.02-.17*k, 1.3+.3*(k-1), 1.3+.3*k, (.72, .7, .66)) for k in range(1, min(n+1, 9))]
    M.box('seam', w.o, w.t, w.n, x-1.4, x+1.4, 2.6, 2.68, 0, 1.5, (.8, .82, .84)); [M.box('iron', w.o, w.t, w.n, x+s-.03, x+s+.03, 0, 2.6, 1.35, 1.41, (.2, .2, .2), back=True) for s in (-1.3, 1.3)] if kind == 'block' else None


def porch(M, w, x, base, wmat, wcol, rmat, rcol, r):
    """Сени с дверью и крыльцом."""
    a, d = 1.25, 1.7; x = min(max(x, a+.2), w.L-a-.2) if w.L > 2*a+.4 else w.L/2; P = lambda s, z, k: (*(w.o+w.t*s+w.n*k), z); H = 2.35; M.box(wmat, w.o, w.t, w.n, x-a, x+a, 0, H, 0, d, wcol, bottom=False); M.box('concrete', w.o, w.t, w.n, x-a-.03, x+a+.03, base, 0, 0, d+.03, (.6, .58, .54)); dc = rgb(['#6b4a30', '#4d6b52', '#7a3b34', '#8a8f93'][int(r.integers(0, 4))]); M.box('paint', w.o, w.t, w.n, x-.55, x+.55, 0, 2.05, d, d+.03, (.93, .92, .88)); M.box('wood', w.o, w.t, w.n, x-.42, x+.42, 0, 1.95, d+.03, d+.06, dc)
    n = max(1, int(-(base+.6)/.17)+1); [M.box('boards', w.o, w.t, w.n, x-.7, x+.7, base, -.02-.17*k, d+.8*(k > 0)+.28*max(0, k-1), d+.8+.28*k, (.62, .55, .46)) for k in range(min(n+1, 9))]; o = .3; roof_slope(M, rmat, rcol, (P(x-a-o, H-.02, d+o), P(x+a+o, H-.02, d+o), P(x+a+o, H+.75, 0), P(x-a-o, H+.75, 0)), .08); [M.face(wmat, f, wcol) for f in ((P(x+a, H, d), P(x+a, H, 0), P(x+a, H+.7, 0)), (P(x-a, H, 0), P(x-a, H, d), P(x-a, H+.7, 0)))]


def soup(M, B, mats, uvs=True):
    """Треугольники первой версии -> грани с материалом по цвету."""
    p, _, c, _ = B.arrays()
    for t, k in zip(p.reshape(-1, 3, 3), c[::3]): mat, col = mats(tuple(k)); M.face(mat, t, col)


def extras(M, ob, body, H, fh, n, w, wcol, rmat, rcol, c0, ctx, r, st):
    B = bc.Mesh(); tr, dk = rgb('#f4f1ea'), rgb('#51606b'); m, t, nn, FL = w.o+w.t*w.L/2, w.t, w.n, w.L; rf = (.3, .31, .32); wm = ob.get('wm', 'plaster'); PV = lambda c: ('glass', (1, 1, 1)) if c == dk else (rmat, rcol) if c == rf else (wm if c == wcol else 'plaster', c)
    if ob.get('low') and n > 1: [M.box('plaster', q.o, q.t, q.n, -.05, q.L+.05, 0, .9, 0, .05, rgb(ob['low'])) for q in walls_of(body)]
    if ob.get('ped'): k = min(FL*.42, 12); bc.pediment(B, m, t, nn, k, H-.02, k*.2, min(6, k*.6), wcol, rf, 0, dk)
    if ob.get('att'):
        bc.semi(B, m, t, nn, 1.7, H, tr, 0); [bc.box_at(B, m, t, nn, s*(FL/2-.9), -.35, 1.5, .9, H, H+1.15, tr, tr, 0) for s in (-1, 1)]
    if ob.get('mez'): k = min(FL*.45, 9); q = bc.box_at(B, m, t, nn, 0, -3.4, k, 6.6, H-.1, H+2.6, wcol, None, 0); gable(M, q, H+2.6, .35, rmat, rcol, wm, wcol, .3, st, r); [window_box(M, Wall(m-t*k/2-nn*.1, m+t*k/2-nn*.1), k*f, H+.75, .9, 1.3, st, r) for f in (.2, .5, .8)]
    soup(M, B, PV)


def church(b, ctx):
    LM = ctx['LM']; g = b['g']; c0 = np.array(g.centroid.coords[0]); sp = LM.CHURCHES[b['id']]; B = bc.Mesh(); g = shapely.affinity.translate(g, -c0[0], -c0[1]); LM.church(B, g, sp, 0, bc.PAL, bc); wh, gold = LM.hexrgb(sp.get('wall', LM.W)), LM.hexrgb(LM.G); out = []
    def mats(c):
        if np.allclose(c, gold, atol=.02) or np.allclose(c, LM.hexrgb('#d9a92f'), atol=.05): return 'gold', (1, 1, 1)
        s = max(c)-min(c); l = sum(c)/3
        if np.allclose(c, wh, atol=.02) or l > .82 and s < .2: return 'plaster', c
        if l < .43 and s < .06 and abs(c[0]-.36) < .03: return 'glass', (1, 1, 1)
        if s < .1 and .55 < l < .82: return 'seam', (.95, .97, 1)
        return 'metal', c
    M = Mesh(); soup(M, B, mats); base = -(b['z']-b['lo'])-.6; k = 0
    for j, f in enumerate(M.f):                                                             # окна церквей: тёмное стекло с переплётом, плоские тёмные кровли не стекло
        if M.m[j] == 'glass': a_, b_, c_ = (np.array(M.v[q]) for q in f[:3]); n_ = np.cross(b_-a_, c_-a_); M.m[j] = 'glassd' if abs(n_[2]) < .5*max(np.linalg.norm(n_), 1e-9) else 'metal'; M.c[j] = (1, 1, 1) if M.m[j] == 'glassd' else (.34, .36, .38)
    for w in walls_of(max(bc.polys(g), key=lambda q: q.area)): M.box('concrete', w.o, w.t, w.n, -.05, w.L+.05, base, .5, -.02, .07, rgb('#b5b0a4'), bottom=False)
    z = max(p[2] for p in M.v); S = closed(max(bc.polys(g), key=lambda q: q.area), None, 'flat', base, min(9, z*.4), 0, 0); return 'church', [M, M, S], dict(kind='church', h=round(z, 1), seen=bool(sp.get('o')), name=sp.get('name', '')), c0


def net(d):
    """Сеть и дома с карты плюс поправки data/outlines.json: новые контуры и дома, которых на карте нет (номера -1, -2...)."""
    N = pickle.load(open(d+'/net.pkl', 'rb')); f = os.path.join(HERE, '..', 'data', 'outlines.json')
    if os.path.exists(f):
        Z = np.load(d+'/relief.npy', mmap_mode='r'); B = {b['id']: b for b in N['B']}
        OJ = json.load(open(f, encoding='utf8')); N['B'] = [b for b in N['B'] if not OJ.get(str(b['id']), {}).get('gone')]      # снесённые
        for i, o in OJ.items():
            if o.get('gone'): continue
            if 'p' not in o:
                if int(i) in B: B[int(i)]['z'] += o.get('dz', 0)-B[int(i)].get('dz', 0)      # что рельеф уже учёл, второй раз не добавляется
                continue
            p = Polygon(o['p']); h = [float(Z[int(round(y))+3072, int(round(x))+3584]) for x, y in o['p']]; lo, hi = min(h), max(h); b = B.get(int(i))
            if b and b.get('src') == o['p']: b['z'] += o.get('dz', 0)-b.get('dz', 0)                    # рельеф и пол уже посчитаны от этого контура
            elif b: b.update(g=p, lo=lo, hi=hi, z=lo+min(.62*(hi-lo), 1.9)+.3+o.get('dz', 0), **({'poly': 1} if o.get('poly') else {}))
            else: N['B'].append(dict(**({'poly': 1} if o.get('poly') else {}), id=int(i), t={'building': 'yes'}, g=p, z=lo+min(.62*(hi-lo), 1.9)+.3+o.get('dz', 0), lo=lo, hi=hi))
    return N


G_ = {}
def init(d, osm):
    import landmarks as LM; N = net(d); G_.update(B={b['id']: b for b in N['B']}, OBS=json.load(open(os.path.join(HERE, '..', '..', 'src', 'observed.json'), encoding='utf8')), LM=LM, SV=json.load(open(os.path.join(HERE, '..', 'data', 'survey.json'))) if os.path.exists(os.path.join(HERE, '..', 'data', 'survey.json')) else {}, ROOF=json.load(open(os.path.join(HERE, '..', 'data', 'roofs.json'))) if os.path.exists(os.path.join(HERE, '..', 'data', 'roofs.json')) else {}, HG=json.load(open(d+'/hgt.json')) if os.path.exists(d+'/hgt.json') else {}, geoms=[b['g'] for b in N['B']], ids=[b['id'] for b in N['B']]); G_['PARTS'] = json.load(open(os.path.join(HERE, '..', 'data', 'parts.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, '..', 'data', 'parts.json')) else {}; G_['FAC'] = json.load(open(os.path.join(HERE, '..', 'data', 'facades.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, '..', 'data', 'facades.json')) else {}; G_['tree'] = shapely.STRtree(G_['geoms']); G_['st'] = shapely.STRtree([LineString(N['X'][w['i']]) for w in N['W'] if w['drive'] and w['k'] != 'service' and w['k'] != 'track'])


def pack(M):
    mats = sorted(set(M.m)); k = {m: i for i, m in enumerate(mats)}; return dict(mats=mats, v=np.array(M.v, 'f4').reshape(-1, 3), n=np.array([len(f) for f in M.f], 'u1'), mi=np.array([k[m] for m in M.m], 'u1'), uv=np.array(M.uv, 'f4').reshape(-1, 2), c=np.clip(np.array(M.c, 'f4').reshape(-1, 3), 0, 2))


def split(g, cuts):
    """Контур, который на деле несколько домов: режется прямыми из data/parts.json, части с запада на восток, номера ID/1, ID/2..."""
    P = [g]
    for a, b in cuts: a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.hypot(*(b-a)); l = LineString([a-u*200, b+u*200]); P = [q for p in P for q in shapely.get_parts(shapely.ops.split(p, l)) if q.area > 6]
    return sorted(P, key=lambda q: q.centroid.x)


def joined(b, cuts, ctx, only=None):
    """Дом из частей: каждая со своими записями, меш общий."""
    R = [build({**b, 'g': p, 'key': f"{b['id']}/{k+1}"}, ctx) for k, p in enumerate(split(b['g'], cuts)) if not only or k+1 in only]; c0 = R[0][3]; LV = []
    for l in range(3):
        M = Mesh()
        for _, L, _, c in R: q = L[l]; d = c-c0; M.v += [(p[0]+d[0], p[1]+d[1], p[2]) for p in q.v]; M.f += [tuple(j+M.n for j in f) for f in q.f]; M.uv += q.uv; M.m += q.m; M.c += q.c; M.n += q.n
        LV.append(M)
    return R[0][0], LV, {**R[0][2], 'h': max(q[2]['h'] for q in R)}, c0


def one(i):
    b = G_['B'][i]
    try:
        kind, LV, info, c0 = church(b, G_) if i in G_['LM'].CHURCHES else joined(b, G_['PARTS'][str(i)], G_) if str(i) in G_['PARTS'] else build(b, G_); R = dict(o=(*c0, b['z']), lods=[pack(m) for m in LV], info=info, t=b['t']); pl = G_['SV'].get(str(i), {}).get('plus')
        if pl and str(i) in G_['PARTS']: _, L_, _, c_ = joined(b, G_['PARTS'][str(i)], G_, {int(q) for q in pl.split('+')}); R['plus'] = (pack(L_[0]), (*c_, b['z']))      # крылья, которых нет в старой подробной модели проспекта
        return i, R
    except Exception as e: import traceback; return i, traceback.format_exc(limit=-2)


def main():
    t0 = time.time(); osm, d = sys.argv[1:3]; N = net(d); ids = [b['id'] for b in N['B']]; out, bad = {}, []
    if len(sys.argv) > 4 and sys.argv[3] == '--near':                                      # только дома вокруг точки, поверх общей сборки
        CR = [tuple(map(float, q.split(','))) for q in sys.argv[4:]]; init(d, osm); out = dict(one(b['id']) for b in N['B'] if any(math.hypot(b['g'].centroid.x-x, b['g'].centroid.y-y) < R_ for x, y, R_ in CR)); bad = [(i, q) for i, q in out.items() if isinstance(q, str)]; [print(*q) for q in bad[:3]]; pickle.dump({i: q for i, q in out.items() if not isinstance(q, str)}, open(d+'/houses_near.pkl', 'wb'), 4); print(round(time.time()-t0, 1), 'домов рядом', len(out), 'ошибок', len(bad)); return
    with ProcessPoolExecutor(int(os.environ.get('USTYUG_JOBS', 4)), mp_context=__import__('multiprocessing').get_context('spawn'), initializer=init, initargs=(d, osm)) as ex:
        for i, r in ex.map(one, ids, chunksize=20): (bad if isinstance(r, str) else out).append((i, r)) if isinstance(r, str) else out.__setitem__(i, r)
    f = [sum(len(r['lods'][k]['n']) for r in out.values()) for k in range(3)]; print(round(time.time()-t0, 1), 'домов', len(out), 'граней по LOD', f, 'ошибок', len(bad), flush=True); [print(b[0], b[1][-500:]) for b in bad[:3]]; pickle.dump(out, open(d+'/houses.pkl', 'wb'), 4)


if __name__ == '__main__': main()
