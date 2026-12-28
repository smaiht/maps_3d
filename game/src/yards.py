"""Зелень и дворы: деревья по высоте крон со спутника, сады, заборы по улицам и границам участков, столбы с проводами, пути, мост.
  python yards.py ustyug.json DIR dtm.npz   -> trees.npy (x y z высота поворот вид) и yards.pkl"""
import json, math, os, pickle, sys, time, zlib
import numpy as np, shapely, cv2
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box, MultiPoint
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src')]
import build_city as bc, roads as RD
from relief import Grid, X0, Y0, NX, NY, kerbed
from dem import raster
t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True); osm, d, dtm = sys.argv[1:4]; r = np.random.default_rng(11); N = pickle.load(open(d+'/net.pkl', 'rb')); G = Grid(np.load(d+'/relief.npy', mmap_mode='r')); M = np.load(dtm); W, X, B = N['W'], N['X'], N['B']; els = json.load(open(osm))['elements']; H_ = {h: v['info'] for h, v in pickle.load(open(d+'/houses.pkl', 'rb')).items()}
drive = lambda w: w['drive'] and not w['bridge'] and not w['tunnel']; U = lambda L, g=.05: shapely.union_all(np.array(L, object), grid_size=g) if len(L) else Polygon()
blds = U([b['g'] for b in B]); roads = U([LineString(X[w['i']]).buffer(w['w']/2, quad_segs=2) for w in W if not w['tunnel']]); walk_ = U([LineString(X[w['i']]).buffer(w['w']/2, quad_segs=2) for w in W if w['id'] < 0]); roads0 = U([LineString(X[w['i']]).buffer(w['w']/2, quad_segs=2) for w in W if not w['tunnel'] and w['id'] >= 0]); water = unary_union([N['river'], *[g for _, g, _ in N['lakes']]]); hole = N['hole']; railz = U([LineString(c[:, :2]).buffer(4) for c in N['rail']])
# ---------------- запретная зона для стволов, сетка 1 м
ban = raster(blds.buffer(2.2), X0, Y0, 1., (NY+1, NX+1)) | raster(roads0.buffer(1.3), X0, Y0, 1., (NY+1, NX+1)) | raster(walk_.buffer(.35), X0, Y0, 1., (NY+1, NX+1)) | raster(unary_union([water.buffer(1.5), railz]), X0, Y0, 1., (NY+1, NX+1)) | raster(hole.buffer(2), X0, Y0, 1., (NY+1, NX+1)); rev_ = unary_union([Polygon(np.concatenate([v_['E']-v_['n']*.3, (v_['E']+v_['n']*(26 if v_['kind'] == 'net' else 34))[::-1]])).buffer(0) for v_ in N['REV']['strips']]) if N.get('REV') else Polygon(); rev_ = unary_union([rev_, *[LineString(q['E']).buffer(q['half']+(q['top']-54.5)*q['slope']+2) for q in N.get('LV', [])]]); ban |= raster(rev_, X0, Y0, 1., (NY+1, NX+1)); ok = lambda P: ~ban[np.clip(np.round(P[:, 1]-Y0).astype(int), 0, NY), np.clip(np.round(P[:, 0]-X0).astype(int), 0, NX)]
st, zx, zy = 4., float(M['x0']), float(M['y0']); can = np.where(M['S'] > 45, M['S']-M['Z'], 0); can = cv2.GaussianBlur(can.astype('f4'), (0, 0), .7); hs = lambda P: can[np.clip(np.round((P[:, 1]-zy)/st).astype(int), 0, can.shape[0]-1), np.clip(np.round((P[:, 0]-zx)/st).astype(int), 0, can.shape[1]-1)]
g2 = os.path.join(os.path.dirname(dtm), 'g2.npz'); FINE = os.path.exists(g2)
if FINE:                                                                                 # кроны по съёмке 2 м
    q = np.load(g2); gx0, gy0 = float(q['x0']), float(q['y0']); c2 = np.where(q['w'] > 0, q['S']-q['Z'], 0).astype('f4'); w2 = q['w'] > .02; c3 = cv2.dilate(c2, np.ones((3, 3), 'u1')); at = lambda A, P: A[np.clip(np.round((P[:, 1]-gy0)/2).astype(int), 0, A.shape[0]-1), np.clip(np.round((P[:, 0]-gx0)/2).astype(int), 0, A.shape[1]-1)]; hs4 = hs; hs = lambda P: np.where(at(w2, P), at(c2, P), hs4(P)); cov = lambda P: at(w2, P); crown = lambda P: at(c3, P); GT = np.load(g2[:-4]+'_trees.npy')
else: cov = lambda P: np.zeros(len(P), bool); crown = lambda P: np.zeros(len(P))
def real(P, thr, p0):
    """Есть ли на этом месте крона на съёмке; где съёмки нет или крона мала для неё, вероятность p0."""
    return ~cov(P) | (crown(P) > thr) | (r.random(len(P)) < p0)
