"""Рельеф города: высоты террас из статьи + линии склонов и горизонтали, прочитанные глазами с OpenTopoMap, + берега и улицы из OSM.
Результат: сетка высот 8 м, z = абсолютная высота - 60 м (центр города около нуля, межень Сухоны -9).
  python3 terrain.py ustyug.json out.npz [hill.png]
Источники: «Геоморфология», статья о террасах Великого Устюга (высоты террас и уреза); OpenTopoMap, CC-BY-SA (форма склонов);
контуры воды и улиц (c) участники OpenStreetMap, ODbL. Точность: метры в плане десятки, по высоте 1-3 м; в лесах кроны вычтены на глаз."""
import json, math, os, sys
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.ndimage import zoom, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
BASE, RIVER = 60.0, 51.0; BRIDGE = ((-2045, 1207), (-2499, 868)); DECK_W = 5.5
VIEWS = dict(C=(60.7680, 46.2860), E=(60.7640, 46.3230), N=(60.7800, 46.2900), W=(60.7470, 46.2680), S=(60.7460, 46.3260)); PXM = 2.536


def px(v, *p):
    x0, y0 = bc.xy(*VIEWS[v]); return [(x0+(a-689.5)*PXM, y0-(b-436.5)*PXM) for a, b in p]


def ll(*p): return [(*bc.xy(a, b), z) for a, b, z in p]


