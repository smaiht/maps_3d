"""Конструктор фасадов: рамы, арки, карнизы, тяги, балясины, буквы. Локальные оси фасада: x вправо (если стоять лицом к дому), y вверх, z к зрителю."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))
import math, os
import numpy as np
import mapbox_earcut as earcut
import shapely
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

UP = np.array([0, 0, 1.])


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))


def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]


def rings(p):
    out = []
    for i, r in enumerate([p.exterior, *p.interiors]):
        c = np.asarray(r.coords)[:-1, :2]; a = np.sum(c[:, 0]*np.roll(c[:, 1], -1)-np.roll(c[:, 0], -1)*c[:, 1])
        out.append(c if (a > 0) == (i == 0) else c[::-1])                       # внешний против часовой, дыры по часовой
    return out


def tri2(p):
    rs = [r for r in rings(p) if len(r) > 2]
    v = np.concatenate(rs); idx = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rs]).astype(np.uint32)).reshape(-1, 3).astype(int)
    a, b, c = v[idx[:, 0]], v[idx[:, 1]], v[idx[:, 2]]
    cr = (b-a)[:, 0]*(c-a)[:, 1]-(b-a)[:, 1]*(c-a)[:, 0]; idx[cr < 0] = idx[cr < 0][:, ::-1]
    return v, idx[np.abs(cr) > 1e-9]


class Kit:
    """Накопитель сетки по материалам."""
    def __init__(self): self.m = {}

    def add(self, mat, P, N, UV, idx, col=(1, 1, 1), dirt=0.):
        P = np.asarray(P, float).reshape(-1, 3); k = len(P)
        if not k: return
        c = np.empty((k, 4)); c[:, :3] = col; c[:, 3] = dirt
        self.m.setdefault(mat, []).append((P, np.asarray(N, float).reshape(-1, 3), np.asarray(UV, float).reshape(-1, 2), c, np.asarray(idx, int).reshape(-1, 3)))

    def arrays(self, mat):
        o = 0; A = [[], [], [], [], []]
        for P, N, U, C, I in self.m[mat]:
            for a, v in zip(A, (P, N, U, C, I+o)): a.append(v)
            o += len(P)
        return [np.concatenate(a) for a in A]

    def mark(self): return {m: len(L) for m, L in self.m.items()}

    def lift(self, mark, fn):
        """Поднять всё, что добавлено после метки и ещё не поднято: fn(P) -> прибавка по высоте на вершину или число."""
        for m, L in self.m.items():
            for i in range(mark.get(m, 0), len(L)):
                b = L[i]
                if len(b) > 5: continue
                P = b[0].copy(); P[:, 2] += fn(P) if callable(fn) else fn; L[i] = (P, *b[1:], True)

    def tris(self): return sum(len(x[4]) for v in self.m.values() for x in v)


class Frame:
    """Плоскость фасада: точка o, направление t вправо, нормаль наружу n = t x вверх. bend(x) -> (точка, нормаль) для скруглений."""
    def __init__(s, kit, o, t, base=0., bend=None, dirt=True):
        s.k = kit; s.o = np.asarray(o, float); t = np.asarray(t, float); s.t = t/np.hypot(*t); s.n = np.array([s.t[1], -s.t[0]]); s.base = base; s.bend = bend; s.dirt = dirt; s.ox = 0.; s.oz = 0.; s.oy = 0.

    def sub(s, dx=0, dz=0, dy=0):
        f = Frame(s.k, s.o, s.t, s.base, s.bend, s.dirt); f.ox, f.oz, f.oy = s.ox+dx, s.oz+dz, s.oy+dy; return f

    def W(s, L):
        L = np.asarray(L, float).reshape(-1, 3); x, y, z = L[:, 0]+s.ox, L[:, 1]+s.oy, L[:, 2]+s.oz
        if s.bend:
            c, n = s.bend(x); q = c+n*z[:, None]
        else: q = s.o+x[:, None]*s.t+z[:, None]*s.n
        return np.column_stack([q, y+s.base])

    def D(s, L, N):
        N = np.asarray(N, float).reshape(-1, 3)
        if s.bend:
            _, n = s.bend(np.asarray(L, float).reshape(-1, 3)[:, 0]+s.ox); t = np.column_stack([-n[:, 1], n[:, 0]])
            q = N[:, :1]*t+N[:, 2:]*n
        else: q = N[:, :1]*s.t+N[:, 2:]*s.n
        return np.column_stack([q, N[:, 1]])

    def raw(s, mat, L, N, idx, col, uv=None, dirt=None):
        L = np.asarray(L, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3)
        if uv is None:
            a = np.abs(N); w = L+[s.ox, s.oy, s.oz]
            uv = np.where((a[:, 2] >= np.maximum(a[:, 0], a[:, 1]))[:, None], w[:, [0, 1]], np.where((a[:, 1] > a[:, 0])[:, None], w[:, [0, 2]], w[:, [2, 1]]+[[.37, 0]]))
        if dirt is None:
            y = L[:, 1]+s.oy; dirt = np.clip(.75-y/1.3, 0, .75) if s.dirt else 0.
            dirt = np.maximum(dirt, np.where(N[:, 1] > .7, .55, 0)) if s.dirt else 0.
        s.k.add(mat, s.W(L), s.D(L, N), uv, idx, hexc(col) if isinstance(col, str) else col, dirt)

    def quad(s, mat, a, b, c, d, col, uv=None, dirt=None):
        a, b, c, d = map(np.asarray, (a, b, c, d)); n = np.cross(b-a, d-a).astype(float); n /= np.linalg.norm(n)+1e-12
        s.raw(mat, [a, b, c, d], [n]*4, [[0, 1, 2], [0, 2, 3]], col, uv, dirt)

    def box(s, mat, x0, x1, y0, y1, z0, z1, col, back=False, bottom=True, top=True, step=None):
        xs = np.linspace(x0, x1, max(2, int(math.ceil((x1-x0)/step))+1)) if step else (x0, x1)
        for a, b in zip(xs[:-1], xs[1:]):
            s.quad(mat, (a, y0, z1), (b, y0, z1), (b, y1, z1), (a, y1, z1), col)
            if top: s.quad(mat, (a, y1, z1), (b, y1, z1), (b, y1, z0), (a, y1, z0), col)
            if bottom: s.quad(mat, (a, y0, z0), (b, y0, z0), (b, y0, z1), (a, y0, z1), col)
            if back: s.quad(mat, (b, y0, z0), (a, y0, z0), (a, y1, z0), (b, y1, z0), col)
        s.quad(mat, (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), col); s.quad(mat, (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), col)

    def face(s, mat, g, z, col, uv=None):
        for p in polys(g):
            v, i = tri2(p); s.raw(mat, np.column_stack([v, np.full(len(v), z)]), [[0, 0, 1]]*len(v), i, col, uv(v) if uv else None)

    def edges(s, mat, g, z0, z1, col, inward=False):
        """Боковые грани контура между z0 и z1; inward = откос проёма (смотрит внутрь дыры)."""
        for p in polys(g):
            for r in rings(p):
                a = r[::-1] if inward else r; b = np.roll(a, -1, 0); d = b-a; l = np.hypot(*d.T); ok = l > 1e-6; a, b, d, l = a[ok], b[ok], d[ok], l[ok]
                n = np.column_stack([d[:, 1]/l, -d[:, 0]/l, 0*l]); m = len(a)
                # сгладить дуги
                nn = [n.copy(), n.copy()]; cosn = np.sum(n*np.roll(n, 1, 0), 1); sm = cosn > .8
                av = n+np.roll(n, 1, 0); av /= np.linalg.norm(av, axis=1)[:, None]+1e-9
                nn[0][sm] = av[sm]; nx = np.roll(sm, -1); nn[1][nx] = np.roll(av, -1, 0)[nx]
                lo, hi = (z0, z1)
                L = np.empty((m, 4, 3)); L[:, 0] = np.column_stack([a, np.full(m, lo)]); L[:, 1] = np.column_stack([b, np.full(m, lo)]); L[:, 2] = np.column_stack([b, np.full(m, hi)]); L[:, 3] = np.column_stack([a, np.full(m, hi)])
                N = np.empty((m, 4, 3)); N[:, 0] = N[:, 3] = nn[0]; N[:, 1] = N[:, 2] = nn[1]
                k = np.arange(m)[:, None]*4; i = np.concatenate([k+[[0, 1, 2]], k+[[0, 2, 3]]])
                cu = np.concatenate([[0], np.cumsum(l)]); U = np.empty((m, 4, 2)); U[:, 0] = np.column_stack([np.full(m, lo), cu[:-1]]); U[:, 1] = np.column_stack([np.full(m, lo), cu[1:]]); U[:, 2] = np.column_stack([np.full(m, hi), cu[1:]]); U[:, 3] = np.column_stack([np.full(m, hi), cu[:-1]])
                s.raw(mat, L, N, i, col, U)

    def prism(s, mat, g, z0, z1, col, front=True):
        if front: s.face(mat, g, z1, col)
        s.edges(mat, g, z0, z1, col)

    def slab(s, mat, g, z0, z1, col, step=.35):
        """Как prism, но лицо нарезано сеткой: свет ложится ровно на крупных деталях."""
        s.wall(mat, g, col, z=z1, step=step); s.edges(mat, g, z0, z1, col)

    def bevel(s, mat, g, z0, z1, b, col):
        """Накладка со скошенным краем b (ловит блик, как настоящая тяга)."""
        i = g.buffer(-b, join_style=2)
        s.edges(mat, g, z0, z1-b, col); s.face(mat, i, z1, col)
        for p, q in zip(polys(g), polys(i)):
            for r, w in zip(rings(p), rings(q)):
                if len(r) != len(w): s.face(mat, p, z1-b, col); continue
                w = np.roll(w, -int(np.argmin(np.hypot(*(w-r[0]).T))), 0)
                for a0, a1, b0, b1 in zip(r, np.roll(r, -1, 0), w, np.roll(w, -1, 0)): s.quad(mat, (*a0, z1-b), (*a1, z1-b), (*b1, z1), (*b0, z1), col)

    def wall(s, mat, g, col, holes=(), z=0., step=.8, xs=(), ys=()):
        """Стена с проёмами, нарезанная сеткой (вершины нужны для запечённого света)."""
        H = unary_union(list(holes)) if len(holes) else None
        g = g.difference(H) if H is not None else g
        x0, y0, x1, y1 = g.bounds
        def cut(a, b, extra):
            e = sorted({round(v, 3) for v in [a, b, *[v for v in extra if a+.05 < v < b-.05]]}); o = [e[0]]
            for q in e[1:]:
                n = max(1, int(math.ceil((q-o[-1])/step))); p = o[-1]; o += [p+(q-p)*(i+1)/n for i in range(n)]
            return o
        X, Y = cut(x0, x1, xs), cut(y0, y1, ys); shapely.prepare(g)
        cells = np.array([box(a, c, b, d) for a, b in zip(X[:-1], X[1:]) for c, d in zip(Y[:-1], Y[1:])], object)
        full = shapely.contains(g, cells)
        if full.any():
            b = shapely.bounds(cells[full]); m = len(b); L = np.zeros((m, 4, 3)); L[..., 2] = z
            L[:, 0, :2] = b[:, [0, 1]]; L[:, 1, :2] = b[:, [2, 1]]; L[:, 2, :2] = b[:, [2, 3]]; L[:, 3, :2] = b[:, [0, 3]]
            k = np.arange(m)[:, None]*4; s.raw(mat, L, np.tile([0, 0, 1.], (m*4, 1)), np.concatenate([k+[[0, 1, 2]], k+[[0, 2, 3]]]), col)
        for q in shapely.intersection(cells[~full], g):
            for p in polys(q):
                if p.area > 1e-5: s.face(mat, p, z, col)

    def mould(s, mat, prof, x0, x1, col, step=1.2, caps=True, back=0.):
        """Тяга вдоль x. prof = [(вынос z, высота y)] снизу вверх по наружной стороне."""
        pr = np.asarray(prof, float); n = max(1, int(math.ceil((x1-x0)/step))); X = np.linspace(x0, x1, n+1)
        d = np.diff(pr, axis=0); l = np.hypot(*d.T); cu = np.concatenate([[0], np.cumsum(l)])
        for j in range(len(d)):
            if l[j] < 1e-6: continue
            nz, ny = d[j, 1]/l[j], -d[j, 0]/l[j]
            for a, b in zip(X[:-1], X[1:]):
                s.raw(mat, [(a, pr[j, 1], pr[j, 0]), (b, pr[j, 1], pr[j, 0]), (b, pr[j+1, 1], pr[j+1, 0]), (a, pr[j+1, 1], pr[j+1, 0])], [[0, ny, nz]]*4, [[0, 1, 2], [0, 2, 3]], col,
                      uv=[(a, pr[0, 1]+cu[j]), (b, pr[0, 1]+cu[j]), (b, pr[0, 1]+cu[j+1]), (a, pr[0, 1]+cu[j+1])])
        if caps:
            c = Polygon([(back, pr[0, 1]), *pr, (back, pr[-1, 1])]).buffer(0)
            for p in polys(c):
                v, i = tri2(p)                                         # (z, y): нормаль +x при обходе (z,y)->(y,z) меняет знак
                L = np.column_stack([np.full(len(v), x0), v[:, 1], v[:, 0]]); s.raw(mat, L, [[-1, 0, 0]]*len(v), i, col)
                L = L.copy(); L[:, 0] = x1; s.raw(mat, L, [[1, 0, 0]]*len(v), i[:, ::-1], col)

    def sweep(s, mat, prof, path, col, closed=False, caps=True):
        """Тяга вдоль ломаной path (x, y). prof = [(z, r)], r наружу от пути (вправо по ходу)."""
        p = np.asarray(path, float); pr = np.asarray(prof, float); m = len(p)
        d = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0); d /= np.hypot(*d.T)[:, None]
        nr = np.column_stack([d[:, 1], -d[:, 0]]); cu = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        A = np.roll(nr, 1, 0) if closed else np.vstack([nr[:1], nr]); B = nr if closed else np.vstack([nr, nr[-1:]])
        mt = A[:m]+B[:m]; mt /= (1+np.sum(A[:m]*B[:m], 1))[:, None]                      # митра
        smooth = np.sum(A[:m]*B[:m], 1) > .85
        e = np.diff(pr, axis=0); l = np.hypot(*e.T)
        for i in range(m if closed else m-1):
            j = (i+1) % m; g = nr[i]; g0 = mt[i]/np.hypot(*mt[i]) if smooth[i] else g; g1 = mt[j]/np.hypot(*mt[j]) if smooth[j] else g
            u0, u1 = cu[i], cu[i]+math.hypot(*(p[j]-p[i]))
            for k in range(len(e)):
                if l[k] < 1e-6: continue
                nz, nn = -e[k, 1]/l[k], e[k, 0]/l[k]                                      # профиль идёт изнутри (r-) наружу (r+): нормаль к зрителю
                nz, nn = -nz, -nn
                q = lambda a, b: (*(p[a]+mt[a]*pr[b, 1]), pr[b, 0])
                s.raw(mat, [q(i, k), q(i, k+1), q(j, k+1), q(j, k)], [(*(g0*nn), nz), (*(g0*nn), nz), (*(g1*nn), nz), (*(g1*nn), nz)], [[0, 1, 2], [0, 2, 3]], col, uv=[(pr[k, 1], u0), (pr[k+1, 1], u0), (pr[k+1, 1], u1), (pr[k, 1], u1)])
        if caps and not closed:
            for i, sg in ((0, -1), (m-1, 1)):
                dd = d[0] if i == 0 else d[-1]; v = [(*(p[i]+mt[i]*r), z) for z, r in pr]; z0 = min(pr[0, 0], pr[-1, 0])
                v = [(*(p[i]+mt[i]*pr[0, 1]), z0), *v, (*(p[i]+mt[i]*pr[-1, 1]), z0)]; ix = [[0, a, a+1] for a in range(1, len(v)-1)]
                s.raw(mat, v, [(*(dd*sg), 0)]*len(v), ix if sg < 0 else [t[::-1] for t in ix], col)

    def lathe(s, mat, prof, x, z, col, seg=10, half=False, y=0.):
        """Тело вращения вокруг вертикали. prof = [(r, y)] снизу вверх."""
        pr = np.asarray(prof, float); an = np.linspace(-math.pi/2, math.pi/2, seg//2+1) if half else np.linspace(0, 2*math.pi, seg+1)
        d = np.gradient(pr, axis=0); nn = np.column_stack([d[:, 1], -d[:, 0]]); nn /= np.linalg.norm(nn, axis=1)[:, None]+1e-9
        S, C = np.sin(an), np.cos(an); a = len(an); m = len(pr)
        L = np.stack([x+pr[:, :1]*S, np.repeat(pr[:, 1:]+y, a, 1), z+pr[:, :1]*C], 2); N = np.stack([nn[:, :1]*S, np.repeat(nn[:, 1:], a, 1), nn[:, :1]*C], 2)
        i = (np.arange(m-1)[:, None]*a+np.arange(a-1)).ravel(); I = np.concatenate([np.column_stack([i, i+1, i+a+1]), np.column_stack([i, i+a+1, i+a])])
        cu = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
        U = np.stack([np.tile(an*max(.04, pr[:, 0].mean()), (m, 1)), np.repeat(cu[:, None], a, 1)], 2)
        s.raw(mat, L, N, I, col, U)

    def tube(s, mat, pts, r, col, seg=8):
        """Труба по точкам (x, y, z)."""
        p = np.asarray(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; m = len(p); r = np.broadcast_to(r, m)
        ref = np.array([0, 0, 1.]) if abs(d[0, 2]) < .8 else np.array([1., 0, 0]); u = np.cross(d, ref); u /= np.linalg.norm(u, axis=1)[:, None]+1e-9; v = np.cross(d, u)
        an = np.linspace(0, 2*math.pi, seg+1); N = u[:, None]*np.cos(an)[None, :, None]+v[:, None]*np.sin(an)[None, :, None]; L = p[:, None]+N*r[:, None, None]
        a = seg+1; i = (np.arange(m-1)[:, None]*a+np.arange(seg)).ravel(); I = np.concatenate([np.column_stack([i, i+1, i+a+1]), np.column_stack([i, i+a+1, i+a])])
        cu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s.raw(mat, L, N, I, col, np.stack([np.tile(an*r.mean(), (m, 1)), np.repeat(cu[:, None], a, 1)], 2), dirt=0)

    def text(s, mat, txt, x, y, h, z, col, font='sans', depth=0., align='c', maxw=None, track=0., vertical=False):
        g = glyphs(txt, font, h, track, vertical)
        if g.is_empty: return
        x0, y0, x1, y1 = g.bounds
        if maxw and x1-x0 > maxw: g = affinity.scale(g, maxw/(x1-x0), 1, origin=(x0, 0))
        x0, y0, x1, y1 = g.bounds; dx = x-(x0+x1)/2 if align == 'c' else x-x0
        g = affinity.translate(g, dx, y if not vertical else y-y1)
        s.prism(mat, g, z, z+depth, col) if depth else s.face(mat, g, z, col)


FD = _ROOT+'/work/fonts/'
FONTS = {'sans': ('oswald', 500), 'slav': ('ruslan-display', 400), 'serif': ('pt-serif', 700), 'script': ('lobster', 400), 'pt': ('pt-sans', 700), 'narrow': ('pt-sans-narrow', 700)}
_f = {}


def _font(name):
    if name not in _f:
        d, w = FONTS[name]; _f[name] = [TTFont(f'{FD}{d}/files/{d}-{s}-{w}-normal.woff') for s in ('cyrillic', 'latin')]
    return _f[name]


def bez(p, n=5):
    t = np.linspace(0, 1, n+1)[1:, None]; p = [np.asarray(q, float) for q in p]
    if len(p) == 3: return (1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2]
    return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]


def glyphs(txt, font, h, track=0., vertical=False):
    fs = _font(font); out = []; x = 0.; row = 0
    cap = None
    for f in fs:
        for ch in 'НH':
            if ord(ch) in f.getBestCmap() and cap is None:
                gs = f.getGlyphSet(); from fontTools.pens.boundsPen import BoundsPen; b = BoundsPen(gs); gs[f.getBestCmap()[ord(ch)]].draw(b); cap = b.bounds[3]
    k = h/cap
    for ch in txt:
        f = next((f for f in fs if ord(ch) in f.getBestCmap()), None)
        if f is None or ch == ' ':
            x += h*.38/k; row += 1; continue
        gs = f.getGlyphSet(); g = gs[f.getBestCmap()[ord(ch)]]; pen = DecomposingRecordingPen(gs); g.draw(pen); cs, cur = [], []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'curveTo': cur += [tuple(q) for q in bez([cur[-1], *a])]
            elif op == 'qCurveTo':
                pts = list(a); st = cur[-1]
                for i in range(len(pts)-1):
                    c = pts[i]; e = pts[i+1] if i == len(pts)-2 else tuple((np.array(pts[i])+np.array(pts[i+1]))/2); cur += [tuple(q) for q in bez([st, c, e])]; st = e
            elif op in ('closePath', 'endPath'):
                if len(cur) > 2: cs.append(cur)
        s = Polygon()
        for c in sorted((Polygon(c).buffer(0) for c in cs), key=lambda q: -q.area): s = s.symmetric_difference(c)
        if vertical:
            b = s.bounds; s = affinity.translate(s, -(b[0]+b[2])/2, -row*h*1.33/k); row += 1
        else:
            s = affinity.translate(s, x, 0); x += g.width+track*h/k
        out.append(s)
    return affinity.scale(unary_union(out), k, k, origin=(0, 0)) if out else Polygon()


def arch(cx, y0, w, h, rise, n=12):
    """Проём: прямоугольник w x h с дугой подъёмом rise (0 = прямой, w/2 = полукруг). h до верха дуги."""
    return Polygon(arc_path(cx, y0, w, h, rise, n))


def arc_path(cx, y0, w, h, rise, n=12):
    """Контур проёма от левого низа вверх по дуге к правому низу."""
    if rise < .01: return [(cx-w/2, y0), (cx-w/2, y0+h), (cx+w/2, y0+h), (cx+w/2, y0)]
    r = (w*w/4+rise*rise)/(2*rise); cy = y0+h-r; a = math.asin(min(1, w/2/r)); a = math.pi-a if rise > w/2+1e-6 else a
    return [(cx-w/2, y0)]+[(cx+r*math.sin(q), cy+r*math.cos(q)) for q in np.linspace(-a, a, n+1)]+[(cx+w/2, y0)]


def ring_seg(cx, cy, r0, r1, a0, a1, n=20):
    a = np.radians(np.linspace(a0, a1, n+1)); return Polygon([(cx+r1*math.cos(t), cy+r1*math.sin(t)) for t in a]+[(cx+r0*math.cos(t), cy+r0*math.sin(t)) for t in a[::-1]])


INTERIOR = [0]
LITE = [False]                                                                  # облегчённые рамы для фоновых домов


def window(f, cx, y, w, h, rise=0., cols=2, rows=(.3,), frame='#e9e7e0', depth=.2, bar=.055, reveal='#ece9e0', wallmat='paint', sill='#cfd3d4', fan=False, dark=None, colw=None, rmat=None, sillout=.09):
    """Окно: откос, рама с переплётом, стекло с «комнатой» за ним, отлив. Возвращает проём для стены.
    cols: число створок; rows: доли высоты для горизонтальных импостов (сверху вниз накопл.), colw: доли ширины створок."""
    g = arch(cx, y, w, h, rise); f.edges(wallmat, g, -depth, 0, reveal, inward=True)
    fr = .075; zf = -depth+.07; inner = g.buffer(-fr, join_style=2)
    bars = [g.difference(inner)]; X0 = cx-w/2; colw = np.array(colw if colw else [1/cols]*cols, float); colw /= colw.sum(); xs = X0+w*np.cumsum(colw)[:-1]; ytop = y+h
    ys = [ytop-h*r for r in rows]; spring = ytop-rise
    if fan:                                                                                # веер в полукруге
        ys = [spring]+ys; bars += [LineString([(cx, spring), (cx+w*math.cos(a), spring+w*math.sin(a))]).buffer(bar*.42) for a in np.radians((45, 90, 135) if w < 1.6 else (30, 60, 90, 120, 150))]
        bars += [ring_seg(cx, spring, w*.2, w*.2+bar*.8, 0, 180)]
    for x in xs: bars.append(box(x-bar*.62, y, x+bar*.62, (spring if fan else ytop)))
    for q in ys: bars.append(box(X0, q-bar*.55, X0+w, q+bar*.55))
    fg = unary_union(bars).intersection(g); f.face('trim', fg, zf, frame) if LITE[0] else f.prism('trim', fg, -depth, zf, frame)
    # створки: вторая тонкая рамка
    cells = [] if LITE[0] else [c for c in polys(g.difference(unary_union(bars))) if c.area > .04]
    for c in cells: f.prism('trim', c.difference(c.buffer(-.028, join_style=2)), -depth, zf-.025, frame)
    i = INTERIOR[0]; INTERIOR[0] += 1; v = (0, 1, 3, 4, 2, 7, 5, 1, 0, 4, 2)[(i*7+3) % 11] if dark is None else dark; u0, v0 = (v % 4)/4, (v//4)/2
    f.face('glass', g, -depth+.015, (1, 1, 1), uv=lambda q: np.column_stack([u0+.004+(q[:, 0]-X0)/w*.242, v0+.006+(q[:, 1]-y)/h*.488]))
    if sill: f.quad('zinc', (X0-.03, y-.05, sillout), (X0+w+.03, y-.05, sillout), (X0+w+.03, y+.012, -depth+.05), (X0-.03, y+.012, -depth+.05), sill); f.quad('zinc', (X0-.03, y-.085, sillout), (X0+w+.03, y-.085, sillout), (X0+w+.03, y-.05, sillout), (X0-.03, y-.05, sillout), sill)
    return g


def surround(f, cx, y, w, h, rise, wd, z, col, mat='paint', prof=None, below=0., inner=0.):
    """Наличник: тяга вокруг проёма."""
    p = arc_path(cx, y-below, w+2*inner, h+below+inner, rise if rise < .01 else rise+inner*.3, 14); z1 = z
    f.sweep(mat, prof or [(0, wd), (z1*.7, wd), (z1, wd*.86), (z1, wd*.3), (z1*.55, wd*.18), (z1*.55, 0), (0, 0)][::-1], [(-(-q[0]), q[1]) for q in p][::-1], col)


def baluster(f, x, y, h, z, col, mat='plaster'):
    p = [(.34, 0), (.34, .07), (.2, .09), (.24, .14), (.44, .28), (.47, .38), (.36, .52), (.19, .66), (.17, .74), (.26, .78), (.2, .82), (.34, .9), (.34, 1)]
    f.lathe(mat, [(r*h*.27, q*h) for r, q in p], x, z, col, 8, half=True, y=y)


def pipe(f, x, y0, y1, col='#b9c0c2', r=.075, z=.14, funnel=True, zt=None, foot=True):
    """Водосточная труба с воронкой и коленом к карнизу; foot=False: внизу прямая, без отвода от стены."""
    zt = zt or z; ytop = y1-.55
    f.tube('zinc', ([(x, y0+.25, z+.22), (x, y0+.32, z+.08), (x, y0+.45, z)] if foot else [(x, y0, z)])+[(x, ytop-.35, z), (x, ytop, z+(zt-z)*.6), (x, ytop+.12, zt)], r, col)
    if funnel: f.lathe('zinc', [(r, 0), (r*1.15, .05), (r*2.1, .3), (r*2.25, .32), (r*2.25, .42)], x, zt, col, 10, y=ytop+.1)
    for q in np.arange(y0+1.2, ytop-.4, 1.9): f.lathe('zinc', [(r*1.0, 0), (r*1.22, .012), (r*1.22, .05), (r*1.0, .06)], x, z, col, 8, y=q)


def ac(f, x, y, w=.85, h=.6, z=.12, col='#e8e8e4'):
    """Наружный блок кондиционера."""
    f.box('trim', x-w/2, x+w/2, y, y+h, z, z+.3, col, back=True)
    c = (x-w*.12, y+h/2); f.face('trim', ring_seg(*c, .0, h*.42, 0, 360, 24), z+.302, '#3b3d3e')
    for r in (.12, .2, .28, .36): f.sweep('trim', [(z+.305, -.008), (z+.318, 0), (z+.305, .008)][::-1], [(c[0]+h*r*1.1*math.cos(a), c[1]+h*r*1.1*math.sin(a)) for a in np.linspace(0, 2*math.pi, 17)[:-1]], '#c9c9c5', closed=True, caps=False)
    for a in (-.32, .32): f.box('zinc', x+w*a-.02, x+w*a+.02, y-.04, y, 0, z+.28, '#8d9192')


def ellipse(cx, cy, a, b, n=28): return Polygon([(cx+a*math.cos(t), cy+b*math.sin(t)) for t in np.linspace(0, 2*math.pi, n+1)[:-1]])