def tall(P, h): c = crown(P); return np.where(cov(P) & (c > 1.6), np.clip(c*1.3+1.5+r.uniform(-1, 1.5, len(P)), 3.5, 24), h)
def grid(b, s): x, y = np.meshgrid(np.arange(b[0], b[2], s), np.arange(b[1], b[3], s)); P = np.column_stack([x.ravel(), y.ravel()]); return P+r.uniform(-.42, .42, P.shape)*s
def inside(g, P): shapely.prepare(g); return shapely.contains_xy(g, P[:, 0], P[:, 1])
T = []                                                                                   # x, y, высота, вид: 0 липа 1 берёза 2 ель 3 куст 4 тополь 5 сосна 6 ива
wood = U([bc.area_of(e).buffer(0) for e in els if e['type'] != 'node' and (e.get('tags', {}).get('natural') in ('wood', 'scrub') or e.get('tags', {}).get('landuse') in ('forest', 'cemetery')) and bc.area_of(e) is not None])
P = grid((X0, Y0, X0+NX, Y0+NY), 6.2); h = hs(P); wm = np.asarray(M['wd'])[np.clip(np.round((P[:, 1]-zy)/st).astype(int), 0, can.shape[0]-1), np.clip(np.round((P[:, 0]-zx)/st).astype(int), 0, can.shape[1]-1)]; k = ok(P) & (h > 2.6) & wm; Q, hq = P[k], h[k]; zq = G(Q[:, 0], Q[:, 1]); u = r.random(len(Q)); patch_ = cv2.GaussianBlur(r.standard_normal((128, 128)).astype('f4'), (0, 0), 3); pn = patch_[((Q[:, 1]-Y0)/52).astype(int) % 128, ((Q[:, 0]-X0)/52).astype(int) % 128]/patch_.std(); con = (zq > 64)*.62+(zq <= 58)*.05+((zq > 58) & (zq <= 64))*.25; sp = np.where(u < np.clip(con+pn*.25, 0, .95), 2, np.where(r.random(len(Q)) < .72, 1, np.where(r.random(len(Q)) < .5, 0, 4))); sp = np.where((sp == 2) & (r.random(len(Q)) < np.where(zq > 64, .68, .25)), 5, np.where((sp != 2) & (zq < 55.5) & (hq < 7) & (r.random(len(Q)) < .55), 6, sp)); T.append(np.column_stack([Q, np.clip(hq*1.12+r.uniform(-1.5, 2.2, len(Q)), 3, 24), sp])); say('лес по высоте крон', len(Q))
P = grid((X0, Y0, X0+NX, Y0+NY), 7.5); h = hs(P); k = ok(P) & (h < 2.6) & inside(wood, P) & (r.random(len(P)) < .22); Q = P[k]; T.append(np.column_stack([Q, r.uniform(1.6, 4.5, len(Q)), np.where(r.random(len(Q)) < .7, np.where((G(Q[:, 0], Q[:, 1]) < 56) & (r.random(len(Q)) < .6), 6, 3), 1)])); say('подлесок', len(Q))
town = ~np.asarray(M['wd']); P = grid((X0, Y0, X0+NX, Y0+NY), 6.5); h = hs(P); wm = ~town[np.clip(np.round((P[:, 1]-zy)/st).astype(int), 0, can.shape[0]-1), np.clip(np.round((P[:, 0]-zx)/st).astype(int), 0, can.shape[1]-1)]; bb = blds.buffer(4.5); k = ok(P) & (h > 1.9) & ~wm & ~cov(P); k[k] &= ~inside(bb, P[k]); Q = P[k]; T.append(np.column_stack([Q, np.clip(h[k]*1.5+r.uniform(2, 5, len(Q)), 4, 19), np.where(r.random(len(Q)) < .5, 1, np.where(r.random(len(Q)) < .7, 0, 4))])); say('деревья в городе по спутнику', len(Q))
if FINE:
    Q = GT[:, :2].astype(float); k = ok(Q) & ~at(cv2.remap(np.asarray(M['wd']).astype('u1'), ((np.arange(c2.shape[1])*2+gx0-zx)/st).astype('f4')[None].repeat(c2.shape[0], 0), ((np.arange(c2.shape[0])*2+gy0-zy)/st).astype('f4')[:, None].repeat(c2.shape[1], 1), 0) > 0, Q); Q, h = Q[k], GT[k, 2]; big_ = np.clip(h*1.3+1.5+r.uniform(-.8, 1.2, len(Q)), 2, 24); T.append(np.column_stack([Q, np.where(h < 2.3, r.uniform(1.8, 4.5, len(Q)), big_), np.where(h < 2.3, 3, np.where((G(Q[:, 0], Q[:, 1]) > 66) & (h > 6) & (r.random(len(Q)) < .16), 5, np.where(r.random(len(Q)) < .6, 1, np.where(r.random(len(Q)) < .7, 0, 4))))])); say('деревья по отдельным кронам', len(Q))
for e in els:                                                                             # парки и аллеи
    t = e.get('tags', {})
    if t.get('leisure') == 'park' and e['type'] != 'node':
        g = bc.area_of(e)
        if g is None or g.is_empty: continue
        P = grid(g.bounds, 9.5); P = P[inside(g, P)]; P = P[ok(P) & (r.random(len(P)) < .75) & real(P, 1.2, .12)]; T.append(np.column_stack([P, tall(P, r.uniform(9, 16, len(P))), np.where(r.random(len(P)) < .6, 0, 1)]))
    if t.get('natural') == 'tree_row': c = shapely.get_coordinates(shapely.segmentize(LineString(bc.line_of(e['geometry'])), 7)); T.append(np.column_stack([c, r.uniform(9, 14, len(c)), np.full(len(c), 1)]))
    if t.get('natural') == 'tree' and e['type'] == 'node': T.append(np.array([[*bc.xy(e['lat'], e['lon']), 11, 0]]))
