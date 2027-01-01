"""Сосна и ива к деревьям из v3/src/trees3.py: в панорамах сосны стоят по всему северу города, ивы по низинам и берегам.
  python trees4.py OUT_DIR TEX_DIR   -> pine*, willow*, tw_pine_a.webp, tw_willow_a.webp, index.json дополнен"""
import json, math, os, struct, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'v3', 'src'))
import trees3 as T3
from trees3 import tubes, chains, cards, colonize, radii, crown
OUT, TEX = sys.argv[1:3]; line = lambda im, a, b, c, w: cv2.line(im, *[tuple(int(v) for v in np.round(np.asarray(u)*16)) for u in (a, b)], c, w, cv2.LINE_AA, 4)


def twig_pine(seed, S=1536):
    """Сосновая лапа: пучки длинной хвои вокруг побегов."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); shoots = []
    def shoot(p, a, L, n):
        P = [np.array(p, float)]
        for i in range(n): a += r.normal(0, .06); P.append(P[-1]+np.array([-math.sin(a), math.cos(a)])*L/n)
        for i in range(n):
            for im, c in ((rgb, (92, 66, 44)), (al, 255)): line(im, P[i], P[i+1], c, 9)
        shoots.append((np.array(P), a)); return np.array(P), a
    P, a = shoot((S/2, 14), 0, S*.62, 8)
    for i, t in enumerate(np.linspace(.12, .95, 11)): j = min(7, int(t*8)); sd = 1 if i % 2 else -1; shoot(P[j], sd*(.70+.35*r.random()), S*(.42-.24*t), 5)
    for P, a in shoots:
        L = np.hypot(*np.diff(P, axis=0).T).sum(); n = int(L/5.2)
        for i in range(n):
            t = (i+.5)/n; j = min(len(P)-2, int(t*(len(P)-1))); q = P[j]+(P[j+1]-P[j])*(t*(len(P)-1)-j); d = P[j+1]-P[j]; b0 = math.atan2(-d[0], d[1])
            if t < .18: continue
            for sd in (-1, 1): b = b0+sd*(.30+1.0*r.random()); ln = (95+70*r.random())*(1-.15*t); k = .62+.7*r.random(); c = tuple(float(v*k) for v in (92, 122, 78)); e = q+np.array([-math.sin(b), math.cos(b)])*ln; line(rgb, q, e, c, 4); line(al, q, e, 255, 4)
        for i in range(18): b = a+r.normal(0, .8); ln = 80+90*r.random(); k = .7+.7*r.random(); e = P[-1]+np.array([-math.sin(b), math.cos(b)])*ln; line(rgb, P[-1], e, tuple(float(v*k) for v in (98, 130, 80)), 4); line(al, P[-1], e, 255, 4)
    return rgb[::-1], al[::-1]


def twig_willow(seed, S=1536):
    """Ивовая веточка: узкие длинные листья, изнанка серебристая."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); todo = []
    def stem(p, a, L, n, w):
        P, A = [np.array(p, float)], [a]
        for i in range(n): a += r.normal(0, .07); P.append(P[-1]+np.array([-math.sin(a), math.cos(a)])*L/n); A.append(a)
        for i in range(n):
            for im, c in ((rgb, (96, 88, 58)), (al, 255)): line(im, P[i], P[i+1], c, w)
        return np.array(P), np.array(A)
    P, A = stem((S/2, 10), 0, S*.88, 14, 11); br = [(P, A)]
    for i, t in enumerate(np.linspace(.10, .84, 11)): j = int(t*14); sd = 1 if i % 2 else -1; br.append(stem(P[j], A[j]+sd*(.45+.3*r.random()), S*(.42-.24*t), 9, 6))
    for P, A in br:
        n = len(P)-1; m = max(4, int(np.hypot(*np.diff(P, axis=0).T).sum()/44))
        for i in range(m+1): t = (i+.3)/(m+1); j = min(n-1, int(t*n)); q = P[j]+(P[j+1]-P[j])*(t*n-j); sd = 1 if i % 2 else -1; todo.append((q, A[j]+sd*(.55+.5*r.random()), 190*(.65+.5*r.random())))
        todo.append((P[-1], A[-1], 170))
    for i in r.permutation(len(todo)): q, a, L = todo[i]; col = (138, 158, 112) if r.random() < .25 else (104, 132, 66); T3.draw_leaf(rgb, al, q, a, L, L*.105, col, r, .62, 0)
    return rgb[::-1], al[::-1]


