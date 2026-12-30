"""Посадка домов и земля по всему городу: числа и худшие места.  ./u zemcheck [сколько мест печатать=12]   Считает по work/g/w (после build), 1-2 минуты.
а) дом на дороге: площадь дома внутри проезжей части; б) посадка: пол минус готовая земля в 0,8 м от стен; в) земля у дорог: канавы и стенки за кромкой, бугры на ровном месте.
Код 1, если хуже порогов LIM: тогда не коммитить правку рельефа, контуров и дорог. Полный список мест: work/zemcheck.json"""
import json, os, pickle, sys
import numpy as np, shapely, cv2
from shapely.geometry import LineString, Polygon
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); D = ROOT+'/work/g/w/'; sys.path[:0] = [ROOT+'/game/src', ROOT+'/src']
import bldg as BG, roads as RD
LIM = json.load(open(ROOT+'/game/data/zemcheck_lim.json')) if os.path.exists(ROOT+'/game/data/zemcheck_lim.json') else {}
geo = lambda x, y: f'{x/54514.63+46.3034:.6f},{y/111425.064+60.7603:.6f}'


def bil(Z, x, y):
    fx, fy = np.asarray(x)+3584., np.asarray(y)+3072.; i, j = np.clip(fy.astype(int), 0, Z.shape[0]-2), np.clip(fx.astype(int), 0, Z.shape[1]-2); u, v = fx-j, fy-i
    return Z[i, j]*(1-u)*(1-v)+Z[i, j+1]*u*(1-v)+Z[i+1, j]*(1-u)*v+Z[i+1, j+1]*u*v


