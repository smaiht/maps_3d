"""ArcticDEM 2 м (GeoTIFF в UTM 38N, куски от человека) -> земля без домов и деревьев, высоты домов, деревья по кронам.
  python dem2.py ustyug.json ПАПКА dtm.npz out.npz     ПАПКА: t0..t2.tif (центр), tW, tE, tS, tN.tif (края, если есть)
out: Z земля 2 м, S поверхность, w доверие 0..1, x0 y0 step; рядом out_bld.json {id: [p50, p90, клеток]} и out_trees.npy (x, y, высота, радиус кроны)"""
import sys, math, json, os, time
import numpy as np, cv2, shapely
from scipy.ndimage import percentile_filter, gaussian_filter as gf, binary_dilation, maximum_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src')]
import build_city as bc
from dem import raster, fill
from relief import X0, Y0, NX, NY
OFF = 7.41  # разница высотных систем; сдвиг в плане 3 м (дома на съёмке западнее контуров OSM)
ST = 2.; BOX = dict(t0=(568100, 6734700), t1=(568100, 6736300), t2=(568100, 6737900), tW=(567240, 6733640), tE=(573140, 6733640), tS=(568100, 6733640), tN=(568100, 6739500)); U0, V0, UW, VH = 567240, 6733640, 7200, 6600


def utm(lat, lon, cm=45):
    a = 6378137.; f = 1/298.257223563; e2 = f*(2-f); ep = e2/(1-e2); k0 = .9996; p = np.radians(lat); l = np.radians(lon-cm); N = a/np.sqrt(1-e2*np.sin(p)**2); T = np.tan(p)**2; C = ep*np.cos(p)**2; A = l*np.cos(p); M = a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-(35*e2**3/3072)*np.sin(6*p))
    return 500000+k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120), k0*(M+N*np.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))