FINE = dict(birch=(92, .56, .58, 1, (106, 130, 58), 52, .85), linden=(120, .62, .60, 1, (92, 126, 54), 74, 1.0), shrub=(98, .44, .55, 0, (100, 130, 70), 60, 1.0))   # длина листа, ширина к длине, где шире всего, зубцы, цвет, шаг, развал
def twig_fine(kind, seed, S=1536):
    """Ветка с мелкими листьями в натуральную величину: побег, боковые и ещё раз боковые. Раньше листья выходили втрое крупнее настоящих."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); Ln, wd, tip, ser, col, stp, sp = FINE[kind]; br, todo = [], []; hang = kind == 'birch'
    def stem(p, a, L, n, w, bend):
        P, A = [np.array(p, float)], [a]
        for i in range(n): a += bend/n+r.normal(0, .05); P.append(P[-1]+np.array([-math.sin(a), math.cos(a)])*L/n); A.append(a)
        for i in range(n):
            for im, c in ((rgb, (70, 56, 44)), (al, 255)): line(im, P[i], P[i+1], c, max(2, int(w*(1-i/n*.7))))
        br.append((np.array(P), np.array(A), L)); return br[-1]
    P, A, L = stem((S/2, 8), 0, S*.90, 16, 10, r.normal(0, .25))
    for i, t in enumerate(np.linspace(.10, .92, 17 if hang else 9)+r.normal(0, .02, 17 if hang else 9)):
        t = min(max(t, .03), .95); j = min(15, int(t*16)); sd = 1 if i % 2 else -1; L2 = S*((.50-.28*t)*(.55+.75*r.random()) if not hang else (.33-.17*t)*(.35+1.0*r.random())); P2, A2, _ = stem(P[j], A[j]+sd*(sp if not hang else .62)*(.75+.4*r.random()), L2, 9, 5, -sd*(.45 if not hang else .62))
        for k, u in enumerate(np.linspace(.22, .82, 4)): j2 = int(u*9); s2 = 1 if k % 2 else -1; stem(P2[j2], A2[j2]+s2*sp*.8, L2*(.42-.2*u), 5, 3, -s2*.4)
    for P, A, L in br:
        n = len(P)-1; m = max(2, int(L/stp))
        for i in range(m+1): t = (i+.4)/(m+1); j = min(n-1, int(t*n)); q = P[j]+(P[j+1]-P[j])*(t*n-j); sd = 1 if i % 2 else -1; todo.append((q, A[j]+sd*(.75+.65*r.random()), Ln*(.6+.5*r.random())))
        todo.append((P[-1], A[-1], Ln))
    for i in r.permutation(len(todo)): q, a, L = todo[i]; k = .72+.5*r.random(); d = np.array([-math.sin(a), math.cos(a)]); T3.draw_leaf(rgb, al, q+d*L*.12, a+r.normal(0, .2), L, L*wd*(.75+.4*r.random()), tuple(v*k for v in col), r, tip, ser)
    return rgb[::-1], al[::-1]


def twig_birch(seed, S=1536):
    """Берёзовая лапа: пучок тонких свисающих прядей разной длины с редкими мелкими листьями, между прядями просветы. Одна плотная ветка на карточку читалась как перо."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); todo = []; n = 9; xs = np.linspace(-.42, .42, n)+r.normal(0, .035, n); ls = r.uniform(.45, .97, n)*(1-.35*np.abs(xs)); ls[r.integers(2, n-2)] = .97
    for x1, L in zip(xs, ls):
        P, A = [np.array((S/2, 8.))], []; m = 22; ph = r.uniform(0, 6.28); amp = r.uniform(.006, .02)*S
        for i in range(1, m+1): t = i/m; P.append(np.array([S/2+x1*S*min(1, t*2.4)**.7+amp*math.sin(ph+t*7), 8+L*S*.985*t]))
        for i in range(m):
            for im, c in ((rgb, (78, 58, 48)), (al, 255)): line(im, P[i], P[i+1], c, 6 if i < 7 else 4)
        q = 0
        while q < m*.995:
            t = q/m; j = min(m-1, int(q)); p = P[j]+(P[j+1]-P[j])*(q-j); d = P[j+1]-P[j]; b = math.atan2(-d[0], d[1])
            if t > .10 and r.random() < .92: todo.append((p, b+(1 if r.random() < .5 else -1)*r.uniform(.5, 1.7), 88*r.uniform(.6, 1.12)))
            if t > .15 and r.random() < .10:                                               # короткий боковой побег
                b2 = b+(1 if r.random() < .5 else -1)*r.uniform(.4, .8); e = p.copy()
                for u in range(int(r.integers(3, 6))): e2 = e+np.array([-math.sin(b2), math.cos(b2)])*34; line(rgb, e, e2, (78, 58, 48), 3); line(al, e, e2, 255, 3); e = e2; b2 *= .85; todo.append((e, b2+r.choice((-1, 1))*r.uniform(.4, 1.4), 80*r.uniform(.6, 1.1)))
            q += r.uniform(.30, .62)
    for i in r.permutation(len(todo)): q, a, L = todo[i]; k = .66+.6*r.random(); yl = r.random() < .05; T3.draw_leaf(rgb, al, q+np.array([-math.sin(a), math.cos(a)])*L*.2, a, L, L*.60*r.uniform(.6, 1.05), tuple(v*k for v in ((176, 160, 60) if yl else (104, 128, 58))), r, .55, 1)
    return rgb[::-1], al[::-1]


