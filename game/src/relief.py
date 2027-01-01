"""Рельеф для модели: голая земля 4 м -> сетка 1 м с врезанными дорогами, берегами, ручьями, железной дорогой и площадками домов.
  python relief.py ustyug.json dtm.npz OUTDIR [картинка.png]     пишет relief.npy (float32, абсолютные м) и net.pkl (дороги, вода, дома)"""
import json, math, os, pickle, sys, time
import numpy as np, cv2, shapely
from scipy.ndimage import map_coordinates, gaussian_filter as gf
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src'), os.path.join(HERE, '..', '..', 'v3', 'src')]
import build_city as bc, roads as RD
from dem import raster, fill, LOW, RIVER
X0, Y0, NX, NY = -3584, -3072, 6912, 6400                                                # 27 x 25 плиток по 256 м, узлы в целых метрах


class Grid:
    def __init__(s, Z, x0=X0, y0=Y0, st=1.): s.Z, s.x0, s.y0, s.st = Z, x0, y0, st
    def __call__(s, x, y):
        fx, fy = (np.asarray(x, float)-s.x0)/s.st, (np.asarray(y, float)-s.y0)/s.st; ix, iy = np.clip(fx.astype(int), 0, s.Z.shape[1]-2), np.clip(fy.astype(int), 0, s.Z.shape[0]-2); u, v = np.clip(fx-ix, 0, 1), np.clip(fy-iy, 0, 1)
        return s.Z[iy, ix]*(1-u)*(1-v)+s.Z[iy, ix+1]*u*(1-v)+s.Z[iy+1, ix]*(1-u)*v+s.Z[iy+1, ix+1]*u*v


def around(lines, r):
    """Узлы сетки в r метрах от линий."""
    m = np.zeros((NY+1, NX+1), 'u1'); [cv2.polylines(m, [np.round((np.asarray(c)-[X0, Y0])*16).astype(np.int32).reshape(-1, 1, 2)], False, 1, int(2*r+1), cv2.LINE_8, 4) for c in lines]; iy, ix = np.nonzero(m); return iy, ix


def contours(L):
    """Дома карты с поправками data/outlines.json: земля, дороги и полы считаются от тех же контуров, что строятся. -> [(id, теги, контур, запись outlines)]"""
    f = os.path.join(HERE, '..', 'data', 'outlines.json'); J = json.load(open(f, encoding='utf8')) if os.path.exists(f) else {}; out = []; done = set()
    for i, t, g in L:
        o = J.get(str(i), {}); done.add(str(i))
        if not o.get('gone'): out.append((i, t, Polygon(o['p']).buffer(0) if 'p' in o else g, o))
    return out+[(int(i), {'building': 'yes'}, Polygon(o['p']).buffer(0), o) for i, o in J.items() if i not in done and 'p' in o and not o.get('gone')]


def calm(Z, A, river):
    """Ровные жилые кварталы: съёмка высот оставляет там бугры от домов и деревьев. Вес 0..1 (0 у оврагов, откосов, реки), земля сглажена на 14 м."""
    q = Z[::4, ::4].astype('f4'); s = cv2.GaussianBlur(q, (0, 0), 3.5); gy, gx = np.gradient(cv2.GaussianBlur(q, (0, 0), 5.), 4.); gr = np.hypot(gx, gy); m = np.zeros(q.shape, 'u1')
    [cv2.circle(m, (int((g.centroid.x-X0)/4), int((g.centroid.y-Y0)/4)), 9, 1, -1) for _, _, g, _ in A]
    ex = shapely.union_all([river.buffer(45), *[l.buffer(28) for l in CTX['stream']], *[g.buffer(16) for g in CTX['lake']]]); m[raster(ex, X0, Y0, 4., q.shape)] = 0
    w = cv2.GaussianBlur(m.astype('f4'), (0, 0), 2.)*np.clip((.085-cv2.dilate(gr, np.ones((3, 3))))/.035, 0, 1)*np.clip((2.2-np.abs(q-s))/.8, 0, 1); w = cv2.GaussianBlur(w, (0, 0), 1.); up = lambda a: cv2.resize(np.pad(a, ((0, 1), (0, 1)), 'edge'), None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR)
    M = np.float32([[4, 0, 0], [0, 4, 0]]); up = lambda a: cv2.warpAffine(a, M, Z.shape[::-1], flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); w = np.clip(up(w), 0, 1); return Z*(1-w)+up(s)*w, w