def main(n=12):
    N = BG.net(D); Z = np.load(D+'relief.npy'); W, X, B = N['W'], N['X'], N['B']; R = {}; bad = {}
    B = [b for b in B if b['g'].area > 12 and -3560 < b['g'].centroid.x < 3300 and -3050 < b['g'].centroid.y < 3300]
    # а) дома на проезжей части
    dr = [w for w in W if w['drive'] and not w['bridge'] and not w['tunnel'] and len(w['i']) > 1]; RP = [LineString(X[w['i']]).buffer(w['w']/2, cap_style='flat') for w in dr]; T = shapely.STRtree(RP); G = [b['g'].buffer(0) for b in B]; on = {}
    for a, k in T.query(G).T:
        s = G[a].intersection(RP[k]).area
        if s > on.get(a, (0, 0))[0]: on[a] = (s, k)
    main_ = {a: q for a, q in on.items() if q[0] > 1 and dr[q[1]]['k'] not in ('service', 'track')}; serv = {a: q for a, q in on.items() if q[0] > 1 and a not in main_}
    R['домов на улице, больше 1 м2'] = len(main_); R['домов на улице, больше 8 м2'] = sum(q[0] > 8 for q in main_.values()); R['домов на проездах, больше 8 м2'] = sum(q[0] > 8 for q in serv.values())
    bad['на улице'] = [(round(q[0], 1), B[a]['id'], geo(*G[a].centroid.coords[0]), dr[q[1]].get('name') or dr[q[1]]['k']) for a, q in sorted({**main_, **serv}.items(), key=lambda t: -t[1][0])]
    # б) посадка
    lo, md, hi, fr = [], [], [], []
    for g, b in zip(G, B):
        r = g.buffer(.8, join_style='mitre'); r = max(shapely.get_parts(r), key=lambda q: q.area).exterior; p = shapely.get_coordinates(shapely.line_interpolate_point(r, np.arange(0, r.length, 1.))); d = b['z']-bil(Z, p[:, 0], p[:, 1]); lo.append(np.percentile(d, 5)); md.append(np.median(d)); hi.append(np.percentile(d, 95)); fr.append((d < .05).mean())
    pit = []; road = shapely.STRtree(RP)
    for g, b in zip(G, B): r = max(shapely.get_parts(g.buffer(5.)), key=lambda q: q.area).exterior; p = shapely.get_coordinates(shapely.line_interpolate_point(r, np.arange(0, r.length, 2.))); d = bil(Z, p[:, 0], p[:, 1])-b['z']; pit.append(np.percentile(d, 30))
    # дома, построенные кодом (detail.pkl): пол из рельефа к ним не относится, смотрим сами стены: низ стен в 1,5 м от точки контура против земли там же
    DP = ROOT+'/work/g/w/detail.pkl'; cod = {k: v for k, v in pickle.load(open(DP, 'rb')).items() if isinstance(v, dict) and 'parts' in v} if os.path.exists(DP) else {}; gap = {}
    for a, (g, b) in enumerate(zip(G, B)):
        if b['id'] not in cod: continue
        v = cod[b['id']]; x0, y0, x1, y1 = g.buffer(4).bounds; M = np.full((int((y1-y0)*2)+1, int((x1-x0)*2)+1), 1e3); r = max(shapely.get_parts(g.buffer(-.1)), key=lambda q: q.area).exterior; p = shapely.get_coordinates(shapely.line_interpolate_point(r, np.arange(0, r.length, 1.5)))
        for q in v['parts']:                                                                                                                        # рёбра треугольников точками через 0,4 м, самая низкая в клетке полметра
            T3 = (q[1]+v['o'])[q[5]]
            for i_, j_ in ((0, 1), (1, 2), (2, 0)):
                A_, B_ = T3[:, i_], T3[:, j_]; n_ = np.clip(np.linalg.norm(B_-A_, axis=1)/.4, 1, 200).astype(int); e_ = np.repeat(np.arange(len(n_)), n_+1); f_ = (np.arange(len(e_))-np.repeat(np.cumsum(n_+1)-(n_+1), n_+1))/n_[e_]; P_ = A_[e_]+(B_-A_)[e_]*f_[:, None]; c_, r_ = ((P_[:, 0]-x0)*2).astype(int), ((P_[:, 1]-y0)*2).astype(int); ok = (c_ >= 0) & (r_ >= 0) & (c_ < M.shape[1]) & (r_ < M.shape[0]); np.minimum.at(M, (r_[ok], c_[ok]), P_[ok, 2])
        M = cv2.erode(M, np.ones((7, 7))); z = M[((p[:, 1]-y0)*2).astype(int), ((p[:, 0]-x0)*2).astype(int)]; z = np.where(z > 900, np.inf, z); gap[a] = z-bil(Z, p[:, 0], p[:, 1]); lo[a], md[a], hi[a], fr[a], pit[a] = .3, .3, .3, 0., 0.
    fl = {a: float((np.isfinite(q) & (q > .03)).mean()) for a, q in gap.items()}; R['построены кодом'] = len(gap); R['построенный кодом висит: низ стен выше земли'] = sum(q > .12 for q in fl.values()); bad['код висит'] = [(round(q, 2), B[a]['id'], geo(*G[a].centroid.coords[0]), '') for a, q in sorted(fl.items(), key=lambda t: -t[1]) if q > .02]
    pit = np.array(pit); lo, md, hi, fr = map(np.array, (lo, md, hi, fr)); obs_ = {i for i, o in json.load(open(ROOT+'/game/data/outlines.json')).items() if 'p' in o}; mv = np.array([str(b['id']) in obs_ for b in B])
    R['утоплено: земля выше пола у четверти стен'] = int((fr > .25).sum()); R['из них с новым контуром'] = int((fr[mv] > .25).sum()); R['домов с новым контуром'] = int(mv.sum()); R['висит: цоколь выше 1,6 м'] = int((hi > 1.6).sum()); R['висит, из них с новым контуром'] = int((hi[mv] > 1.6).sum()); R['висит кругом: середина выше 1,1 м'] = int((md > 1.1).sum())
    R['в яме: земля в 5 м от стен выше пола на 0,3 м'] = int((pit > .3).sum()); bad['в яме'] = [(round(float(pit[a]), 2), B[a]['id'], geo(*G[a].centroid.coords[0]), '') for a in np.argsort(-pit) if pit[a] > .3]
    R['пол над землёй 1/10/50/90/99 %'] = [round(float(q), 2) for q in np.percentile(md, [1, 10, 50, 90, 99])]
    bad['утоплен'] = [(round(float(lo[a]), 2), B[a]['id'], geo(*G[a].centroid.coords[0]), 'новый контур' if mv[a] else '') for a in np.argsort(lo) if fr[a] > .25]; bad['висит кругом'] = [(round(float(md[a]), 2), B[a]['id'], geo(*G[a].centroid.coords[0]), 'новый контур' if mv[a] else '') for a in np.argsort(-md) if md[a] > 1.1]; bad['висит'] = [(round(float(hi[a]), 2), B[a]['id'], geo(*G[a].centroid.coords[0]), 'новый контур' if mv[a] else '') for a in np.argsort(-hi) if hi[a] > 1.6]
    # в) поперёк дорог: профиль от кромки наружу, где рядом нет дома; овраги, дамбу и берег не считать
    keep = lambda x, y: np.ones(len(x), bool); ex = [N['river'].buffer(60), *[LineString(q['E']).buffer(40) for q in N['LV']], *[s.buffer(25) for s in N['streams']], *[g.buffer(15) for _, g, _ in N['lakes']], *[LineString(c[:, :2]).buffer(18) for c in N['rail']]]; ex = shapely.union_all(ex); shapely.prepare(ex)
    gt = shapely.STRtree(G); dit = wal = tot = 0; dl, wl = [], []; allr = shapely.union_all([p.buffer(.3) for p in RP]); shapely.prepare(allr)
    for w in dr:
        if w['k'] in ('service', 'track'): continue
        l = LineString(X[w['i']]); t = np.arange(4, l.length-4, 4.)
        if not len(t): continue
        p, q = (shapely.get_coordinates(shapely.line_interpolate_point(l, t+k)) for k in (0, .5)); u = q-p; u /= np.linalg.norm(u, axis=1)[:, None]+1e-9
        for sd in (1, -1):
            nn = np.column_stack([-u[:, 1], u[:, 0]])*sd; e = np.arange(0, 6.1, .5); Q = p[:, None]+nn[:, None]*(w['w']/2+e)[None, :, None]; far = Q[:, -1]
            ok = ~shapely.contains_xy(ex, p[:, 0], p[:, 1]) & ~shapely.contains_xy(allr, Q[:, 6, 0], Q[:, 6, 1]) & (np.abs(far[:, 0]) < 3250) & (np.abs(far[:, 1]) < 3000); Q, pp = Q[ok], p[ok]
            if not len(Q): continue
            z = bil(Z, Q[..., 0], Q[..., 1]); ln = z[:, :1]+(z[:, -1:]-z[:, :1])*e/6; dp = (ln-z)[:, 1:8].max(1); sl = np.abs(z[:, 7]-z[:, 0])/3.5; tot += len(Q); dit += (dp > .25).sum(); wal += (sl > .3).sum(); dl += [(round(float(a), 2), w.get('name') or w['k'], geo(*c)) for a, c in zip(dp, pp) if a > .45]; wl += [(round(float(a*3.5), 2), w.get('name') or w['k'], geo(*c)) for a, c in zip(sl, pp) if a > .45]
    R['кромок улиц проверено, км'] = round(tot*4/1000, 1); R['канавы глубже 0,25 м у кромки, %'] = round(100*dit/tot, 1); R['стенки круче 0,3 у кромки, %'] = round(100*wal/tot, 1); bad['канава'] = sorted(dl, reverse=True); bad['стенка'] = sorted(wl, reverse=True)
    # продольный профиль улиц: рывки
    k_ = []
    for w in dr:
        if w['k'] in ('service', 'track'): continue
        l = LineString(X[w['i']]); t = np.arange(0, l.length, 5.)
        if len(t) > 6: c = shapely.get_coordinates(shapely.line_interpolate_point(l, t)); z = bil(Z, c[:, 0], c[:, 1]); k_ += [(round(float(a), 2), w.get('name') or w['k'], geo(*q)) for a, q in zip(np.abs(z[4:]-2*z[2:-2]+z[:-4]), c[2:-2]) if abs(q[0]) < 3250 and abs(q[1]) < 3000 and not ex.contains(shapely.Point(q))]
    v = np.array([q[0] for q in k_]); R['горбы и ямы на оси больше 0,3 м на 20 м, %'] = round(100*float((v > .3).mean()), 2); bad['горб на улице'] = sorted([q for q in k_ if q[0] > .3], reverse=True)
    # бугры во дворах у домов: отклонение от сглаженной на 15 м земли
    S = Z[::2, ::2].astype('f4'); df = np.abs(S-cv2.GaussianBlur(S, (0, 0), 7.5)); c = np.array([g.centroid.coords[0] for g in G]); o = ~shapely.contains_xy(ex, c[:, 0], c[:, 1]); m = np.zeros(S.shape, 'u1'); [cv2.circle(m, (int((x+3584)/2), int((y+3072)/2)), 12, 1, -1) for x, y in c[o]]; m = m > 0; R['земля в жилых кварталах: отклонение от ровной, см'] = round(100*float(df[m].mean()), 1); R['бугры и ямы больше 0,6 м, га'] = round(float((df[m] > .6).sum())*4/1e4, 2)
    iy, ix = np.nonzero(m & (df > .6)); bad['бугор'] = sorted([(round(float(df[a, b]), 2), '', geo(b*2-3584, a*2-3072)) for a, b in zip(iy[::7], ix[::7])], reverse=True)
    f = 0
    for k, q in R.items(): x = k in LIM and q > LIM[k]; f |= x; print(('ХУЖЕ ПОРОГА ' if x else '')+f'{k}: {q}'+(f' (порог {LIM[k]})' if k in LIM else ''))
    json.dump(dict(R=R, bad=bad), open(ROOT+'/work/zemcheck.json', 'w'), ensure_ascii=False)
    for k, q in bad.items():
        if n: print(f'{k}, всего {len(q)}:', '; '.join(' '.join(map(str, t)) for t in q[:n]))
    return int(bool(f))


if __name__ == '__main__': sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 12))
