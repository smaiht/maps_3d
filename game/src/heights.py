"""Высота каждого дома по съёмке 2 м: поверхность = сумма размытых домов, решаем на высоты сразу все.  python heights.py ustyug.json g2.npz out.json"""
import sys, json, os, time
import numpy as np, cv2, shapely, scipy.sparse as sp, scipy.sparse.linalg as sl
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'src')]
import build_city as bc
from dem import raster
t0 = time.time(); osm, npz, out = sys.argv[1:4]; q = np.load(npz); H = q['S']-q['Z']; w = q['w']; x0, y0, sh = float(q['x0']), float(q['y0']), H.shape; B = []
for e in json.load(open(osm))['elements']:
    if e['type'] != 'node' and 'building' in e.get('tags', {}):
        g = bc.area_of(e)
        if g is not None and g.area > 9: B.append((e['id'], g, e['tags']))
def solve(SG, sel):
    I, J, V, k = [], [], [], 0; use = np.zeros(sh, bool); C = []
    for i, g, t in sel:
        b = g.bounds; p = int(SG*3/2)+2; j0, i0, j1, i1 = int((b[0]-x0)/2)-p, int((b[1]-y0)/2)-p, int((b[2]-x0)/2)+p+2, int((b[3]-y0)/2)+p+2
        if j0 < 0 or i0 < 0 or j1 > sh[1] or i1 > sh[0] or w[i0:i1, j0:j1].min() < .99 and not w[(i0+i1)//2, (j0+j1)//2] > .9: continue
        s = 4; m = raster(g, x0+j0*2-1+1/s, y0+i0*2-1+1/s, 2/s, ((i1-i0)*s, (j1-j0)*s)).astype('f4'); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), SG/2*s), (j1-j0, i1-i0), interpolation=cv2.INTER_AREA); ii, jj = np.nonzero(m > .06); I.append((ii+i0)*sh[1]+jj+j0); J.append(np.full(len(ii), k)); V.append(m[ii, jj]); C.append((i, float(m.max()), g.area)); k += 1
    I, J, V = map(np.concatenate, (I, J, V)); u, r = np.unique(I, return_inverse=True); A = sp.csr_matrix((V, (r, J)), (len(u), k)); tot = np.asarray(A.sum(1)).ravel(); wt = np.clip(tot, .1, 1); b = np.clip(H.ravel()[u], -1, 40); D = sp.diags(wt); h = sl.lsqr(sp.vstack([D @ A, sp.eye(k)*.15]), np.concatenate([wt*b, np.full(k, .15*3.5)]), iter_lim=200)[0]; return h, C, float(np.sqrt(np.mean((wt*(A @ h-b))**2)))
if __name__ == '__main__':
    if '--fit' in sys.argv:
        S = [b for b in B if abs(b[1].centroid.x-800) < 500 and abs(b[1].centroid.y+800) < 500]; print([(s, round(solve(s, S)[2], 3)) for s in (2.5, 3.5, 4.5, 5.5, 6.5)])
    h, C, r = solve(5.5, B); O = {i: [round(float(a), 2), round(m, 2)] for a, (i, m, ar) in zip(h, C)}; json.dump(O, open(out, 'w')); print('домов', len(O), 'невязка', round(r, 2), round(time.time()-t0, 1), 'с'); from collections import defaultdict
    D = defaultdict(list); [D[t['building:levels']].append(O[i][0]) for i, g, t in B if i in O and t.get('building:levels')]
    for n in sorted(D): print('этажей', n, len(D[n]), np.percentile(D[n], [10, 25, 50, 75, 90]).round(1))
