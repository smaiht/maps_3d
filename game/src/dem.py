"""Спутниковая поверхность (дома и кроны внутри) -> голая земля, сетка 4 м, высоты абсолютные.
  python dem.py ustyug.json dem_raw.npz dtm.npz [картинка.png]
Источник: Terrain Tiles (AWS Open Data), за 60-й широтой это ArcticDEM (Polar Geospatial Center), шаг 5 м. Дома, кроны и вода вырезаны по контурам OpenStreetMap и по форме, земля под ними достроена."""
import json, math, os, sys, time
import numpy as np, cv2, shapely, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.ndimage import map_coordinates, gaussian_filter as gf, binary_dilation, percentile_filter, minimum_filter, uniform_filter
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc
STEP = 4.; X0, Y0, X1, Y1 = -3584, -3072, 3328, 3328; RIVER = (915454, 19744253); LOW = 51.0
OUT = 24.; OX0, OY0, OX1, OY1 = -11520, -11520, 11520, 11520                         # окрестности крупной сеткой


def sampler(A, o, z):
    def f(x, y, order=3):
        lon = x/bc.KX+bc.LON0; lat = y/bc.KY+bc.LAT0; n = 2**z; u = ((lon+180)/360*n-o[0])*256-.5; v = ((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-o[1])*256-.5
        return map_coordinates(A, [v, u], order=order, mode='nearest')
    return f


def raster(g, x0, y0, st, shape):
    """Маска полигона на сетке."""
    m = np.zeros(shape, 'u1'); tr = lambda r: np.round(((np.asarray(r)[:, :2]-[x0, y0])/st)*16).astype(np.int32)
    for p in bc.polys(g): cv2.fillPoly(m, [tr(p.exterior.coords)]+[tr(i.coords) for i in p.interiors], 1, cv2.LINE_8, 4)
    return m > 0


def plate(Z, w, lam=1., mem=.02):
    """Тонкая пластина по данным Z с весами w (сетка как есть)."""
    my, mx = Z.shape; N = mx*my; idx = np.arange(N).reshape(my, mx); I, J, V = [], [], []; r = 0
    def eq(cols, vals, k):
        nonlocal r; m = cols[0].size; q = r+np.arange(m)
        for c, v in zip(cols, vals): I.append(q); J.append(c.ravel()); V.append(np.full(m, v*k))
        r += m
    eq([idx[:, :-2], idx[:, 1:-1], idx[:, 2:]], (1, -2, 1), lam); eq([idx[:-2], idx[1:-1], idx[2:]], (1, -2, 1), lam); eq([idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]], (1, -1, -1, 1), lam*1.41); eq([idx[:, :-1], idx[:, 1:]], (1, -1), mem); eq([idx[:-1], idx[1:]], (1, -1), mem)
    k = np.flatnonzero(w.ravel() > 0); I.append(r+np.arange(len(k))); J.append(k); V.append(w.ravel()[k]); b = np.zeros(r+len(k)); b[r:] = (Z.ravel()*w.ravel())[k]; r += len(k)
    A = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (r, N)); return sl.splu((A.T @ A).tocsc(), permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0, options=dict(SymmetricMode=True)).solve(A.T @ b).reshape(my, mx)