CTX = {}
def dist_to(mask): return cv2.distanceTransform((~mask).astype('u1'), cv2.DIST_L2, 5)


BUGRY = [(-894.6, 991.9, 3.6, .42), (-847.4, 922.9, 3.2, -.55), (-842.9, 919.2, 3.2, -.55), (-838.6, 915.6, 3.0, -.55), *((x, y, 2.9, .5) for x, y in ((-820.9, 903.0), (-817.6, 899.9), (-814.2, 896.8)))]                                                        # x, y, радиус, подъём: местные насыпи, увиденные на панораме и впадины (въезд в гараж у Красной 23, тропа у забора 28)


def main():
    t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True); osm, npz, out = sys.argv[1:4]; D = np.load(npz); G4 = np.maximum(D['Z'], 50.2); els, W = RD.load(osm); os.makedirs(out, exist_ok=True)
    yy, xx = np.arange(NY+1)+Y0, np.arange(NX+1)+X0; st = float(D['step']); Z = np.empty((NY+1, NX+1), 'f4')
    for a in range(0, NY+1, 800): v, u = np.meshgrid((yy[a:a+800]-D['y0'])/st, (xx-D['x0'])/st, indexing='ij'); Z[a:a+800] = map_coordinates(G4, [v, u], order=3, mode='nearest')
    g2 = os.path.join(os.path.dirname(npz), 'g2.npz')
    if os.path.exists(g2):                                                                # точная земля 2 м там, где есть съёмка
        Q2 = np.load(g2); s2 = float(Q2['step']); w2, z2 = Q2['w'], np.maximum(Q2['Z'], 50.2)
        for a in range(0, NY+1, 800): v, u = np.meshgrid(((yy[a:a+800]-Q2['y0'])/s2).astype('f4'), ((xx-Q2['x0'])/s2).astype('f4'), indexing='ij'); k = cv2.remap(w2, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Z[a:a+800] = Z[a:a+800]*(1-k)+cv2.remap(z2, u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)*k
        del Q2, w2, z2
    say('сетка 1 м', Z.shape); A = {}
    for e in els:
        t = e.get('tags', {}); n = t.get('natural')
        if e['type'] == 'node': continue
        if 'building' in t or n == 'water':
            g = bc.area_of(e)
            if g is not None and not g.is_empty and (n == 'water' or g.area > 4): A.setdefault('b' if 'building' in t else 'riv' if e['id'] in RIVER else 'lake', []).append((e['id'], t, g))
        elif t.get('waterway') == 'stream' and t.get('tunnel') != 'culvert': A.setdefault('stream', []).append(LineString(bc.line_of(e['geometry'])))
        elif t.get('railway') == 'rail': A.setdefault('rail', []).append(LineString(bc.line_of(e['geometry'])))
    river = unary_union([g for _, _, g in A['riv']]); SH = RD.shore()
    if SH is not None:                                                                    # урез у дамбы по виду сверху
        E_, n_, wd_ = SH['E'], SH['n'], SH['wd'][:, None]; q_ = lambda a, b: Polygon(np.concatenate([E_+n_*a, (E_+n_*b)[::-1]])).buffer(0); river = unary_union([river.difference(q_(-3., wd_)), q_(wd_, wd_+14)]); river = river.difference(Polygon(SH['quay']['p'])); river = max(bc.polys(river), key=lambda g: g.area)
    A['b'] = contours(A['b']); CTX.update(stream=A.get('stream', []), lake=[g for _, _, g in A['lake']]); Z, calm_ = calm(Z, A['b'], river); say('ровные кварталы, га', round(float(calm_.sum())/1e4)); rm = raster(river, X0, Y0, 1., Z.shape); d_out, d_in = dist_to(rm), dist_to(~rm)
    # река: межень 51 м, дно вниз от берега, у воды пляж
    Z = np.where(rm, LOW-np.minimum(3.2, .25+d_in*.11), np.maximum(Z, LOW+.03+np.minimum(d_out, 14)*.035)); m = ~rm & (d_out < 14); lim = LOW+.06+d_out*1.1; Z = np.where(m, np.minimum(Z, lim), Z); lakes = []
    b_ = np.array([(-105., -375), (-150, -300), (-202, -238), (-262, -172), (-322, -112), (-376, -60), (-430, -14)]); cb = shapely.get_coordinates(shapely.segmentize(LineString(b_), 3.)); tb = np.linspace(-1, 1, len(cb)); iy, ix = around([cb], 24); dd, k = cKDTree(cb).query(np.column_stack([ix+X0, iy+Y0])); q_ = np.linspace(0, 1, len(cb)); wob = 1+.28*np.sin(q_*17)+.18*np.sin(q_*41+1)+.10*np.sin(q_*93); hw = 9.5*(np.maximum(1-tb**2, 0)**.6*wob)[k]+1e-3; und = .12*np.sin(ix*.21+iy*.13)+.08*np.sin(ix*.07-iy*.31); Z[iy, ix] = np.maximum(Z[iy, ix], LOW-2.6+(2.98+und)*np.clip(1-(dd/hw-.30)/1.25, 0, 1))      # песчаная коса против набережной: видна в межень на панораме
    for i, t, g in A['lake']:
        if not g.intersects(box(X0, Y0, X0+NX, Y0+NY)): continue
        b = g.buffer(14).bounds; j0, i0, j1, i1 = [int(np.clip(v, 0, q)) for v, q in zip((b[0]-X0, b[1]-Y0, b[2]-X0+1, b[3]-Y0+1), (NX, NY, NX, NY))]
        if j1-j0 < 3 or i1-i0 < 3: continue
        q = raster(g, X0+j0, Y0+i0, 1., (i1-i0, j1-j0)); S = Z[i0:i1, j0:j1]; do, di = dist_to(q), dist_to(~q); edge = (do > 1) & (do < 5); lv = float(np.percentile(S[edge], 15)-.3) if edge.any() else 55.; Z[i0:i1, j0:j1] = np.where(q, lv-np.minimum(1.8, .2+di*.15), np.where(do < 12, np.clip(S, lv+.05+do*.05, lv+.35+do*.8), S)); lakes.append((i, g, lv))
    for l in A.get('stream', []):                                                         # ручьи: русло метр глубиной, вода только вниз
        c = shapely.get_coordinates(shapely.segmentize(l, 2.)); h = Grid(Z)(c[:, 0], c[:, 1]); h = gf(h, 6); h = np.minimum.accumulate(h) if h[0] > h[-1] else np.minimum.accumulate(h[::-1])[::-1]; iy, ix = around([c], 7); dd, k = cKDTree(c).query(np.column_stack([ix+X0, iy+Y0])); Z[iy, ix] = np.minimum(Z[iy, ix], h[k]-.9+np.maximum(0, dd-.8)*.62)
    say('вода', len(lakes), 'озёр')
    # железная дорога: насыпь
    rail = [shapely.get_coordinates(shapely.segmentize(l, 4.)) for l in A.get('rail', [])]
    for i, c in enumerate(rail):
        h = gf(Grid(Z)(c[:, 0], c[:, 1]), 12, mode='nearest')+.45; rail[i] = np.column_stack([c, h]); iy, ix = around([c], 12); dd, k = cKDTree(c).query(np.column_stack([ix+X0, iy+Y0])); e = np.maximum(0, dd-1.9); Z[iy, ix] = np.clip(Z[iy, ix], h[k]-.35-e*.67, h[k]-.35+np.maximum(0, e-1)*.67)
    LV = RD.levees(); wet = raster(unary_union([river, *[g for _, g, _ in lakes]]).buffer(1), X0, Y0, 1., Z.shape)      # дамбы, которых нет в съёмке высот
    for q in LV:
        iy, ix = around([q['E']], 34); dd = cKDTree(q['E']).query(np.column_stack([ix+X0, iy+Y0]))[0]; Z[iy, ix] = np.where(wet[iy, ix], Z[iy, ix], np.maximum(Z[iy, ix], q['top']-np.maximum(0, dd-q['half'])/q['slope']-.02*np.minimum(dd, q['half']))); say('дамба, м', 2*len(q['E']))
    # дороги
    from zemlya import wrong; pt = wrong([(g.centroid.x, g.centroid.y) for _, _, g, o in A['b'] if o.get('dz', 0) < -.55]); m = np.zeros(Z.shape, 'u1'); [cv2.circle(m, (int(x-X0), int(y-Y0)), 32, 1, -1) for x, y in pt]; calm_ = np.maximum(calm_, cv2.GaussianBlur(m.astype('f4'), (0, 0), 6.)*(~wet)); say('мест, где съёмка заведомо врёт', len(pt))      # панорама видела там землю ниже: двор держится у высоты улицы
    X = RD.network(W); X, nd = RD.aside(X, W, [g for _, _, g, _ in A['b'] if g.area > 14]); say('оси отодвинуты от домов, точек', nd); z = Grid(Z)(X[:, 0], X[:, 1]); fix = None
    if SH is not None:                                                                    # высота дамбы закреплена по виду, смежные улицы подстроятся сами
        on = np.unique(np.concatenate([w['i'] for w in W if w['id'] in (SH['path'], SH['north'])])); d_, j_ = cKDTree(SH['E']).query(X[on]); on, j_ = on[d_ < 9], j_[d_ < 9]; fix = (on, SH['z'][j_])
    for q in LV:                                                                         # проезды переваливают через гребень, а не режут его
        on = np.unique(np.concatenate([w['i'] for w in W if w['id'] > 0])); on = on[cKDTree(q['E']).query(X[on])[0] < max(q['half']+.5, 4.4)]; a = (on, np.full(len(on), q['top'])); fix = a if fix is None else (np.r_[fix[0], a[0]], np.r_[fix[1], a[1]])
    h, g = RD.profile(X, W, z, fix); say('дороги: уклон к пределу', round(float(g), 2), 'сдвиг профиля', np.abs(h-z).mean().round(2))
    drive = lambda w: w['drive'] and not w['bridge'] and not w['tunnel']
    S = RD.samples(X, h, W, drive); F = RD.Field(S); iy, ix = around([X[w['i']] for w in W if drive(w)], 13); R_ = [F(ix[a:a+2000000]+X0, iy[a:a+2000000]+Y0, k=8, r=22) for a in range(0, len(ix), 2000000)]; q = np.concatenate([np.column_stack(r[:3]) for r in R_]); wi = np.concatenate([r[3][:, 8] for r in R_]).astype(int); hr, e, dc = q.T; say('точек у дорог', len(ix))
    soft = np.array([w['s'] in ('gravel', 'dirt', 'sand') and w['k'] in ('residential', 'unclassified', 'tertiary', 'secondary') for w in W])[wi]; kerb = np.array([kerbed(w) for w in W])[wi]; sh = np.array([RD.CLASS[w['k']][1] for w in W])[wi]; hr = hr-np.where(soft, .03, .02)*np.maximum(dc, 0).clip(0, 5)
    z0 = Z[iy, ix]; hr = np.where(dc > 1e5, z0, hr); e2 = np.maximum(0, e-sh); ed = np.where(kerb, .12, -.03*np.clip(e, 0, sh)); ks = calm_[iy, ix]; lo_, hi_ = hr+ed-e2*(.6-.45*ks), hr+ed+e2*(.7-.55*ks); z1 = np.where(e <= 0, hr, np.clip(z0, lo_, hi_)); keep = rm[iy, ix] | (dc > 1e5); Z[iy, ix] = np.where(keep, z0, z1)
    foot = lambda w: not w['drive'] and not w['bridge'] and not w['tunnel']; S2 = RD.samples(X, h, W, foot); F2 = RD.Field(S2); iy, ix = around([X[w['i']] for w in W if foot(w)], 5); hr, e, dc, s2 = F2(ix+X0, iy+Y0, k=6, r=9); z0 = Z[iy, ix]; in_ = raster(shapely.union_all([LineString(X[w['i']]).buffer(w['w']/2+.8) for w in W if drive(w)]), X0, Y0, 1., Z.shape)[iy, ix]; e2 = np.maximum(0, e-.3); z1 = np.clip(z0, hr-e2*.7, hr+e2*.7); Z[iy, ix] = np.where(in_ | (dc > 1e5) | rm[iy, ix], z0, z1); say('дороги врезаны')
    from zemlya import apply                                                              # дворы опускаются до земли, увиденной на панорамах у стен
    def near(x, y): r = [F(x[a:a+500000], y[a:a+500000], k=8, r=40) for a in range(0, len(x), 500000)]; hr, e, dc = (np.concatenate([q[k] for q in r]) for k in range(3)); return hr, np.where(dc > 1e5, 1e6, e)
    W_ = Z.copy(); n_ = apply(Z, X0, Y0, near); iy, ix = around([X[w['i']] for w in W if drive(w)], 40); iy, ix = (q[calm_[iy, ix] > .02] for q in (iy, ix)); hr, e = near(ix+X0, iy+Y0); k = calm_[iy, ix]*np.clip((40-e)/12, 0, 1)*(e > 0); z = Z[iy, ix]; Z[iy, ix] = z+k*(np.clip(z, hr-.10-.03*e, hr+.20+.03*e)-z)       # двор на ровном месте держится у высоты своих улиц
    Z = np.where(rm | wet, W_, Z); del W_; say('земля по панорамам у домов', n_)
    REV = revetment(Z, W, X, h, river, rm); say('откосы набережной', [(q['kind'], round(q['L'])) for q in REV['strips']])
    # подробный отрезок проспекта: ровная полка по оси улицы, края плавно сходят в рельеф
    os.environ['USTYUG_OSM'] = osm; from ground import patch; import b101 as Q; hole = patch(); hm = raster(hole, X0, Y0, 1., Z.shape); do = dist_to(hm); iy, ix = np.nonzero(do < 16); tt = np.linspace(-245, 175, 211); ax_ = Q.C0+np.outer(tt, Q.T)+Q.NO*9.5; hp = gf(Grid(Z)(ax_[:, 0], ax_[:, 1]), 9, mode='nearest'); t_ = (np.column_stack([ix+X0, iy+Y0])-Q.C0) @ Q.T; s_ = np.clip(do[iy, ix]/16, 0, 1); s_ = s_*s_*(3-2*s_); Z[iy, ix] = np.interp(t_, tt, hp)*(1-s_)+Z[iy, ix]*s_
    from ground import level, verge; import obs; HB = [g for _, _, g, _ in A['b']]; ar = [(t, g) for t, g in obs.AREA if t != 'grass']; Z = verge(level(Z, [g for _, g in ar], HB), dict(W=W, X=X, S=S, hole=hole))       # увиденные площадки ровняются до посадки домов
    PAN = {95935881: (60.4, 60.6), 95071932: (59.5, 59.7), 95071952: (60.0, 60.2), 95071886: (60.05, 60.25), 95935876: (60.1, 60.3), 95935846: (60.1, 60.3), 95935834: (60.2, 60.4), 95935859: (59.6, 59.82), 95071977: (59.8, 60.02), 95935860: (60.3, 60.55), 95935871: (60.2, 60.4), 95071935: (59.15, 59.35), 95071902: (59.45, 59.7), 329350739: (60.8, 61.05), 329350714: (60.95, 61.05), 376081987: (59.74, 60.), 96052046: (60.55, 60.7), 96052031: (60.2, 60.35), 96051972: (59.4, 59.5), 96052002: (60.55, 60.7), 96052040: (60.95, 61.1), 96051953: (60.45, 60.62), 96052003: (61.1, 61.25), 96052012: (60.7, 60.85), 678833954: (60.65, 60.8), 376082000: (61.25, 61.4), 376082002: (61.08, 61.25), 167429926: (60.7, 60.88), 678838271: (60.4, 60.55), 616514819: (60.55, 60.75), 945696323: (60.45, 60.62), 95071946: (60.2, 60.38), -15: (59.6, 59.85), 95092811: (60.95, 61.2), 95071936: (59.85, 60.1), -18: (59.5, 59.75), 95071880: (59.2, 59.45), 95092791: (60.15, 60.35), 95092830: (60.25, 60.45), 95092818: (59.95, 60.15), 95071884: (60.05, 60.3), 95071956: (60.7, 60.88), 95071881: (59.85, 60.05), 95071964: (59.82, 60.02), 95071914: (59.5, 59.95), 95071960: (59.33, 59.68), 95071928: (60.05, 60.25), 95071917: (60.2, 60.4), 95071896: (60.25, 60.45), 95935817: (60.45, 60.75), 329350686: (61.4, 61.75), 95935883: (59.8, 60.02), 95935904: (59.15, 59.5), 95935828: (60.4, 60.6), 95935914: (60.2, 60.45), 95935897: (59.95, 60.2), 678845173: (60.35, 60.5), -500: (60.3, 60.5)}      # земля у стены не ниже и не выше: видно на панорамах, съёмка высот там врёт. Дальше 2,5 м от стены сходит на нет
    for x, y, r, dz in BUGRY: i, j = np.mgrid[int(y-Y0-2*r):int(y-Y0+2*r)+1, int(x-X0-2*r):int(x-X0+2*r)+1]; Z[i, j] += dz*np.exp(-np.maximum(0, np.hypot(j+X0-x, i+Y0-y)/r-.55)**2*6.)
    # площадки домов: пол чуть выше середины, сверху по склону подрезка, снизу цоколь
    B = []; road_m = raster(shapely.union_all([LineString(X[w['i']]).buffer(w['w']/2+.3) for w in W if drive(w)]), X0, Y0, 1., Z.shape); ZB = Z.copy()                              # полы считаются по земле до подрезок, чтобы сосед не менял высоту
    for i, t, g, o in A['b']:
        b = g.buffer(6).bounds; j0, i0, j1, i1 = int(b[0]-X0), int(b[1]-Y0), int(b[2]-X0)+2, int(b[3]-Y0)+2
        if j0 < 1 or i0 < 1 or j1 > NX or i1 > NY: continue
        q = raster(g.buffer(.4), X0+j0, Y0+i0, 1., (i1-i0, j1-j0)); T = Z[i0:i1, j0:j1]; big = g.area > 600; do = dist_to(q) if q.any() else None
        if do is None: continue
        ring_ = (do <= 1.5); a, c = np.percentile(ZB[i0:i1, j0:j1][ring_], [5, 95]); dz = float(o.get('dz', 0)); base = float(a+min(.62*(c-a), 1.9)); base = base if c-a < 1.4 else max(base, float(np.median(ZB[i0:i1, j0:j1][ring_]))-.25); base += dz; floor = base+(.45 if g.area > 60 else .12); B.append(dict(id=i, t=t, g=g, z=floor, lo=float(a), hi=float(c), dz=dz, **({'src': o['p']} if 'p' in o else {}), **({'poly': 1} if o.get('poly') else {}))); cut = base-.02+np.maximum(0, do-1.2)*.8; T2 = np.minimum(T, cut); T2 = np.maximum(T2, np.minimum(base-1.1-np.maximum(0, do-1.2)*.7, T+1.5)); T2 = np.where(do <= .5, np.minimum(T2, base-.05), T2); e_ = np.maximum(0, do-2.5)*.12; T2 = np.where(do < 9, np.clip(T2, PAN[i][0]-e_, PAN[i][1]+e_), T2) if i in PAN else T2; T2 = T if hole.contains(g.centroid) else T2; Z[i0:i1, j0:j1] = np.where(road_m[i0:i1, j0:j1] | rm[i0:i1, j0:j1], T, T2)
    say('домов', len(B), 'перепад под домом больше 1 м у', sum(b['hi']-b['lo'] > 1 for b in B)); np.save(out+'/relief.npy', Z.astype('f4')); pickle.dump(dict(AREA=[g.wkt for _, g in ar], LV=LV, REV=REV, W=W, X=X, h=h, S=S, S2=S2, B=B, river=river, lakes=lakes, rail=rail, streams=A.get('stream', []), F=(D['F'], float(D['fx0']), float(D['fy0']), float(D['fstep']))), open(out+'/net.pkl', 'wb')); say('записано', Z.min(), Z.max())
    if len(sys.argv) > 4:
        for nm, (x, y, r) in dict(center=(-100, 0, 700), gora=(700, 950, 700), most=(-2200, 1100, 700)).items():
            i, j = y-Y0, x-X0; A_ = Z[max(0, i-r):i+r, max(0, j-r):j+r]; gy, gx = np.gradient(A_); n = np.dstack([-gx*2.5, -gy*2.5, np.ones_like(A_)]); n /= np.linalg.norm(n, axis=2)[..., None]; s = np.clip(n @ np.array([-.5, .5, .7]), 0, 1); im = cv2.applyColorMap((np.clip((A_-50)/30, 0, 1)*255).astype('u1'), cv2.COLORMAP_TURBO)*(s[..., None]*.85+.2); cv2.imwrite(sys.argv[4].replace('.png', f'_{nm}.png'), im.clip(0, 255).astype('u1')[::-1])


def revetment(Z, W, X, h, river, rm):
    """Набережная, как в панорамах: у пешеходной части полоса плит и бетонный откос до уреза, у соборов короткий откос из решётчатых плит и каменная отсыпка, у музея природы смотровая площадка с подпорной стенкой."""
    G = Grid(Z); by = {w['id']: w for w in W}; out = []; polys = dict(slab=[], stone=[])
    def side(ids, a=0., b=1e9, extra=0.):
        P, H = [], []
        for i in ids:
            w = by[i]; p, z = X[w['i']], h[w['i']]
            if P and np.hypot(*(p[0]-P[-1][-1])) > np.hypot(*(p[-1]-P[-1][-1])): p, z = p[::-1], z[::-1]
            P.append(p); H.append(z)
        p, z = np.concatenate(P), np.concatenate(H); k = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > .05]; p, z = p[k], z[k]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.arange(max(a, 0), min(b, l[-1]), 1.5); q = np.column_stack([gf(np.interp(np.arange(0, l[-1], 1.5), l, p[:, j]), 2, mode='nearest') for j in (0, 1)]); q = np.column_stack([np.interp(s, np.arange(0, l[-1], 1.5), q[:, j]) for j in (0, 1)]); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.column_stack([-t[:, 1], t[:, 0]]); m = q[len(q)//2]
        if river.distance(Point(*(m+n[len(q)//2]*8))) > river.distance(Point(*(m-n[len(q)//2]*8))): n = -n
        return q+n*(by[ids[0]]['w']/2+extra), n, np.interp(s, l, z)
    def carve(E, n, hz, flat, run, zt, kind, tail):
        """E кромка, n к реке; полка flat, откос длиной run (по точкам) до высоты zt, дальше не выше плавного спуска."""
        iy, ix = around([E+n*12], 17); P = np.column_stack([ix+X0, iy+Y0]).astype(float); dd, k = cKDTree(E).query(P); v = P-E[k]; d = (v*n[k]).sum(1); lat = np.abs(v[:, 0]*n[k][:, 1]-v[:, 1]*n[k][:, 0]); ok = (d > 0) & (d < flat+run[k]+tail) & (lat < 1.6); iy, ix, d, k = iy[ok], ix[ok], d[ok], k[ok]; z0 = Z[iy, ix]; e = d-flat; z = np.where(e <= 0, hz[k]-.02*d, hz[k]-.02*flat-(hz[k]-.02*flat-zt[k])*np.clip(e/run[k], 0, 1)); o = e-run[k]; f = np.clip(1-o/tail, 0, 1); Z[iy, ix] = np.where(o <= 0, z, np.where(rm[iy, ix], np.minimum(z0, z), np.minimum(z0, zt[k]+.05+.10*o)*(1-f*.3)+f*.3*(zt[k]-.12*o)))
        out.append(dict(kind=kind, E=E, n=n, hz=hz, flat=flat, run=run, zt=zt, L=1.5*len(E))); polys['slab'].append(Polygon(np.concatenate([E+n*(flat if kind == 'net' else 0), (E+n*(flat+run)[:, None])[::-1]])).buffer(0))
    SH = RD.shore(); E, n, hz, zt = SH['E'], SH['n'], SH['z'], np.where(SH['wd']-SH['foot'] > 3, 52.15, 51.45); zt = gf(zt, 12, mode='nearest'); run = SH['foot']-3.2; wd = SH['wd']
    iy, ix = around([E+n*13], 21); P = np.column_stack([ix+X0, iy+Y0]).astype(float); _, k = cKDTree(E).query(P); v = P-E[k]; d = (v*n[k]).sum(1); lat = np.abs(v[:, 0]*n[k][:, 1]-v[:, 1]*n[k][:, 0]); ok = (d > -.3) & (d < wd[k]) & (lat < 1.6); iy, ix, d, k = iy[ok], ix[ok], d[ok], k[ok]; h0 = hz[k]-.02*3.2; Z[iy, ix] = np.where(d <= 3.2, hz[k]-.02*d, np.where(d <= SH['foot'][k], h0-(h0-zt[k])*(d-3.2)/run[k], zt[k]-.12-(zt[k]-.12-50.98)*np.clip((d-SH['foot'][k])/np.maximum(wd[k]-SH['foot'][k], .5), 0, 1)))
    out.append(dict(kind='slabs', E=E, n=n, hz=hz, flat=3.2, run=run, zt=zt, L=1.5*len(E))); polys['slab'].append(Polygon(np.concatenate([E, (E+n*SH['foot'][:, None])[::-1]])).buffer(0)); polys['stone'].append(Polygon(np.concatenate([E+n*(SH['foot'][:, None]+.05), (E+n*(wd[:, None]+1.5))[::-1]])).buffer(0)); qy = Polygon(SH['quay']['p']); q_ = raster(qy.buffer(.8), X0, Y0, 1., Z.shape); Z[q_] = np.minimum(Z[q_], 50.4)
    E, n, hz = side([978533139, 978533138], 30, 395, extra=.25); hz = gf(hz, 4, mode='nearest'); zn = G(E[:, 0]+n[:, 0]*6, E[:, 1]+n[:, 1]*6); drop = np.clip(hz-gf(zn, 4), 1.2, 2.4); carve(E, n, hz, 1.6, np.full(len(E), 3.8), hz-drop, 'net', 5.)
    for ids, a, b, d0, d1 in (([95062065], 935, 990, 1.5, 9.), ([978533138], 165, 225, 1.5, 9.5)):
        E, n, hz = side(ids, a, b); polys['stone'].append(Polygon(np.concatenate([E+n*d0, (E+n*d1)[::-1]])).buffer(0))
    A, B, m = np.array((-51., -278.)), np.array((-33., -301.)), np.array((.78, .62)); pf = Polygon([A, B, B+m*21, A+m*21]); hp = float(np.median(G(np.array((-9., -13., -4.)), np.array((-263., -274., -250.))))); q = raster(pf.buffer(.3), X0, Y0, 1., Z.shape); Z[q] = hp; do = dist_to(q); f = (do > 0) & (do < 14) & ~rm; Z[f] = np.minimum(Z[f], hp-.1-np.where((np.column_stack([np.nonzero(f)[1]+X0, np.nonzero(f)[0]+Y0])-(A+B)/2) @ -m > .3, 2.7, 0)) if f.any() else Z[f]; return dict(quay=SH['quay'], strips=out, slab=unary_union([*polys['slab'], qy]), stone=unary_union(polys['stone']).difference(river.buffer(-1.6)).difference(qy), pad=pf, padz=hp, A=A, B=B, m=m)


def kerbed(w):
    """Бордюр только там, где он виден в панорамах: главные улицы, набережная и самый центр; остальной асфальт с грунтовой обочиной."""
    x, y = w['p'][:, 0].mean(), w['p'][:, 1].mean(); r = np.hypot(x+20, y); return w['s'] == 'asphalt' and ('абереж' in w['name'] and np.hypot(x, y) < 1300 or w['name'] == 'улица Шилова' or w['name'] == 'Советский проспект' and (r < 420 or np.hypot(x-465, y+590) < 110) or w['k'] in ('residential', 'living_street', 'tertiary') and r < 260)


if __name__ == '__main__': main()