def twig_rowan(seed, S=1536):
    """Рябина: перистые листья по 11-13 узких листочков и красные кисти."""
    r = np.random.default_rng(seed); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); P = [np.array((S/2, 8.))]; a = 0.; leaves, todo = [], []; berry = []
    for i in range(12): a += r.normal(0, .07); P.append(P[-1]+np.array([-math.sin(a), math.cos(a)])*S*.055)
    for i in range(12):
        for im, c in ((rgb, (70, 58, 48)), (al, 255)): line(im, P[i], P[i+1], c, 12-i//2)
    for i in range(1, 13):
        for sd in (-1, 1):
            if r.random() < .93: leaves.append((P[i], a*.5+sd*(1.35-.075*i+r.normal(0, .18)), S*r.uniform(.27, .38)))
    leaves += [(P[-1], r.normal(0, .3), S*.33), (P[-1], .5, S*.30), (P[-1], -.5, S*.30)]
    for i in r.permutation(len(leaves)):
        p, b, L = leaves[i]; q = p.copy(); bend = r.normal(0, .35); k0 = .72+.5*r.random(); n = 6; yl = r.random() < .07
        for u in range(n+1):
            e = q+np.array([-math.sin(b), math.cos(b)])*L/(n+1); line(rgb, q, e, (110, 96, 58), 5); line(al, q, e, 255, 5); q = e; b += bend/n
            if u >= 1:
                for sd in (-1, 1): k = k0*r.uniform(.85, 1.2); l2 = L*r.uniform(.30, .38)*(1-.05*abs(u-3)); T3.draw_leaf(rgb, al, q, b+sd*r.uniform(.95, 1.2), l2, l2*.30, tuple(v*k for v in ((180, 150, 52) if yl else (74, 116, 52))), r, .5, 1)
        T3.draw_leaf(rgb, al, q, b, L*.30, L*.09, tuple(v*k0 for v in (74, 116, 52)), r, .5, 1)
    if seed % 4 != 1:
        for c in range(1+(seed % 4 == 2)):
            q = P[int(r.integers(7, 13))]+r.normal(0, S*.07, 2)
            for u in range(34): e = q+r.normal(0, S*.026, 2); R0 = int(r.uniform(9, 13)); k = r.uniform(.75, 1.15); cv2.circle(rgb, tuple(int(v) for v in e), R0, tuple(float(v*k) for v in (196, 44, 18)), -1, cv2.LINE_AA); cv2.circle(rgb, (int(e[0]-3), int(e[1]+4)), 3, (236, 130, 92), -1, cv2.LINE_AA); cv2.circle(al, tuple(int(v) for v in e), R0, 255, -1, cv2.LINE_AA)
    return rgb[::-1], al[::-1]


def rowan(seed=41, H=7.5):
    """Рябина: несколько тонких стволов от земли, раскидистая крона почти до низа."""
    G = list(willow(seed, H)); r = G[0]; P = G[1]; k = r.choice(np.flatnonzero((G[3] < .03) & (P[:, 1] > .9)), 1650); pos = P[k]+r.normal(0, .10, (1650, 3)); out = pos-[0, H*.45, 0]; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]; dr = out*.9+r.normal(0, .55, (1650, 3))+[0, .1, 0]; dr /= np.linalg.norm(dr, axis=1)[:, None]; G[4:8] = pos, dr, .80*r.uniform(.75, 1.2, 1650), r.uniform(.25, .7, 1650); return tuple(G)