priv = [b for b in B if H_.get(b['id'], {}).get('kind') == 'house']; C = np.array([b['g'].centroid.coords[0] for b in priv]); rad = np.sqrt([b['g'].area for b in priv]); L = []
for m in range(9): a = r.uniform(0, 6.283, len(C)); q = rad*.7+r.uniform(2.5, 9+m*1.6, len(C)); L.append(np.column_stack([C+np.column_stack([np.cos(a), np.sin(a)])*q[:, None], np.where(m < 4, r.uniform(1.4, 3.6, len(C)), r.uniform(4.5, 12.5, len(C))), np.where(m < 4, 3, np.where(r.random(len(C)) < .55, 1, np.where(r.random(len(C)) < .8, 0, 4)))])[r.random(len(C)) < (.85, .7, .6, .45, .55, .42, .32, .22, .15)[m]])
Q = np.concatenate(L); Q = Q[ok(Q[:, :2])]; k = (Q[:, 3] == 3) | real(Q, .9, .22); Q = Q[k]; m = Q[:, 3] != 3; Q[m, 2] = tall(Q[m], np.minimum(Q[m, 2], 7.5)); T.append(Q); say('сады', len(Q))
big = [b for b in B if H_.get(b['id'], {}).get('kind') in ('block', 'town') and not hole.intersects(b['g'])]
for b in big:
    c = shapely.get_coordinates(shapely.segmentize(b['g'].buffer(6.5+r.uniform(0, 3)).exterior, 9)); c = c+r.uniform(-1.5, 1.5, c.shape); c = c[ok(c) & (r.random(len(c)) < .48)]; c = c[real(c, .9, .3)] if len(c) else c; T.append(np.column_stack([c, np.where(r.random(len(c)) < .35, r.uniform(1.5, 3, len(c)), tall(c, r.uniform(5, 8, len(c)))), np.zeros(len(c))])); T[-1][:, 3] = np.where(T[-1][:, 2] < 3.1, 3, np.where(r.random(len(c)) < .5, 1, 0))
for w in W:                                                                               # ряды вдоль улиц
    if not drive(w) or w['k'] not in ('residential', 'tertiary', 'secondary', 'living_street') or w['id'] % 5 == 0 and w['name'] not in RD.MAIN and w['name'] not in RD.ROWS or 'абереж' in w['name'] and w['s'] == 'asphalt': continue
    l = LineString(X[w['i']]).simplify(.3); mn = RD.MAIN.get(w['name'], (0, .32 if w['s'] == 'asphalt' else .12))[1]*(1 if np.hypot(w['p'][:, 0].mean()+100, w['p'][:, 1].mean()-100) < 1700 else .5); mn = RD.ROWS.get(w['name'], mn)
    for sd in (-1, 1):
        o = l.offset_curve(sd*(w['w']/2+max(3.2, RD.SHOULDER.get(w['name'], 0)+.9)))
        if o.is_empty or o.length < 20: continue
        c = shapely.get_coordinates(shapely.segmentize(o, 6.5)); m = np.convolve(np.pad((crown(c) > .9).astype(float), 4, 'edge'), np.ones(9)/9, 'valid'); u = np.sin(np.arange(len(c))*.35+w['id'] % 97)+r.normal(0, .6, len(c)); p_ = np.where(cov(c), np.clip(m*2.1, mn*np.clip(.8+.5*np.sin(np.arange(len(c))*.13+w['id'] % 31), .35, 1), .92), u > .45); cr = crown(c); c = c+r.uniform(-.7, .7, c.shape)*(.6 if w['name'] in RD.MAIN else 1.); k = (r.random(len(c)) < p_) & (ok(c) if len(c) else False); c, cr = c[k], cr[k]; bir = r.random() < .72
        if len(c): T.append(np.column_stack([c, np.where(cov(c), np.clip(12.5+r.uniform(0, 6., len(c))+np.clip(cr, 0, 6)*.5, 8, 21), r.uniform(8, 16, len(c))), np.where(r.random(len(c)) < (.88 if bir else .25), 1, np.where(r.random(len(c)) < .85, 0, 4))])); q = T[-1]; ro = r.random(len(q)) < (.16 if w['k'] == 'residential' else .06); q[ro, 3] = 7; q[ro, 2] = r.uniform(4.2, 7.6, ro.sum())
P = grid((X0, Y0, X0+NX, Y0+NY), 5.); rb = N['river'].buffer(60).difference(N['river'].buffer(3)); P = P[inside(rb, P)]; P = P[ok(P)]; gx = np.hypot(G(P[:, 0]+3, P[:, 1])-G(P[:, 0]-3, P[:, 1]), G(P[:, 0], P[:, 1]+3)-G(P[:, 0], P[:, 1]-3))/6; P = P[(gx > .12) & (r.random(len(P)) < .22)]; T.append(np.column_stack([P, r.uniform(.8, 2.4, len(P)), np.where(r.random(len(P)) < .45, 6, 3)])); say('кусты на береговом откосе', len(P))
def plants():
    """Посадки, которые видно в панорамах: ряды круглых ив, молодые сосны, рябины (data/plants.json): точки или ломаная с шагом."""
    f = os.path.join(HERE, '..', 'data', 'plants.json')
    if not os.path.exists(f): return
    for q in json.load(open(f)):
        c = np.array(q['p'], float)
        if q.get('step'): c = shapely.get_coordinates(shapely.segmentize(LineString(c), q['step']))
        T.append(np.column_stack([c, r.uniform(*q['h'], len(c)), np.full(len(c), dict(linden=0, birch=1, spruce=2, shrub=3, poplar=4, pine=5, willow=6, rowan=7)[q['kind']])])); KEEP.append(c)