def main():
    t0 = time.time(); say = lambda *a: print(round(time.time()-t0, 1), *a, flush=True); osm, d, dtm, out = sys.argv[1:5]; W = np.full((VH//2, UW//2), np.nan, 'f4')
    for k, (u, v) in BOX.items():
        if os.path.exists(f'{d}/{k}.tif'): a = cv2.imread(f'{d}/{k}.tif', cv2.IMREAD_UNCHANGED)[::-1]; i, j = (v-V0)//2, (u-U0)//2; W[i:i+a.shape[0], j:j+a.shape[1]] = np.where(a < 20, np.nan, a)-OFF
    xs, ys = X0+1+ST*np.arange(NX//2), Y0+1+ST*np.arange(NY//2); X, Y = np.meshgrid(xs, ys); e, n = utm(bc.LAT0+Y/bc.KY, bc.LON0+X/bc.KX); Z = cv2.remap(W, ((e-3.-U0)/2-.5).astype('f4'), ((n-V0)/2-.5).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=float('nan')); cov = np.isfinite(Z); say('покрыто', cov.mean().round(3)); sh = Z.shape
    M = np.load(dtm); g4 = lambda A, m=cv2.INTER_CUBIC: cv2.remap(A.astype('f4'), ((X-M['x0'])/4).astype('f4'), ((Y-M['y0'])/4).astype('f4'), m, borderMode=cv2.BORDER_REPLICATE); G = g4(np.nan_to_num(M['Z'], nan=50.)); wd = g4(M['wd'], cv2.INTER_LINEAR) > .5; riv = g4(M['riv'], cv2.INTER_LINEAR) > .3; els = json.load(open(osm))['elements']; B = []
    for q in els:
        if q['type'] != 'node' and 'building' in q.get('tags', {}):
            g = bc.area_of(q)
            if g is not None and g.area > 4: B.append((q['id'], g))
    R_ = lambda g: raster(g, X0+1, Y0+1, ST, sh); bl = R_(shapely.union_all([g.buffer(3.2, quad_segs=2) for _, g in B], grid_size=.05)); Zf = np.where(cov, Z, G); R = (Zf-G).astype('f4'); R = cv2.medianBlur(R, 3); say('остаток от прежней земли', np.percentile(R[cov & ~riv], [1, 10, 50, 90, 99]).round(2))
    ok = cov & ~riv & ~bl; base = percentile_filter(np.where(ok, R, 9.)[::3, ::3], 12, size=11); base = cv2.resize(np.clip(base, -4, 3.).astype('f4'), sh[::-1], interpolation=cv2.INTER_LINEAR); ok &= R < base+1.6; F = fill(R, ok); obj = np.zeros(sh, bool)
    for rad, thr in ((2, .30), (4, .40), (7, .55), (11, .75)):                             # кусты, сараи, заборы, рощи: всё, что торчит над окружением
        se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*rad+1, 2*rad+1)); q = cv2.GaussianBlur(F, (0, 0), .8); sl = np.hypot(*np.gradient(cv2.GaussianBlur(F+G, (0, 0), 2.), ST)); th = q-cv2.morphologyEx(q, cv2.MORPH_OPEN, se); m = th > thr+sl*rad*ST*.30; obj |= binary_dilation(m, iterations=1); F = fill(R, ok & ~obj)
    ok &= ~obj; say('открытая земля, доля', (ok.sum()/(cov & ~riv).sum()).round(2)); far = cv2.distanceTransform((~ok).astype('u1'), cv2.DIST_L2, 5)*ST; a = np.clip((far-14)/30, 0, 1); wood = cv2.GaussianBlur((wd & (far > 8)).astype('f4'), (0, 0), 3.); g = F+G; sm = lambda A, s_: cv2.GaussianBlur(A.astype('f4'), (0, 0), s_)
    # под сплошным лесом земля = кроны минус их высота; высота крон измерена по опушкам, поэтому край угора остаётся на месте
    wb = (wood > .5) & cov & (Zf-g > 2); can = np.where(wb, sm(np.where(wb, Zf, 0), 5.)/np.maximum(sm(wb, 5.), 1e-4), g); big = lambda A, n_: cv2.resize(cv2.dilate(A[::4, ::4], np.ones((n_, n_), 'u1')), A.shape[::-1], interpolation=cv2.INTER_LINEAR); g8 = sm(g, 3.); flat_ = big(g8, 7)+big(-g8, 7) < 3.5
    see = (wb & (far > 9) & (far < 32) & flat_)*np.exp(np.clip(can-g, 0, 28)/3.5)/50; q3 = sm(see, 60.); hc = np.clip(sm(see*(can-g), 60.)/np.maximum(q3, 1e-5), 3, 28); under = np.where(wb, can-hc, g); under = sm(np.where(wb, under, 0), 6.)/np.maximum(sm(wb, 6.), 1e-4)*wb+g*~wb; rel = big(g8, 39)+big(-g8, 39); k_ = sm(np.clip((rel-7)/6, 0, 1)*np.clip(q3/.004, 0, 1)*wb, 3.); alt = under*k_+G*(1-k_); g = g*(1-a*wood)+alt*a*wood                     # глубоко под лесом остаётся прежняя оценка
    sl = np.hypot(*np.gradient(cv2.GaussianBlur(g, (0, 0), 2.), ST)); town = cv2.GaussianBlur((cv2.morphologyEx(R_(shapely.union_all([q.buffer(16, quad_segs=1) for _, q in B], grid_size=.1)).astype('u1'), cv2.MORPH_CLOSE, np.ones((13, 13), 'u1')) > 0).astype('f4'), (0, 0), 4.); st = np.hypot(*np.gradient(cv2.GaussianBlur(g, (0, 0), 5.), ST)); kt = np.clip((st-.045)/.07, 0, 1); gt = cv2.GaussianBlur(g, (0, 0), 5.)*(1-kt)+cv2.GaussianBlur(g, (0, 0), 1.6)*kt; k = np.clip((sl-.05)/.10, 0, 1); g = cv2.GaussianBlur(g, (0, 0), 3.)*(1-k)+cv2.GaussianBlur(g, (0, 0), .9)*k; g = g*(1-town)+gt*town; edge = cv2.distanceTransform(np.pad(cov, 1).astype('u1')[1:-1, 1:-1] if cov.all() else cov.astype('u1'), cv2.DIST_L2, 5)*ST; w = np.where(cov, np.clip(edge/60, 0, 1), 0) if not cov.all() else np.ones(sh); by, bx = np.ogrid[:sh[0], :sh[1]]; w = w*np.clip(np.minimum(np.minimum(by, sh[0]-1-by), np.minimum(bx, sh[1]-1-bx))/60., 0, 1); w = np.where(riv, 0, w); np.savez_compressed(out, Z=g.astype('f4'), S=Zf.astype('f4'), w=w.astype('f4'), x0=xs[0], y0=ys[0], step=ST); say('земля', np.percentile(g[cov & ~riv], [0, 1, 50, 99, 100]).round(1), 'поправка к прежней, м', np.percentile(np.abs(F[cov & ~riv]), [50, 90, 99]).round(2))
    H = np.where(cov, Zf-g, 0).astype('f4'); O = {}
    for i, p in B:
        q = p.buffer(-1.); q = p if q.is_empty or q.area < 12 else q; b = q.bounds; j0, i0, j1, i1 = [int(v) for v in ((b[0]-xs[0])/2-1, (b[1]-ys[0])/2-1, (b[2]-xs[0])/2+3, (b[3]-ys[0])/2+3)]
        if j0 < 0 or i0 < 0 or j1 > sh[1] or i1 > sh[0] or not cov[i0:i1, j0:j1].all(): continue
        m = raster(q, xs[0]+j0*2, ys[0]+i0*2, ST, (i1-i0, j1-j0)); v = H[i0:i1, j0:j1][m]
        if len(v) >= 3: O[i] = [round(float(np.percentile(v, 50)), 2), round(float(np.percentile(v, 90)), 2), int(len(v))]
    json.dump(O, open(out[:-4]+'_bld.json', 'w')); say('высоты домов', len(O)); C = H.copy(); C[raster(shapely.union_all([g.buffer(1.4, quad_segs=1) for _, g in B], grid_size=.05), X0+1, Y0+1, ST, sh) | riv | ~cov] = 0; C = cv2.GaussianBlur(C, (0, 0), .7); T = []
    for lo, hi, r in ((1.6, 5, 1), (5, 11, 2), (11, 45, 3)): se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)).astype(bool); m = (C >= lo) & (C < hi) & (C >= maximum_filter(C, footprint=se)-1e-6); ii, jj = np.nonzero(m); T.append(np.column_stack([xs[jj], ys[ii], C[ii, jj], np.full(len(ii), r*1.6)]))
    T = np.concatenate(T); np.save(out[:-4]+'_trees.npy', T.astype('f4')); say('деревьев по кронам', [len(T), int((T[:, 2] < 5).sum()), int((T[:, 2] > 11).sum())])


if __name__ == '__main__': main()