def leafy(nm):
    """Липа, берёза, тополь, куст: тот же рост ветвей, что в v3, но берёза выше, с голым стволом внизу и свисающими прядями, как в панорамах."""
    s = dict(T3.SPEC[nm]); H = s['H']
    if nm == 'birch': s.update(H=18, y0=4.4, prof=lambda t: 3.9*max(0, math.sin(math.pi*min(1, (t*.92+.06))**.80))**.62*(1+.16*math.sin(t*15+1)), n=1350, hole=.14, size=.82, nc=3000, trop=(0, .40, 0), inf=2.9, kill=.72); H = 18
    if nm in ('linden', 'poplar'): s.update(size=s['size']*.80, nc=4600)
    r = np.random.default_rng(s['seed']); att = crown(r, s['n'], s['y0'], H, s['prof'], hole=s.get('hole', 0)); m = int(H*s['lead']/s['step']); tr = [np.array([.12*math.sin(i*.17+s['seed'])*min(1, i/8), i*s['step'], .12*math.cos(i*.13)*min(1, i/8)-.12*min(1, i/8)]) for i in range(m)]; tr = tr[:3] if nm == 'shrub' else tr
    P, par = colonize(r, att, tr, s['step'], s['inf'], s['kill'], s['trop']); R, _ = radii(par, s['tip']); thin = np.flatnonzero((R < s['tip']*3.2) & (P[:, 1] > s['y0']*.8)); T = P-P[par]; T[0] = (0, 1, 0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
    k = r.choice(thin, s['nc'], replace=len(thin) < s['nc']); R = R*(1+.55*np.clip((R-s['tip']*4)/(s['tip']*12), 0, 1)) if nm == 'birch' else R; pos = P[k]+r.normal(0, .06, (len(k), 3)); dr = T[k]*.75+r.normal(0, .62, (len(k), 3))+np.array([0, .12, 0]); out = pos.copy(); out[:, 1] = (out[:, 1]-H*.5)*.5; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]; dr += .55*out; sz = s['size']*(.72+.5*r.random(len(k))); dp = s['droop']*(.5+r.random(len(k)))
    if nm == 'birch': g = r.random(len(k)) < .50*np.clip((H*.97-pos[:, 1])/5, .1, 1); m_ = int(g.sum()); q_ = r.random(m_)**2.1*1.9; pos[g] += (out[g]*[.10, 0, .10]+[0, -1., 0])*q_[:, None]; dr[g] = np.array([0, -1., 0])+out[g]*[.34, 0, .34]+r.normal(0, .24, (m_, 3)); sz[g] *= 1.10*(.7+.6*r.random(m_)); dp[~g] *= .7; dp[g] = 0
    dr /= np.linalg.norm(dr, axis=1)[:, None]; wd = np.percentile(np.hypot(P[:, 0], P[:, 2]), 97); return r, P, par, R, pos, dr, sz, dp, np.array([0, (s['y0']+H)/2, 0]), np.array([wd, (H-s['y0'])/2, wd])


