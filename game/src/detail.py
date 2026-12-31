"""Подробные дома и улица из v3 -> куски для Blender (оси мира, развёртка в метрах).  python detail.py ustyug.json DIR -> DIR/detail.pkl"""
import json, os, pickle, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); osm, d = sys.argv[1:3]; os.environ['USTYUG_OSM'] = os.path.abspath(osm); sys.path[:0] = [os.path.join(HERE, '..', '..', 'v3', 'src'), os.path.join(HERE, '..', '..', 'src')]
from kit import *
import b101 as Q, houses as HS, houses2 as H2, houses3 as H3, houses4 as H4, houses5 as H5, houses6 as H6, houses7 as H7, props as PR, street as ST, street2 as W2
import build_city as bc
Z = np.load(d+'/relief.npy', mmap_mode='r'); X0, Y0 = -3584, -3072


def H(x, y):
    fx, fy = np.asarray(x, float)-X0, np.asarray(y, float)-Y0; ix, iy = fx.astype(int), fy.astype(int); u, v = fx-ix, fy-iy; return np.asarray(Z[iy, ix]*(1-u)*(1-v)+Z[iy, ix+1]*u*(1-v)+Z[iy+1, ix]*(1-u)*v+Z[iy+1, ix+1]*u*v)


WORLD = {'paint', 'plaster', 'plasterw', 'peel', 'peel2', 'brick', 'brickp', 'brickw', 'pavers', 'grass', 'soil', 'concrete', 'boards', 'boardsv', 'boardp', 'wood', 'wood2', 'trim', 'zinc', 'iron', 'sign', 'cloth', 'dark', 'decal', 'wire', 'glow', 'glassl', 'asphalt', 'tile'}


def pack(k, o):
    out = []
    for m in k.m:
        k.m[m] = [b[:5] for b in k.m[m]]; P, N, U, C, I = k.arrays(m); l = np.linalg.norm(N, axis=1); N = np.where(l[:, None] > .1, N/np.maximum(l, 1e-9)[:, None], [[0, 0, 1.]])
        if m in WORLD and not (m == 'tile'):
            w = P[:, :2]-Q.C0; L = np.column_stack([w @ Q.T, P[:, 2], w @ Q.NO]); n = np.abs(np.column_stack([N[:, :2] @ Q.T, N[:, 2], N[:, :2] @ Q.NO])); U = np.where((n[:, 1] > np.maximum(n[:, 0], n[:, 2]))[:, None], L[:, [0, 2]], np.where((n[:, 2] >= n[:, 0])[:, None], L[:, [0, 1]], np.column_stack([L[:, 2]+.37, L[:, 1]]))); U = U[:, ::-1] if m == 'boardsv' else U
        q = np.ascontiguousarray(np.round(np.concatenate([P*1000, N*60, U*400, C[:, :3]*200], 1)).astype(np.int32)); _, ix, inv = np.unique(q.view([('', q.dtype)]*q.shape[1]).ravel(), return_index=True, return_inverse=True); I = inv.ravel()[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        if len(I): out.append((m, (P[ix]-o).astype('f4'), N[ix].astype('f4'), U[ix].astype('f4'), C[ix].astype('f4'), I.astype('i4')))
    return out


def main():
    t0 = time.time(); E = {e['id']: e for e in json.load(open(osm))['elements'] if 'building' in e.get('tags', {}) and e.get('id') in ST.OWN}; G = {i: bc.area_of(e) for i, e in E.items()}; out = {}
    names = {**H6.NAMES, **H7.NAMES, 'arcade': 'Аркада и ротонда', 'kiosk': 'Киоск «Мороженое»', 'b17': 'Летнее кафе, Красноармейская 17', 'b56': 'Красная улица 56', 'b50': 'Красная улица 50', 'b17k': 'Красная улица 17', 'b31u': 'Красная улица 31, склад на углу Кирова', 'b42': 'Красная улица 42'}; neg = {**H6.NEG, **H7.NEG, 'b56': -15, 'b50': -18, 'b42': -500, 'b17k': 95935897, 'b31u': 329350739}                      # neg: домов нет на карте, номер из outlines.json
    for fn in (Q.build, HS.b72, HS.b74, HS.b70, HS.b107, *H2.ALL, H3.b64, H3.b62, H3.b61, H3.b63, H3.b6v, H3.b4v, *H4.ALL, *H5.ALL, *H6.ALL, *H7.ALL):
        k = Kit(); fn(k); P = np.concatenate([b[0] for L in k.m.values() for b in L]); lo, hi = np.percentile(P[:, :2], [2, 98], axis=0); c = (lo+hi)/2; h = float(H(*c)); k.lift({}, h) if not hasattr(fn, 'abs') else None; pt = shapely.Point(*c); i = min(G, key=lambda j: G[j].centroid.distance(pt)) if fn.__name__ not in names else None; i = None if i in out else i; i = neg.get(fn.__name__, i); e = E.get(i); o = np.array([*c, h]); key = i or fn.__name__; out[key] = dict(id=i, name=names.get(fn.__name__) or ' '.join(x for x in (e['tags'].get('addr:street'), e['tags'].get('addr:housenumber')) if x) or fn.__name__, o=o, parts=pack(k, o)); print(fn.__name__, key, out[key]['name'], round(h, 2), sum(len(p[5]) for p in out[key]['parts']), flush=True)
    for nm, (fn, c) in PR.PL.items(): k = Kit(); fn(PR.Yard(k, H)); o = np.array([*c, float(H(*c))]); out[nm] = dict(id=None, name='Двор, '+nm, o=o, parts=pack(k, o)); print(nm, sum(len(p[5]) for p in out[nm]['parts']), flush=True)          # мелочи дворов по точкам
    k = Kit(); near = dict(ST.NEAR); ST.NEAR.clear(); ST.build(k, osm, H); o = np.array([*Q.C0, 60.]); out['street'] = dict(id=None, name='Советский проспект, улица', o=o, parts=pack(k, o)); tr, tf = ST.veg(); w = lambda a: Q.C0+np.outer(a[:, 0], Q.T)+np.outer(a[:, 1], Q.NO); out['trees'] = np.column_stack([w(tr), H(*w(tr).T), tr[:, 2:5]]); out['tufts'] = np.column_stack([w(tf), H(*w(tf).T)+tf[:, 2], tf[:, 3:5]]); print('улица', sum(len(p[5]) for p in out['street']['parts']), 'деревьев', len(tr), round(time.time()-t0, 1)); pickle.dump(out, open(d+'/detail.pkl', 'wb'), 4)


main()
