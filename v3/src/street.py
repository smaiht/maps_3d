"""Земля, бордюры, фонари, столбы, знаки, клумбы, провода и соседние дома отрезка.
Локальные оси улицы: x вдоль проспекта к площади (0 = угол дома 101), z поперёк к дому 72, y вверх."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))
import json, os, sys
from kit import *
import b101 as Q, houses as HS, street2 as W2, houses2 as H2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc

SB = .12; C0, T, NO = Q.C0, Q.T, Q.NO; X_MIN = -175
to = lambda x, y: (float((np.array([x, y])-C0) @ T), float((np.array([x, y])-C0) @ NO))
v1, v2 = np.array([.215, -.977]), np.array([-.336, .94]); X = np.array([-12.1, 9.0])


def ln(p, q, w, cap=2): return LineString([tuple(p), tuple(q)]).buffer(w, cap_style=cap)


main = box(-14, 4.3, 168, 13.7).difference(box(-.5, 4.2, 31.5, 5.3))
lanes = [ln(X, X+v1*75, 4.2), ln(X, X+v2*60, 4.0)]
drives = [ln((36.1, 5), (36.1, -1), 2.0), ln((93.2, 6), (93.4, -46), 2.1), ln((21.3, 12), (21.3, 40), 1.75), ln((118, 12), (118, 60), 4.0)]
road = unary_union([main, W2.road, *W2.drives, *lanes, *drives]); road = unary_union([road.buffer(3.2, join_style=1).buffer(-3.2, join_style=1), road]).buffer(-.6).buffer(.6)
walk0 = unary_union([W2.walk, box(-62, -3, 168, 19.6), ln(X, X+v1*75, 9.0), Polygon([tuple(X), tuple(X+v1*75), tuple(X+v1*75+np.array([15., 0])), (12, -3)]), ln(X, X+v2*60, 8.0), box(89.6, -46, 97.4, 4), box(112, 13, 168, 60)])
_p = os.environ.get('USTYUG_OSM', _ROOT+'/work/ustyug.json')
_FT = {190017320, 64195295, 973265671, 973265669, 167953478, 167953486, 167953472, 2566030, 167953479, 167953480, 190017339, 190017294, 167953483, *H2.IDS}
FOOT = [Polygon([to(*p) for p in rings(bc.area_of(e))[0]]) for e in json.load(open(_p))['elements'] if 'building' in e.get('tags', {}) and e.get('id') in _FT]
walk0 = unary_union([walk0, *[g.buffer(1.4, join_style=2) for g in FOOT]])                      # отмостка вокруг домов
PATCH = unary_union([walk0, road.buffer(.3)]).buffer(5, join_style=2).buffer(-5, join_style=2)          # без щелей между тротуаром и отмосткой
PATCH = unary_union([Polygon(p.exterior) if all(Polygon(i).area < 60 for i in p.interiors) else p for p in polys(PATCH)])
PATCH = PATCH.intersection(box(-219.5, -500, 1000, 500)); PATCH = PATCH if PATCH.geom_type == 'MultiPolygon' else unary_union([PATCH])      # до бордюра Октябрьского переулка: дальше на снимке асфальт, а плитка лежала поперёк проезжей части
beds = [box(.8, 3.45, 30.6, 5.05), box(73.4, 13.95, 114.2, 15.85), W2.bed]
grass = unary_union([W2.grass, box(23.4, 13.95, 46.2, 15.9), box(89.75, -46, 91.0, -1.5), box(95.7, -46, 97.3, -4), box(122.6, 14.4, 168, 60)])
grass = grass.difference(Polygon([to(*q) for q in ((-157.6, 50.0), (-152.8, 45.3), (-164.8, 34.0), (-169.6, 38.6))]).buffer(.01))      # плитка от тротуара к дверям дома 87
POLES = [*W2.POLES, (-25, 3.4), (9.6, 3.1), (40.3, 3.55), (70.4, 3.6), (93.0, 1.9), (119, 3.4), (146, 3.4)]
LAMPS = [*W2.LAMPS, (6.0, 14.5), (44.6, 14.75), (75.2, 16.3), (115.4, 14.6)]


def ground(f, mat, g, y, col, step=1.5, uv=None, holes=None):
    k = Frame(f.k, f.o, f.t, 0, dirt=False)
    x0, z0, x1, z1 = g.bounds; X_ = np.arange(math.floor(x0/step), math.ceil(x1/step)+1)*step; Z = np.arange(math.floor(z0/step), math.ceil(z1/step)+1)*step; shapely.prepare(g)
    for a in X_[:-1]:
        for c in Z[:-1]:
            b = box(a, c, a+step, c+step)
            if not g.intersects(b): continue
            for p in polys(b if g.contains(b) else g.intersection(b)):
                if p.area < 1e-4: continue
                v, i = tri2(p); k.raw(mat, np.column_stack([v[:, 0], np.full(len(v), y), v[:, 1]]), [[0, 1, 0]]*len(v), i[:, ::-1], col, uv(v) if uv else None, dirt=0)


def kerb(f, line, inner, h=SB+.015, w=.16, col='#d6d2c8'):
    """Бордюрный камень вдоль границы дороги."""
    p = np.asarray(line); d = np.diff(p, axis=0); l = np.hypot(*d.T)
    for a, b, dd, ll in zip(p[:-1], p[1:], d, l):
        if ll < .02: continue
        n = max(1, round(ll/1.0)); t = dd/ll; no = np.array([-t[1], t[0]])*inner
        for i in range(n):
            q0, q1 = a+dd*i/n-t*.012, a+dd*(i+1)/n+t*.012; r0, r1 = q0+no*w, q1+no*w; c = .93+.14*((q0[0]*7.3+q0[1]*3.1) % 1)
            cc = tuple(np.array(hexc(col))*c); P = lambda q, y: (q[0], y, q[1])
            A = [P(q0, h-.02), P(q1, h-.02), P(q1+no*.02, h), P(q0+no*.02, h)]
            for quad in ([P(q0, -.02), P(q1, -.02), P(q1, h-.02), P(q0, h-.02)], A, [P(q0+no*.02, h), P(q1+no*.02, h), P(r1, h), P(r0, h)], [P(q0, -.02), P(q0, h), P(r0, h), P(r0, -.02)]):
                m = np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[3], quad[0])); out = np.array([-no[0], .8, -no[1]])
                if m @ out < 0: quad = quad[::-1]
                f.quad('concrete', *quad, cc, dirt=.12)


def cpole(f, x, z, num, flag=None, h=9.2, lamp=1):
    """Круглый бетонный столб с кронштейном, фонарём, хомутами и перетяжкой."""
    f.lathe('concrete', [(.19, 0), (.19, 1.05), (.205, 1.08), (.205, 1.16), (.185, 1.2), (.115, h)], x, z, '#c9c4b6', 14); f.lathe('concrete', [(.115, h), (0, h+.03)], x, z, '#b5b0a4', 14)
    if lamp:
        s = lamp; f.tube('zinc', [(x, h-1.1, z+.13*s), (x, h+.25, z+.15*s), (x, h+.75, z+.5*s), (x, h+.98, z+1.15*s), (x, h+1.05, z+1.9*s)], .038, '#8d9396', 8)
        f.prism('zinc', box(x-.13, h+.98, x+.13, h+1.1), z+1.85*s-(.62 if s < 0 else 0), z+1.85*s+(.62 if s > 0 else 0), '#a9aeb0'); f.box('glassl', x-.1, x+.1, h+.95, h+.98, min(z+1.95*s, z+2.4*s), max(z+1.95*s, z+2.4*s), '#f3f1e6', back=True)
    for y in (3.3, 4.6, 5.9, h-1.15, h-.35): r = np.interp(y, [1.2, h], [.185, .115])+.006; f.lathe('zinc', [(r-.006, 0), (r, .005), (r, .045), (r-.006, .05)], x, z, '#6b4a3c' if y > 5 else '#8f9497', 14, y=y)
    f.box('iron', x-.55, x+.55, h-.42, h-.36, z-.03, z+.03, '#5a5450', back=True)
    for s in (-.5, -.2, .2, .5): f.lathe('trim', [(.012, 0), (.035, .03), (.03, .07), (.04, .1), (.01, .12)], x+s, z, '#e4e2dc', 8, y=h-.36)
    if num:
        g = Frame(f.k, f.o+f.t*x+f.n*z, f.t, 0, bend=None); q = lambda a, y, tx: [f.raw('decal', np.column_stack([x+.192*np.sin(v[:, 0]/.19), v[:, 1], z+.194*np.cos(v[:, 0]/.19)]), np.column_stack([np.sin(v[:, 0]/.19), 0*v[:, 0], np.cos(v[:, 0]/.19)]), i, '#6a4433', dirt=0) for v, i in [tri2(p) for p in polys(affinity.translate(a, 0, y))]]
        for y, tx in ((1.62, num), (1.38, '70')): t = glyphs(tx, 'sans', .13); b = t.bounds; q(affinity.translate(t, -(b[0]+b[2])/2, 0), y, tx)
        f.raw('decal', [(x-.07, 1.57, z+.195), (x+.07, 1.57, z+.195), (x+.07, 1.585, z+.195), (x-.07, 1.585, z+.195)], [(0, 0, 1)]*4, [[0, 1, 2], [0, 2, 3]], '#6a4433', dirt=0)
    if flag is not None:
        u = flag*.25; s = 1
        for y in (3.45, 5.75): f.tube('zinc', [(x+.12, y, z+.05), (x+.85, y, z+.05)], .012, '#a9aeb0', 5)
        n = 12
        for i in range(n):                                                             # ткань чуть надута ветром
            y0, y1 = 3.47+2.26*i/n, 3.47+2.26*(i+1)/n; w = lambda y: .09*math.sin((y-3.47)/2.26*math.pi)
            for a, b in ((0, .5), (.5, 1)):
                X0, X1 = x+.2+.6*a, x+.2+.6*b; zz = lambda e, y: z+.05+w(y)*(1+.6*math.sin(e*3))
                q = [(X0, y0, zz(a, y0)), (X1, y0, zz(b, y0)), (X1, y1, zz(b, y1)), (X0, y1, zz(a, y1))]; f.quad('banner2', *q, '#ffffff', uv=[(u+.25*a, i/n), (u+.25*b, i/n), (u+.25*b, (i+1)/n), (u+.25*a, (i+1)/n)], dirt=0)


def lamp(f, x, z):
    """Чугунный фонарь с двумя гранёными плафонами."""
    c = '#1c1e20'; f.lathe('iron', [(.17, 0), (.17, .08), (.13, .12), (.12, .5), (.14, .55), (.085, .62), (.07, .95), (.085, 1.0), (.055, 1.05), (.042, 3.1), (.06, 3.14), (.06, 3.2), (.035, 3.25), (.03, 3.75), (.05, 3.8), (0, 3.95)], x, z, c, 12, y=SB)
    for s in (-1, 1):
        f.tube('iron', [(x+s*.03, 3.1, z), (x+s*.3, 3.05, z), (x+s*.52, 3.18, z), (x+s*.58, 3.38, z)], .018, c, 6); f.tube('iron', [(x+s*(.12+.09*math.cos(t)), 3.24+.09*math.sin(t), z) for t in np.linspace(math.pi, -2.6, 13)], .01, c, 5); f.tube('iron', [(x+s*(.3+.07*math.cos(t)), 2.96+.07*math.sin(t), z) for t in np.linspace(math.pi*.5, -3.6, 11)], .01, c, 5)
        X_ = x+s*.58; f.lathe('iron', [(.02, 0), (.1, .03), (.1, .06)], X_, z, c, 6, y=3.36); f.lathe('glassl', [(.095, 0), (.175, .4)], X_, z, '#f0e2bd', 6, y=3.42); f.lathe('iron', [(.19, 0), (.2, .02), (.13, .12), (.05, .17), (.03, .24), (0, .28)], X_, z, c, 6, y=3.81)
        for i in range(6): a = i*math.pi/3; f.tube('iron', [(X_+.097*math.sin(a), 3.42, z+.097*math.cos(a)), (X_+.18*math.sin(a), 3.82, z+.18*math.cos(a))], .008, c, 4)


def face_sign(f, x, z, az, col, shape, y, parts, post=True, h=None, r=.05):
    """Щит, повёрнутый на угол az вокруг столба: parts = [(полигон, цвет)]."""
    n = f.n*math.cos(az)+f.t*math.sin(az); t = np.array([-n[1], n[0]]); g = Frame(f.k, f.o+f.t*x+f.n*z, t, 0, dirt=False)
    if post: g.tube('zinc', [(0, SB, 0), (0, h or y+.45, 0)], .038 if r is None else .035, '#8a9094', 8)
    g.prism('sign', affinity.translate(shape, 0, y), .045, .055, '#9a9fa2'); [g.quad('sign', *[(p[0], p[1]+y, .044) for p in q], '#8d9295', dirt=0) for q in []]
    for i, (p, c) in enumerate(parts): g.face('sign', affinity.translate(p, 0, y), .061+.006*i, c)
    bk = affinity.translate(affinity.scale(shape, -1, 1, origin=(0, 0)), 0, y); w = Frame(f.k, g.o, -g.t, 0, dirt=False); w.face('zinc', bk, -.045, '#8d9295'); return g


def signs(f):
    di = lambda r: ellipse(0, 0, r, r, 32); sq = lambda a: affinity.rotate(box(-a, -a, a, a), 45, origin=(0, 0)).buffer(.03)
    # остановка запрещена + эвакуатор
    x, z = -5.6, -5.2; bar = lambda a: affinity.rotate(box(-.4, -.032, .4, .032), a, origin=(0, 0)).intersection(di(.31))
    face_sign(f, x, z, -.1, '', di(.35), 2.65, [(di(.35), '#c62828'), (di(.285), '#1f4fa3'), (bar(45).union(bar(-45)), '#c62828')], h=3.05)
    tow = unary_union([box(-.2, -.06, .02, .02), box(.04, -.03, .2, .03), LineString([(-.14, .02), (.02, .1), (.1, .04)]).buffer(.012), *[ellipse(a, -.07, .025, .025) for a in (-.15, -.04, .08, .17)]]); face_sign(f, x, z, -.1, '', box(-.35, -.17, .35, .17), 2.08, [(box(-.35, -.17, .35, .17), '#22252a'), (box(-.325, -.145, .325, .145), '#f2f2f0'), (tow, '#22252a')], post=False)
    # главная дорога (сторона 74), парковка, уступите дорогу
    face_sign(f, 106.0, 16.25, -2.45, '', sq(.26), 2.75, [(sq(.26), '#f4f4f2'), (sq(.17), '#f2b31d')], h=3.2)
    P = glyphs('P', 'pt', .34); b = P.bounds; P = affinity.translate(P, -(b[0]+b[2])/2, -.17); face_sign(f, 70.4, 4.05, 1.45, '', box(-.33, -.33, .33, .33), 3.35, [(box(-.33, -.33, .33, .33), '#f2f2f0'), (box(-.305, -.305, .305, .305), '#1f5fb3'), (P, '#f7f7f5')], post=False); ar = unary_union([box(-.02, -.12, .02, .08), Polygon([(-.07, .06), (.07, .06), (0, .15)])]); face_sign(f, 70.4, 4.05, 1.45, '', box(-.17, -.17, .17, .17), 2.82, [(box(-.17, -.17, .17, .17), '#f2f2f0'), (box(-.155, -.155, .155, .155), '#1f5fb3'), (ar, '#f7f7f5')], post=False)
    tr = Polygon([(-.42, .3), (.42, .3), (0, -.42)]).buffer(.03); ti = Polygon([(-.27, .215), (.27, .215), (0, -.25)]); face_sign(f, -4.4, 20.4, .25, '', tr, 2.6, [(tr, '#c62828'), (ti, '#f4f4f2')], h=3.0); face_sign(f, -19.8, -3.4, 3.4, '', tr, 2.6, [(tr, '#c62828'), (ti, '#f4f4f2')], h=3.0)
    # коричневый туристический указатель у «Альбиона»
    g = face_sign(f, 1.6, 14.6, .9, '', box(-.02, -.02, .02, .02), 3.3, [], h=3.35)
    for i, (tx, d) in enumerate((('Успенский собор', 1), ('Музей «Дом Деда Мороза»', 1), ('Набережная р. Сухоны', -1), ('Площадь Ленина', -1))):
        y = 2.95-i*.2; s = box(0, -.08, 1.05, .08).union(Polygon([(1.05, -.08), (1.14, 0), (1.05, .08)])); s = s if d > 0 else affinity.scale(s, -1, 1, origin=(0, 0)); g.prism('sign', affinity.translate(s, 0, y), .05, .07, '#6b3f24'); g.text('sign', tx, .53*d, y-.03, .062, .078, '#f3efe6', 'pt', maxw=.92)


def planter(f, x0, x1, z0, z1, h=.55):
    c = '#8d777b'; f2 = Frame(f.k, f.o, f.t, SB)
    for z in (z0, z1): [f2.box('wood2', x, x+.1, .03, h, z-.02, z+.02, c, back=True) for x in np.arange(x0, x1-.05, .115)]
    for x in (x0, x1): [f2.box('wood2', x-.02, x+.02, .03, h, z, z+.1, c, back=True) for z in np.arange(z0, z1-.05, .115)]
    f2.box('wood2', x0-.12, x1+.12, h, h+.05, z0-.14, z0+.16, '#b96a3c', back=True); f2.box('wood2', x0-.12, x1+.12, h, h+.05, z1-.16, z1+.14, '#b96a3c', back=True); f2.box('wood2', x0-.12, x0+.16, h, h+.05, z0+.16, z1-.16, '#b96a3c'); f2.box('wood2', x1-.16, x1+.12, h, h+.05, z0+.16, z1-.16, '#b96a3c')
    k = Frame(f.k, f.o, f.t, 0, dirt=False); k.quad('soil', (x0, SB+h-.06, z1), (x1, SB+h-.06, z1), (x1, SB+h-.06, z0), (x0, SB+h-.06, z0), '#ffffff', dirt=0)


def bike_rack(f, x, z):
    for i in range(5): f.tube('iron', [(x+i*.28+.09*math.cos(t), SB+.02+(.4 if t < 3.2 else 0)*1+.18*math.sin(t), z) for t in np.linspace(0, math.pi, 9)], .012, '#3f8a72', 6)
    for y in (.1, .42): f.tube('iron', [(x-.15, SB+y, z), (x+1.3, SB+y, z)], .014, '#3f8a72', 6)
    for i in range(6): f.tube('iron', [(x-.12+i*.27, SB, z), (x-.12+i*.27, SB+.62, z)], .012, '#3f8a72', 6)


def wire(f, p, q, sag=.35, r=.009, n=14, col='#1b1c1e'):
    p, q = np.array(p, float), np.array(q, float); f.tube('wire', [tuple(p+(q-p)*t-np.array([0, 4*sag*t*(1-t), 0])) for t in np.linspace(0, 1, n)], r, col, 4)


def manhole(f, x, z, y):
    k = Frame(f.k, f.o, f.t, 0, dirt=False)
    for r, c, d in ((.42, '#4c4a47', .004), (.34, '#5b5956', .008)): v, i = tri2(ellipse(x, z, r, r, 24)); k.raw('concrete', np.column_stack([v[:, 0], np.full(len(v), y+d), v[:, 1]]), [[0, 1, 0]]*len(v), i[:, ::-1], c, dirt=0)
    for a in np.arange(-.24, .3, .12): w = math.sqrt(.3**2-a*a); k.box('concrete', x-w, x+w, y+.008, y+.018, z+a-.02, z+a+.02, '#66635f', back=True)


def garland(f, p, q, sag=.5):
    p, q = np.array(p, float), np.array(q, float); wire(f, p, q, sag, .008, col='#e9e7df'); n = int(np.linalg.norm(q-p)/.42)
    for i in range(1, n): t = i/n; c = p+(q-p)*t-np.array([0, 4*sag*t*(1-t)+.07, 0]); f.lathe('trim', [(0, 0), (.035, .02), (.04, .05), (.015, .09)], c[0], c[2], '#f4f2ea', 6, y=c[1])


def generic(k, g, fl, wall, roof, rng, frame='#eceae2', arch_=False, h0=3.35, mat='plaster', roofmat='metal', base='#a9a59c', trim_='#f2efe8'):
    """Соседний дом попроще: настоящие окна, пояса и карниз, но без индивидуальной лепнины."""
    r = rings(g)[0]; E = fl*h0+.55
    for a, b in zip(r, np.roll(r, -1, 0)):
        L = float(np.hypot(*(b-a)))
        if L < .4: continue
        f = Frame(k, a, b-a, .1); n = max(0, int(round((L-1.2)/2.5))); H = []; mid = (a+b)/2+f.n*1.2
        front = L > 3 and not g.buffer(-.2).contains(Point(mid))
        if front:
            for j in range(fl):
                y = .55+.55+j*h0; hh = 1.6 if j == 0 else 1.75
                for i in range(n):
                    cx = L*(i+.5)/n; H.append(window(f, cx, y, 1.0, hh, .12 if arch_ else 0, 2, (.32,), frame=frame, depth=.14, rmat=None)); s = arch(cx, y-.12, 1.36, hh+.32, 0).difference(arch(cx, y, 1.0, hh, .12 if arch_ else 0)); f.prism('trim' if mat == 'boards' else 'plaster', s, 0, .045, trim_); f.mould('plaster', [(0, y+hh+.2), (.1, y+hh+.25), (.1, y+hh+.32), (0, y+hh+.35)], cx-.72, cx+.72, trim_)
        f.wall(mat, box(0, .55, L, E), wall, H, step=1.6); f.wall('concrete', box(0, 0, L, .55), base, z=.05, step=2)
        for j in range(1, fl): f.mould('plaster', [(0, j*h0+.35), (.08, j*h0+.4), (.08, j*h0+.5), (0, j*h0+.55)], 0, L, trim_)
        f.mould('plaster', [(0, E-.4), (.08, E-.36), (.1, E-.2), (.28, E-.06), (.28, E), (0, E)], 0, L, trim_)
        if L > 8: pipe(f, .25, .2, E, zt=.4)
    # вальма по рёбрам: средняя ось прямоугольника
    m = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e1, e2 = m[1]-m[0], m[2]-m[1]
    if np.hypot(*e1) < np.hypot(*e2): m = np.roll(m, -1, 0); e1, e2 = m[1]-m[0], m[2]-m[1]
    fill = g.area/g.minimum_rotated_rectangle.area
    if fill > .8:
        c = m.mean(0); u = e1/np.hypot(*e1); v = e2/np.hypot(*e2); a, b = np.hypot(*e1)/2+.45, np.hypot(*e2)/2+.45; h = b*.42; P = lambda s, t, z: (*(c+u*s+v*t), z+.1); y = E+.03; q = max(0, a-b)
        F = [[P(-a, -b, y), P(a, -b, y), P(q, 0, y+h), P(-q, 0, y+h)], [P(a, b, y), P(-a, b, y), P(-q, 0, y+h), P(q, 0, y+h)], [P(a, -b, y), P(a, b, y), P(q, 0, y+h)], [P(-a, b, y), P(-a, -b, y), P(-q, 0, y+h)]]; UV = [[(-a, 0), (a, 0), (q, b*1.1), (-q, b*1.1)]]*2+[[(-b, 0), (b, 0), (0, b*1.1)]]*2
        for w, uv in zip(F, UV):
            nn = np.cross(np.subtract(w[1], w[0]), np.subtract(w[2], w[0])); s = 1 if nn[2] > 0 else -1; nn = nn*s/np.linalg.norm(nn); ix = [[0, 1, 2], [0, 2, 3]] if len(w) == 4 else [[0, 1, 2]]; k.add(roofmat, w, [nn]*len(w), uv, ix if s > 0 else [i[::-1] for i in ix], hexc(roof))
        vv = [P(-a, -b, y-.02), P(a, -b, y-.02), P(a, b, y-.02), P(-a, b, y-.02)]; k.add('boards', vv, [(0, 0, -1)]*4, [(0, 0), (2*a, 0), (2*a, 2*b), (0, 2*b)], [[0, 2, 1], [0, 3, 2]], (.6, .57, .52))
    else:
        M = bc.Mesh(); bc.hipped(M, g.buffer(.4, join_style=2), E+.13, (1, 1, 1), 0, .45); p, n, _, _ = M.arrays(); k.add(roofmat, p, n, np.column_stack([p[:, 0]*T[0]+p[:, 1]*T[1], (p[:, 0]*NO[0]+p[:, 1]*NO[1])*1.1]), np.arange(len(p)).reshape(-1, 3), hexc(roof))


from shapely.geometry import Point
NEAR = {  # id: этажи, стена, крыша, материал стены, материал крыши, арки
    167953483: (3, '#efece4', '#ffffff', 'plaster', 'metal', False), 167953468: (2, '#d8b98e', '#c99a90', 'boards', 'metalred', False), 96052014: (2, '#e9dcc0', '#ffffff', 'plaster', 'metal', False), 190017320: (1, '#efece4', '#ffffff', 'brickw', 'metal', False), 64195295: (2, '#ece7dc', '#ffffff', 'plaster', 'metal', False),
    973265671: (1, '#efece4', '#ffffff', 'plaster', 'metal', False), 973265669: (2, '#e2bd6d', '#ffffff', 'plaster', 'metalred', False),
    167953478: (1, '#b9694f', '#d9a59c', 'boards', 'metalred', False), 167953486: (1, '#b9694f', '#d9a59c', 'boards', 'metalred', False), 167953472: (2, '#e4d8c2', '#ffffff', 'plaster', 'metalred', False), 167953506: (1, '#b0a08c', '#7c8286', 'boards', 'metal', False),
    190017335: (1, '#b98a6c', '#c99a90', 'boards', 'metalred', False), 190017347: (1, '#b39678', '#c99a90', 'boards', 'metalred', False), 973265670: (1, '#d8cbb4', '#ffffff', 'plaster', 'metal', False), 167953481: (2, '#a9705a', '#c99a90', 'boards', 'metalred', False), 167953508: (2, '#e9dfcf', '#ffffff', 'plaster', 'metalred', False), 978533132: (1, '#d5b98a', '#ffffff', 'boards', 'metalred', False), 190017293: (1, '#d8cbb4', '#ffffff', 'plaster', 'metalred', False)}
OWN = [95071973, 95935881, 95071932, 95935876, 95071886, 95071952, 95935846, 95935834, 95935860, 95935871, 95071935, 95071902, 329350731, 329350739, 329350714, 2566030, 167953479, 167953480, 190017339, 190017294, 96051983, 96052035, 96052019, 96051985, 96052026, 96052034, 96051973, 96052024, 96051998, 96051971, 96051989, 630242403, 96051958, 96052007, 78446396, 96052018, 376081989, 376081987, 96052046, 96051972, 96052023, 96052031, 96052002, 96052040, 96051953, 96052003, 96052012, 678833954, 376082000, 376082002, 167429926, 678838271, 616514819, 945696323, 95071946, 95092811, 95071936, 95071880, 95092791, 95092830, 95092818, 95071884, 95071956, 95071881, 95071964, 95071914, 95071960, 95071928, 95071917, 95071896, 95935817, 95935828, 95935914, 95935897, 95935883, 95935904, 329350686, 678845173, *H2.IDS, 95071872, 95071967, 95071977, 95071923, 95935868, 95935878, 95935885, 95935859]


def build(k, osm, H=lambda x, y: 0*np.asarray(x)):
    f = Frame(k, C0, T, 0); m0 = k.mark(); base = lambda g: float(H(g.centroid.x, g.centroid.y))
    uv = lambda v: np.column_stack([np.abs(v[:, 0]+62)/235, (v[:, 1]-9)/20+.5])
    P = PATCH; R = road.intersection(P); ground(f, 'asphalt', R, 0, '#ffffff', 2.0, uv)
    lane_a = lambda v: np.column_stack([(v[:, 1]+60)/160, (v[:, 0]+12)/20+.5])
    W = P.difference(road).difference(grass).difference(unary_union(beds)).difference(box(121.2, 14.0, 168, 60))
    ground(f, 'pavers', W, SB, '#ffffff', 1.5)
    # красноватая полоса плитки вдоль бордюра и у домов
    for g in (box(31.5, 2.2, 88, 2.75), box(23.4, 17.55, 113, 18.1)): ground(f, 'pavers', g.difference(road), SB+.006, '#e0b3a5', 2.0)
    ground(f, 'grass', grass.difference(road).intersection(P), SB+.01, '#f4f2ea', 2.0)
    for b in beds: ground(f, 'soil', b, SB+.02, '#ffffff', 1.2)
    ground(f, 'pavers', box(121.2, 14.0, 168, 60).difference(grass), SB, '#ffffff', 2)
    for p in polys(road):
        for i, r in enumerate(rings(p)):
            q = np.vstack([r, r[:1]]); L = LineString(q).intersection(P.buffer(-.8))
            for s in (getattr(L, 'geoms', [L])):
                if s.is_empty or s.length < .5: continue
                c = np.asarray(s.coords)
                if len(c) > 1: kerb(f, c, -1)
    for b in beds:
        for r in rings(b): kerb(f, np.vstack([r, r[:1]]), 1, SB+.1, .08, '#dcd8ce')
    nb = len(W2.POLES)-1
    for i, (x, z) in enumerate(POLES): cpole(f, x, z, {2: '49', 3: '50', 4: '51', 5: '52'}.get(i-nb, ''), {1: 0, 2: 0, 3: 1, 4: 0, 6: 1, -1: 0, -3: 1, -5: 0}.get(i-nb))
    for x, z in LAMPS: lamp(f, x, z)
    signs(f); W2.props(f)
    for a, b in zip(POLES[:-1], POLES[1:]):
        for s in (-.5, -.2, .2, .5): wire(f, (a[0], 9.0, a[1]+s*.05), (b[0], 9.0, b[1]+s*.05), .45+.1*s)
        wire(f, (a[0], 6.3, a[1]+.15), (b[0], 6.35, b[1]+.15), .3, .012); wire(f, (a[0], 6.1, a[1]+.15), (b[0], 6.05, b[1]+.15), .4, .008)
    for a, b in (((9.6, 8.6, 3.1), (12, 7.3, 18)), ((40.3, 8.7, 3.55), (41.8, 9.3, 28)), ((40.3, 6.2, 3.55), (37, 8.0, 0)), ((70.4, 8.5, 3.6), (62, 7.4, 20)), ((9.6, 7.6, 3.1), (-14, 7.5, 30)), ((93, 8.6, 1.9), (92, 8, -46)), ((93, 8.7, 1.9), (119, 8.6, 34)), ((-25, 8.8, 3.4), (-16, 8.4, -40)), ((9.6, 8.8, 3.1), (-6, 8.2, -44))): wire(f, a, b, .7)
    garland(f, (40.3, 5.6, 3.6), (44.6, 3.9, 14.7)); garland(f, (70.4, 5.6, 3.7), (75.2, 3.9, 16.2)); garland(f, (93, 5.6, 2), (115.4, 3.9, 14.5), .8)
    planter(f, 46.6, 48.4, 13.95, 16.3); planter(f, 58.3, 60.7, 14.2, 16.6); planter(f, 71.2, 73.0, 13.95, 16.2)
    for x, z in ((38.7, 10.6), (27, 9.4), (64, 8.6), (55.2, 17.3), (80, 6.2), (30.5, 17.0)): manhole(f, x, z, SB if z > 14 else 0)
    # у «Альбиона»: велопарковка, штендер, урна
    bike_rack(f, 13.6, 16.3); g = Frame(k, C0+T*12.6+NO*15.9, T, SB); g2 = Frame(k, C0+T*12.6+NO*15.9, -T, SB)
    s = box(-.42, .35, .42, 1.85).union(ellipse(0, 1.85, .42, .3)); [q.prism('trim', s, 0, .02, '#b8c22e') for q in ()]
    b7 = Frame(k, C0+T*13.4+NO*16.1, np.array([-T[0], -T[1]])*-1, SB); m = Frame(k, C0+T*13.4+NO*15.6, -T, SB); m.prism('trim', s, 0, .02, '#c3cc3a'); m.face('trim', ellipse(0, 1.72, .33, .24), .028, '#e8e6d8'); m.text('trim', 'ГОРОД МАСТЕРОВ', 0, 1.98, .07, .028, '#7a3f1d', 'pt', maxw=.5)
    for i in range(6): m.box('trim', -.34, -.02 if i % 2 else .3, 1.25-i*.14, 1.33-i*.14, .02, .03, ('#7a4a9a', '#3f6f3a', '#b0563a')[i % 3])
    for x in (-.38, .38): m.tube('iron', [(x, 0, .01), (x, 1.9, .01)], .015, '#2a2c2e', 5)
    # соседние дома
    LITE[0] = True; data = json.load(open(osm)); rng = np.random.default_rng(3)
    for e in data['elements']:
        if e.get('id') in NEAR and 'building' in e.get('tags', {}):
            fl, w, r, mt, rm, ar = NEAR[e['id']]; g = bc.area_of(e).simplify(.05); g = max(polys(g.difference(Point(*(C0+T*-54.2+NO*-25.4)).buffer(6.9))), key=lambda q: q.area) if e['id'] == 167953508 else g; m1 = k.mark(); generic(k, g, fl, w, r, rng, arch_=ar, mat=mt, roofmat=rm); k.lift(m1, base(g))
    LITE[0] = False
    for e in data['elements']:                                                       # подземная кромка, чтобы под стеной не было щели
        if (e.get('id') in NEAR or e.get('id') in OWN) and 'building' in e.get('tags', {}):
            for r in rings(bc.area_of(e).buffer(-.25)):
                for a, b in zip(r, np.roll(r, -1, 0)):
                    if np.hypot(*(b-a)) > .1: Frame(k, a, b-a, 0, dirt=False).quad('concrete', (0, -.6, 0), (float(np.hypot(*(b-a))), -.6, 0), (float(np.hypot(*(b-a))), .1, 0), (0, .1, 0), '#8a8780')
    k.lift(m0, lambda P: H(P[:, 0], P[:, 1]))


def veg():
    """Расстановка: деревья [x, z, высота, поворот, вид], кустики клумб [x, z, y, размер, вид]."""
    r = np.random.default_rng(12); tr, tf = [], []
    A = lambda x, z, h, v: tr.append((x, z, h*r.uniform(.93, 1.07), r.uniform(0, 6.28), v))
    for x, z, h, v in ((99, -30, 13, 1), (88, -33, 14, 1), (103, -36, 13, 0), (108, -27, 11, 1), (84, -40, 15, 0), (90.2, -13.5, 2.2, 3), (96.6, -24, 9, 1),       # берёзы и липы за 103 и 107
                       (62, 46, 14, 1), (46, 44, 13, 1), (71, 47, 12, 1), (33, 46, 12, 0), (54, 49, 13, 0), (12, 52, 11, 0), (24, 41, 7, 0),                           # за домом 72
                       (126, 19, 12, 0), (133, 18, 13, 0), (140.5, 19, 12.5, 0), (148, 18, 13, 0), (156, 19, 12, 0), (129, 27, 13, 1), (137, 28, 12, 0), (146, 27, 14, 1), (154, 28, 13, 0), (163, 24, 13, 0), (131, 38, 13, 0), (143, 39, 14, 0), (155, 40, 13, 1),   # площадь Ленина
                       (124, 49, 12, 0), (136, 50, 13, 0), (150, 52, 12, 0), (165, 45, 13, 1),
                       (-8, 47, 9, 1), (8, -78, 12, 1), (-3, -92, 13, 0),
                       (30, -46, 7, 0), (52, -50, 8, 0), (66, -44, 9, 1), (110, -52, 13, 0), (125, -44, 12, 1), (140, -34, 11, 0), (160, -36, 12, 1), (84, 52, 11, 1), (100, 58, 12, 0), (112, 66, 12, 1)): A(x, z, h, v)
    for x, z in ((87, 41.5), (90.5, 42.3), (94, 42)): tr.append((x, z, 6.5, 0, 2))                                                                     # голубые ели за 74
    for i, x in enumerate(np.arange(171, 330, 9.5)): A(x, 17.5+r.uniform(-1, 1.5), 13.5, i % 2); A(x+4, 24+r.uniform(-1, 3), 15, 0); A(x+2, -3.5+r.uniform(-1.5, .5), 12.5, (i+1) % 2) if x > 215 else None; A(x+5, -26+r.uniform(-4, 3), 13, i % 2)       # дальний конец проспекта в зелени
    B = lambda x, z, s, v, y=SB+.02: tf.append((x, z, y, s*r.uniform(.8, 1.2), v))
    g = lambda x0, x1, z0, z1, st: [(x+r.uniform(-.4, .4)*st, z+r.uniform(-.4, .4)*st) for x in np.arange(x0+st/2, x1, st) for z in np.arange(z0+st/2, z1, st)]
    W2.veg(tr, B, g, r)
    for x, z in g(73.6, 114.0, 14.1, 15.7, .27):                                      # клумба у 74: серебро, сирень, рыжие пятна
        e = min(((x-84)/3.1)**2+((z-14.9)/.95)**2, ((x-102.5)/3.1)**2+((z-14.9)/.95)**2); mid = 14.75+.35*math.sin(x*.33); B(x, z, .30 if e > 1 else .27, 3 if e < 1 else 2 if z < mid else 0)
    for x, z in g(1.0, 30.4, 3.6, 4.9, .27): u = (z-3.6)/1.3+.16*math.sin(x*1.2); B(x, z, .29, 0 if u < .40 else 1 if u < .74 else 2)   # у 101
    for x0, x1, z0, z1 in ((46.8, 48.2, 14.1, 16.1), (58.5, 60.5, 14.4, 16.4), (71.4, 72.8, 14.1, 16.0)):
        for x, z in g(x0, x1, z0, z1, .3): B(x, z, .28, int(r.integers(1, 4)), SB+.5)
    for x, z in g(23.6, 46.0, 14.05, 15.8, .16): B(x, z, .075, 4)
    for x, z in g(89.8, 90.9, -40, -2, .3)+g(95.8, 97.2, -40, -5, .32): B(x, z, .13, 4)
    for x, z in g(122.7, 150, 14.5, 26, .36): B(x, z, .11, 4)
    return np.array(tr), np.array(tf)