KEEP = []
def greenery():
    """Недостающие кроны: снимок высот теряет одиночные и дворовые деревья, густота взята на глаз по виду сверху (data/green.json)."""
    f = os.path.join(HERE, '..', 'data', 'green.json')
    if not os.path.exists(f): return
    J = json.load(open(f)); tg = np.full((NY//4+2, NX//4+2), np.nan, 'f4'); ws = np.zeros(tg.shape, 'f4'); gx, gy = X0+np.arange(tg.shape[1])*4., Y0+np.arange(tg.shape[0])*4.
    for k, v in J.items():
        if k == '_': continue
        R = np.array([[dict(a=4, b=8).get(c, 0) if c in 'ab' else int(c) for c in q] for q in v['rows']], 'f4')/10; R2 = np.array([[1. if c in 'ab' else 0. for c in q] for q in v['rows']], 'f4'); s_ = v.get('k', 1.372); u, w_ = ((gx-v['cx'])*s_+930-340)/60-.5, ((v['cy']-gy)*s_+395)/60-.5; ix, iy = np.flatnonzero((u > -.5) & (u < R.shape[1]-.5)), np.flatnonzero((w_ > -.5) & (w_ < R.shape[0]-.5))
        if not len(ix) or not len(iy): continue
        V = cv2.remap(R, np.tile(u[ix].astype('f4'), (len(iy), 1)), np.tile(w_[iy].astype('f4')[:, None], (1, len(ix))), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ws[np.ix_(iy, ix)] = np.maximum(ws[np.ix_(iy, ix)], cv2.remap(R2, np.tile(u[ix].astype('f4'), (len(iy), 1)), np.tile(w_[iy].astype('f4')[:, None], (1, len(ix))), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); q = tg[np.ix_(iy, ix)]; tg[np.ix_(iy, ix)] = np.where(np.isnan(q), V, (q+V)/2)
    A = np.concatenate(T); have = np.zeros(tg.shape, 'f4'); big = A[A[:, 2] > 3.2]; ij = np.column_stack([(big[:, 0]-X0)/4, (big[:, 1]-Y0)/4])
    H = np.zeros((tg.shape[0]*2, tg.shape[1]*2), 'u1'); [cv2.circle(H, (int(a*2), int(b*2)), max(1, int(round(h_*.23/2))), 1, -1) for (a, b), h_ in zip(ij, big[:, 2]) if 0 <= a < tg.shape[1] and 0 <= b < tg.shape[0]]; cvr = cv2.GaussianBlur(H.astype('f4'), (0, 0), 7)
    fr_ = cv2.GaussianBlur((~ban[::2, ::2]).astype('f4'), (0, 0), 7); P = grid((X0, Y0, X0+NX, Y0+NY), 4.6); i, j = np.clip(((P[:, 1]-Y0)/4).round().astype(int), 0, tg.shape[0]-1), np.clip(((P[:, 0]-X0)/4).round().astype(int), 0, tg.shape[1]-1); t_, wl = tg[i, j], ws[i, j]; k = ~np.isnan(t_); k[k] &= ok(P[k]); P, t_, wl = P[k], t_[k], wl[k]; i, j = np.clip(((P[:, 1]-Y0)/2).round().astype(int), 0, fr_.shape[0]-1), np.clip(((P[:, 0]-X0)/2).round().astype(int), 0, fr_.shape[1]-1)
    ns = cv2.GaussianBlur(r.standard_normal(H.shape).astype('f4'), (0, 0), 4); ns /= ns.std(); p_ = np.clip((t_*1.12-cvr[i, j])/np.maximum(fr_[i, j], .25), 0, 1)*np.clip(1+.45*ns[i, j], .1, 2)*(H[np.clip(i, 0, H.shape[0]-1), np.clip(j, 0, H.shape[1]-1)] == 0); k = r.random(len(P)) < p_; P, t_, wl = P[k], t_[k], wl[k] > .5; n = len(P); u = r.random(n); tall_ = (u < np.clip((t_-.25)*1.7, .10, .95)) & ~wl; h_ = np.where(tall_, r.uniform(10.5, 17.5, n), r.uniform(4., 8.5, n)); sp = np.where(tall_, np.where(r.random(n) < .68, 1, np.where(r.random(n) < .75, 0, 4)), np.where(r.random(n) < .3, 3, np.where(r.random(n) < .55, 0, 1))); sp = np.where(wl, 6, sp); h_ = np.where(sp == 6, r.uniform(2.6, 6., n), np.where(sp == 3, r.uniform(2.2, 4.4, n), h_)); T.append(np.column_stack([P, h_, sp])); say('деревья по густоте на глаз', n)
greenery()
A = np.concatenate(T); A = A[(A[:, 0] > X0) & (A[:, 0] < X0+NX) & (A[:, 1] > Y0) & (A[:, 1] < Y0+NY)]; A = A[np.argsort(-A[:, 2])]; tr = cKDTree(A[:, :2]); drop = np.zeros(len(A), bool); pr = tr.query_pairs(2.6, output_type='ndarray'); drop[pr.max(1)] = True; A = A[~drop]
if KEEP: kt = cKDTree(np.concatenate(KEEP)); dk = kt.query(A[:, :2])[0]; A = A[(dk < .05) | (dk > 3.)]                 # вокруг записанных посадок случайных нет
# берёзы у проезжей части в панорамах 14-20 м; съёмка с шагом 2 м срезает узкие кроны, поэтому у дорог высота поднята
sm = raster(U([LineString(X[w['i']]).buffer(w['w']/2+7.5, quad_segs=2) for w in W if drive(w) and w['k'] in ('residential', 'tertiary', 'secondary', 'living_street')]), X0, Y0, 1., (NY+1, NX+1)); up = sm[np.clip(np.round(A[:, 1]-Y0).astype(int), 0, NY), np.clip(np.round(A[:, 0]-X0).astype(int), 0, NX)] & (A[:, 3] == 1) & (A[:, 2] > 6.5) & (A[:, 2] < 14); A[up, 2] = np.clip(A[up, 2]*.75+r.uniform(6., 11.5, up.sum()), 10, 20.5); say('берёзы у дорог подняты', int(up.sum()))
bi = np.flatnonzero((A[:, 3] == 1) & (A[:, 2] > 9.5) & (r.random(len(A)) < .16)); a_ = r.uniform(0, 6.283, len(bi)); tw = A[bi].copy(); tw[:, :2] += np.column_stack([np.cos(a_), np.sin(a_)])*r.uniform(.35, .7, len(bi))[:, None]; tw[:, 2] *= r.uniform(.72, .98, len(bi)); A = np.concatenate([A, tw]); say('берёзы в два ствола', len(bi)); zt = G(A[:, 0], A[:, 1]); np.save(d+'/trees.npy', np.column_stack([A[:, :2], zt-.08, A[:, 2], r.uniform(0, 6.283, len(A)), A[:, 3]])); say('деревьев всего', len(A), np.bincount(A[:, 3].astype(int)))
# ---------------- заборы
hs_ = [b for b in B if H_.get(b['id'], {}).get('kind') == 'house']; near = U([b['g'].buffer(24, quad_segs=2) for b in hs_], .1); big_ = U([b['g'].buffer(16, quad_segs=2) for b in big], .1); wide = lambda w: 6.9 if w['name'] in RD.MAIN and w['s'] == 'asphalt' and np.hypot(w['p'][:, 0].mean()+100, w['p'][:, 1].mean()-100) < 2100 else 3.1
# линия забора идёт по фасадам: у каждого дома своя, от 3.1 м до 11 м от кромки улицы, как в панорамах (между домом и дорогой открытая обочина с травой)
WS = [w for w in W if drive(w) and w['k'] in ('residential', 'unclassified', 'tertiary', 'secondary', 'living_street')]; WL = [LineString(X[w['i']]) for w in WS]; WT = shapely.STRtree(WL); vp_ = shapely.get_parts(shapely.voronoi_polygons(MultiPoint([tuple(c) for c in C]), extend_to=box(X0, Y0, X0+NX, Y0+NY))); own = np.full(len(C), -1); vt = shapely.STRtree(vp_)
qi, qj = vt.query(shapely.points(C), predicate='within'); own[qi] = qj; hard_ = unary_union([water.buffer(3), railz, hole.buffer(12), big_])
def chop(g, s=150.):
    """Режет большую фигуру пополам, пока куски не станут мелкими: дальше вычитание идёт только с соседними."""
    if g.is_empty: return []
    b_ = g.bounds
    if max(b_[2]-b_[0], b_[3]-b_[1]) <= s or shapely.get_num_coordinates(g) < 24: return [g if g.is_valid else shapely.make_valid(g)]
    h_ = b_[2]-b_[0] > b_[3]-b_[1]; m_ = (b_[0]+b_[2])/2 if h_ else (b_[1]+b_[3])/2; R_ = [(b_[0]-1, b_[1]-1, m_, b_[3]+1), (m_, b_[1]-1, b_[2]+1, b_[3]+1)] if h_ else [(b_[0]-1, b_[1]-1, b_[2]+1, m_), (b_[0]-1, m_, b_[2]+1, b_[3]+1)]
    return [q for r_ in R_ for q in chop(shapely.clip_by_rect(g, *r_), s)]
HP = np.array(chop(hard_), object); HT = shapely.STRtree(HP)
def near_(P_, T_, g):
    """Куски больших фигур только рядом с g: вычитать целые реки и леса из каждого забора долго."""
    q = T_.query(g); b_ = g.bounds; return shapely.union_all(P_[q]) if len(q) else Polygon()
FD = {}; ZN = {}; F = []; PAL = []
for i, b in enumerate(priv):
    if own[i] < 0: continue
    js = [j for j in WT.query(b['g'].buffer(24)) if WL[j].distance(b['g']) < 24+WS[j]['w']/2]; bufs = []
    for j in js:
        w = WS[j]; dh = max(WL[j].distance(b['g'])-w['w']/2, 0); D = float(np.clip(dh+.3, wide(w), 11.)) if dh < 15 else wide(w)+2.; bufs.append(WL[j].buffer(w['w']/2+D, quad_segs=2)); FD.setdefault(i, []).append((dh, D, j))
    ZN[own[i]] = unary_union(bufs) if bufs else None
    cell = vp_[own[i]].intersection(b['g'].buffer(24, quad_segs=2))
    if bufs:
        l = ZN[own[i]].boundary.intersection(cell); l = l.difference(unary_union([b['g'].buffer(.12)]+[WL[j].buffer(WS[j]['w']/2+1.2, quad_segs=2) for j in js])); l = l.difference(near_(HP, HT, l)) if not l.is_empty else l; o_ = [q for q in shapely.get_parts(shapely.line_merge(l) if l.geom_type == 'MultiLineString' else l) if q.geom_type == 'LineString' and q.length > 2.2]; sd_ = int(r.integers(0, 1000)); gate = r.random() < .8
        for q in o_:
            q = q.simplify(.25)
            if r.random() < .10: continue
            if q.length > 7 and gate: g0 = 1.0 if r.random() < .5 else q.length-4.2; parts_ = [shapely.ops.substring(q, 0, g0), shapely.ops.substring(q, g0+3.2, q.length)]; gate = False; PAL.append((np.array(shapely.ops.substring(q, g0, g0+3.2).coords), sd_, 3))
            else: parts_ = [q]
            F += [(np.array(x.coords), sd_, 0) for x in parts_ if x.length > .8]
        dh, D, j = min(FD[i])                                                               # палисадник под окнами
        if 3.6 < dh < 13 and r.random() < .30:
            t_ = WL[j]; e = shapely.ops.nearest_points(b['g'], t_)[0]; s_ = t_.project(e); a_, b_ = t_.interpolate(max(s_-.5, 0)), t_.interpolate(s_+.5); u_ = np.array([b_.x-a_.x, b_.y-a_.y]); u_ /= max(np.hypot(*u_), 1e-6); c_ = np.array(b['g'].centroid.coords[0]); n_ = np.array([-u_[1], u_[0]]); n_ = n_ if n_@(np.array(t_.interpolate(s_).coords[0])-c_) > 0 else -n_; pr = (np.array(b['g'].exterior.coords)-c_ if b['g'].geom_type == 'Polygon' else np.array(b['g'].convex_hull.exterior.coords)-c_); lo_, hi_ = (pr@u_).min()-.2, (pr@u_).max()+.2; f_ = (pr@n_).max(); dp_ = float(min(2.4, dh-1.4)); k_ = [c_+u_*lo_+n_*(f_-.6), c_+u_*lo_+n_*(f_+dp_), c_+u_*hi_+n_*(f_+dp_), c_+u_*hi_+n_*(f_-.6)]; F.append((np.array(k_), int(r.integers(0, 1000)), 4))
ev = shapely.voronoi_polygons(MultiPoint([tuple(c) for c in C]), extend_to=box(X0, Y0, X0+NX, Y0+NY), only_edges=True); near2 = U([b['g'].buffer(19, quad_segs=2) for b in hs_], .1); nn_ = cKDTree(C); hsb = blds.buffer(.5); NP = np.array(list(HP)+chop(roads.buffer(1.1))+chop(wood)+list(shapely.get_parts(hsb)), object); NT_ = shapely.STRtree(NP)
for e in shapely.get_parts(ev):                                                            # межи: от линии забора вглубь
    if e.length < 3 or e.length > 400: continue
    m_ = e.interpolate(.5, normalized=True); i, k_ = nn_.query([m_.x, m_.y], k=2)[1]; l = e.intersection(near2)
    if l.is_empty: continue
    z_ = [ZN.get(own[i]), ZN.get(own[k_])]; z_ = [q for q in z_ if q is not None]; z_ = z_[0] if len(z_) == 1 else z_[0].intersection(z_[1]) if z_ else Polygon(); l = l.difference(z_); l = l.difference(near_(NP, NT_, l)) if not l.is_empty else l
    for q in shapely.get_parts(l):
        if q.geom_type == 'LineString' and q.length > 3.5 and r.random() < .72: F.append((np.array(q.simplify(.25).coords), int(r.integers(0, 1000)), 1))
F += PAL
ms = U([LineString(X[w['i']]).buffer(w['w']/2+6.9, quad_segs=2) for w in W if drive(w) and wide(w) > 5], .05); f2 = ms.boundary.intersection(U([b['g'].buffer(20, quad_segs=2) for b in B if b['g'].area > 60], .1)).difference(near).difference(unary_union([blds.buffer(.4), roads.buffer(1.), water.buffer(3), railz, hole.buffer(12)]))       # палисадники на главных улицах: тёмно-зелёный штакетник
for l in shapely.get_parts(shapely.line_merge(f2)):
    if l.geom_type != 'LineString' or l.length < 4: continue
    l = l.simplify(.25)
    for a in np.arange(0, l.length, 24.):
        s = shapely.ops.substring(l, a+1.4, min(l.length, a+24)); core = np.hypot(s.centroid.x, s.centroid.y) < 420
        if s.length > 3 and r.random() < (.3 if core else .8): F.append((np.array(s.coords), int(r.integers(0, 1000)), 2))
nm = U([LineString(X[w['i']]).buffer(w['w']/2+7.6, quad_segs=2) for w in W if drive(w) and wide(w) > 5], .1); shapely.prepare(nm); F = [(c, sd, 2 if k == 0 and nm.contains(Point(*c.mean(0))) else k) for c, sd, k in F]
say('заборы, км', round(sum(np.hypot(*np.diff(c, axis=0).T).sum() for c, _, _ in F)/1000, 1), len(F))
# ---------------- столбы и провода вдоль улиц
PO, WI = [], []; bl2 = blds.buffer(1.0); shapely.prepare(bl2); rd2 = roads.buffer(.3); shapely.prepare(rd2); taken = []
for w in sorted(W, key=lambda w: -len(w['i'])):
    if not drive(w) or w['k'] not in ('residential', 'tertiary', 'secondary', 'unclassified', 'living_street'): continue
    if 'абереж' in w['name'] and w['s'] == 'asphalt' and np.hypot(*w['p'].mean(0)) < 900: continue
    l = LineString(X[w['i']]).simplify(.3)
    if l.length < 45: continue
    sd = 1 if (w['id'] % 2) else -1; off = w['w']/2+1.9; prev = None; n = max(1, round(l.length/36))
    for k in range(n+1):
        s = l.length*k/n; s = min(max(s, 4), l.length-4); a, b = l.interpolate(s-.5), l.interpolate(s+.5); t = np.array([b.x-a.x, b.y-a.y]); t /= max(np.hypot(*t), 1e-6); p = np.array([a.x, a.y])+np.array([-t[1], t[0]])*off*sd; q = Point(*p)
        if shapely.contains(bl2, q) or shapely.contains(rd2, q) or hole.contains(q) or water.contains(q) or not (X0+5 < p[0] < X0+NX-5 and Y0+5 < p[1] < Y0+NY-5) or any((p[0]-u)**2+(p[1]-v)**2 < 400 for u, v in taken[-400:]): prev = None; continue
        taken.append(tuple(p)); z = float(G(*p)); wood_ = w['k'] in ('residential', 'unclassified') and w['s'] != 'asphalt' and zlib.crc32((w['name'] or str(w['id'])).encode()) % 100 < 28; PO.append((*p, z, math.atan2(t[1], t[0]), int(wood_), sd)); 
        if prev is not None: WI.append((prev, len(PO)-1))
        prev = len(PO)-1
DR = []; bt = shapely.STRtree([b['g'] for b in B])                                          # отводы от столба к дому
for k, (x, y, z, a, wd, sd) in enumerate(PO):
    q = Point(x, y); js = [j for j in bt.query(q.buffer(30)) if H_.get(B[j]['id'], {}).get('kind') in ('house', 'town')]; js.sort(key=lambda j: B[j]['g'].distance(q))
    for j in js[:2]:
        e = shapely.ops.nearest_points(B[j]['g'], q)[0]; dd = e.distance(q)
        if 4 < dd < 30: DR.append((k, e.x, e.y, B[j]['z']+(3.3 if H_[B[j]['id']]['kind'] == 'house' else 5.)))
LA, L1 = [], []                                                                                  # кованые фонари набережной, со стороны домов; у домов 51-54 стоят столбы из houses4.lamp
for w in W:
    if 'абереж' in w['name'] and w['s'] == 'asphalt' and np.hypot(*w['p'].mean(0)) < 900:
        l = LineString(X[w['i']])
        one_ = w['id'] == 798808282
        for s in np.arange(8, l.length-4, 21. if one_ else 28.): a, b = l.interpolate(s-.5), l.interpolate(s+.5); t = np.array([b.x-a.x, b.y-a.y]); n = np.array([-t[1], t[0]])/np.hypot(*t); p = np.array([a.x, a.y]); n = n if N['river'].distance(Point(*(p+n*5))) > N['river'].distance(Point(*(p-n*5))) else -n; p = p+n*(w['w']/2+.9); -484 < p[0] < -378 and 70 < p[1] < 145 or (L1 if one_ else LA).append((*p, float(G(*p)), math.atan2(t[1], t[0])))
say('отводов', len(DR), 'фонарей', len(LA), 'столбов', len(PO), 'пролётов', len(WI)); GH = []; bb2 = blds.buffer(1.8); shapely.prepare(bb2); rr2 = roads.buffer(4.5); shapely.prepare(rr2); wt2 = water.buffer(6); shapely.prepare(wt2)          # теплицы за домами
for c, q, b in zip(C, rad, priv):
    if r.random() > .42: continue
    m = b['g'].minimum_rotated_rectangle; e = np.array(m.exterior.coords); d_ = e[1]-e[0]; an = math.atan2(d_[1], d_[0])
    for _ in range(6):
        a = r.uniform(0, 6.283); p = c+np.array([math.cos(a), math.sin(a)])*(q*.6+r.uniform(6, 15)); g = shapely.affinity.rotate(box(p[0]-3, p[1]-1.5, p[0]+3, p[1]+1.5), an, use_radians=True)
        if not (shapely.intersects(bb2, g) or shapely.intersects(rr2, g) or shapely.intersects(wt2, g)) and X0+8 < p[0] < X0+NX-8 and Y0+8 < p[1] < Y0+NY-8: GH.append((*p, float(G(*p)), an)); break
gd = U([box(p[0]-3.4, p[1]-2, p[0]+3.4, p[1]+2) for p in GH], .1); SH, BD = [], []; taken_ = [blds, gd]; fr = U([LineString(c) for c, _, _ in F], .05).buffer(.4)      # сараи и грядки во дворах, стоят условно: в OSM их нет
for c, q, b in zip(C, rad, priv):
    m = b['g'].minimum_rotated_rectangle; e = np.array(m.exterior.coords); d_ = e[1]-e[0]; an = math.atan2(d_[1], d_[0]); near_ = []
    for what in ('s', 's', 'b', 'b'):
        if r.random() > dict(s=.62, b=.55)[what]: continue
        L_, W_ = (r.uniform(3.2, 6.5), r.uniform(2.8, 4.2)) if what == 's' else (r.uniform(7, 14), r.uniform(5, 9))
        for _ in range(7):
            a = r.uniform(0, 6.283); p = c+np.array([math.cos(a), math.sin(a)])*(q*.6+r.uniform(5, 17)); g = shapely.affinity.rotate(box(p[0]-L_/2, p[1]-W_/2, p[0]+L_/2, p[1]+W_/2), an+(math.pi/2 if r.random() < .5 else 0), use_radians=True)
            if shapely.intersects(bb2, g) or shapely.intersects(rr2, g) or shapely.intersects(wt2, g) or g.intersects(gd) or any(g.intersects(o) for o in near_) or not (X0+20 < p[0] < X0+NX-20 and Y0+20 < p[1] < Y0+NY-20): continue
            near_.append(g.buffer(.6)); k = np.array(g.exterior.coords); an2 = math.atan2(*(k[1]-k[0])[::-1]); (SH if what == 's' else BD).append((*p, float(G(*p)), an2, float(np.hypot(*(k[1]-k[0]))), float(np.hypot(*(k[2]-k[1]))), int(r.integers(0, 1000)))); break
SH, BD = np.array(SH), np.array(BD); say('сараев', len(SH), 'грядок', len(BD)); T_ = np.load(d+'/trees.npy'); T_ = T_[(cKDTree(SH[:, :2]).query(T_[:, :2])[0] > 3.4) & (cKDTree(BD[:, :2]).query(T_[:, :2])[0] > 4.5)]; np.save(d+'/trees.npy', T_)
WP = []; ne_ = U([b['g'].buffer(26, quad_segs=2) for b in priv], .1); shapely.prepare(ne_); fr3 = fr.buffer(.9); shapely.prepare(fr3); bb3 = blds.buffer(.5); shapely.prepare(bb3); rr3 = roads.buffer(1.5); shapely.prepare(rr3); pp = cKDTree(np.array(PO)[:, :2])          # поленницы вдоль улиц частного сектора: в панорамах почти на каждой
for w in W:
    if not drive(w) or w['k'] != 'residential' and w['k'] != 'unclassified' or not w['name']: continue
    l = LineString(X[w['i']])
    if l.length < 40: continue
    for sd in (-1, 1):
        s = r.uniform(5, 60)
        while s < l.length-6:
            L_ = float(r.choice([2.5, 3.5, 5., 7.], p=[.3, .3, .27, .13])); hp = r.random(); hp = 6 if hp < .12 else 9 if hp < .24 else 0; L_ = 3.6 if hp else L_; hw = 1.15 if hp else .3; a, b = l.interpolate(s-.5), l.interpolate(s+.5); t = np.array([b.x-a.x, b.y-a.y]); t /= max(np.hypot(*t), 1e-6); n = np.array([-t[1], t[0]])*sd; p = np.array([a.x, a.y])+n*(w['w']/2+(r.uniform(2.7, 4.2) if hp else r.uniform(1.9, 3.6))); an = math.atan2(t[1], t[0])+r.normal(0, .25 if hp else .04); g = shapely.affinity.rotate(box(p[0]-L_/2, p[1]-hw, p[0]+L_/2, p[1]+hw), an, use_radians=True)
            if shapely.contains(ne_, g) and not (shapely.intersects(fr3, g) or shapely.intersects(bb3, g) or shapely.intersects(rr3, g) or shapely.intersects(wt2, g)) and pp.query(p)[0] > L_/2+.8: WP.append((*p, float(G(*p)), an, L_, hp+int(r.integers(0, 3)) if hp else int(r.integers(0, 6)))); s += r.uniform(45, 150)
            else: s += r.uniform(5, 14)
WP = np.array(WP); say('поленниц', len(WP)); T_ = np.load(d+'/trees.npy'); T_ = T_[cKDTree(WP[:, :2]).query(T_[:, :2])[0] > 2.4]; np.save(d+'/trees.npy', T_)
T_ = np.load(d+'/trees.npy'); pj = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'specials.json'); SPC = [(i['x'], i['y'], i.get('clear', 4)) for i in json.load(open(pj, encoding='utf8'))['items'] if i['kind'] != 'line'] if os.path.exists(pj) else []          # место под сооружения из specials.json
for sx, sy, sr in SPC: T_ = T_[np.hypot(T_[:, 0]-sx, T_[:, 1]-sy) > sr]; WP = WP[np.hypot(WP[:, 0]-sx, WP[:, 1]-sy) > sr]
np.save(d+'/trees.npy', T_)
gp = np.array(GH)[:, :2]; T_ = np.load(d+'/trees.npy'); T_ = T_[cKDTree(gp).query(T_[:, :2])[0] > 3.6]; np.save(d+'/trees.npy', T_); say('теплиц', len(GH)); pickle.dump(dict(WP=WP, GH=np.array(GH), SH=SH, BD=BD, F=F, PO=np.array(PO), WI=WI, DR=DR, LA=np.array(LA), L1=np.array(L1), rail=N['rail']), open(d+'/yards.pkl', 'wb'), 4)
