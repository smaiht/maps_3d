"""Деревья своими руками: скелет растёт к точкам в объёме кроны (space colonization), толщина по правилу труб, листва - веточки с нарисованными листьями.
  python3 trees3.py OUT_DIR TEX_DIR [вид]   -> <имя><0|1|2>_{b,l}.bin, index.json, tw_*_a.webp"""
import json, math, os, struct, sys
import numpy as np, cv2
from PIL import Image
from scipy.spatial import cKDTree
OUT, TEX = sys.argv[1:3]; ONLY = sys.argv[3:]; os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- листва: рисунок веточек
def leaf_poly(L, w, tip=.55, ser=0):
    t = np.linspace(0, 1, 26); r = w*np.sin(np.pi*t**tip)**.85*(1-.12*t); r = r*(1+ser*np.where(np.arange(26) % 2, .09, -.03)); return np.vstack([np.column_stack([r, t*L]), np.column_stack([-r, t*L])[::-1]])


def draw_leaf(rgb, al, p, a, L, w, col, r, tip, ser):
    q = leaf_poly(L, w, tip, ser); fs = .55+.45*r.random(); q[:, 0] *= fs; c, s = math.cos(a), math.sin(a); R = np.array([[c, -s], [s, c]]); pts = (q @ R.T+p); I = np.round(pts*16).astype(np.int32)[:, None]; k = .74+.5*r.random(); base = np.array(col)*k*np.array([1+.16*(r.random()-.4), 1, 1+.2*(r.random()-.5)])
    cv2.fillPoly(al, [I], 255, cv2.LINE_AA, 4); cv2.fillPoly(rgb, [I], tuple(float(v) for v in base), cv2.LINE_AA, 4); h = np.round(pts[:26]*16).astype(np.int32); mid = np.round((np.column_stack([np.zeros(26), np.linspace(0, L, 26)]) @ R.T+p)*16).astype(np.int32); cv2.fillPoly(rgb, [np.vstack([h, mid[::-1]])[:, None]], tuple(float(v)*.86 for v in base), cv2.LINE_AA, 4)
    lw = max(1, int(L*.022)); cv2.polylines(rgb, [mid[:24, None]], False, tuple(min(255, float(v)*1.35+8) for v in base), lw, cv2.LINE_AA, 4)
    for t in np.linspace(.18, .8, 6):
        for sd in (-1, 1): v = np.array([[0, t*L], [sd*fs*w*np.sin(np.pi*t**tip)**.85*.86, t*L+.16*L]]) @ R.T+p; cv2.line(rgb, *[tuple(int(z) for z in np.round(u*16)) for u in v], tuple(min(255, float(z)*1.14+3) for z in base), max(1, lw//2), cv2.LINE_AA, 4)


def twig(kind, seed, S=1536):
    """Веточка: снизу по центру черенок, вверх побег с боковыми."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); wood = (74, 60, 44)
    def stem(p, a, L, n, w0, bend):
        P = [np.array(p, float)]; A = [a]
        for i in range(n): a += bend/n+r.normal(0, .05); P.append(P[-1]+np.array([-math.sin(a), math.cos(a)])*L/n); A.append(a)
        for i in range(n): cv2.line(rgb, *[tuple(int(v) for v in np.round(q*16)) for q in (P[i], P[i+1])], wood, max(2, int(w0*(1-i/n*.8))), cv2.LINE_AA, 4); cv2.line(al, *[tuple(int(v) for v in np.round(q*16)) for q in (P[i], P[i+1])], 255, max(2, int(w0*(1-i/n*.8))), cv2.LINE_AA, 4)
        return np.array(P), np.array(A)
    if kind == 'spruce':
        def spray(p, a, L, depth):
            P, A = stem(p, a, L, 14, 9 if depth == 0 else 5, r.normal(0, .15)); n = int(L/6.5)
            for i in range(n):
                t = i/n; j = min(13, int(t*14)); q = P[j]+(P[j+1]-P[j])*(t*14-j)
                for sd in (-1, 1):
                    b = A[j]+sd*(.75+.35*r.random()); ln = (40+18*r.random())*(1-.45*t); e = q+np.array([-math.sin(b), math.cos(b)])*ln; k = .6+.75*r.random(); c = tuple(float(v*k) for v in (74, 100, 66)); cv2.line(rgb, *[tuple(int(v) for v in np.round(u*16)) for u in (q, e)], c, 4, cv2.LINE_AA, 4); cv2.line(al, *[tuple(int(v) for v in np.round(u*16)) for u in (q, e)], 255, 4, cv2.LINE_AA, 4)
            return P, A
        P, A = spray((S/2, 12), 0, S*.94, 0)
        for i, t in enumerate(np.linspace(.10, .92, 11)):
            j = int(t*14); q = P[j]+(P[min(14, j+1)]-P[j])*(t*14-j)
            for sd in (-1, 1): P2, A2 = spray(q, A[j]+sd*(.78+.12*r.random()), S*.36*(1-t)**.8+70, 1); [spray(P2[k], A2[k]+s2*.7, S*.10*(1-t)+30, 2) for k in (5, 9) for s2 in (-1, 1)]
    else:
        birch = kind == 'birch'; Ln, wd, tip, ser, col = (150, 58, .60, 1, (132, 158, 70)) if birch else (235, 98, .62, 1, (100, 134, 58)) if kind == 'linden' else (205, 82, .55, 0, (108, 138, 78)); todo = []
        P, A = stem((S/2, 10), 0, S*.86, 14, 13, r.normal(0, .3)); br = [(P, A, 1.)]
        for t in np.linspace(.12, .86, 9 if birch else 7):
            j = int(t*14); sd = 1 if len(br) % 2 else -1; br.append((*stem(P[j], A[j]+sd*(.7+.35*r.random()), S*(.42-.26*t), 9, 7, -sd*.35), .9))
        for P, A, k in br:
            n = len(P)-1; m = max(3, int(np.sum(np.hypot(*np.diff(P, axis=0).T))/(62 if birch else 98)))
            for i in range(m+1): t = (i+.35)/(m+1); j = min(n-1, int(t*n)); q = P[j]+(P[j+1]-P[j])*(t*n-j); sd = 1 if i % 2 else -1; todo.append((q, A[j]+sd*(.85+.5*r.random()), Ln*k*(.7+.45*r.random())))
            todo.append((P[-1], A[-1], Ln*k))
        r.shuffle(todo) if False else None
        for i in r.permutation(len(todo)): q, a, L = todo[i]; d = np.array([-math.sin(a), math.cos(a)]); draw_leaf(rgb, al, q+d*L*.14, a+r.normal(0, .18), L, wd*L/Ln, col, r, tip, ser)
    return rgb[::-1], al[::-1]


def atlas(kind):
    """2 x 2 разных веточки в листе 1024."""
    A = np.zeros((1024, 1024, 4), 'f4')
    for i in range(4):
        c, a = twig(kind, 11+i); a = a.astype('f4')/255; p = cv2.resize(c*a[..., None], (508, 508), interpolation=cv2.INTER_AREA); q = cv2.resize(a, (508, 508), interpolation=cv2.INTER_AREA); y, x = (i//2)*512+2, (i % 2)*512+2; A[y:y+508, x:x+508] = np.dstack([p, q])
    a = A[..., 3]; c, w = A[..., :3].copy(), a.copy(); m = np.zeros_like(c); f = a > .02; m[f] = c[f]/a[f][:, None]
    for k in (5, 15, 41, 101): b, bw = cv2.blur(c, (k, k)), cv2.blur(w, (k, k)); g = (~f) & (bw > 1e-3); m[g] = b[g]/bw[g][:, None]; f = f | g
    m[~f] = m[f].mean(0); Image.fromarray(np.dstack([np.clip(m, 0, 255), a*255]).round().astype('u1'), 'RGBA').save(f'{TEX}/tw_{kind}_a.webp', quality=84, method=6, exact=True); print(kind, os.path.getsize(f'{TEX}/tw_{kind}_a.webp')//1000, 'КБ', 'заполнение %.2f' % a.mean())


# ---------------------------------------------------------------- скелет
def colonize(r, att, trunk, step, inf, kill, trop, it=220):
    P = [np.array(p, float) for p in trunk]; par = [-1]+list(range(len(trunk)-1)); att = att.copy()
    for _ in range(it):
        if not len(att): break
        T = cKDTree(np.array(P)); d, i = T.query(att, distance_upper_bound=inf); ok = np.isfinite(d)
        if not ok.any(): break
        Q = np.array(P); v = att[ok]-Q[i[ok]]; v /= np.linalg.norm(v, axis=1)[:, None]; acc = np.zeros_like(Q); np.add.at(acc, i[ok], v); g = np.unique(i[ok]); D = acc[g]; D /= np.maximum(np.linalg.norm(D, axis=1), 1e-6)[:, None]; D += np.array(trop)+r.normal(0, .12, D.shape); D /= np.linalg.norm(D, axis=1)[:, None]; N = Q[g]+D*step; dd, _ = T.query(N); keep = dd > step*.55
        if not keep.any(): break
        for p, k in zip(N[keep], g[keep]): P.append(p); par.append(int(k))
        dn, _ = cKDTree(np.array(P)).query(att, distance_upper_bound=kill); att = att[~np.isfinite(dn)]
    return np.array(P), np.array(par)


def radii(par, tip=.009, e=2.35):
    n = len(par); a = np.zeros(n); kids = np.zeros(n, int); np.add.at(kids, par[1:], 1); a[kids == 0] = tip**e
    for i in range(n-1, 0, -1): a[par[i]] += a[i]
    return a**(1/e), kids


def chains(par, R):
    n = len(par); ch = [[] for _ in range(n)]
    for i in range(1, n): ch[par[i]].append(i)
    out = []; st = [(0, -1)]
    while st:
        i, p = st.pop(); c = [i] if p < 0 else [p, i]
        while ch[c[-1]]: k = sorted(ch[c[-1]], key=lambda j: -R[j]); st += [(j, c[-1]) for j in k[1:]]; c.append(k[0])
        out.append(c)
    return out


def tubes(P, R, C, rmin, flare=0):
    V, N, U, I = [], [], [], []; o = 0
    for c in C:
        r0 = R[c[1]] if len(c) > 1 else 0
        if r0 < rmin: continue
        q = [c[0]]                                                                  # прореживаем прямые куски
        for a, b, d in zip(c[:-2], c[1:-1], c[2:]):
            u, v = P[b]-P[q[-1]], P[d]-P[b]
            if u @ v < .985*np.linalg.norm(u)*np.linalg.norm(v) or np.linalg.norm(u) > 1.4: q.append(b)
        q.append(c[-1]); p = P[q]; rr = R[q].copy(); rr[0] = min(rr[0], r0*1.05); k = 10 if r0 > .1 else 6 if r0 > .04 else 4 if r0 > .018 else 3; t = np.gradient(p, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; ref = np.array([1., 0, 0]) if abs(t[0, 0]) < .8 else np.array([0, 0, 1.]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); an = np.arange(k+1)/k*2*np.pi
        a = np.cross(t, ref); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(t, a); n = a[:, None]*np.cos(an)[None, :, None]+b[:, None]*np.sin(an)[None, :, None]; f = rr[:, None, None]*(1+(flare*np.exp(-p[:, 1]/.35))[:, None, None]*(1+.35*np.cos(an*5))[None, :, None] if r0 > .1 else 1)
        V.append((p[:, None]+n*f).reshape(-1, 3)); N.append(n.reshape(-1, 3)); U.append(np.dstack([np.broadcast_to(an/(2*np.pi)*max(1, round(r0*2*np.pi/.5)), (len(q), k+1)), np.broadcast_to(L[:, None]/1.6, (len(q), k+1))]).reshape(-1, 2)); g = np.arange((len(q)-1)*(k+1)).reshape(len(q)-1, k+1)[:, :-1].ravel()+o; I.append(np.concatenate([np.column_stack([g, g+k+1, g+1]), np.column_stack([g+1, g+k+1, g+k+2])])); o += len(q)*(k+1)
    return [np.concatenate(x) for x in (V, N, U, I)]


def cards(r, pos, dr, size, droop, cen, rad, ar=1.):
    """Веточки: основание в pos, рост вдоль dr; слегка изогнуты (3 ряда вершин)."""
    n = len(pos); d = dr+np.array([0, -1., 0])*droop[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, r.normal(size=(n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; nn = np.cross(s, d); sz = size[:, None]; cell = r.integers(0, 4, n); flip = r.integers(0, 2, n); V, U = [], []
    for t in (0, .5, 1):
        c = pos+d*sz*t+np.array([0, -1., 0])*(sz*.16*t*t)
        for x in (-1, 1): V.append(c+s*sz*.5*ar*x); u = (x*np.where(flip, -1, 1)+1)/2*.98+.01; U.append(np.column_stack([(cell % 2+u)/2, 1-((cell//2)+1-(t*.98+.01))/2]))
    V = np.stack(V, 1).reshape(-1, 3); U = np.stack(U, 1).reshape(-1, 2); o = np.arange(n)[:, None]*6; I = np.concatenate([o+np.array(q) for q in ([0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4])]); w = (V-cen)/rad; N = w/np.maximum(np.linalg.norm(w, axis=1), 1e-6)[:, None]; return V, N, U, I


def crown(r, n, y0, y1, prof, lean=.0, hole=.0):
    y = r.random(n*3)**.9; a = r.random(n*3)*2*np.pi; q = r.random(n*3)**.5; lump = 1+.16*np.sin(a*3+y*7)+.12*np.sin(a*5-y*11+1.3); R = np.array([prof(v) for v in y])*lump; P = np.column_stack([np.cos(a)*q*R, y0+(y1-y0)*y, np.sin(a)*q*R]); w = R/R.max(); k = r.random(n*3) < w**1.6; P = P[k & (q > hole)]; return P[:n]


SPEC = dict(
    linden=dict(seed=5, H=13, tex='linden', bark='barko', y0=2.6, prof=lambda t: 4.2*max(0, math.sin(math.pi*min(1, (t*.94+.03))**.72))**.62, n=2100, lead=.55, step=.32, inf=2.6, kill=.62, trop=(0, .10, 0), size=.92, droop=.35, nc=3000, tip=.0100),
    birch=dict(seed=9, H=15, tex='birch', bark='barkb', y0=2.7, prof=lambda t: 2.9*max(0, math.sin(math.pi*min(1, (t*.95+.02))**.62))**.8, n=1500, hole=.16, lead=.93, step=.32, inf=2.4, kill=.60, trop=(0, .22, 0), size=.80, droop=1.3, nc=2300, tip=.0092),
    spruce=dict(seed=3, H=15, tex='spruce', bark='barko'),
    shrub=dict(seed=7, H=3.2, tex='shrub', bark='barko', y0=.35, prof=lambda t: 1.45*max(0, math.sin(math.pi*min(1, (t*.9+.1))**.8))**.5, n=700, lead=.2, step=.14, inf=1.2, kill=.26, trop=(0, .12, 0), size=.46, droop=.2, nc=900, tip=.0045),
    poplar=dict(seed=21, H=17, tex='linden', bark='barko', y0=3.4, prof=lambda t: 4.4*max(0, math.sin(math.pi*min(1, (t*.93+.04))**.85))**.7*(1+.12*math.sin(t*19)), n=2200, lead=.7, step=.38, inf=3.0, kill=.74, trop=(0, .16, 0), size=1.05, droop=.3, nc=3000, tip=.0110))


def spruce(s):
    r = np.random.default_rng(s['seed']); H = s['H']; P = [np.array([.03*math.sin(y*.5), y, .03*math.cos(y*.7)]) for y in np.linspace(0, H, 40)]; par = [-1]+list(range(39)); R = list(.17*(1-np.linspace(0, 1, 40))**.9+.008); pos, dr, sz, dp = [], [], [], []; y = 1.15; a0 = 0
    while y < H-.15:
        t = y/H; Lb = 2.75*(1-t)**.82*(.9+.25*r.random())+.12; k = int(r.integers(6, 9)) if t < .85 else 5; a0 += 1.1
        for i in range(k):
            a = a0+i*2*math.pi/k+r.normal(0, .14); L = Lb*(.78+.35*r.random()); dn = -.30-.35*(1-t)+.75*t+r.normal(0, .07); d = np.array([math.cos(a), dn, math.sin(a)]); d /= np.linalg.norm(d); b = np.array([0, y+r.normal(0, .08), 0]); m = max(2, int(L/.33)); j = len(P); q = int(np.clip(t*39, 0, 38)); prev = q
            for u in range(1, m+1): w = u/m; P.append(b+d*L*w+np.array([0, .16*L*w*w, 0])); par.append(prev); prev = len(P)-1; R.append(max(.006, .028*(1-t*.6)*(1-w)))
            for u in np.arange(.12, 1.0, .34/max(.45, L)):
                e = b+d*L*u+np.array([0, .16*L*u*u, 0]); sd = np.array([-d[2], 0, d[0]])
                for x in (-1, 0, 1): f = d+sd*x*.85+r.normal(0, .08, 3); f[1] -= .12; pos.append(e); dr.append(f/np.linalg.norm(f)); sz.append((.20+.36*L*(1.12-.62*u))*(.85+.3*r.random())*(1 if x else 1.1)); dp.append(.12+.1*r.random())
        y += .36-.13*t
    for i in range(7): pos.append(np.array([0, H-.5+i*.06, 0])); a = i*2.4; dr.append(np.array([math.cos(a)*.5, .8, math.sin(a)*.5])); sz.append(.4); dp.append(0)
    return r, np.array(P), np.array(par), np.array(R), np.array(pos), np.array(dr), np.array(sz), np.array(dp)


def make(nm):
    s = SPEC[nm]; H = s['H']
    if nm == 'spruce': r, P, par, R, pos, dr, sz, dp = spruce(s); C = chains(par, R); cen, rad = np.array([0, H*.36, 0]), np.array([2.0, H*.62, 2.0])
    else:
        r = np.random.default_rng(s['seed']); att = crown(r, s['n'], s['y0'], H, s['prof'], hole=s.get('hole', 0)); m = int(H*s['lead']/s['step']); tr = [np.array([.12*math.sin(i*.17+s['seed'])*min(1, i/8), i*s['step'], .12*math.cos(i*.13)*min(1, i/8)-.12*min(1, i/8)]) for i in range(m)]
        if nm == 'shrub': tr = tr[:3]
        P, par = colonize(r, att, tr, s['step'], s['inf'], s['kill'], s['trop']); R, kids = radii(par, s['tip']); C = chains(par, R); thin = np.flatnonzero((R < s['tip']*3.2) & (P[:, 1] > s['y0']*.8)); T = P-P[par]; T[0] = (0, 1, 0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        k = r.choice(thin, s['nc'], replace=len(thin) < s['nc']); pos = P[k]+r.normal(0, .05, (len(k), 3)); dr = T[k]*.75+r.normal(0, .62, (len(k), 3))+np.array([0, .12, 0]); out = pos.copy(); out[:, 1] = (out[:, 1]-H*.5)*.5; dr += .55*out/np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]; dr /= np.linalg.norm(dr, axis=1)[:, None]; sz = s['size']*(.72+.5*r.random(len(k))); dp = s['droop']*(.5+r.random(len(k))); cen = np.array([0, (s['y0']+H)/2, 0]); wd = np.percentile(np.hypot(P[:, 0], P[:, 2]), 97); rad = np.array([wd, (H-s['y0'])/2, wd])
    top = max(P[:, 1].max(), pos[:, 1].max()+.3)
    for lod, (fr, gs, rm) in enumerate(((1, 1, 0), (.36, 1.55, .016), (.13, 2.35, .035))):
        V, N, U, I = tubes(P, R, C, rm if nm != 'shrub' else rm*.4, .55); n = max(60, int(len(pos)*fr)); k = r.permutation(len(pos))[:n]; LV, LN, LU, LI = cards(r, pos[k], dr[k], sz[k]*gs, dp[k], cen, rad, .62 if nm == 'spruce' else 1.)
        for part, (v, nn, u, i) in (('b', (V, N, U, I)), ('l', (LV, LN, LU, LI))): open(f'{OUT}/{nm}{lod}_{part}.bin', 'wb').write(struct.pack('<II', len(v), i.size)+v.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+u.astype('<f4').tobytes()+i.astype('<u4').tobytes())
        print(nm, lod, 'ветки', len(I), 'листва', len(LI), 'верх %.1f' % top, 'ширина %.1f' % (2*np.percentile(np.hypot(LV[:, 0], LV[:, 2]), 98)), flush=True)
    return dict(name=nm, leaf='tw_'+s['tex'], bark=s['bark'], h=float(top), cy=float(cen[1]/top), rx=float(rad[0]/top), ry=float(rad[1]/top), H=H)


if __name__ == '__main__':
    if ONLY and ONLY[0] == '--index': json.dump([json.load(open(f'{OUT}/{n}.json')) for n in ('linden', 'birch', 'spruce', 'shrub', 'poplar')], open(OUT+'/index.json', 'w')); sys.exit()
    for n in ONLY or list(SPEC):
        if n.startswith('tw_'): atlas(n[3:])
        else: json.dump(make(n), open(f'{OUT}/{n}.json', 'w'))