def fill(Z, ok):
    """Плавное заполнение дыр (пирамида + релаксация)."""
    V, W = [np.where(ok, Z, 0.).astype('f4')], [ok.astype('f4')]
    while min(V[-1].shape) > 4: a, b = V[-1], W[-1]; q = lambda m: cv2.resize(m, (max(1, (m.shape[1]+1)//2), max(1, (m.shape[0]+1)//2)), interpolation=cv2.INTER_AREA); w = q(b); V.append(q(a*b)/np.maximum(w, 1e-6)*(w > 1e-6)); W.append(np.minimum(1, w*2.5))
    f = V[-1]
    for a, b in zip(V[-2::-1], W[-2::-1]): f = cv2.resize(f, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR); f = a*b+f*(1-b)
    f = np.ascontiguousarray(np.where(ok, Z, f).astype('f4')); m = (~ok).astype('u1')
    for _ in range(60): cv2.copyTo(cv2.blur(f, (3, 3), borderType=cv2.BORDER_REFLECT), m, f)
    return f


def flatten(g, area, thr, q=.4):
    """Бугор, который целиком обводится маленькой замкнутой горизонталью, это куст, роща или дом: срезать до окружения. Мысы и холмы остаются."""
    lo = math.floor(np.nanmin(g)); out = np.full(g.shape, lo, 'f4')
    for t in np.arange(lo, np.nanmax(g)+q, q):
        n, lb, st, _ = cv2.connectedComponentsWithStats((g >= t).astype('u1'), connectivity=4); ok = st[:, 4] >= area; ok[0] = False; m = ok[lb]
        if not m.any(): break
        out[m] = t
    cut = g-out > thr+q; r = np.where(cut, out+q, g); m = binary_dilation(cut, iterations=2); f = gf(r, 3.); return np.where(m, np.minimum(f, g), r), cut


def shrink(Z, w, k):
    s = lambda a: a.reshape(a.shape[0]//k, k, a.shape[1]//k, k).sum((1, 3)); W = s(w); return s(Z*w)/np.maximum(W, 1e-9), W/k**2


def main():
    t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True); osm, raw, out = sys.argv[1:4]; D = np.load(raw); f14, f12 = sampler(D['z14'], D['o14'], 14), sampler(D['z12'], D['o12'], 12); els = json.load(open(osm))['elements']
    nx, ny = int((X1-X0)/STEP)//4*4, int((Y1-Y0)/STEP)//4*4; gx, gy = X0+(np.arange(nx)+.5)*STEP, Y0+(np.arange(ny)+.5)*STEP; X, Y = np.meshgrid(gx, gy); Z = f14(X, Y); sh = Z.shape; R = lambda g: raster(g, X0+STEP/2, Y0+STEP/2, STEP, sh)
    G = dict(b=[], w=[], riv=[], lake=[])
    for e in els:
        t = e.get('tags', {}); n, lu = t.get('natural'), t.get('landuse')
        if e['type'] == 'node' or not ('building' in t or n in ('wood', 'scrub', 'water', 'tree_row') or lu in ('forest', 'cemetery')): continue
        g = bc.area_of(e)
        if g is None or g.is_empty: continue
        G['b' if 'building' in t else 'riv' if e['id'] in RIVER else 'lake' if n == 'water' else 'w'].append(g)
    river, wood, blds, lake = (unary_union(G[k]) for k in ('riv', 'w', 'b', 'lake')); riv = R(river.buffer(9)); wd = R(wood.buffer(9)); bl = R(blds.buffer(5)); lk = R(lake.buffer(4)); say('контуры', sh)
    bad = binary_dilation((Z > 62) & R(river.buffer(40)) & (np.hypot(*np.gradient(Z)) > 5), iterations=2); hard = riv | bad                     # край заливки реки в исходных данных
    ok = ~(hard | wd | bl | lk); Z = np.where(hard, np.nan, Z); Zf = fill(np.nan_to_num(Z), ok); obj = np.zeros(sh, bool)
    for rad, thr in ((3, .8), (6, 1.0), (10, 1.6)):                                       # отдельные деревья, сараи, ряды: всё, что торчит над окружением
        base = gf(Zf, 5); q = (Zf-base).astype('f4'); se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*rad+1, 2*rad+1)); th = q-cv2.morphologyEx(q, cv2.MORPH_OPEN, se); slope = np.hypot(*np.gradient(gf(Zf, 2), STEP)); m = th > thr+slope*rad*STEP*.55; obj |= binary_dilation(m, iterations=1); Zf = fill(np.nan_to_num(Z), ok & ~obj)
    say('объектов вне контуров, га', round(obj.sum()*STEP**2/1e4, 1)); ok &= ~obj
    # лес: просеки и поляны видят землю, под кроной земля = верх минус высота леса у опушки
    # лес: земля затекает в контур леса снаружи, пока нет резкой ступеньки; ступенька в несколько метров = опушка
    zz = np.nan_to_num(Z, nan=0).astype('f4'); up = lambda a: cv2.resize(a.astype('f4'), (nx, ny), interpolation=cv2.INTER_CUBIC); se = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
    env = zz[::4, ::4].copy(); env[(hard | (zz < 40))[::4, ::4]] = 999; r = 15; yy, xx = np.mgrid[-r:r+1, -r:r+1]; c = np.hypot(yy, xx)*16; k = c <= r*16; P = np.pad(env, r, mode='edge'); W = np.lib.stride_tricks.sliding_window_view(P, (2*r+1, 2*r+1)); env = (W[:, :, k]+c[k]*.07).min(2); env = up(env)                    # нижняя огибающая с уклоном не круче 7%
    gm = np.hypot(*np.gradient(gf(zz, .8), STEP)); town_w = ok | (wd & ~hard & ~bl); flat = town_w & (gm < .24) & ((zz < env+1.3) | ~wd); n, lb = cv2.connectedComponents(flat.astype('u1'), connectivity=4); seed = np.bincount(lb[ok & flat], minlength=n) > 60; seed[0] = False; gr = seed[lb]; p80 = up(percentile_filter(zz[::4, ::4], 80, size=9)); gr |= wd & (gm < .3) & (zz < env+1.3) & (p80-zz > 8); gr = cv2.morphologyEx(gr.astype('u1'), cv2.MORPH_OPEN, se(1)) > 0
    can = wd & ~hard & ~gr; ext = cv2.dilate(can.astype('u1'), se(10)) > 0; more = ok & ext & ~gr; can |= more; can = binary_dilation(can, iterations=2) & ~hard & ~bl; ok = (ok | (gr & wd)) & ~can; say('под кронами, га', round(can.sum()*STEP**2/1e4), 'открыто внутри леса', round((ok & wd).sum()*STEP**2/1e4))
    z16, w16 = shrink(zz*1., ok*1., 4); g1 = up(plate(z16, np.minimum(w16, 1)*1.2, .25, .15)); dist = cv2.distanceTransform(can.astype('u1'), cv2.DIST_L2, 5)*STEP; top = gf(zz, 3); e = can & (dist > 16) & (dist < 48) & (top-g1 > 3); q = np.clip(top-g1, 3, 26); num, den = gf(np.where(e, q**4, 0), 45), gf(np.where(e, q**3, 0), 45); hh = (num+15*8)/(den+8); say('высота крон у опушек, м', np.percentile((top-g1)[e], [10, 50, 90]).round(1))
    far = can & (dist > 140); z2 = np.where(far, gf(zz, 5)-hh, zz); z16, w16 = shrink(z2, np.where(ok, 1., np.where(far, .06, 0.)), 4); g2 = up(plate(z16, np.minimum(w16, 1)*1.2, .30, .10)); g2 = np.where(can & (zz > 45), np.minimum(g2, zz+.5), g2); keep = ok; g = g2+fill(np.where(keep, zz-g2, 0), keep); wd = can
    g0 = g; g, c1 = flatten(g.astype('f4'), 1100, .7); tk = R(unary_union([shapely.LineString(bc.line_of(e['geometry'])).buffer(26) for e in els if e['type'] == 'way' and e.get('tags', {}).get('highway') == 'trunk' and 'bridge' not in e['tags']])); g = np.where(tk, g0, g); n_, c2 = flatten(-g, 60, .8); g = np.where(lk | hard, g, -n_); g = np.maximum(g, 50.); say('срезано бугров, га', round(c1.sum()*STEP**2/1e4, 1), 'ям', round(c2.sum()*STEP**2/1e4, 1))
    # город: огороды, сараи и кусты дают бугры; земля = нижняя часть высот в окне 28 м, на улицах как есть
    town = cv2.morphologyEx(R(blds.buffer(26)).astype('u1'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))) > 0; rd = R(unary_union([shapely.LineString(bc.line_of(e['geometry'])).buffer(3.5) for e in els if e['type'] == 'way' and e.get('tags', {}).get('highway') in ('trunk', 'secondary', 'tertiary', 'residential', 'unclassified') and 'bridge' not in e['tags'] and len(e['geometry']) > 1]))
    tr = gf(g, 9); q = (g-tr).astype('f4'); low = percentile_filter(np.where(rd & keep, q-.0, q), 30, size=7); low = gf(low, 1.5); st = np.hypot(*np.gradient(gf(g, 3), STEP)); k = gf((town & (st < .07)).astype(float), 2.5)*np.clip((.10-st)/.05, 0, 1); g = g*(1-k)+(tr+low+.12)*k; say('город выровнен, га', round((k > .5).sum()*STEP**2/1e4))
    # сгладить шум огородов на ровном, уступы не трогать
    sl_ = np.hypot(*np.gradient(gf(g, 2.5), STEP)); a = np.clip((sl_-.035)/.07, 0, 1); g = gf(g, 3.2)*(1-a)+gf(g, .8)*a; g = np.where(riv, np.nan, g); g = fill(np.nan_to_num(g), ~riv); say('земля', np.percentile(g[~riv], [0, 1, 50, 99, 100]).round(1))
    # окрестности
    mx, my = int((OX1-OX0)/OUT), int((OY1-OY0)/OUT); ox, oy = OX0+(np.arange(mx)+.5)*OUT, OY0+(np.arange(my)+.5)*OUT; XX, YY = np.meshgrid(ox, oy); F = f12(XX, YY)
    np.savez_compressed(out, x0=X0+STEP/2, y0=Y0+STEP/2, step=STEP, Z=g.astype('f4'), S=np.nan_to_num(Z).astype('f4'), wd=wd, keep=keep, riv=riv, fx0=OX0+OUT/2, fy0=OY0+OUT/2, fstep=OUT, F=F.astype('f4')); say('записано')
    if len(sys.argv) > 4:
        def pic(A): gy_, gx_ = np.gradient(A, STEP); n = np.dstack([-gx_*3, -gy_*3, np.ones_like(A)]); n /= np.linalg.norm(n, axis=2)[..., None]; s = np.clip(n @ np.array([-.5, .5, .7]), 0, 1); return (cv2.applyColorMap((np.clip((A-50)/60, 0, 1)*255).astype('u1'), cv2.COLORMAP_TURBO)*(s[..., None]*.8+.25)).clip(0, 255).astype('u1')[::-1]
        im = pic(g); im[raster(river, X0+STEP/2, Y0+STEP/2, STEP, sh)[::-1]] = (150, 110, 60); cv2.imwrite(sys.argv[4], im); im2 = pic(np.nan_to_num(Z, nan=50)); im2[(~keep)[::-1]] = (im2[(~keep)[::-1]]*.4+np.array([90, 90, 90])*.6); cv2.imwrite(sys.argv[4].replace('.png', '_mask.png'), im2)


if __name__ == '__main__': main()