# ---- горизонтали и бровки: (высота, точки)
LINES = [
    # уступ II террасы к I: бровка 69 и подошва 61 (мост - Гледенская - Кирова - Красная гора)
    (68.5, px('C', (300, 283), (345, 284), (400, 262), (458, 254), (530, 250), (600, 252), (700, 256), (775, 256), (860, 256), (930, 262), (985, 240), (1050, 296), (1072, 330), (1125, 362), (1190, 418), (1232, 455))),
    (61.2, px('C', (290, 318), (340, 338), (400, 350), (470, 340), (500, 308), (560, 296), (620, 293), (700, 293), (770, 303), (860, 303), (920, 313), (972, 290), (1030, 330), (1045, 356), (1100, 397), (1160, 444), (1197, 484), (1218, 520))),
    # Красная гора: бровка и подошва, дальше на север вдоль кладбища
    (69.5, px('E', (430, 312), (453, 283), (496, 248), (524, 227), (560, 212), (602, 195), (659, 181), (692, 178), (710, 168), (718, 145), (718, 100), (714, 40), (711, 0))),
    (57.2, px('E', (448, 352), (478, 338), (500, 312), (540, 266), (604, 226), (690, 219), (732, 204), (750, 172), (751, 100), (748, 40), (745, 0))),
    (60.0, px('N', (1271, 0), (1274, 42), (1289, 124), (1292, 177), (1306, 241), (1328, 283), (1352, 354), (1380, 386), (1425, 520), (1437, 640))),
    (56.2, px('N', (1300, 0), (1304, 42), (1320, 124), (1324, 177), (1340, 241), (1360, 275), (1385, 330), (1420, 380), (1460, 520), (1462, 640))),
    (69.0, px('N', (1225, 10), (1248, 60), (1262, 120), (1272, 205), (1268, 235))),
    (69.0, px('N', (1160, 330), (1147, 407), (1143, 470), (1160, 540), (1175, 600), (1215, 650), (1280, 700), (1300, 770), (1290, 800), (1330, 830))),
    # берег ниже Набережной улицы: бровка около 60, за ней луг и пляж
    (60.0, px('C', (222, 322), (255, 347), (297, 361), (340, 386), (375, 397), (404, 432), (425, 446), (453, 443), (471, 464), (496, 489), (567, 517), (609, 535), (690, 585), (732, 602), (757, 623), (775, 652), (803, 684), (853, 708), (902, 735))),
    (55.6, px('C', (300, 392), (360, 420), (400, 455), (450, 478), (490, 515), (560, 545), (610, 565), (685, 612), (725, 630), (750, 652), (770, 680), (800, 706), (850, 728), (893, 752))),
    (53.6, px('C', (330, 470), (400, 540), (470, 600), (560, 630), (650, 668), (720, 702), (800, 722), (870, 752))),
    # II терраса у Сухоны выше моста
    (69.0, px('C', (0, 78), (50, 118), (100, 165), (150, 205), (190, 245), (225, 285), (262, 300), (300, 283))),
    # правый берег: подошва и склон холмов
    (60.0, px('W', (690, 150), (680, 165), (700, 195), (750, 228), (800, 233), (860, 206), (885, 222), (905, 255), (910, 290))),
    (59.5, px('W', (858, 430), (872, 480), (890, 560), (912, 625), (928, 690), (966, 750), (950, 830), (960, 870))),
    (56.0, px('W', (900, 215), (935, 262), (960, 320), (985, 375), (975, 400))),
    (55.5, px('W', (905, 480), (925, 560), (945, 625), (965, 690), (1000, 750), (985, 870))),
    (70.0, px('W', (700, 292), (760, 296), (800, 350), (835, 400), (845, 457), (845, 560), (868, 650), (878, 740), (890, 830))),
    (80.0, px('W', (650, 330), (690, 420), (705, 545), (750, 640), (800, 730), (825, 795), (838, 860))),
    (90.0, px('W', (470, 460), (560, 440), (605, 497), (650, 560), (680, 610), (640, 700), (600, 760), (640, 860))),
    (99.0, px('W', (465, 560), (478, 500), (520, 472), (555, 495), (575, 540), (572, 640), (560, 740))),
    # ложбина: Немчинов ручей - Смольниковское озеро - Сухона
    (56.4, px('C', (890, 440), (905, 458), (950, 490), (1010, 520), (1060, 552), (1095, 580), (1130, 575), (1165, 602))),
    (55.0, px('E', (412, 450), (432, 480), (424, 560), (432, 620), (455, 680))),
]
PTS = [
    *[(x, y, z) for v, L in dict(
        C=[(1000, 470, 61.4), (1090, 455, 61), (740, 460, 60.8), (680, 480, 60.8), (600, 400, 60.6), (560, 350, 60.8), (820, 420, 60.6), (900, 380, 60.8), (1000, 400, 61.2), (860, 600, 61.2), (950, 610, 61.2), (900, 560, 60.8), (1010, 590, 60.2), (780, 560, 61),
           (100, 700, 59.5), (50, 620, 59), (60, 650, 59), (200, 620, 53), (270, 720, 52.6), (150, 540, 53.5), (160, 760, 58.6), (260, 800, 58.8), (20, 760, 55), (350, 340, 62), (430, 300, 65)],
        E=[(350, 640, 60.4), (260, 600, 61.2), (300, 700, 60.6), (390, 760, 59.4), (350, 800, 59.2), (300, 520, 60.8), (380, 480, 59.4), (340, 420, 60.2), (480, 480, 57.0), (520, 600, 57.2), (550, 700, 57.4), (620, 780, 57.2), (520, 780, 57.2), (560, 420, 56.2), (620, 330, 55.8), (560, 300, 56.2),
           (800, 350, 55.4), (700, 450, 55.6), (700, 560, 56.4), (850, 600, 56.2), (950, 720, 56.2), (900, 200, 55.4), (1100, 250, 55), (850, 60, 55.2), (1000, 600, 54.8), (1250, 500, 55.4), (1200, 700, 54.8), (1100, 780, 54.4), (1330, 170, 57), (1290, 700, 56), (1320, 60, 56.6), (650, 60, 70), (560, 120, 70), (500, 170, 70), (430, 220, 69.8), (640, 130, 70.5)],
        N=[(40, 200, 84), (142, 150, 81), (230, 180, 78), (300, 100, 75), (330, 400, 72), (100, 480, 74.5), (50, 400, 78), (150, 560, 72.5), (310, 480, 72.5), (450, 400, 72), (600, 500, 72), (800, 300, 72), (950, 250, 71.5), (700, 400, 73), (900, 500, 71), (620, 650, 70.5), (450, 700, 70.5), (250, 650, 71), (800, 680, 70), (950, 650, 70), (1050, 750, 69.8), (1200, 720, 69.5), (1250, 600, 66), (1300, 500, 63.5), (1050, 150, 71.5), (1100, 60, 71.5), (1180, 330, 69.5), (1200, 160, 70), (1240, 420, 65.5), (1290, 380, 62), (500, 100, 73), (650, 200, 72), (720, 80, 70.5), (900, 60, 72.5), (1370, 100, 55.4), (1370, 250, 55.8), (0, 20, 89), (0, 150, 87), (60, 60, 88), (550, 560, 72)],
        W=[(520, 560, 101), (530, 700, 104), (450, 800, 101), (400, 650, 92), (300, 650, 87), (150, 780, 91), (60, 650, 84), (330, 420, 75), (250, 300, 65.5), (180, 230, 63), (60, 380, 57), (20, 480, 55.5), (100, 90, 59.4), (300, 60, 59.6), (430, 100, 60.2), (520, 60, 59.4), (600, 80, 59.6), (560, 200, 64), (620, 280, 71), (700, 330, 74), (740, 650, 79), (700, 720, 84), (650, 800, 91), (560, 850, 97), (460, 330, 72), (400, 200, 62.5), (320, 180, 61.5), (200, 420, 71), (150, 550, 78),
           (1040, 650, 54), (1200, 500, 55.6), (1150, 700, 55), (1300, 700, 54.6), (960, 240, 55), (1000, 180, 56), (870, 110, 57.2), (1000, 60, 58.6), (1100, 60, 59), (1180, 120, 59), (1250, 150, 58.4), (1150, 330, 56.6), (1200, 420, 56.6), (1000, 850, 55), (1060, 300, 56.2), (800, 100, 56), (1320, 300, 55), (1370, 500, 54.6)],
        S=[(365, 205, 58.4), (420, 420, 57.4), (500, 640, 57), (560, 760, 55.6), (600, 300, 57), (700, 500, 56.6), (850, 400, 57), (950, 300, 56), (850, 200, 56.4), (700, 100, 56.6), (950, 100, 55.4), (500, 250, 57.6), (600, 600, 56.4), (800, 620, 55.4), (1100, 200, 54.4), (1200, 50, 54.4), (1050, 380, 55.2), (900, 800, 54), (1000, 700, 53.6), (1130, 520, 53), (1330, 420, 53.6), (1340, 200, 53.4), (1300, 830, 53.4), (100, 300, 54.6), (150, 500, 54.6), (250, 700, 54.4), (60, 700, 54.8), (120, 180, 54.6), (330, 840, 53.6)],
    ).items() for a, b, z in L for x, y in px(v, (a, b))],
    *ll((60.7900, 46.2400, 106), (60.7850, 46.2400, 105), (60.7800, 46.2400, 90), (60.7900, 46.2500, 97), (60.7850, 46.2500, 96), (60.7800, 46.2500, 83), (60.7775, 46.2450, 75), (60.7715, 46.2440, 58), (60.7680, 46.2500, 58.5), (60.7665, 46.2450, 55), (60.7640, 46.2520, 58.5), (60.7610, 46.2440, 59), (60.7560, 46.2440, 60), (60.7500, 46.2420, 58.5)),
]
STREET = {'Гледенская улица': 69.4}                                                      # улица идёт по бровке