def pine(seed=17, H=18.):
    r = np.random.default_rng(seed); n0 = 48; yy = np.linspace(0, H*.97, n0); bend = lambda y: np.array([.22*math.sin(y*.19+.6)*min(1, y/5), y, .18*math.sin(y*.23+2)*min(1, y/5)]); P = [bend(y) for y in yy]; par = [-1]+list(range(n0-1)); R = list(.185*(1-yy/H)**.75+.02); pos, dr, sz, dp = [], [], [], []
    def branch(y, a, L, el, bare=False):
        """Ветка: идёт полого, конец загибается вверх, на концах подушки хвои."""
        q = int(np.clip(y/(H*.97)*(n0-1), 0, n0-1)); b = P[q].copy(); d = np.array([math.cos(a)*math.cos(el), math.sin(el), math.sin(a)*math.cos(el)]); m = max(3, int(L/.4)); prev = q; pts = [b]; w1 = r.normal(0, .25)
        for u in range(1, m+1):
            w = u/m; a2 = a+w1*w; d = np.array([math.cos(a2)*math.cos(el), math.sin(el)+.55*w*w, math.sin(a2)*math.cos(el)]); d /= np.linalg.norm(d); pts.append(pts[-1]+d*L/m+r.normal(0, .02, 3)); P.append(pts[-1]); par.append(prev); prev = len(P)-1; R.append(max(.007, .05*(L/3)*(1-w*.85)))
        if bare: return
        tips = [(pts[-1], d, 1.)]
        for u in range(int(m*.38), m):                                                   # боковые побеги второго порядка
            for sd in (-1, 1):
                if r.random() < .72: a3 = a+sd*(.6+.5*r.random()); L2 = L*(.42-.22*u/m)*(.7+.5*r.random()); d2 = np.array([math.cos(a3), .35+.3*r.random(), math.sin(a3)]); d2 /= np.linalg.norm(d2); e = pts[u]+d2*L2; P.append(e); par.append(prev-m+u); R.append(.008); tips.append((e, d2, .9)); tips.append(((pts[u]+e)/2, d2, .7))
        for e, d2, k in tips:
            for _ in range(int(13*k)): f = d2*.55+np.array([0, .45, 0])+r.normal(0, .55, 3); pos.append(e+r.normal(0, .13, 3)); dr.append(f/np.linalg.norm(f)); sz.append(.50*(.7+.6*r.random())); dp.append(.05)
    for y in np.arange(H*.22, H*.46, 1.1): branch(y, r.uniform(0, 6.28), r.uniform(.5, 1.5), r.uniform(-.35, 0.), True)      # сухие сучья
    y, a0 = H*.44, 0.
    while y < H*.96:
        t = (y/H-.44)/.52; Lb = 3.2*(math.sin(math.pi*min(1, .22+.70*t))**.8)*(.75+.5*r.random()); a0 += 1.3
        for i in range(int(r.integers(2, 5))): branch(y+r.normal(0, .2), a0+i*2*math.pi/3.3+r.normal(0, .35), Lb*(.6+.6*r.random()), -.12+.85*t+r.normal(0, .1))
        y += .82-.25*t
    for i in range(22): f = np.array([0, .8, 0])+r.normal(0, .5, 3); pos.append(P[n0-1]+r.normal(0, .18, 3)); dr.append(f/np.linalg.norm(f)); sz.append(.6); dp.append(0.)
    return r, np.array(P), np.array(par), np.array(R), np.array(pos), np.array(dr), np.array(sz), np.array(dp), np.array([0, H*.72, 0]), np.array([2.8, H*.30, 2.8])


