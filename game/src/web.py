"""Собранный город -> плитки для просмотра в браузере (web/).
  python web.py DIR TEX_DIR TREES_DIR СЦЕНА.blend ВЫХОД [--tiles i_j,i_j,...]
Дома и земля берутся прямо из DIR (те же файлы, что читает blend.py), остальное (заборы, столбы, сараи, мост) из готовой сцены.
Всё пишется в том виде, в каком лежит в памяти видеокарты: браузер только распаковывает gzip и копирует. Формат в web/README.md."""
import ast, glob, gzip, hashlib, json, math, os, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); T = 256; NX, NY = 27, 25; X0, Y0 = -3584, -3072; CELL = 64
KIND = dict(ground=0, road=1, solid=2, alpha=3, water=4)


# ------------------------------------------------------------------ материалы: таблица одна, в blend.py
def from_blend(names):
    """Словари из blend.py без запуска самого blend.py."""
    out = {}
    for n in ast.parse(open(os.path.join(HERE, 'blend.py'), encoding='utf8').read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in names: out[n.targets[0].id] = eval(compile(ast.Expression(n.value), 'blend.py', 'eval'), {'dict': dict})
    return out


B = from_blend(('MT', 'DIM', 'ROUGH', 'RU', 'V3', 'CLS')); MT, DIM, ROUGH, RU, V3, CLS = (B[k] for k in ('MT', 'DIM', 'ROUGH', 'RU', 'V3', 'CLS'))
#            цвет, рельеф, размер, сила, металл, оттенок, яркость, шероховатость, признак
EXTRA = dict(glass=('glass_c', None, 1, 0, 0, 0, 1, .06, 'glass'), glassd=(None, None, 1, 0, 0, 1, 1, .12, 'lattice'), gold=(None, None, 1, 0, 1, 1, 1, .25, ''), banner=('banner_c', None, 1, 0, 0, 0, 1, .7, ''), banner2=('banner2_c', None, 1, 0, 0, 0, 1, .7, ''), glow=(None, None, 1, 0, 0, 1, 1.5, .5, 'glow'), glassl=(None, None, 1, 0, 0, 1, 1, .2, ''),
             picket=('x_picket', None, 1, 0, 0, 1, 1, .85, 'alpha'), mesh=('x_mesh', None, 1, 0, .3, 1, 1, .5, 'alpha'), bars=('x_bars', None, 1, 0, .3, 1, 1, .5, 'alpha'),
             wood_end=('x_wood', None, 1, 0, 0, 0, 1, .9, ''), sandpile=('sand_c', 'sand_n', 3, 1, 0, 0, .8, .97, ''), garden=('soil_c', 'soil_n', 1.5, 1, 0, 0, .9, .95, 'garden'), poly=(None, None, 1, 0, 0, 1, .50, .4, ''), haze=(None, None, 1, 0, 0, 1, 1, 1, ''),
             m_asphalt=('asphalt_c', 'asphalt_n', 2.5, 1, 0, 0, .30, .86, ''), m_planks=('boards_c', 'boards_n', 2.4, 1, 0, 0, .36, .9, ''),
             m_grass=('grass_c', 'grass_n', 2, 1, 0, 0, .55, .95, ''),
             barko=('barko_c', None, 1, 0, 0, 0, .75, .95, ''), barkb=('barkb_c', None, 1, 0, 0, 0, 1, .95, 'birch'), barkp=('barko_c', None, 1, 0, 0, 0, .9, .95, 'pine'))
LEAF = dict(linden=(.42, .39, .40), birch=(.60, .57, .58), spruce=(.80, .84, .80), shrub=(.44, .41, .31), pine=(.74, .77, .65), willow=(.50, .51, .48), rowan=(.84, .68, .56), weed=(.30, .38, .18))
for k_, t_ in LEAF.items(): EXTRA['tw_'+k_] = ('tw_'+k_+'_a', None, 1, 0, 0, t_, 1, .8, 'leaf')
EXTRA['sandp'] = ('sand_c', 'sand_n', 3, 1, 0, 1, .85, .97, '')                                     # новые материалы только в конец: номера записаны в готовых плитках
EXTRA['bricky'] = ('brickg_c', 'brick_n', 3, 1.1, 0, 1, 1., .9, '')
GROUND_TEX = ('grass_c', 'soil_c', 'gravel_c', 'sand_c', 'asphalt_c', 'concrete_c', 'pavers_c', 'boards_c')
FLAG = {'': 0, 'glass': 1, 'lattice': 2, 'glow': 3, 'alpha': 4, 'leaf': 5, 'pine': 6, 'garden': 7, 'birch': 8, 'boards': 9}
MATS = [*MT, *EXTRA]; MI = {k: i for i, k in enumerate(MATS)}
NAMES = {**{v: k for k, v in RU.items()}, **{'Д_'+k: k for k in MATS}, 'Штакетник': 'picket', 'Сетка': 'mesh', 'Решётка ограды': 'mesh', 'Прутья': 'bars', 'Дрова': 'wood_end', 'Песок': 'sandpile', 'Огород': 'garden', 'Поликарбонат': 'poly', 'Асфальт': 'm_asphalt', 'Настил': 'm_planks', 'Газон': 'm_grass', 'Бетонка': 'concrete', 'Плитка': 'pavers'}
mat = lambda m: MI[V3.get(m, m) if V3.get(m, m) in MI else m if m in MI else 'trim']


def materials():
    """Таблица материалов и списки слоёв: цвет и рельеф лежат в двух массивах текстур, материал знает номера слоёв."""
    col, nor, rows = list(GROUND_TEX), [], []
    lay = lambda L, n: -1 if not n else (L.append(n) or len(L)-1 if n not in L else L.index(n))
    for k in MATS:
        if k in MT: c, n, size, ns, met, tint = MT[k]; dim, ro, fl = DIM.get(k, 1.), ROUGH.get(k, -1. if n and k not in ('paint', 'trim', 'zinc', 'metal', 'soffit') else .55), 'boards' if k == 'boards' else ''
        else: c, n, size, ns, met, tint, dim, ro, fl = EXTRA[k]
        tc = tint if isinstance(tint, tuple) else (max(tint, 1.),)*3 if tint else (1., 1., 1.)
        rows.append([*tc, dim, lay(col, c), lay(nor, n), 1/size, ns, met, ro, FLAG[fl], 0 if (not tint or isinstance(tint, tuple)) else 1])
    return col, nor, rows


# ------------------------------------------------------------------ запись
def octa(n):
    n = n/np.maximum(np.abs(n).sum(-1, keepdims=True), 1e-9); xy = n[:, :2].copy(); m = n[:, 2] < 0; s = np.where(xy >= 0, 1., -1.); xy[m] = ((1-np.abs(xy[:, ::-1]))*s)[m]; return np.clip(np.round(xy*127), -127, 127).astype('i1')


def pack_verts(P, lo, sc, M, N, H, UV, C):
    n = len(P); p = np.empty((n, 4), 'u2'); p[:, :3] = np.clip(np.round((P-lo)/sc), 0, 65535); p[:, 3] = M; a = np.empty((n, 4), 'u1'); a[:, :2] = octa(N).view('u1'); a[:, 2:] = np.asarray(H, '<u2').reshape(-1, 1).view('u1').reshape(n, 2); c = np.zeros((n, 4), 'u1'); c[:, :C.shape[1]] = C; return p, a, UV.astype('f2'), c


class File:
    """Куски геометрии одного файла: потоки вершин подряд, затем индексы, затем высоты. Куски из четырёхугольников индексов не хранят."""
    def __init__(s): s.ch, s.v, s.ix, s.nv, s.ni, s.hgt = [], [[], [], [], []], [], 0, 0, None

    def add(s, kind, P, M, N, H, UV, C, F=None, cell=0xFFFFFFFF, box=None):
        if not len(P): return
        lo, hi = box or (P.min(0), P.max(0)); sc = np.maximum(hi-lo, 1e-3)/65535
        for a, b in zip(s.v, pack_verts(P, lo, sc, M, N, H, UV, C)): a.append(b)
        if F is None: s.ch.append((lo, sc, kind, 1, 0, len(P)//4*6, s.nv, cell))
        else: s.ch.append((lo, sc, kind, 0, s.ni, F.size, s.nv, cell)); s.ix.append(F.astype('u4').ravel()); s.ni += F.size
        s.nv += len(P)

    def data(s):
        head = np.zeros(8, 'u4'); head[:] = (0x47545355, 1, len(s.ch), s.nv, s.ni, 0 if s.hgt is None else s.hgt[2].size, 0, 0); ch = np.zeros((len(s.ch), 12), 'u4'); f = ch.view('f4')
        for i, (lo, sc, k, q, fi, n, bv, ce) in enumerate(s.ch): f[i, :3] = lo; ch[i, 3] = k; f[i, 4:7] = sc; ch[i, 7] = q; ch[i, 8:12] = fi, n, bv, ce
        h = b'' if s.hgt is None else np.array(s.hgt[:2], 'f4').tobytes()+s.hgt[2].astype('<u2').tobytes(); h += b'\0'*(-len(h) % 4)
        return b''.join([head.tobytes(), ch.tobytes(), *(b''.join(x.tobytes() for x in a) for a in s.v), *(x.tobytes() for x in s.ix), h])


def write(out, name, raw):
    """Имя файла содержит сумму содержимого: браузер держит старое в кэше и сам замечает новое."""
    z = gzip.compress(raw, 6, mtime=0); n = f'{name}.{hashlib.sha1(raw).hexdigest()[:10]}.gz'; p = os.path.join(out, n)
    if not os.path.exists(p):
        for q in glob.glob(os.path.join(out, name+'.*.gz')): os.remove(q)
        with open(p+'.tmp', 'wb') as f: f.write(z)
        os.replace(p+'.tmp', p)
    return dict(f=n, z=len(z), n=len(raw))


def quads(P, n, per):
    """Многоугольники из 3 и 4 углов (углы подряд) -> только четвёрки: у треугольника последний угол повторён. per: массивы по углам."""
    st = np.concatenate([[0], np.cumsum(n)[:-1]]); i = st[:, None]+np.minimum(np.arange(4), n[:, None]-1); i = i.ravel(); return P[i], [a[i] for a in per]


def flat(P): a = np.cross(P[2::4]-P[0::4], P[3::4]-P[1::4]); return np.repeat(a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9), 4, 0)


class Soup:
    """Четырёхугольники всего города, потом делятся по плиткам и клеткам 64 м по середине грани."""
    def __init__(s): s.a = []
    def add(s, P, UV, C, M, H=0, N=None):
        if len(P): n = len(P); s.a.append((P.astype('f8'), (UV-np.floor(UV.reshape(-1, 4, 2).min(1)).repeat(4, 0)).astype('f4'), C, np.broadcast_to(np.asarray(M, 'u2'), n), np.broadcast_to(np.asarray(H, 'u2'), n), (flat(P) if N is None else N).astype('f4')))
    def tiles(s, only=None):
        P, UV, C, M, H, N = (np.concatenate([a[k] for a in s.a]) for k in range(6)); c = P.reshape(-1, 4, 3)[:, :, :2].mean(1); t = np.clip(((c-[X0, Y0])//T).astype(int), 0, [NX-1, NY-1]); q = np.clip(((c-[X0, Y0]-t*T)//CELL).astype(int), 0, 3); al = np.isin(M[::4], ALPHA); key = (t[:, 1]*NX+t[:, 0])*32+q[:, 1]*8+q[:, 0]*2+al; o = np.argsort(key, kind='stable'); k = key[o]; cut = np.flatnonzero(np.diff(k))+1; out = {}
        for a, b in zip(np.concatenate([[0], cut]), np.concatenate([cut, [len(k)]])):
            i, j = divmod(int(k[a])//32, NX)[::-1]
            if only is not None and (i, j) not in only: continue
            ix = (o[a:b, None]*4+np.arange(4)).ravel(); out.setdefault((i, j), []).append((KIND['alpha'] if k[a] & 1 else KIND['solid'], P[ix], M[ix], N[ix], H[ix], UV[ix], C[ix], None, (j*NX+i)*16+(int(k[a])%32 >> 1)))
        return out


ALPHA = [MI[k] for k in ('picket', 'mesh', 'bars')]; SIZE = np.array([1/r for r in (MT[k][2] if k in MT else EXTRA[k][2] for k in MATS)]); LODM = {'wall': 'plaster', 'roof': 'seam'}


def job(a):
    out, name, chunks = a; f = File(); [f.add(*c) for c in chunks]; return name, write(out, name, f.data())


# ------------------------------------------------------------------ земля
_GM = {}
def mesh_z(D, W):
    """Высота готовой сетки земли в точках W: разметка ложится на сам асфальт, у обмеренных площадок он расходится с рельефом на 10-15 см."""
    import shapely; out = W[:, 2].copy(); T_ = np.column_stack([(W[:, 1]-Y0)//T, (W[:, 0]-X0)//T]).astype(int)
    for ti, tj in np.unique(T_, axis=0):
        f = f'{D}/ground/{ti:02d}_{tj:02d}.npz'; m = np.flatnonzero((T_ == (ti, tj)).all(1))
        if not os.path.exists(f): continue
        if f not in _GM: g = np.load(f); v, F = g['v'], g['f']; _GM[f] = v, F, shapely.STRtree(shapely.polygons(v[F][:, :, :2]))
        v, F, tr = _GM[f]; i, j = tr.query(shapely.points(W[m, 0], W[m, 1]), predicate='intersects')
        if not len(i): continue
        P = v[F[j]]; a, b, c = P[:, 0], P[:, 1], P[:, 2]; k = m[i]; x, y = W[k, 0], W[k, 1]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); d = np.where(np.abs(d) < 1e-9, 1e-9, d); u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d; w = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d; out[k] = a[:, 2]*u+b[:, 2]*w+c[:, 2]*(1-u-w)
    return out


_AX = {}
def paths(D, P):
    """Какие точки края принадлежат пешеходной дорожке: до оси ближайшей проезжей дороги дальше её полуширины и двух метров."""
    from scipy.spatial import cKDTree
    if D not in _AX:
        S_ = pickle.load(open(D+'/net.pkl', 'rb')); A = []
        for u in S_['W']:
            if u['drive']: p = np.asarray(S_['X'][u['i']], float); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); s = np.arange(0, l[-1]+1, 1.); A.append(np.column_stack([np.interp(s, l, p[:, 0]), np.interp(s, l, p[:, 1]), np.full(len(s), u['w']/2)]))
        A = np.concatenate(A); _AX[D] = cKDTree(A[:, :2]), A[:, 2]
    t, w = _AX[D]; d, i = t.query(P); return d > w[i]+2.


def edge_dist(v, F, c, w, q, g, rd, D, fine=None):
    """До края ближайшей дороги, м, в каждой вершине земли: по ним страница рисует песчаную кромку одной ширины. Треугольник, у которого все углы на краю дороги, получает вершину в середине."""
    from scipy.spatial import cKDTree
    E = lambda T: np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); e = np.full(len(v), 30.); q = dict(r=q['r'], n=q['n'])
    if not (rd.any() and g.any()): return v, F, c, w, q, g, e
    n = len(v); A, B = E(F[g]), E(F[rd]); k = np.intersect1d(A[:, 0]*n+A[:, 1], B[:, 0]*n+B[:, 1]); a, b = v[k//n, :2], v[k % n, :2]
    if not len(k): return v, F, c, w, q, g, e
    m = np.maximum(1, np.ceil(np.hypot(*(b-a).T)/.25)).astype(int); i = np.repeat(np.arange(len(k)), m+1); s = np.concatenate([np.linspace(0, 1, j+1) for j in m])[:, None]; E_ = a[i]*(1-s)+b[i]*s; tr = cKDTree(E_); pa = paths(D, E_)*.9
    def dist(p): d_, j_ = tr.query(p); return np.minimum(d_+pa[j_], 30.)                          # у пешеходной дорожки песчаной кромки почти нет
    e = dist(v[:, :2])
    if fine is not None:                                                                      # на обмеренных местах узкая полоса между дорогой и дорожкой дробится, пока расстояние внутри треугольника не станет верным
        for _ in range(4):
            n = len(v); G = np.nonzero(g & (e[F].min(1) < 2.5))[0]; T = F[G]; K = np.sort(np.stack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1), 2); U, inv = np.unique((K[..., 0].astype(np.int64)*n+K[..., 1]).ravel(), return_inverse=True); a_, b_ = U//n, U % n; M = (v[a_]+v[b_])/2; dm = dist(M[:, :2]); mk = (np.abs(dm-(e[a_]+e[b_])/2) > .22) & (np.hypot(*(v[a_]-v[b_])[:, :2].T) > .6) & fine(M) & ~np.isin(U, k)
            if not mk.any(): break
            no = np.full(len(U), -1); no[mk] = n+np.arange(mk.sum()); ml = lambda x: np.concatenate([x, ((np.asarray(x[a_[mk]], float)+np.asarray(x[b_[mk]], float))/2).astype(x.dtype)]); q = dict(r=ml(q['r']), n=ml(q['n'])); w = ml(w); v = np.concatenate([v, M[mk]]); e = np.concatenate([e, dm[mk]]); H = no[inv].reshape(-1, 3); ch = (H >= 0).any(1); new, own = [], []
            for f_, t_, (x, y, z) in zip(G[ch], T[ch].tolist(), H[ch].tolist()):
                P_ = [t_[0]]; x >= 0 and P_.append(x); P_.append(t_[1]); y >= 0 and P_.append(y); P_.append(t_[2]); z >= 0 and P_.append(z); m_ = len(P_)
                if m_ == 6: L_ = [(t_[0], x, z), (x, t_[1], y), (z, y, t_[2]), (x, y, z)]
                elif m_ == 5: i0 = next(i for i in range(5) if P_[i] < n and P_[i-1] >= n and P_[(i+1) % 5] >= n); R_ = P_[i0:]+P_[:i0]; L_ = [(R_[0], R_[1], R_[4]), (R_[1], R_[2], R_[3]), (R_[1], R_[3], R_[4])]
                else: i0 = next(i for i in range(4) if P_[i] >= n); R_ = P_[i0:]+P_[:i0]; L_ = [(R_[0], R_[1], R_[2]), (R_[0], R_[2], R_[3])]
                new += L_; own += [f_]*len(L_)
            kp = np.ones(len(F), bool); kp[G[ch]] = False; own = np.array(own); F = np.concatenate([F[kp], np.array(new, F.dtype)]); c = np.concatenate([c[kp], c[own]]); g = np.concatenate([g[kp], g[own]]); nn_ = len(v); k = k//n*nn_+k % n
    n = len(v); G = np.nonzero(g & (e[F] < .62).all(1))[0]; P = v[F[G]]; l = np.stack([np.hypot(*(P[:, (j+1) % 3, :2]-P[:, (j+2) % 3, :2]).T) for j in range(3)], 1)+1e-9; o = (l/l.sum(1, keepdims=True))[:, :, None]; C = (P*o).sum(1); d = dist(C[:, :2]); ok = d > .85; G, o, C, d = G[ok], o[ok], C[ok], d[ok]
    if len(G):
        mid = lambda x: np.concatenate([x, (np.asarray(x[F[G]], float)*o).sum(1).astype(x.dtype)]); j = n+np.arange(len(G)); T = F[G]; q = dict(r=mid(q['r']), n=mid(q['n'])); w = mid(w); v = np.concatenate([v, C]); e = np.concatenate([e, d]); F = F.copy(); F[G] = np.column_stack([T[:, 0], T[:, 1], j]); F = np.concatenate([F, np.column_stack([T[:, 1], T[:, 2], j]), np.column_stack([T[:, 2], T[:, 0], j])]).astype(T.dtype); c = np.concatenate([c, c[G], c[G]]); g = np.concatenate([g, g[G], g[G]])
    return v, F, c, w, q, g, e


def ground(a):
    """Одна плитка земли с дорогами, высоты через метр для ходьбы и цвет сверху для вида издалека."""
    import cv2, obs
    out, f, D = a; ti, tj = map(int, os.path.basename(f)[:-4].split('_')); x0, y0 = X0+tj*T, Y0+ti*T; q = np.load(f); v, F, c = q['v'], q['f'], q['c']; g = np.isin(c, (0, 1, 18)); fl = File()
    bare = obs.bare(v) if obs.AREA else np.zeros(len(v), bool); w = np.where(bare[:, None], np.array([0, 0, 255, 0], 'u1'), q['w']); rd = (c >= 2) & (c <= 8) & (c != 4) | (c == 10); v, F, c, w, q, g, e = edge_dist(v, F, c, w, q, g, rd, D, obs.lush if obs.AREA else None); ng = obs.nograss(v, F[g]) if g.any() else e*0; w = np.where(obs.lush(v)[:, None], np.array([0, 0, 0, 90], 'u1'), w)
    for kd, m, uv in ((KIND['ground'], g, np.column_stack([e, ng])), (KIND['road'], ~g, q['r'])):
        if not m.any(): continue
        key = F[m].astype(np.int64)*32+c[m][:, None]; u, inv = np.unique(key, return_inverse=True); i, k = u >> 5, (u & 31).astype('u2'); n = q['n'][i]; fl.add(kd, v[i], k, n, np.zeros(len(i), 'u2'), np.clip(uv[i], -60, 60), w[i] if kd == 0 else np.full((len(i), 4), 255, 'u1'), inv.reshape(-1, 3))
    R = np.load(D+'/relief.npy', mmap_mode='r'); h = np.asarray(R[ti*T:ti*T+T+1, tj*T:tj*T+T+1], 'f8'); h = np.pad(h, ((0, T+1-h.shape[0]), (0, T+1-h.shape[1])), 'edge'); lo, sc = h.min(), max(np.ptp(h), .01)/65535; fl.hgt = (lo, sc, np.diff(np.round((h-lo)/sc).astype('u2'), axis=1, prepend=np.uint16(0)).ravel())      # разности вдоль строки: сжимаются вдвое лучше
    im = np.zeros((T//2, T//2, 3), 'u1'); s = 8; px = np.round((v[:, :2]-[x0, y0])/2*s-s/2).astype(np.int32); t = w[F].mean(1)/255; col = np.array([TOP[CLS[k]] for k in c]); gg = np.isin(c, (0, 18))
    if gg.any(): y_, wd, sd, me = t[gg].T; b = TOP['lawn']+(TOP['meadow']-TOP['lawn'])*me[:, None]; b = b+(TOP['soil']-b)*(y_*.45)[:, None]; b = b+(TOP['litter']-b)*wd[:, None]; col[gg] = b+(TOP['sand']-b)*(sd*.7)[:, None]
    col = (np.clip(col, 0, 1)**(1/2.2)*255).round()
    for k in np.argsort(~g, kind='stable'): cv2.fillConvexPoly(im, px[F[k]], col[k].tolist(), cv2.LINE_8, 3)
    n = f'g{tj}_{ti}'; return n, write(out, n, fl.data()), (ti, tj, im)


TOP = {k: np.array(v) for k, v in dict(lawn=(.055, .075, .022), meadow=(.085, .095, .035), soil=(.15, .115, .075), litter=(.045, .042, .02), sand=(.24, .21, .15), ground=(.06, .08, .025), pad=(.06, .08, .025), bed=(.10, .095, .07), asphalt=(.075, .075, .078), concrete=(.30, .29, .27), paving=(.20, .185, .17), planks=(.13, .11, .085), gravel=(.16, .145, .125), dirt=(.13, .105, .075), kerb=(.30, .29, .27), ballast=(.17, .17, .175)).items()}
for k_ in ('asphalt', 'concrete', 'paving', 'planks', 'gravel', 'sand', 'dirt'): TOP['f_'+k_] = TOP[k_]


# ------------------------------------------------------------------ дома
def houses(D, data, only):
    """Три уровня подробности, список домов для подписей и стен, через которые нельзя пройти."""
    J = lambda n: json.load(open(f'{data}/{n}.json', encoding='utf8')) if os.path.exists(f'{data}/{n}.json') else {}; H = pickle.load(open(D+'/houses.pkl', 'rb')); near = D+'/houses_near.pkl'
    if os.path.exists(near): H.update(pickle.load(open(near, 'rb')))
    [H.pop(int(i), None) for i, o in J('outlines').items() if o.get('gone')]; DT = pickle.load(open(D+'/detail.pkl', 'rb')) if os.path.exists(D+'/detail.pkl') else {}; own = {k for k in DT if isinstance(k, int)}; SEEN, FAC = set(J('survey')), {k.split('/')[0] for k, f in J('facades').items() if f.get('o')}
    S = [Soup(), Soup(), Soup()]; L = []
    for k, (i, h) in enumerate(sorted(H.items())):
        o = np.array(h['o'], float); t = h['t']; L.append((i, h, o, t)); tl = tuple(((o[:2]-[X0, Y0])//T).astype(int))
        for l in range(3):
            if l < 2 and only is not None and max(abs(tl[0]-a)+abs(tl[1]-b) > 2 for a, b in only) and min(max(abs(tl[0]-a), abs(tl[1]-b)) for a, b in only) > 1: continue
            if l == 0 and i in own and 'plus' not in h: continue
            p, z = (h['plus'] if l == 0 and i in own else (h['lods'][l], o)); n = p['n'].astype(int); m = np.array([mat(LODM.get(q, q)) for q in p['mats']], 'u2')[p['mi']]; mc = m.repeat(n); P, (U, C, M) = quads(p['v'].astype('f8')+z, n, [p['uv']*SIZE[mc][:, None], (np.clip(p['c'], 0, 1).repeat(n, 0)*255).round().astype('u1'), mc]); S[l].add(P, U, C, M, k+1)
    num = {i: k+1 for k, (i, *_) in enumerate(L)}
    for key, q in DT.items():
        if key in ('trees', 'tufts'): continue
        for m, P, Nn, U, C, I in q['parts']:
            if m == 'stain': continue
            j = np.column_stack([I, I[:, 2]]).ravel(); M = mat({'asphalt': 'm_asphalt', 'grass': 'm_grass'}.get(m, m)); W = np.asarray(P, 'f8')[j]+q['o']; W = np.column_stack([W[:, :2], mesh_z(D, W)+.02]) if m == 'kraska' else W; S[0].add(W, (W[:, :2] if m in ('asphalt', 'grass') else np.asarray(U)[j])*SIZE[M], (np.clip(np.asarray(C)[j, :3], 0, 1)*255).round().astype('u1'), M, num.get(key, 0), np.asarray(Nn)[j])
    return S, L, SEEN, FAC, DT


def house_list(L, SEEN, FAC, D):
    """Номера с единицы: ноль значит «не дом»."""
    sys.path[:0] = [HERE, HERE+'/tools']; import bldg as BG, fas
    B = {b['id']: b for b in BG.net(D+'/')['B']}; out = []
    for i, h, o, t in L:
        b = B.get(i); g = None
        if b is not None:
            try: g = np.asarray(fas.body_of(b['g'], b.get('poly')).exterior.coords)[:-1]
            except Exception: g = np.asarray(b['g'].exterior.coords)[:-1]
        ad = ' '.join(q for q in (t.get('addr:street'), t.get('addr:housenumber')) if q); out.append([i, *(round(float(q), 2) for q in o), round(float(h['info'].get('h', 6)), 1), round(float(h['info'].get('fl', 0) or 0), 1), 2 if str(i) in FAC else 1 if h['info'].get('seen') or str(i) in SEEN else 0, ad, t.get('name', ''), [] if g is None else [round(float(q), 2) for q in g.ravel()]])
    return out


# ------------------------------------------------------------------ остальное из готовой сцены
FAR = ('Мост', 'Набережная', 'Сооружения', 'Железная дорога'); NEAR = ('Заборы', 'Сараи', 'Поленницы', 'Перила улиц', 'Улицы', 'Столбы и провода')
def scene(path, tx):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); S = dict(near=Soup(), far=Soup()); cache = {}; D = bpy.data
    def soup(me):
        """Меш сцены -> четвёрки углов в его собственных координатах."""
        if me.name not in cache:
            n = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('loop_total', n); mi = np.empty(len(n), 'i4'); me.polygons.foreach_get('material_index', mi); V = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', V); lv = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); U = np.zeros(len(lv)*2, 'f4')
            if me.uv_layers: me.uv_layers[0].data.foreach_get('uv', U)
            C = np.full(len(lv)*4, 1., 'f4')
            if 'Color' in me.color_attributes: me.color_attributes['Color'].data.foreach_get('color_srgb', C)
            m = np.array([MI.get(NAMES.get(q.name.split('.')[0], ''), MI['trim']) if q else MI['trim'] for q in me.materials] or [MI['trim']], 'u2')[mi]
            if n.max(initial=0) > 4:                                                         # многоугольники больше четырёх углов режем веером
                st = np.concatenate([[0], np.cumsum(n)[:-1]]); ix = []; mm = []
                for a, k, q in zip(st, n, m): ix += [(a, a+j, a+j+1, a+j+1) for j in range(1, k-1)] if k > 4 else [(a, a+1, a+2, a+min(3, k-1))]; mm += [q]*((k-2) if k > 4 else 1)
                j = np.array(ix).ravel(); mc = np.array(mm, 'u2').repeat(4)
            else: st = np.concatenate([[0], np.cumsum(n)[:-1]]).astype(int); j = (st[:, None]+np.minimum(np.arange(4), n[:, None]-1)).ravel(); mc = m.repeat(4)
            cache[me.name] = V.reshape(-1, 3)[lv[j]].astype('f8'), U.reshape(-1, 2)[j]*SIZE[mc][:, None], (np.clip(C.reshape(-1, 4)[j, :3], 0, 1)*255).round().astype('u1'), mc
        return cache[me.name]
    for nm in FAR+NEAR:
        if nm not in D.collections: continue
        s = S['far' if nm in FAR else 'near']
        for o in D.collections[nm].objects:
            if o.type != 'MESH': continue
            md = [m for m in o.modifiers if m.type == 'NODES' and m.node_group and m.node_group.name.startswith('Рассадка ')]
            if md:                                                                           # точки с образцом: столбы, фонари, теплицы
                P, U, C, M = soup(D.objects[md[0].node_group.name[9:]].data); me = o.data; k = len(me.vertices); A = np.empty(k*3, 'f4'); me.vertices.foreach_get('co', A); h, r = np.empty(k, 'f4'), np.empty(k, 'f4'); me.attributes['h'].data.foreach_get('value', h); me.attributes['rot'].data.foreach_get('value', r)
                if not k or not len(P): continue
                c, sn = np.cos(r)[:, None], np.sin(r)[:, None]; A = A.reshape(-1, 3); W = np.stack([P[:, 0]*c-P[:, 1]*sn, P[:, 0]*sn+P[:, 1]*c, np.broadcast_to(P[:, 2], (k, len(P)))], 2)*h[:, None, None]+A[:, None]; s.add(W.reshape(-1, 3), np.tile(U, (k, 1)), np.tile(C, (k, 1)), np.tile(M, k))
            elif len(o.data.polygons): P, U, C, M = soup(o.data); w = np.array(o.matrix_world if o.parent else o.matrix_basis); s.add(P@w[:3, :3].T+w[:3, 3], U, C, M)
    for n, k in (('Штакетник', 'x_picket'), ('Сетка', 'x_mesh'), ('Прутья', 'x_bars')):         # рисунки, которые extra.py создаёт прямо в сцене
        im = next((i for i in D.images if i.name.split('.')[0] == n), None)
        if im: a = np.empty(im.size[0]*im.size[1]*4, 'f4'); im.pixels.foreach_get(a); tx[k] = (np.clip(a.reshape(im.size[1], im.size[0], 4)[::-1], 0, 1)*255).round().astype('u1')
    ring = None; ob = D.objects.get('Окрестности')
    if ob: me = ob.data; V = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', V); me.calc_loop_triangles(); F = np.empty(len(me.loop_triangles)*3, 'i4'); me.loop_triangles.foreach_get('vertices', F); N = np.empty(len(V), 'f4'); me.vertices.foreach_get('normal', N); W = np.zeros(len(me.vertices)*4, 'f4'); 'w' in me.attributes and me.attributes['w'].data.foreach_get('color', W); ring = V.reshape(-1, 3).astype('f8'), F.reshape(-1, 3), N.reshape(-1, 3), (np.clip(W.reshape(-1, 4), 0, 1)*255).astype('u1')
    out = []                                                                                  # лес за краем города
    for o in D.objects:
        if o.name.startswith('Лес вокруг '): k = len(o.data.vertices); A = np.empty(k*3, 'f4'); o.data.vertices.foreach_get('co', A); h, r = np.empty(k, 'f4'), np.empty(k, 'f4'); o.data.attributes['h'].data.foreach_get('value', h); o.data.attributes['rot'].data.foreach_get('value', r); out.append(np.column_stack([A.reshape(-1, 3), h, r, np.full(k, dict(birch=1, spruce=2, pine=5)[o.name.split()[-1]])]))
    return S, ring, np.concatenate(out) if out else np.zeros((0, 6))


# ------------------------------------------------------------------ деревья
def tree_meshes(TR):
    """Девять пород по три уровня, высота единица. Ствол и крона одним куском: различает их материал."""
    import struct
    import texextra; texextra.ensure(os.path.join(TR, "..", "tx"), TR); IDX = json.load(open(TR+'/index.json')); f = File(); names = []
    for q in IDX:
        for lod in range(3):
            P, N, U, M, F, o = [], [], [], [], [], 0
            for k, p in enumerate('bl'):
                raw = open(f"{TR}/{q['name']}{lod}_{p}.bin", 'rb').read(); n, ni = struct.unpack('<II', raw[:8]); A = np.frombuffer(raw, '<f4', n*8, 8); I = np.frombuffer(raw, '<u4', ni, 8+n*32); a, b = A[:n*3].reshape(-1, 3)/q['h'], A[n*3:n*6].reshape(-1, 3); sw = lambda v: np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
                P.append(sw(a)); N.append(sw(b)); U.append(A[n*6:].reshape(-1, 2)); M.append(np.full(n, MI[q['bark'] if k == 0 else q['leaf']], 'u2')); F.append(I.reshape(-1, 3)+o); o += n
            P, N, U, M, F = map(np.concatenate, (P, N, U, M, F)); f.add(KIND['alpha'], P.astype('f8'), M, N, np.zeros(len(P), 'u2'), U, np.full((len(P), 3), 255, 'u1'), F, box=(np.array([-1., -1., -.25]), np.array([1., 1., 1.75])))      # коробка общая: шейдер знает её наизусть
        names.append(q['name'])
    return f, names


def tree_points(D, DT, wood):
    import obs
    RZ = np.load(D+'/relief.npy', mmap_mode='r'); P = obs.trees(np.load(D+'/trees.npy'), lambda x, y: float(RZ[int(round(y))-Y0, int(round(x))-X0])); tr = DT.get('trees'); P = np.concatenate([P[:, :6], *([tr[obs.free(tr)][:, :6]] if tr is not None else []), wood]); k = np.lexsort((P[:, 0], (P[:, 0]//T), (P[:, 1]//T))); P = P[k]; out = np.zeros((len(P), 4), 'u4'); out.view('f4')[:, :3] = P[:, :3]; b = out[:, 3:].view('u1').reshape(-1, 4); b[:, 0] = np.clip(P[:, 3]*6, 1, 255); b[:, 1] = ((P[:, 4] % 6.28318)/6.28318*255).astype('u1'); b[:, 2] = P[:, 5]; b[:, 3] = np.random.default_rng(1).integers(0, 256, len(P)); return out


# ------------------------------------------------------------------ всё вместе
def textures(tx_dir, out, col, nor, made):
    """Слои массивов картинками: браузер раскладывает их сам. Цветным с прозрачностью нужен WebP без потерь."""
    from PIL import Image; sys.path[:0] = [HERE]; import texextra; texextra.ensure(tx_dir)
    os.makedirs(out+'/tx', exist_ok=True); r = {}
    for n in dict.fromkeys(col+nor):
        src = next((p for p in (f'{tx_dir}/{n}.jpg', f'{tx_dir}/{n}.webp', f'{tx_dir}/{n}.png') if os.path.exists(p)), None); raw = open(src, 'rb').read() if src else made[n].tobytes() if n in made else None
        if raw is None: made[n] = np.full((64, 64, 4), 200, 'u1'); raw = made[n].tobytes()
        f = f'{n}.{hashlib.sha1(raw).hexdigest()[:8]}{os.path.splitext(src)[1] if src else ".webp"}'; r[n] = 'tx/'+f; p = f'{out}/tx/{f}'
        if os.path.exists(p): continue
        for q in glob.glob(f'{out}/tx/{n}.*'): os.remove(q)
        if src: open(p, 'wb').write(raw)
        else: Image.fromarray(made[n]).save(p, lossless=True)
    return [r[n] for n in col], [r[n] for n in nor]


def wood_ends():
    """Торцы поленьев: в сцене это узлы шейдера, здесь картинка."""
    n = 512; r = np.random.default_rng(4); g = 9; c = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1)+.5+r.uniform(-.28, .28, (g, g, 2)))/g; y, x = np.mgrid[0:n, 0:n]/n; d = np.full((n, n), 9.); w = np.zeros((n, n), int)
    for k, (a, b) in enumerate(c.reshape(-1, 2)): e = np.hypot((x-a+.5) % 1-.5, (y-b+.5) % 1-.5); m = e < d; d[m] = e[m]; w[m] = k
    t = r.uniform(.75, 1.15, g*g)[w]; ring = .92+.08*np.sin(d*n*.55); a = np.array([190, 150, 100])*(t*ring)[..., None]; a[d > .058] = np.array([52, 40, 30]); return np.dstack([np.clip(a, 0, 255), np.full((n, n), 255)]).astype('u1')


def main():
    D, TX, TR, SC, OUT = sys.argv[1:6]; only = {tuple(map(int, q.split('_'))) for q in sys.argv[sys.argv.index('--tiles')+1].split(',')} if '--tiles' in sys.argv else None; t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True)
    os.makedirs(OUT, exist_ok=True); sys.path.insert(0, HERE); data = os.path.join(HERE, '..', 'data'); old = json.load(open(OUT+'/index.json')) if os.path.exists(OUT+'/index.json') else {}; tiles = dict(old.get('tiles', {})) if only is not None else {}
    col, nor, rows = materials(); made = dict(x_wood=wood_ends()); GF = [f for f in sorted(glob.glob(D+'/ground/*.npz')) if only is None or tuple(map(int, os.path.basename(f)[:-4].split('_')))[::-1] in only]
    with ProcessPoolExecutor(int(os.environ.get('USTYUG_JOBS', 8))) as ex:
        gr = [ex.submit(ground, (OUT, f, D)) for f in GF]; S, L, SEEN, FAC, DT = houses(D, data, only); say('дома', len(L)); M, ring, wood = scene(SC, made); say('сцена'); keep_ = D+'/web_far.pkl'      # мост, река, лес вокруг: в куске сцены их нет, берём от последней полной выгрузки
        if only is None: pickle.dump((M['far'].a, ring, wood, {k: made[k] for k in made if k != 'x_wood'}), open(keep_, 'wb'))
        elif os.path.exists(keep_): M['far'].a, ring, wood, mk = pickle.load(open(keep_, 'rb')); made.update(mk)
        else: sys.exit('Сначала полная выгрузка: ./u web')
        sets = [('a', S[0]), ('b', S[1]), ('m', M['near'])]; js = []
        for pre, s in sets:
            if not s.a: continue
            R = s.tiles(only); js += [ex.submit(job, (OUT, f'{pre}{i}_{j}', c)) for (i, j), c in R.items()]; s.a.clear(); say(pre, 'плиток', len(R))
        for r in js: n, i = r.result(); tiles[n] = i
        top = None; import cv2; tp = OUT+'/top.png'; top = cv2.imread(tp) if only is not None and os.path.exists(tp) else np.zeros((NY*T//2, NX*T//2, 3), 'u1')
        for r in gr: n, i, (a, b, im) = r.result(); tiles[n] = i; top[a*T//2:(a+1)*T//2, b*T//2:(b+1)*T//2] = im[..., ::-1]
        say('земля', len(gr))
    cv2.imwrite(tp, top); ok, jp = cv2.imencode('.jpg', top, [cv2.IMWRITE_JPEG_QUALITY, 88]); tn = f'top.{hashlib.sha1(jp.tobytes()).hexdigest()[:8]}.jpg'; [os.remove(q) for q in glob.glob(OUT+'/top.*.jpg') if os.path.basename(q) != tn]; open(f'{OUT}/{tn}', 'wb').write(jp.tobytes())
    far = File()                                                                              # видно отовсюду: объёмы домов, мост, вода, местность вокруг
    for s, own in ((S[2], 1), (M['far'], 0)):
        if s.a: [far.add(*(c if own else c[:-1])) for (i, j), v in sorted(s.tiles().items()) for c in v]
    N = pickle.load(open(D+'/net.pkl', 'rb')); import shapely, mapbox_earcut as ec
    for g, z in [(N['river'].buffer(2.5), 51.0)]+[(g.buffer(2.), z) for i, g, z in N['lakes']]:
        for p in shapely.get_parts(g.simplify(.3)): r = [np.asarray(q.coords)[:-1, :2] for q in (p.exterior, *p.interiors)]; v = np.concatenate(r); ix = np.asarray(ec.triangulate_float64(v, np.cumsum([len(q) for q in r]).astype(np.uint32))).reshape(-1, 3); a, b = v[ix[:, 1]]-v[ix[:, 0]], v[ix[:, 2]]-v[ix[:, 0]]; s = a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]; ix[s < 0] = ix[s < 0][:, ::-1]; n = len(v); far.add(KIND['water'], np.column_stack([v, np.full(n, float(z))]), np.zeros(n, 'u2'), np.tile([0., 0, 1], (n, 1)), np.zeros(n, 'u2'), np.zeros((n, 2)), np.zeros((n, 3), 'u1'), ix)
    if ring: V, F, Nn, W = ring; n = len(V); far.add(KIND['ground'], V, np.zeros(n, 'u2'), Nn, np.zeros(n, 'u2'), np.full((n, 2), 30.), W, F)
    R = np.load(D+'/relief.npy', mmap_mode='r'); h = np.asarray(R[::4, ::4], 'f4'); lo, sc = float(h.min()), float(np.ptp(h))/65535
    tf, names = tree_meshes(TR); idx = dict(v=1, size=[NX, NY, T, X0, Y0], tiles=tiles, far=write(OUT, 'far', far.data()), trees=write(OUT, 'trees', tf.data()), points=write(OUT, 'points', tree_points(D, DT, wood).tobytes()), height=write(OUT, 'height', np.round((h-lo)/sc).astype('<u2').tobytes()), hq=[lo, sc, h.shape[1], h.shape[0], 4], top=tn, kinds=names, mats=rows)
    idx['col'], idx['nor'] = textures(TX, OUT, col, nor, made); idx['houses'] = write(OUT, 'houses', json.dumps(house_list(L, SEEN, FAC, D), ensure_ascii=False, separators=(',', ':')).encode()); idx['made'] = time.strftime('%d.%m.%Y %H:%M'); idx['last'] = os.environ.get('USTYUG_LAST') or old.get('last', '')
    keep = {q['f'] for q in (*tiles.values(), idx['far'], idx['trees'], idx['points'], idx['height'], idx['houses'])}; [os.remove(OUT+'/'+q) for q in os.listdir(OUT) if q.endswith('.gz') and q not in keep]
    with open(OUT+'/index.tmp', 'w', encoding='utf8') as f: json.dump(idx, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(OUT+'/index.tmp', OUT+'/index.json'); tot = lambda p, k: sum(q[k] for n, q in tiles.items() if n[0] == p)/1e6
    say('готово:', ', '.join(f'{nm} {tot(p, "z"):.0f} МБ (в памяти {tot(p, "n"):.0f})' for p, nm in (('g', 'земля'), ('a', 'дома'), ('b', 'дома издали'), ('m', 'дворы'))), '| общее', round(sum(idx[k]['z'] for k in ('far', 'trees', 'points', 'height', 'houses'))/1e6, 1), 'МБ')


if __name__ == '__main__': import web; web.main()                                          # не main() напрямую: bpy подменяет __main__, и задания для процессов теряют свои функции