def load(osm):
    els = json.load(open(osm))['elements']; W, named = [], {}
    for e in els:
        t = e.get('tags', {})
        if t.get('natural') == 'water':
            g = bc.area_of(e)
            if g is not None and not g.is_empty: W.append((e['id'], g))
        if t.get('highway') and t.get('name') and e['type'] == 'way': named.setdefault(t['name'], []).append(LineString(bc.line_of(e['geometry'])))
    return els, W, named


def build(osm, step=8):
    els, W, named = load(osm); pad = 160; x0, y0, x1, y1 = bc.X0-pad, bc.Y0-pad, bc.X1+pad, bc.Y1+pad; nx, ny = math.ceil((x1-x0)/32)*32//step+1, math.ceil((y1-y0)/32)*32//step+1
    frame = shapely.box(x0-50, y0-50, x0+nx*step+50, y0+ny*step+50); river = unary_union([g for i, g in W if i in (915454, 19744253)]).intersection(frame); lakes = [(i, g) for i, g in W if i not in (915454, 19744253)]
    C = [np.array([(x, y, z, 1.) for x, y, z in PTS])]
    def along(l, z, w, st=10.):
        n = max(2, int(l.length/st)); p = [l.interpolate(t, normalized=True) for t in np.linspace(0, 1, n)]; C.append(np.array([(q.x, q.y, z(q) if callable(z) else z, w) for q in p]))
    for z, p in LINES: along(LineString(p), z, 3.)
    land = lambda q: not river.contains(q)
    for l in named['Гледенская улица']: along(l, STREET['Гледенская улица'], 2.)
    for l in named['Набережная улица']:                                                    # центр: улица по бровке, ниже по течению дамба
        for p in [l.interpolate(t, normalized=True) for t in np.linspace(0, 1, max(2, int(l.length/10)))]:
            s = p.x*.36-p.y*.93; z = 60.2 if p.x < -300 else 60.6 if p.y > -330 else 60.6-(-330-p.y)/340*2.2 if p.y > -670 else 58.2-min(1.2, (-670-p.y)/1500*1.2); C.append(np.array([(p.x, p.y, z, 3.)]))
    for e in els:                                                                          # дамба вдоль Сухоны
        if e.get('id') in (973257777, 973257778, 1194213104): along(LineString(bc.line_of(e['geometry'])), lambda p: 58.6-min(1.4, (-670-p.y)/1500*1.4), 4.)
        if e.get('id') == 1194213110: along(LineString(bc.line_of(e['geometry'])), 58.8, 4.)
    # ровная площадка проспекта: дома, что сделаны подробно, и дальше к собору
    a, b = np.array([-24.1, -92.8]), None
    for t in np.linspace(-420, 190, 62):
        for s in (-55, -25, 0, 9, 30, 55): p = a+AX[0]*t+AX[1]*s; C.append(np.array([(*p, 60+prof(t), 6.)]))
    C = np.concatenate(C); Z = None
    for st in (32, 16, 8):
        mx, my = (nx-1)*step//st+1, (ny-1)*step//st+1; gx, gy = x0+np.arange(mx)*st, y0+np.arange(my)*st; X, Y = np.meshgrid(gx, gy); N = mx*my; idx = np.arange(N).reshape(my, mx)
        # тонкая пластина + немного мембраны
        I, J, V = [], [], []; r = 0
        def eq(cols, vals, w):
            nonlocal r; m = cols[0].size; k = r+np.arange(m)
            for c, v in zip(cols, vals): I.append(k); J.append(c.ravel()); V.append(np.full(m, v*w))
            r += m
        eq([idx[:, :-2], idx[:, 1:-1], idx[:, 2:]], (1, -2, 1), 1.); eq([idx[:-2], idx[1:-1], idx[2:]], (1, -2, 1), 1.); eq([idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]], (1, -1, -1, 1), 1.41); mw = .16*st/32
        eq([idx[:, :-1], idx[:, 1:]], (1, -1), mw); eq([idx[:-1], idx[1:]], (1, -1), mw); nreg = r; B = [np.zeros(r)]
        fx, fy = (C[:, 0]-x0)/st, (C[:, 1]-y0)/st; ok = (fx > 0) & (fy > 0) & (fx < mx-1) & (fy < my-1); fx, fy, cz, cw = fx[ok], fy[ok], C[ok, 2], C[ok, 3]; ix, iy = fx.astype(int), fy.astype(int); u, v = fx-ix, fy-iy; k = r+np.arange(len(fx)); w = cw*(.35 if st == 32 else .8)
        for c, q in ((idx[iy, ix], (1-u)*(1-v)), (idx[iy, ix+1], u*(1-v)), (idx[iy+1, ix], (1-u)*v), (idx[iy+1, ix+1], u*v)): I.append(k); J.append(c); V.append(q*w)
        B.append(cz*w); r += len(fx)
        A = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (r, N)); rhs = np.concatenate(B); M = (A.T @ A).tocsc(); y = A.T @ rhs
        if st >= 16: Z = sl.spsolve(M, y, permc_spec='MMD_AT_PLUS_A') if False else sl.splu(M, permc_spec='MMD_AT_PLUS_A', diag_pivot_thresh=0, options=dict(SymmetricMode=True)).solve(y)
        else:
            z0 = zoom(Z.reshape(((ny-1)*step//16+1, (nx-1)*step//16+1)), 1, order=1); zz = np.zeros((my, mx)); zz[::2, ::2] = z0; zz[1::2, ::2] = (z0[1:]+z0[:-1])/2; zz[:, 1::2] = (zz[:, 2::2]+zz[:, :-2:2])/2; D = sp.diags(1/M.diagonal()); Z, info = sl.cg(M, y, zz.ravel(), maxiter=400, rtol=1e-6, M=D); print('cg', info)
        res = A[nreg:nreg+len(fx)] @ Z-cz*w; print(st, 'м: невязка по точкам, м: средн %.2f, макс %.2f' % (np.abs(res/w).mean(), np.abs(res/w).max()), flush=True)
    Z = Z.reshape(ny, nx)-BASE; XX, YY = X.ravel(), Y.ravel(); k = .8; e_ = np.clip(.5+.5*(Z+6.1)/k, 0, 1); Z = -6.1*(1-e_)+Z*e_+k*e_*(1-e_)*.5          # пойма не ниже 54 м
    # берег: от уреза вверх склоном до поверхности, посчитанной без реки; крутизна ~1:2.6, у воды положе
    shapely.prepare(river); inr = shapely.contains_xy(river, XX, YY); nearb = shapely.contains_xy(river.buffer(110), XX, YY) & ~inr; d = np.full(len(XX), 1e3); d[nearb] = shapely.distance(river, shapely.points(XX[nearb], YY[nearb])); d[inr] = 0
    cap = RIVER-BASE+.12+np.where(d < 6, d*.12, .72+(d-6)*.40); a_, b_ = Z.ravel(), cap; k = 1.2; hs = np.clip(.5+.5*(b_-a_)/k, 0, 1); Z = (b_*(1-hs)+a_*hs-k*hs*(1-hs)*.5); Z[inr] = RIVER-BASE-1.2; Z = np.maximum(Z, RIVER-BASE-1.2).reshape(ny, nx)
    # насыпь подхода к мосту на правом берегу
    tr = [LineString(bc.line_of(e['geometry'])) for e in els if e.get('tags', {}).get('highway') == 'trunk' and e['type'] == 'way' and e['id'] != 23535868]; pw = Point(BRIDGE[1]); near = unary_union(tr).intersection(pw.buffer(340)); shapely.prepare(near); m = shapely.dwithin(shapely.points(XX, YY), near, 26) & (shapely.distance(shapely.points(XX, YY), Point(BRIDGE[0])) > 480) & ~inr
    q = shapely.points(XX[m], YY[m]); s_ = np.clip(1-shapely.distance(q, pw)/330, 0, 1); d_ = shapely.distance(q, near); zf = Z.ravel(); zf[m] = np.maximum(zf[m], zf[m]*(1-s_)+DECK_W*s_-np.maximum(0, d_-8)*.55)
    lv = {}
    for i, q in lakes:                                                                     # озёра плоские, чуть ниже своего берега
        p = np.array(q.exterior.coords if q.geom_type == 'Polygon' else max(q.geoms, key=lambda s: s.area).exterior.coords); h = sample((x0, y0, step, Z), p[:, 0], p[:, 1]); lv[i] = float(np.percentile(h, 12)-.35); lv[i] = min(lv[i], -7.4) if i == 53216758 else min(lv[i], -7.6) if i == 53559287 else lv[i]
        b = q.buffer(12); m = shapely.contains_xy(b, X.ravel(), Y.ravel()).reshape(Z.shape); d = shapely.distance(q, shapely.points(X[m], Y[m])); Z[m] = np.where(d < 1, lv[i]-.8, np.minimum(Z[m], lv[i]+.15+d*.28))
    return x0, y0, step, Z, lv


AX = None
def axes():
    global AX
    import b101 as Q
    AX = (Q.T, Q.NO)


def prof(t):
    """Продольный профиль проспекта, м над 60: ровно на готовом отрезке, к собору лёгкий подъём, за площадью спуск."""
    return float(np.interp(t, [-420, -300, -180, -70, 200], [.9, 1.0, .5, 0, 0]))


def sample(T, x, y):
    x0, y0, s, Z = T[:4]; fx, fy = (np.asarray(x)-x0)/s, (np.asarray(y)-y0)/s; ix, iy = np.clip(fx.astype(int), 0, Z.shape[1]-2), np.clip(fy.astype(int), 0, Z.shape[0]-2); u, v = np.clip(fx-ix, 0, 1), np.clip(fy-iy, 0, 1)
    return Z[iy, ix]*(1-u)*(1-v)+Z[iy, ix+1]*u*(1-v)+Z[iy+1, ix]*(1-u)*v+Z[iy+1, ix+1]*u*v


if __name__ == '__main__':
    axes(); T = build(sys.argv[1]); np.savez_compressed(sys.argv[2], x0=T[0], y0=T[1], step=T[2], Z=T[3].astype('f4'), lk=np.array(list(T[4].keys())), lv=np.array(list(T[4].values()))); Z = T[3]; print(Z.shape, Z.min(), Z.max(), T[4])
    if len(sys.argv) > 3:
        import cv2
        gy, gx = np.gradient(Z, T[2]); n = np.dstack([-gx*3, -gy*3, np.ones_like(Z)]); n /= np.linalg.norm(n, axis=2)[..., None]; sh = np.clip(n @ np.array([-.5, .5, .7]), 0, 1); hue = np.clip((Z+9)/52, 0, 1); im = cv2.applyColorMap((hue*255).astype('u1'), cv2.COLORMAP_TURBO).astype(float)*(sh[..., None]*.8+.25)
        im = cv2.resize(np.clip(im, 0, 255).astype('u1')[::-1], None, fx=2, fy=2); big = cv2.resize(Z[::-1].astype('f4'), None, fx=2, fy=2)
        for lv in range(-5, 45, 5): m = ((big > lv).astype('u1')); e = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((2, 2), 'u1')); im[e > 0] = (30, 30, 30) if lv else (0, 0, 255)
        for e in json.load(open(sys.argv[1]))['elements']:
            if e.get('tags', {}).get('highway') in ('primary', 'secondary', 'tertiary', 'trunk', 'residential'): p = np.array(bc.line_of(e['geometry'])); q = np.column_stack([(p[:, 0]-T[0])/T[2]*2, (Z.shape[0]-1-(p[:, 1]-T[1])/T[2])*2]).round().astype(int); cv2.polylines(im, [q.reshape(-1, 1, 2)], False, (255, 255, 255), 1)
        cv2.imwrite(sys.argv[3], im)