def willow(seed=31, H=7.):
    """Ива куртиной: несколько стволов от земли, крона шаром."""
    r = np.random.default_rng(seed); prof = lambda t: 3.1*max(0, math.sin(math.pi*min(1, t*.86+.12)))**.55; att = crown(r, 1900, .7, H, prof, hole=.1); tr = [np.array([0, 0, 0.]), np.array([0, .15, 0.])]; P = list(tr); par = [-1, 0]
    for a in np.linspace(0, 2*math.pi, 6)[:-1]+r.uniform(0, 1): 
        prev = 1
        for u in range(1, 9): w = u/8; P.append(np.array([math.cos(a)*1.5*w**1.1, .15+2.6*w, math.sin(a)*1.5*w**1.1])+r.normal(0, .04, 3)); par.append(prev); prev = len(P)-1
    P0, par0 = np.array(P), par
    Q, pa = [p for p in P0], list(par0); att = att.copy()
    from scipy.spatial import cKDTree
    for _ in range(160):
        if not len(att): break
        T = cKDTree(np.array(Q)); d, i = T.query(att, distance_upper_bound=1.8); ok = np.isfinite(d)
        if not ok.any(): break
        X = np.array(Q); v = att[ok]-X[i[ok]]; v /= np.linalg.norm(v, axis=1)[:, None]; acc = np.zeros_like(X); np.add.at(acc, i[ok], v); g = np.unique(i[ok]); D = acc[g]; D /= np.maximum(np.linalg.norm(D, axis=1), 1e-6)[:, None]; D += np.array([0, .1, 0])+r.normal(0, .14, D.shape); D /= np.linalg.norm(D, axis=1)[:, None]; N = X[g]+D*.24; dd, _ = T.query(N); keep = dd > .13
        if not keep.any(): break
        for p, k in zip(N[keep], g[keep]): Q.append(p); pa.append(int(k))
        dn, _ = cKDTree(np.array(Q)).query(att, distance_upper_bound=.46); att = att[~np.isfinite(dn)]
    P, par = np.array(Q), np.array(pa); R, _ = radii(par, .0070); th = np.flatnonzero((R < .024) & (P[:, 1] > .6)); D = P-P[par]; D[0] = (0, 1, 0); D /= np.maximum(np.linalg.norm(D, axis=1), 1e-9)[:, None]; k = r.choice(th, 2300, replace=len(th) < 2300); pos = P[k]+r.normal(0, .05, (len(k), 3)); dr = D[k]*.8+r.normal(0, .5, (len(k), 3))+np.array([0, .15, 0]); dr /= np.linalg.norm(dr, axis=1)[:, None]
    return r, P, par, R, pos, dr, .72*(.7+.5*r.random(len(k))), .35*(.5+r.random(len(k))), np.array([0, H*.5, 0]), np.array([3., H*.55, 3.])


def twig_weed(seed, S=1536):
    """Пучок бурьяна: длинные травинки от земли, сухие стебли с метёлками, снизу гуще."""
    r = np.random.default_rng(seed+90); rgb = np.zeros((S, S, 3), 'f4'); al = np.zeros((S, S), 'u1'); G_ = ((92, 118, 46), (108, 130, 58), (128, 140, 66), (84, 106, 44), (150, 146, 82)); D_ = ((176, 158, 104), (158, 138, 92), (142, 120, 84))
    def blade(x, L, a, w, c, bend, n=9):
        p = np.array([x, 6.]); q = [p]
        for i in range(n): p = p+np.array([math.sin(a), math.cos(a)])*L/n; a += bend/n*(.3+1.5*i/n); q.append(p)
        q = np.array(q); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; k = w*(1-(np.arange(n+1)/n)**1.8)[:, None]+1.2; s = np.column_stack([d[:, 1], -d[:, 0]])*k; poly = np.round(np.vstack([q+s, (q-s)[::-1]])*16).astype(np.int32)[:, None]; cv2.fillPoly(al, [poly], 255, cv2.LINE_AA, 4); cv2.fillPoly(rgb, [poly], tuple(float(v) for v in c), cv2.LINE_AA, 4); line(rgb, q[0], q[n//2], tuple(float(v)*1.12 for v in c), 3); return q
    for i in range(74):
        t = i/74; k = r.uniform(.72, 1.18); c = np.array(G_[int(r.integers(5))])*k*(.72+.38*t); x = S/2+r.normal(0, S*.15); blade(x, S*r.uniform(.42, .86)*(1-.25*(1-t)), (x-S/2)/S*1.3+r.normal(0, .13), r.uniform(5.5, 10), c, r.normal(0, .8)+(x-S/2)/S*1.6)
    for i in range(64):                                                                       # широкие листья лопуха и крапивы в нижней половине
        x, y = S/2+r.normal(0, S*.17), S*(.05+.52*r.beta(1.3, 1.9)); c = np.array(G_[int(r.integers(4))])*r.uniform(.55, 1.05)*(.7+.5*y/S/.57); an = float(r.uniform(-65, 65)+(90 if r.random() < .25 else 0)); a_, b_ = int(r.uniform(38, 82)), int(r.uniform(17, 38)); o = (int(x), int(y)); cv2.ellipse(al, o, (a_, b_), an, 0, 360, 255, -1, cv2.LINE_AA); cv2.ellipse(rgb, o, (a_+2, b_+2), an, 0, 360, tuple(float(v) for v in c), -1, cv2.LINE_AA); d = np.array((math.cos(math.radians(an)), math.sin(math.radians(an)))); line(rgb, np.array(o)-d*a_*.9, np.array(o)+d*a_*.9, tuple(float(v)*1.25 for v in c), 3)
    for i in range(3):
        x = S/2+r.normal(0, S*.15); c = np.array(D_[int(r.integers(3))])*r.uniform(.85, 1.1); q = blade(x, S*r.uniform(.70, .93), (x-S/2)/S*.8+r.normal(0, .10), 4.2, c, r.normal(0, .35)); m = int(r.integers(16, 26)); L = S*r.uniform(.10, .17); e = q[-1]; d = (q[-1]-q[-3])/np.linalg.norm(q[-1]-q[-3]); s = np.array([d[1], -d[0]])
        for j in range(m):
            u = j/m; o = e-d*L*(1-u)+s*r.normal(0, S*.011*(1.25-u)); o = tuple(int(v) for v in o); ax, an, f = (7, int(r.uniform(12, 20))), float(r.uniform(-25, 25)), r.uniform(.78, 1.12); cv2.ellipse(al, o, ax, an, 0, 360, 255, -1, cv2.LINE_AA); cv2.ellipse(rgb, o, (ax[0]+2, ax[1]+2), an, 0, 360, tuple(float(v)*f for v in c), -1, cv2.LINE_AA)
    return rgb[::-1], al[::-1]


def weed(seed=51):
    """Бурьян: куртина высокой травы метр высотой и два шириной, пучки стоят, края ниже."""
    r = np.random.default_rng(seed); n = 150; a = r.uniform(0, 2*np.pi, n); q = np.sqrt(r.random(n))*.60; pos = np.column_stack([q*np.cos(a), np.full(n, -.03), q*np.sin(a)]); dr = np.column_stack([r.normal(0, .10, n)+.16*q*np.cos(a), np.ones(n), r.normal(0, .10, n)+.16*q*np.sin(a)]); dr /= np.linalg.norm(dr, axis=1)[:, None]
    P = np.array([(0, 0, 0), (.01, .2, 0), (.02, .45, .01)], float); return r, P, np.array([-1, 0, 1]), np.array([.004, .003, .002]), pos, dr, (1.16-.5*q)*r.uniform(.62, 1.1, n), np.zeros(n), np.array([0, -2.6, 0]), np.array([1., 1., 1.])


def write(nm, G, H, leaf, bark, ar, lods=((1, 1, 0), (.40, 1.45, .02), (.13, 2.3, .04)), top=None):
    r, P, par, R, pos, dr, sz, dp, cen, rad = G; R = R*(1+.75*R/R.max()) if nm == 'birch' else R; C = chains(par, R); top = top or max(P[:, 1].max(), pos[:, 1].max()+.3)
    for lod, (fr, gs, rm) in enumerate(lods):
        V, N, U, I = tubes(P, R, C, rm*(.25 if nm == 'shrub' else .6 if nm == 'birch' else 1), .4); n = max(60, int(len(pos)*fr)); k = r.permutation(len(pos))[:n]; LV, LN, LU, LI = cards(r, pos[k], dr[k], sz[k]*gs, dp[k], cen, rad, ar)
        for part, (v, nn, u, i) in (('b', (V, N, U, I)), ('l', (LV, LN, LU, LI))): open(f'{OUT}/{nm}{lod}_{part}.bin', 'wb').write(struct.pack('<II', len(v), i.size)+v.astype('<f4').tobytes()+nn.astype('<f4').tobytes()+u.astype('<f4').tobytes()+i.astype('<u4').tobytes())
        print(nm, lod, 'ветки', len(I), 'хвоя' if nm == 'pine' else 'листва', len(LI), 'верх %.1f' % top, 'ширина %.1f' % (2*np.percentile(np.hypot(LV[:, 0], LV[:, 2]), 98)), flush=True)
    d = dict(name=nm, leaf=leaf, bark=bark, h=float(top), cy=float(cen[1]/top), rx=float(rad[0]/top), ry=float(rad[1]/top), H=H); json.dump(d, open(f'{OUT}/{nm}.json', 'w')); return d


if __name__ == '__main__':
    old = T3.twig; T3.OUT, T3.TEX = OUT, TEX; T3.twig = lambda k, s: twig_pine(s) if k == 'pine' else twig_willow(s) if k == 'willow' else twig_rowan(s) if k == 'rowan' else twig_weed(s) if k == 'weed' else twig_birch(s) if k == 'birch' else twig_fine(k, s) if k in FINE else old(k, s); ONLY = sys.argv[3:]; [T3.atlas(k) for k in ('pine', 'willow', 'rowan', 'weed', *FINE) if not ONLY or k in ONLY]
    A = [write(n, leafy(n), 18. if n == 'birch' else float(T3.SPEC[n]['H']), 'tw_'+T3.SPEC[n]['tex'], T3.SPEC[n]['bark'], 1. if n == 'birch' else 1.) for n in ('linden', 'birch', 'poplar', 'shrub') if not ONLY or n in ONLY]+([write('pine', pine(), 18., 'tw_pine', 'barkp', .95)] if not ONLY or 'pine' in ONLY else [])+([write('willow', willow(), 7., 'tw_willow', 'barko', .9)] if not ONLY or 'willow' in ONLY else [])+([write('rowan', rowan(), 7.5, 'tw_rowan', 'barko', 1.)] if not ONLY or 'rowan' in ONLY else [])+([write('weed', weed(), 1., 'tw_weed', 'barko', .72, ((1, 1, 0), (.5, 1.25, 0), (.2, 1.6, 0)), 1.)] if not ONLY or 'weed' in ONLY else [])
    I = {q['name']: q for q in json.load(open(OUT+'/index.json'))}; I.update({q['name']: q for q in A}); json.dump([I[n] for n in ('linden', 'birch', 'spruce', 'shrub', 'poplar', 'pine', 'willow', 'rowan', 'weed') if n in I], open(OUT+'/index.json', 'w')); print(list(I))
