"""Дома 72, 74, 70, 107 и упрощённый 97/99. Наблюдения глазами с панорам Яндекса 22.12.2026, контуры OSM."""
from kit import *
import b101 as Q

W0, W1 = '#efede7', '#e4e2dc'
SB = .12


def canopy(f, cx, y, w, d=1.0):
    """Кованый козырёк с просечным краем."""
    n = 10; P = [(cx+w/2*math.sin(t)*1.0, y+.26*math.cos(t*1.0)) for t in np.linspace(-1.45, 1.45, n)]
    for a, b in zip(P[:-1], P[1:]): f.quad('zinc', (*a, 0), (*a, d), (*b, d), (*b, 0), '#8f9598') if False else (f.quad('zinc', (a[0], a[1], d), (b[0], b[1], d), (b[0], b[1]+.05, 0), (a[0], a[1]+.05, 0), '#9aa0a3'), f.quad('zinc', (b[0], b[1]-.01, d), (a[0], a[1]-.01, d), (a[0], a[1]+.04, 0), (b[0], b[1]+.04, 0), '#5c6164'))
    fr = Polygon([*P, *[(x, y_-.09) for x, y_ in P[::-1]]]).buffer(0); holes = [ellipse(x, np.interp(x, [p[0] for p in P], [p[1] for p in P])-.12, .032, .05, 8) for x in np.arange(P[0][0]+.05, P[-1][0], .085)]
    f.prism('iron', fr.difference(unary_union(holes)), d-.01, d+.006, '#7d8385')
    for s in (-1, 1):
        x = cx+s*(w/2-.22); f.tube('iron', [(x, y-.75, .02), (x, y+.1, .02)], .018, '#1b1c1e', 6); f.tube('iron', [(x, y+.05, .02), (x, y+.08, d*.85)], .014, '#1b1c1e', 6)
        f.tube('iron', [(x, y-.7+.62*(1-math.cos(t)), .03+.6*math.sin(t)) for t in np.linspace(0, math.pi/2, 9)], .012, '#1b1c1e', 5)
        f.tube('iron', [(x, y-.33+(.13-.012*i)*math.sin(i*.6), .2+(.13-.012*i)*math.cos(i*.6)) for i in range(11)], .009, '#1b1c1e', 5)


def leaf(f, cx, y, w, h, z, col='#3c2520'):
    """Тёмная дверь с витражом."""
    o = box(cx-w/2, y, cx+w/2, y+h); gl = ellipse(cx, y+h*.62, .13, .42).union(box(cx-.13, y+h*.42, cx+.13, y+h*.8)); lo = box(cx-.17, y+.22, cx+.17, y+.6)
    f.prism('wood2', o.difference(gl), z, z+.06, col); f.face('glass', gl, z+.03, (1, 1, 1), uv=lambda q: np.column_stack([.1+q[:, 0]*0, .1+q[:, 1]*0])); f.bevel('wood2', lo, z+.06, z+.085, .02, '#4a2f28')
    f.edges('wood2', gl, z+.03, z+.06, col, inward=True)
    f.sweep('iron', [(z+.06, -.02), (z+.085, 0), (z+.06, .02)], [(cx+.17*math.cos(t), y+h*.61+.5*math.sin(t)) for t in np.linspace(2*math.pi, 0, 21)[:-1]], '#8d7443', closed=True, caps=False)
    for t in np.linspace(-.36, .36, 4): f.tube('iron', [(cx+.1*math.cos(q), y+h*.62+t+.1*math.sin(q), z+.05) for q in np.linspace(0, 6.28, 9)], .007, '#b08d4c', 5)
    f.tube('zinc', [(cx-w*.38, y+h*.46, z+.06), (cx-w*.38, y+h*.46, z+.12), (cx-w*.38+.12, y+h*.46, z+.12)], .012, '#c9b27a', 5)


def attic72(f, cx, y, w, lines, z0=-.1):
    """Кремовый аттик с полукругом и красными буквами."""
    C = '#cbbf93'; hw = w/2; bh = .9; R0 = 1.05
    sh = box(cx-hw, y, cx+hw, y+bh).union(Polygon([(cx+R0*math.cos(t), y+bh-.1+R0*math.sin(t)) for t in np.linspace(0, math.pi, 25)]))
    pn = [box(cx-hw+.75, y+.2, cx-R0+.12, y+bh-.18), box(cx+R0-.12, y+.2, cx+hw-.75, y+bh-.18)]; mid = Polygon([(cx+(R0-.26)*math.cos(t), y+bh-.1+(R0-.26)*math.sin(t)) for t in np.linspace(0, math.pi, 25)]).union(box(cx-R0+.12, y+.2, cx+R0-.12, y+bh)); field = unary_union([*pn, mid])
    f.prism('plaster', sh.difference(field), z0-.35, z0+.12, C); f.edges('plaster', field, z0+.05, z0+.12, C, inward=True); f.face('plaster', field, z0+.05, '#f1f0ec'); f.face('plaster', sh, z0-.35, C)
    top = [(cx-hw, y+bh), (cx-R0, y+bh)]; arcp = [(cx+R0*math.cos(t), y+bh-.1+R0*math.sin(t)) for t in np.linspace(math.pi-.1, .1, 21)]
    for q in (top, arcp, [(cx+R0, y+bh), (cx+hw, y+bh)]): f.sweep('plaster', [(z0-.38, 0), (z0+.14, 0), (z0+.2, .04), (z0+.2, .1), (z0-.38, .1)], q, C)
    for s in (-1, 1): f.box('plaster', cx+s*(hw-.3)-.3, cx+s*(hw-.3)+.3, y, y+bh, z0+.12, z0+.2, C); f.box('plaster', cx+s*(hw-.3)-.36, cx+s*(hw-.3)+.36, y+bh-.02, y+bh+.12, z0-.4, z0+.27, C)
    f.quad('zinc', (cx-hw-.05, y-.16, z0+.75), (cx+hw+.05, y-.16, z0+.75), (cx+hw+.05, y+.03, z0+.1), (cx-hw-.05, y+.03, z0+.1), '#5f8096')
    # крыша-люкарна за полукругом
    P = [(cx+R0*math.cos(t), y+bh+R0*math.sin(t)) for t in np.linspace(math.pi, 0, 13)]
    for a, b in zip(P[:-1], P[1:]): f.quad('metal', (*a, z0-.35), (*b, z0-.35), (cx+(b[0]-cx)*.6, max(y+bh, b[1]), z0-2.6), (cx+(a[0]-cx)*.6, max(y+bh, a[1]), z0-2.6), '#ffffff', uv=[(a[0], 0), (b[0], 0), (b[0], 2), (a[0], 2)], dirt=0)
    RED = '#a52a22'
    arc, *rest = lines; n = len(arc); g = [glyphs(c, 'slav', .165) for c in arc]; ws = [q.bounds[2]-q.bounds[0] for q in g]; tot = sum(ws)+.05*(n-1); rr = .57; a = math.pi/2+tot/2/rr; yc = y+bh-.12
    for q, w_ in zip(g, ws):
        a -= w_/2/rr; b = q.bounds; q = affinity.rotate(affinity.translate(q, -(b[0]+b[2])/2, 0), math.degrees(a)-90, origin=(0, 0)); f.prism('trim', affinity.translate(q, cx+rr*math.cos(a), yc+rr*math.sin(a)), z0+.09, z0+.15, RED); a -= (w_/2+.05)/rr
    if len(rest) == 2: f.text('trim', rest[0], cx, y+bh-.04, .16, z0+.09, RED, 'slav', .06); f.text('trim', rest[1], cx, y+.38, .22, z0+.09, RED, 'slav', .06, maxw=1.75)
    else: f.text('trim', rest[0], cx, y+.42, .3, z0+.09, RED, 'slav', .06, maxw=1.6)


def b72(k):
    A, Bq = np.array([19.1, -162.3]), np.array([-20.7, -122.5]); L = float(np.hypot(*(Bq-A))); f = Frame(k, A, Bq-A, SB); J = 33.4; PK = '#d08c7e'; BR = '#7a4037'
    # ---- низкая часть 0..33.4
    E = 2.9; H = []
    def wide(cx, w, y, h, cols, frame='#e8e6e0', case=BR, rows=(.26,), colw=None, dark=None):
        H.append(window(f, cx, y, w, h, 0, cols, rows, frame=frame, depth=.16, colw=colw, dark=dark, sill=None)); g = box(cx-w/2-.1, y-.1, cx+w/2+.1, y+h+.1).difference(box(cx-w/2, y, cx+w/2, y+h)); f.prism('trim', g, 0, .035, case); f.box('trim', cx-w/2-.14, cx+w/2+.14, y-.14, y-.09, 0, .09, case)
    def shop(cx, w):
        H.append(window(f, cx, .72, w, 1.25, 0, 1, (), frame='#23272a', depth=.14, sill=None, dark=6, bar=.03)); g = box(cx-w/2-.09, .63, cx+w/2+.09, 2.06).difference(box(cx-w/2, .72, cx+w/2, 1.97)); f.prism('trim', g, 0, .04, '#26292c')
        f.text('trim', 'Трапеzа'.replace('z', 'z'), cx, 1.34, .2, -.1, '#b03a55', 'script', .006, maxw=w*.72); f.prism('trim', LineString([(cx-.35, 1.29), (cx+.45, 1.25)]).buffer(.016), -.1, -.094, '#b03a55')
    shop(2.45, 1.6); shop(4.5, 1.55); wide(11.95, 2.3, .72, 1.28, 4, colw=(.2, .29, .2, .31), rows=(.0,)); wide(15.2, 1.25, .72, 1.28, 3, colw=(.33, .33, .34)); wide(21.15, 1.9, .72, 1.28, 4, colw=(.17, .33, .33, .17), dark=5); wide(25.9, 1.85, .72, 1.28, 4, colw=(.22, .28, .28, .22), dark=5); wide(31.4, .78, .68, 1.3, 1, rows=(.28,), dark=2)
    D = [6.45, 17.0, 30.2]
    for cx in D: g = box(cx-.55, .03, cx+.55, 2.12); H.append(g); f.edges('peel', g, -.2, 0, W1, inward=True); canopy(f, cx, 2.28, 2.35)
    leaf(f, 17.0, .05, 1.04, 2.05, -.2); leaf(f, 30.2, .05, 1.04, 2.05, -.2, '#2f2422'); f.face('dark', box(5.9, .03, 7.0, 2.12), -.55, '#1d1a19'); f.box('concrete', 5.9, 7.0, 0, .05, -.6, 0, '#9c968c')
    r = Frame(k, f.o+f.t*5.88, f.n, SB); r2 = Frame(k, f.o+f.t*5.84+f.n*1.06, -f.n, SB); leaf(r, .55, .05, 1.0, 2.05, 0); leaf(r2, .53, .05, 1.0, 2.05, 0)      # распахнутая створка
    f.wall('peel', box(0, .36, 3.3, E-.08).union(box(3.3, 2.5, J, E-.08)), W0, H, step=.5); f.wall('peel2', box(3.3, .36, J, 2.5), W0, H, step=.5); f.wall('brickp', box(0, 0, J, .36), PK, [h for h in H if h.bounds[1] < .3], z=.05, step=.7); f.quad('brickp', (0, .36, .05), (J, .36, .05), (J, .4, 0), (0, .4, 0), PK)
    for i, y in enumerate((.56, .78, 1.02, 1.26, 1.5, 1.74, 1.98)):                    # обшивка горизонтальными тягами
        for l, rr in ((7.1, 8.1), (13.4, 14.4), (18.2, 19.95), (22.3, 24.7), (27.1, 29.5), (32.0, J)): f.mould('peel', [(0, y), (.022, y+.01), (.022, y+.045), (0, y+.06)], l, rr, W0, caps=False)
    f.mould('peel', [(0, E-.42), (.05, E-.4), (.05, E-.3), (.1, E-.27), (.1, E-.17), (.16, E-.14), (.16, E-.05), (0, E-.05)], 0, J, W0)
    f.box('trim', 8.15, 10.65, .8, 2.02, 0, .06, '#6b6a33'); f.quad('banner', (8.22, .87, .066), (10.58, .87, .066), (10.58, 1.95, .066), (8.22, 1.95, .066), '#ffffff', uv=[(0, .5), (.5, .5), (.5, 1), (0, 1)])
    f.quad('banner', (7.3, 1.0, .03), (7.85, 1.0, .03), (7.85, 2.02, .03), (7.3, 2.02, .03), '#ffffff', uv=[(.5, .5), (.75, .5), (.75, 1), (.5, 1)]); f.quad('banner', (15.65, 1.02, .05), (16.2, 1.02, .05), (16.2, 2.0, .05), (15.65, 2.0, .05), '#ffffff', uv=[(.75, .5), (1, .5), (1, 1), (.75, 1)])
    f.box('trim', 18.0, 18.5, 1.52, 1.86, 0, .03, '#6d6a62'); f.box('trim', 28.95, 29.25, 1.42, 1.84, 0, .02, '#222427'); f.box('iron', 28.05, 28.12, 1.8, 2.6, .1, .55, '#17191b', back=True)
    ac(f, .85, 1.98, .8, .56, .1); ac(f, 13.95, 2.0, .8, .62, .1); ac(f, 27.35, 2.02, .75, .55, .1); Q.bin_(f, 29.1, 0, .35)
    # ---- гладкая часть с бордовыми окнами, 33.4..L
    E2 = 3.5; H2 = []; zz = .06
    g = f.sub(dz=zz); X = [35.35, 37.5, 39.65, 41.8, 43.95, 46.1, 48.3, 50.45, 52.6]
    for i, cx in enumerate(X):
        w = .92 if i % 2 == 0 else 1.18; H2.append(window(g, cx, .78, w, 1.55, .16, 2, (.32, .5) if False else (.33,), frame='#e6e4dd', depth=.15, colw=(.45, .55), sill='#6d2a28', sillout=.06)); surround(g, cx, .78, w, 1.55, .16, .09, .035, '#6e2624', 'trim', prof=[(0, 0), (.03, 0), (.03, .09), (0, .09)])
        fr = arc_path(cx, .78, w+.34, 1.55+.2, .2, 14); g.sweep('peel', [(0, 0), (.03, 0), (.03, .1), (0, .1)], fr[1:-1], W0)
        g.box('trim', cx-w*.42, cx-w*.05, 1.3, 1.34, -.1, -.065, '#e6e4dd')
    g.wall('peel2', box(J, .36, L, E2-.1), W0, H2, step=.5); g.wall('brickp', box(J, 0, L, .36), PK, z=.05, step=.7); g.quad('brickp', (J, .36, .05), (L, .36, .05), (L, .4, 0), (J, .4, 0), PK); g.quad('peel2', (J, 0, -.4), (J, 0, 0), (J, E2, 0), (J, E2, -.4), W0)
    g.mould('peel2', [(0, E2-.62), (.04, E2-.6), (.04, E2-.46), (.09, E2-.44), (.09, E2-.3), (.15, E2-.27), (.15, E2-.13), (.24, E2-.1), (.24, E2), (0, E2)], J, L, W0)
    for x in (J+.45, L-.45): g.box('plaster', x-.36, x+.36, E2-.02, E2+.75, -.5, .12, '#c9bd92', back=True); g.box('plaster', x-.44, x+.44, E2+.75, E2+.9, -.58, .2, '#c9bd92', back=True); g.tube('zinc', [(x, E2+.9, -.1), (x, E2+1.1, 0), (x-.05, E2+1.25, .25)], .02, '#6d7072', 5); g.box('zinc', x-.2, x+.12, E2+1.2, E2+1.42, .12, .42, '#8f9496', back=True)
    ac(g, 34.45, 2.55, .85, .7, .1); ac(g, 49.4, 2.5, .7, .5, .1); pipe(g, J+.05, 2.2, E2+.05, z=.12, zt=.35)
    attic72(f, 16.95, E+.2, 7.1, ('РУССКАЯ', 'КУХНЯ')); attic72(f, 43.95, E2+.15, 7.2, ('РЕСТОРАН', 'НА', 'УСПЕНСКОЙ'))
    g.box('trim', L-.75, L-.35, 1.9, 2.2, 0, .02, '#2b57a5'); g.text('trim', '72', L-.55, 1.96, .17, .028, '#ffffff', 'pt')
    # боковая стена к дому 70 и задняя
    s = Frame(k, Bq+f.n*zz, -f.n, SB); s.wall('peel2', box(0, 0, 22.5, E2), W0, step=1.2); s.quad('peel2', (0, E2, 0), (15.2, E2, 0), (7.6, 7.4, 0), (7.6, 7.4, 0), W0)
    f.quad('peel', (L, 0, -16), (0, 0, -16), (0, E+.6, -16), (L, E+.6, -16), W1)
    # ---- крыша: скаты, вальма у 74, ступень на стыке
    m = -8.2; R = 7.55
    def slope(x0, x1, y, o, xr0, xr1, mat):
        a, b, c, d = (x0, y, o), (x1, y, o), (xr1, R, m), (xr0, R, m); l = math.hypot(o-m, R-y); f.quad(mat, a, b, c, d, '#ffffff', uv=[(x0, 0), (x1, 0), (xr1, l), (xr0, l)], dirt=0)
        for x in np.arange(x0+.3, x1, .62):
            t = 1 if xr0 <= x <= xr1 else max(0, (x-x0)/(xr0-x0)) if x < xr0 else max(0, (x1-x)/(x1-xr1)); f.tube('zinc', [(x, y+.02, o), (x, y+.02+(R-y)*t, o+(m-o)*t)], .017, '#9aa2a6', 4)
        f.box('zinc', x0, x1, y-.06, y+.005, o-.02, o+.01, '#7f878b', step=5); f.quad('boards', (x0, y-.06, 0), (x1, y-.06, 0), (x1, y-.05, o), (x0, y-.05, o), '#8f8a80')
    slope(0, J, E, .55, 6.5, J, 'metalrust'); slope(J, L+.25, E2+.02, .42, J, L-7.0, 'metalrust')
    f.raw('metalrust', [(0, E, -17), (0, E, .55), (6.5, R, m)], [np.array([-(R-E), 6.5, 0])/np.hypot(R-E, 6.5)]*3, [[0, 1, 2]], '#ffffff', uv=[(0, 0), (17, 0), (8, 8)], dirt=0)
    f.raw('metalrust', [(L+.25, E2, .42), (L+.25, E2, -17), (L-7.0, R, m)], [np.array([R-E2, 7.2, 0])/np.hypot(R-E2, 7.2)]*3, [[0, 1, 2]], '#ffffff', uv=[(0, 0), (17, 0), (8, 8)], dirt=0)
    f.quad('metal', (L, E, -17), (0, E, -17), (6.5, R, m), (L-7, R, m), '#ffffff', uv=[(0, 0), (L, 0), (L-7, 10), (7, 10)], dirt=0)
    f.raw('brick', [(J, E, .5), (J, E2+.02, .42), (J, R, m), (J, R-.05, m)], [(-1, 0, 0)]*4, [[0, 1, 2]], '#b9a08c')
    for x, z, y in ((3.0, -6.5, 6.6), (11.6, -7.4, 7.0), (20.5, -7.8, 7.3), (45.5, -7.9, 7.3)): f.box('zinc', x-.18, x+.18, y, y+1.35, z-.18, z+.18, '#8fa0ab', back=True); f.lathe('zinc', [(.1, 0), (.1, .25), (.2, .3), (.02, .42)], x, z, '#777f84', 8, y=y+1.35)
    Q.antenna(f, 24.5, 8.1, -8.0); Q.antenna(f, 26.0, 7.9, -8.3); f.tube('boards', [(37.4, 7, -9), (37.4, 9.4, -9)], .07, '#4b4640', 6); f.box('boards', 36.9, 37.9, 9.0, 9.1, -9.05, -8.95, '#4b4640', back=True)


def urn(f, x, y, z, col=W0, s=1.):
    f.lathe('plaster', [(r*s, h*s) for r, h in ((.2, 0), (.2, .06), (.1, .1), (.08, .18), (.2, .34), (.25, .5), (.22, .62), (.13, .68), (.17, .72), (.15, .8), (.06, .92), (.08, .97), (.02, 1.08))], x, z, col, 12, y=y)


def relief(f, x0, x1, y0, y1, z, seed, col=W0, d=.035):
    """Лепной узор: завитки в прямоугольнике."""
    r = np.random.default_rng(seed); cx, cy = (x0+x1)/2, (y0+y1)/2; w, h = (x1-x0)/2, (y1-y0)/2; P = [(z, -.017), (z+d, -.006), (z+d, .006), (z, .017)]
    for s in (-1, 1):
        for i, q in enumerate((.2, .5, .8)):
            c = (cx+s*w*q, cy+h*(.12 if i % 2 else -.1)); R = min(h*.8, w*.19); g = 1 if i % 2 else -1; pts = [(c[0]+s*R*(1-t/8.5)*math.cos(g*t+q*3), c[1]+R*(1-t/8.5)*math.sin(g*t+q*3)) for t in np.linspace(0, 6.6, 13)]; f.sweep('plaster', P[::-1] if s > 0 else P, pts, col, caps=False)
            for u in (-1, 1): f.lathe('plaster', [(0, 0), (.028, .02), (.028, .05), (0, .075)], cx+s*w*(q+.15), z, col, 6, half=True, y=cy+u*h*.55-.035)
    f.lathe('plaster', [(.0, 0), (.05, .01), (.05, .08), (0, .1)], cx, z, col, 8, half=True, y=cy-.05)


def b74(k):
    A, Bq = np.array([41.2, -184.0]), np.array([19.1, -162.3]); L = float(np.hypot(*(Bq-A))); f = Frame(k, A, Bq-A, SB); E = 8.55; Z = '#7d8288'
    def facade(g, L, X, pipes, att, ob):
        H = []; seed = 0
        for i, cx in enumerate(X):
            H.append(window(g, cx, 3.88, .98, 2.2, 0, 2, (.3,), frame='#dcd8cf', depth=.22, colw=(.5, .5))); H.append(window(g, cx, .92, 1.08, 1.4, 0, 2, (.42,), frame='#dcd8cf', depth=.2))
            surround(g, cx, 3.88, .98, 2.2, 0, .2, .05, W0, 'plaster', prof=[(0, 0), (.04, 0), (.05, .07), (.03, .1), (.05, .16), (.05, .2), (0, .2)])
            g.mould('plaster', [(0, 6.92), (.06, 6.94), (.08, 7.02), (.17, 7.08), (.17, 7.15), (0, 7.19)], cx-.78, cx+.78, W0); g.box('plaster', cx-.62, cx+.62, 6.86, 6.92, 0, .05, W0)
            relief(g, cx-.52, cx+.52, 6.44, 6.76, 0, i)
            # балясины
            for j in range(6): baluster(g, cx-.45+.18*j, 3.27, .4, .045, W0)
            g.box('plaster', cx-.66, cx+.66, 3.67, 3.84, 0, .13, W0); g.box('plaster', cx-.66, cx+.66, 3.17, 3.27, 0, .13, W0)
            for s in (-1, 1): g.box('plaster', cx+s*.62-.06, cx+s*.62+.06, 3.27, 3.67, 0, .11, W0)
            # лепной кронштейн под балюстрадой
            g.mould('plaster', [(0, 2.98), (.1, 3.0), (.14, 3.08), (.2, 3.12), (.2, 3.17), (0, 3.18)], cx-.76, cx+.76, W0)
            g.prism('plaster', Polygon([(cx-.55, 2.98), (cx-.42, 2.62), (cx-.2, 2.62), (cx-.1, 2.46), (cx+.1, 2.46), (cx+.2, 2.62), (cx+.42, 2.62), (cx+.55, 2.98)]), 0, .05, W0); relief(g, cx-.45, cx+.45, 2.62, 2.95, .05, i+40)
            for s in (-1, 1): g.lathe('plaster', [(0, 0), (.06, .05), (.08, .16), (.05, .3), (.09, .4)], cx+s*.62, .03, W0, 8, half=True, y=2.58)
            g.quad('stain', (cx-.6, 2.98, .205), (cx+.6, 2.98, .205), (cx+.6, 3.18, .205), (cx-.6, 3.18, .205), '#b98a62', uv=[(cx*.31, 0), (cx*.31+.5, 0), (cx*.31+.5, .2), (cx*.31, .2)])
        xs = sorted(X); eds = [.2]+sum([[c-.78, c+.78] for c in xs], [])+[L-.2]
        for l, r in zip(eds[::2], eds[1::2]):
            if r-l < .25: continue
            for y in (.82, 1.24, 1.66, 2.08, 2.5): g.bevel('plaster', box(l+.08, y, r-.08, y+.12), 0, .045, .02, W0)
        g.wall('plasterw', box(0, .5, L, E-.3), W0, H, step=.55); g.wall('concrete', box(0, 0, L, .5), '#c4c6c6', z=.08, step=.6); g.quad('concrete', (0, .5, .08), (L, .5, .08), (L, .56, 0), (0, .56, 0), '#d5d6d4')
        g.box('concrete', -.02, L+.02, .5, .6, 0, .1, '#dedcd5', step=2)
        # карниз: пояс, сухарики, модульоны
        g.mould('plaster', [(0, 7.5), (.05, 7.52), (.07, 7.6), (0, 7.63)], 0, L, W0); g.mould('plaster', [(0, 7.78), (.08, 7.82), (.08, 7.9), (.12, 7.92), (.12, 7.97), (0, 7.98)], 0, L, W0)
        for x in np.arange(.05, L-.05, .1): g.box('plaster', x, x+.055, 7.98, 8.06, 0, .12, W0, bottom=False)
        for x in np.arange(.1, L-.1, .3): g.box('plaster', x, x+.14, 8.16, 8.31, 0, .3, W0)
        g.mould('plaster', [(0, 8.06), (.14, 8.08), (.16, 8.16), (0, 8.17)], 0, L, W0); g.mould('plaster', [(0, 8.3), (.34, 8.31), (.34, 8.4), (.4, 8.44), (.44, 8.52), (.44, E), (0, E)], 0, L, W0)
        for x in pipes: pipe(g, x, .1, E+.05, '#8f979b', .08, .16, zt=.6); g.box('zinc', x-.17, x+.17, E-.42, E-.12, .43, .77, '#747c80', back=True)
        attic74(g, *att, E, ob)
        for x in np.arange(2, L, 4.7): g.box('trim', x, x+.13, 7.3, 7.45, .02, .18, '#b9b3a5', back=True)
    X = [2.1, 4.4, 6.75, 9.05, 11.35, 13.7, 16.35, 18.75, 21.2, 23.6, 25.95, 28.35]
    facade(f, L, X, (.12, 10.2, 20.0, L-.12), (15.1, 10.2, 20.0), True)
    V = 20.5; e = Frame(k, A-f.n*V, f.n, SB); facade(e, V, [1.9, 4.5, 6.9, 9.3, 11.6, 14.0, 16.4, 18.8], (.15, 6.0, 14.6), (10.3, 6.0, 14.6), True)
    # плиты, флаг, знак дома (угол к площади)
    for x, y, w, h, c in ((.75, 3.75, .62, .42, '#6b2530'), (3.27, 3.72, .72, .5, '#6b2530'), (3.25, 2.9, .44, .62, '#e4e2dd')): f.box('trim', x-w/2, x+w/2, y, y+h, 0, .035, c); [f.box('trim', x-w*.38, x+w*.38, y+h*.78-j*h*.16, y+h*.84-j*h*.16, .036, .042, '#cbb48a' if c[1] == '6' else '#55585c') for j in range(4)]
    f.box('trim', .5, .95, 2.35, 2.72, 0, .03, '#f1f1ee'); f.text('trim', '74', .725, 2.43, .2, .04, '#2b57a5', 'serif')
    q = Frame(k, f.o+f.t*.15+f.n*.1, f.n, SB); q.tube('zinc', [(0, 3.4, 0), (1.5, 4.6, 0)], .02, '#9b7a4b', 6)
    for j, c in enumerate(('#c8312f', '#2a4f9e', '#f2f2f0')):
        for a in range(9):
            u0, u1 = a*.13, (a+1)*.13; z = lambda u: .09*math.sin(u*7); P = lambda u, v: (1.38-u*.42-v*.24, 4.45-u*.92-v*.30+.0, z(u)); v0, v1 = .72-j*.24-.24, .72-j*.24; v0, v1 = .72-(j+1)*.24+.0, .72-j*.24
            q.quad('cloth', P(u0, .72-v1), P(u0, .72-v0), P(u1, .72-v0), P(u1, .72-v1), c, dirt=0)
    # крыша
    o = .5; D = V; y = E+.03; h = D/2*.36; f.quad('metal', (-o, y, o), (L, y, o), (L, y+h, -D/2), (D/2, y+h, -D/2), '#b9c4cc', uv=[(0, 0), (L, 0), (L, 11), (D/2, 11)], dirt=0)
    f.raw('metal', [(-o, y, -D-o), (-o, y, o), (D/2, y+h, -D/2)], [np.array([-h, D/2, 0])/np.hypot(h, D/2)]*3, [[0, 1, 2]], '#b9c4cc', uv=[(0, 0), (D, 0), (D/2, 11)], dirt=0); f.quad('metal', (L, y, -D-o), (-o, y, -D-o), (D/2, y+h, -D/2), (L, y+h, -D/2), '#b9c4cc', uv=[(0, 0), (L, 0), (L, 11), (D/2, 11)], dirt=0)
    for x in np.arange(0, L, .62): t = min(1, x/(D/2)); f.tube('zinc', [(x, y+.02, o), (x, y+.02+h*t, o+(-D/2-o)*t)], .016, '#6d757a', 4)
    for z in np.arange(-D, 0, .62): t = min(1, min(-z, D+z)/(D/2)); f.tube('zinc', [(-o, y+.02, z), (-o+(D/2+o)*t, y+.02+h*t, z)], .016, '#6d757a', 4)
    f.box('zinc', -o, L, y-.08, y+.01, o-.02, o+.01, '#565d61', step=5); f.quad('zinc', (-o-.005, y-.08, -D-o), (-o-.005, y-.08, o), (-o-.005, y+.01, o), (-o-.005, y+.01, -D-o), '#565d61')
    f.quad('plasterw', (L, 0, -D), (0, 0, -D), (0, E, -D), (L, E, -D), W0); f.quad('plasterw', (L, 0, 0), (L, 0, -D), (L, E, -D), (L, E, 0), W0); f.raw('plasterw', [(L, E, 0), (L, E, -D), (L, E+h, -D/2)], [(1, 0, 0)]*3, [[0, 1, 2]], W0)
    f.tube('zinc', [(13.3, 9, -3), (13.3, 14.6, -3)], .035, '#5a5f63', 6); Q.antenna(f, 18.0, 10.2, -1.4)
    for x, z in ((6, -7), (23, -7)): f.box('brick', x-.4, x+.4, 10.4, 12.6, z-.3, z+.3, '#ffffff', back=True)


def attic74(g, cx, x0, x1, E, ob):
    d = .3; y = E; hw = 1.12; w = 4.9; r = w/2-hw
    g.slab('plaster', box(cx-w/2, y, cx+w/2, y+.55), -.3, d, W0); g.face('plaster', box(cx-w/2, y, cx+w/2, y+.55), -.3, W1); g.mould('plaster', [(d, y+.47), (d+.1, y+.52), (d+.1, y+.58), (-.3, y+.6)], cx-w/2-.05, cx+w/2+.05, W0)
    relief(g, cx-.95, cx+.95, y+.1, y+.42, d, 90)
    for s in (-1, 1): g.bevel('plaster', box(cx+s*(hw+r/2)-r*.4, y+.12, cx+s*(hw+r/2)+r*.4, y+.42), d, d+.04, .02, W0)
    y += .58
    for s in (-1, 1):                                                                   # боковые волюты
        a = np.linspace(0, math.pi/2, 13); o = (cx+s*hw, y); q = [(o[0]+s*(r*math.cos(t)), y+.28+(.98)*math.sin(t)) for t in a]; q = [(o[0]+s*r, y), *q, (o[0], y+1.26), o]; gg = Polygon(q).buffer(0); g.slab('plaster', gg, -.28, d-.08, W0); g.face('plaster', gg, -.28, W1)
        top = q[1:-2]; top = top if s < 0 else top[::-1]; g.sweep('plaster', [(-.3, 0), (d-.02, 0), (d+.08, .05), (d+.08, .12), (-.3, .13)], top, W0)
        c = (o[0]+s*.62, y+.52)
        for R in (.36, .23, .11): g.sweep('plaster', [(d-.08, -.035), (d, 0), (d-.08, .035)], [(c[0]+R*math.cos(t), c[1]+R*math.sin(t)) for t in np.linspace(2*math.pi, 0, 19)[:-1]], W0, closed=True, caps=False)
    c = (cx, y+.72); hole = ellipse(*c, .3, .3); body = box(cx-hw, y, cx+hw, y+1.62); g.slab('plaster', body.difference(hole), -.3, d, W0); g.edges('plaster', hole, -.3, d, W0, inward=True); g.face('dark', hole, -.28, '#1b1b1c'); g.face('plaster', body, -.3, W1)
    g.sweep('plaster', [(d, 0), (d+.07, .02), (d+.07, .1), (d, .13)][::-1], [(c[0]+.31*math.cos(t), c[1]+.31*math.sin(t)) for t in np.linspace(2*math.pi, 0, 25)[:-1]], W0, closed=True, caps=False)
    for s in (-1, 1): relief(g, *sorted((cx+s*.5, cx+s*1.02)), y+.2, y+1.3, d, 7); g.box('plaster', cx+s*(hw-.02)-.09, cx+s*(hw-.02)+.09, y, y+1.62, d, d+.07, W0)
    for i, t in enumerate(np.radians(np.arange(0, 360, 30))): g.lathe('plaster', [(0, 0), (.055, .03), (.055, .08), (0, .11)], c[0]+.5*math.cos(t), d, W0, 6, half=True, y=c[1]+.5*math.sin(t)-.05)
    yt = y+1.62; pr = [(cx+x, yt+.05+.42*math.cos(x/1.32*math.pi/2)**.9 if abs(x) < 1.31 else yt+.05) for x in np.linspace(-1.32, 1.32, 21)]; seg = Polygon([(cx-1.32, yt), (cx+1.32, yt), *pr[::-1]]).buffer(0); g.slab('plaster', seg, -.3, d, W0); g.face('plaster', seg, -.3, W1)
    g.sweep('plaster', [(-.32, 0), (d+.05, 0), (d+.16, .05), (d+.16, .11), (-.32, .12)], pr, W0); g.sweep('zinc', [(d+.18, .12), (d+.18, .135), (-.34, .14)], pr, '#6d757a', caps=False)
    for x in (x0, x1):
        g.box('plaster', x-.42, x+.42, E, E+1.02, -.32, .28, W0, back=True); g.box('plaster', x-.5, x+.5, E+.12, E+.2, -.36, .34, W0, back=True)
        g.prism('plaster', Polygon([(x+.46*math.cos(t), E+1.02+.36*math.sin(t)) for t in np.linspace(0, math.pi, 13)]), -.36, .32, W0); g.sweep('plaster', [(.28, -.04), (.36, 0), (.28, .04)], [(x+.42*math.cos(t), E+1.02+.32*math.sin(t)) for t in np.linspace(math.pi, 0, 13)], W0); urn(g, x, E+1.36, -.02, s=.95)
    for l, r in ((x0+.44, cx-w/2), (cx+w/2, x1-.44)):                                      # кованая решётка
        for y_ in (E+.1, E+.62): g.box('iron', l, r, y_, y_+.025, -.02, .005, '#23262a', back=True)
        for x in np.arange(l+.08, r, .13): g.tube('iron', [(x, E+.02, -.01), (x, E+.8, -.01)], .008, '#23262a', 4)
        for x in np.arange(l+.2, r-.1, .26): g.tube('iron', [(x+.1*math.cos(t), E+.36+.16*math.sin(t), -.01) for t in np.linspace(0, 6.28, 9)], .007, '#23262a', 4)


def b70(k):
    A, Bq = np.array([-22.8, -118.9]), np.array([-38.5, -103.3]); L = float(np.hypot(*(Bq-A))); f = Frame(k, A, Bq-A, SB); E = 7.45; BR = '#5f2f22'; GR = '#9aa0a0'
    def pvc(g, H, cx, y, w, h, cols=2, rows=(.3,), colw=None, dark=None):
        H.append(window(g, cx, y, w, h, 0, cols, rows, frame='#efefec', depth=.14, colw=colw, sill=None, dark=dark)); g.prism('trim', box(cx-w/2-.14, y-.14, cx+w/2+.14, y+h+.14).difference(box(cx-w/2, y, cx+w/2, y+h)), 0, .04, BR)
    H = []; bx0, bx1 = 7.1, 12.7
    for i, cx in enumerate((1.6, 3.8, 6.0, 13.95, 16.2, 18.4, 20.6)): pvc(f, H, cx, 4.62, 1.05, 1.85, dark=[1, 3, 1, 2, 0, 5, 1][i])
    for cx in (14.15, 16.5, 18.6): pvc(f, H, cx, .95, 1.15, 2.1, dark=6)
    H.append(box(bx0+.95, .45, bx0+4.7, 3.1)); f.wall('plaster', box(0, .55, L, E), '#f4f3f0', H, step=.6); f.wall('concrete', box(0, 0, L, .55), '#8a5a50', z=.06, step=.8); f.quad('concrete', (0, .55, .06), (L, .55, .06), (L, .6, 0), (0, .6, 0), '#8a5a50')
    g = f.sub(dz=.38); H = []; c = (bx0+bx1)/2+.08; pvc(g, H, c, 4.55, 3.0, 2.02, 4, colw=(.2, .29, .29, .22), dark=1); H.append(box(c-1.75, .45, c+1.75, 3.1))
    g.wall('plaster', box(bx0, 0, bx1, E), '#efeeea', H, step=.6)
    for x, s in ((bx0, -1), (bx1, 1)): g.raw('plaster', [(x, 0, -.38), (x, 0, 0), (x, E, 0), (x, E, -.38)], [(s, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]] if s < 0 else [[0, 2, 1], [0, 3, 2]], '#efeeea')
    for fr, x, w in ((g, bx0+.32, .56), (g, bx1-.32, .56), (f, .32, .6), (f, L-.32, .6)):
        for y in np.arange(.62, E-.3, .44): fr.bevel('plaster', box(x-w/2, y, x+w/2, y+.36), 0, .06, .02, '#efeeea')
    # вход
    e = box(c-1.75, .45, c+1.75, 3.1); g.edges('plaster', e, -.2, 0, '#efeeea', inward=True); g.box('trim', c-1.75, c+1.75, 2.95, 3.12, -.2, .05, BR)
    for x in (c-1.75, c-1.0, c+1.3, c+1.75): g.box('trim', x-.07, x+.07, .45, 3.0, -.2, .05, BR)
    g.face('dark', box(c-1.0, .45, c+1.3, 2.95), -.75, '#211c18'); g.quad('banner', (c-1.66, 1.75, -.05), (c-1.1, 1.75, -.05), (c-1.1, 2.9, -.05), (c-1.66, 2.9, -.05), '#ffffff', uv=[(.5, .5), (.75, .5), (.75, 1), (.5, 1)]); g.face('glass', box(c-1.68, .6, c-1.08, 1.7), -.06, (1, 1, 1), uv=lambda q: np.column_stack([.3+q[:, 0]*0, .3+0*q[:, 1]])); g.face('glass', box(c+1.37, .6, c+1.68, 2.9), -.06, (1, 1, 1), uv=lambda q: np.column_stack([.3+q[:, 0]*0, .3+0*q[:, 1]]))
    g.box('trim', c-.95, c+1.25, 2.62, 2.7, -.2, 0, '#e8e8e4'); g.face('glass', box(c-.93, 2.7, c+1.23, 2.93), -.1, (1, 1, 1), uv=lambda q: np.column_stack([.3+q[:, 0]*0, .3+0*q[:, 1]]))
    def wdoor(fr, x0, x1, z):
        o = box(x0, .5, x1, 2.6); q = box(x0+.12, 1.2, x1-.12, 2.45); fr.prism('trim', o.difference(q), z, z+.05, '#edeeec'); fr.face('glass', q, z+.02, (1, 1, 1), uv=lambda v: np.column_stack([.02+(v[:, 0]-x0)*.2, .52+(v[:, 1]-1.2)*.3])); fr.bevel('trim', box(x0+.14, .62, x1-.14, 1.06), z+.05, z+.07, .02, '#e2e3e0')
    wdoor(g, c-.95, c-.35, -.05); wdoor(g, c+.4, c+1.25, -.02)
    for i in range(3): g.box('concrete', c-2.3+.22*i, c+2.6-.22*i, 0, .15*(i+1), -.2, 1.35-.36*i, '#a39b90', step=1.5)
    g.quad('banner', (c-1.62, 3.2, .1), (c+1.72, 3.2, .1), (c+1.72, 4.42, .1), (c-1.62, 4.42, .1), '#ffffff', uv=[(0, 0), (.5, 0), (.5, .5), (0, .5)]); g.box('trim', c-1.64, c+1.74, 3.18, 4.44, 0, .095, '#6b86b5')
    for i, cx in enumerate((1.45, 3.75, 6.05)): f.box('trim', cx-.68, cx+.68, .9, 3.12, 0, .05, '#d9d9d6'); f.quad('banner', (cx-.66, .92, .056), (cx+.66, .92, .056), (cx+.66, 3.1, .056), (cx-.66, 3.1, .056), '#ffffff', uv=[(.5+i*.166, 0), (.5+(i+1)*.166, 0), (.5+(i+1)*.166, .5), (.5+i*.166, .5)])
    f.box('trim', 13.55, 14.75, .85, 2.35, .05, .09, '#2f7fc2'); f.text('trim', 'КРАСКИ', 14.0, 2.05, .13, .1, '#ffffff', 'pt', maxw=.75); f.text('trim', 'ОБОИ', 14.0, 1.85, .13, .1, '#ffffff', 'pt', maxw=.55); f.box('trim', 15.9, 17.1, .95, 2.35, .05, .09, '#9cc7d8'); f.box('trim', 18.0, 19.2, .95, 2.35, .05, .09, '#2f7fc2')
    f.box('iron', 16.9, L+.1, 3.05, 3.5, .02, .2, '#141416', back=True); f.text('glow', 'Великий Устюг', 19.4, 3.18, .2, .21, '#ff3a22', 'pt', maxw=3.6)
    # карниз
    for fr, a, b in ((f, 0, bx0), (f, bx1, L), (g, bx0, bx1)): fr.mould('plaster', [(0, E-.35), (.12, E-.28), (.12, E-.18), (.3, E-.05), (.3, E+.02), (0, E+.02)], a, b, '#e2dfd7'); fr.quad('boards', (a-.3, E+.02, 0), (b+.3, E+.02, 0), (b+.3, E+.06, .62), (a-.3, E+.06, .62), '#8c8378'); fr.box('trim', a-.3, b+.3, E+.04, E+.2, .6, .64, '#6a3a30', step=4)
    # фронтон с зелёной вагонкой
    gx0, gx1, ga = bx0-.75, bx1+.6, E+2.75; m = (gx0+gx1)/2; T_ = Polygon([(gx0+.55, E+.1), (gx1-.55, E+.1), (m, ga-.42)]); lv = box(m-.33, E+.35, m+.33, E+1.15)
    g.face('boardsv', T_.difference(lv), .02, '#7fa65e'); g.prism('trim', lv.buffer(.09, join_style=2).difference(lv), .02, .09, '#7a3328')
    for y in np.arange(E+.4, E+1.12, .085): g.quad('trim', (m-.33, y, .08), (m+.33, y, .08), (m+.33, y+.07, .02), (m-.33, y+.07, .02), '#8a3b2c')
    for p, q in (((gx0, E+.1), (m, ga)), ((m, ga), (gx1, E+.1))): d = np.subtract(q, p); n = np.array([-d[1], d[0]])/np.hypot(*d); g.prism('trim', Polygon([p, q, tuple(np.add(q, n*.05)), tuple(np.add(p, n*.05))]), -.0, .52, '#6d3a30'); g.prism('boards', Polygon([p, q, tuple(np.subtract(q, n*.13)), tuple(np.subtract(p, n*.13))]), .3, .5, '#cfc9bd')
    red = '#ffffff'
    for p, q, u in (((gx0, E+.12), (m, ga+.04), 0), ((m, ga+.04), (gx1, E+.12), 1)): g.quad('metalred', (p[0], p[1]+.05, .78), (q[0], q[1]+.05, .78), (q[0], q[1]+.05, -6.4), (p[0], p[1]+.05, -6.4), red, uv=[(0, 0), (4, 0), (4, 7), (0, 7)], dirt=0)
    # крыша
    D = 13.4; y = E+.2; h = 3.1; f.quad('metalred', (-.45, y, .64), (L+.45, y, .64), (L-5.5, y+h, -D/2), (5.5, y+h, -D/2), red, uv=[(0, 0), (L, 0), (L-5.5, 8), (5.5, 8)], dirt=0); f.quad('metalred', (L+.45, y, -D-.6), (-.45, y, -D-.6), (5.5, y+h, -D/2), (L-5.5, y+h, -D/2), red, uv=[(0, 0), (L, 0), (L-5.5, 8), (5.5, 8)], dirt=0)
    f.raw('metalred', [(-.45, y, -D-.6), (-.45, y, .64), (5.5, y+h, -D/2)], [np.array([-h, 5.95, 0])/np.hypot(h, 5.95)]*3, [[0, 1, 2]], red, uv=[(0, 0), (14, 0), (7, 7)], dirt=0); f.raw('metalred', [(L+.45, y, .64), (L+.45, y, -D-.6), (L-5.5, y+h, -D/2)], [np.array([h, 5.95, 0])/np.hypot(h, 5.95)]*3, [[0, 1, 2]], red, uv=[(0, 0), (14, 0), (7, 7)], dirt=0)
    for x in np.arange(.2, L, .62):
        t = min(1, (x+.45)/5.95, (L+.45-x)/5.95); f.tube('zinc', [(x, y+.02, .64), (x, y+.02+h*t, .64+(-D/2-.64)*t)], .015, '#7d4238', 4)
    s = Frame(k, Bq, -f.n, SB); H = []                                                   # к Красному переулку
    for i, cx in enumerate(np.arange(1.7, 32, 2.45)): pvc(s, H, cx, 4.62, 1.05, 1.85); (pvc(s, H, cx, 1.0, 1.15, 2.0, dark=6) if i % 3 else None)
    s.wall('plaster', box(0, 0, 33, E), '#efeeea', H, step=1.0); s.mould('plaster', [(0, E-.35), (.12, E-.28), (.3, E-.05), (.3, E+.02), (0, E+.02)], 0, 33, '#e2dfd7'); s.quad('metalred', (-.4, y, .6), (33, y, .6), (33, y+h, -7), (6, y+h, -7), red, uv=[(0, 0), (33, 0), (33, 8), (6, 8)], dirt=0); s.box('trim', -.4, 33, E+.04, E+.2, .58, .62, '#6a3a30', step=4)
    q = Frame(k, A-f.n*14, f.n, SB); H = []
    for cx in (2.2, 5, 7.8, 10.6): pvc(q, H, cx, 4.62, 1.0, 1.8)
    q.wall('plaster', box(0, 0, 14, E), '#e6e4de', H, step=1.0); pipe(f, .08, .2, E+.1, '#7d8285', .07, .2, zt=.6)


def nalichnik(f, cx, y, w, h, col='#f3f3ef'):
    """Резной наличник дома 107."""
    a, b = cx-w/2, cx+w/2; f.prism('trim', box(a-.1, y-.06, b+.1, y+h+.08).difference(box(a, y, b, y+h)), 0, .06, col)
    for s in (-1, 1):
        x = cx+s*(w/2+.19); g = [ellipse(x, yy, .1, .115) for yy in np.arange(y+.1, y+h, .175)]; f.prism('trim', unary_union([box(x-.055, y-.02, x+.055, y+h+.05), *g]), 0, .045, col)
        for yy in np.arange(y+.1, y+h, .175): f.face('trim', ellipse(x+s*.03, yy, .035, .06, 10), .048, '#c9b3a4')
        e = Polygon([(x-.14, y+h+.02), (x+.14, y+h+.02), (x+.17, y+h+.24), (x+.1, y+h+.34), (x-.1, y+h+.34), (x-.17, y+h+.24)]); f.prism('trim', e, 0, .1, col); f.lathe('trim', [(0, 0), (.05, .02), (.05, .07), (0, .09)], x, .1, col, 8, half=True, y=y+h+.13)
        q = Polygon([(x-.14, y-.05), (x+.14, y-.05), (x+.17, y-.2), (x+.06, y-.34), (x+.02, y-.24), (x-.02, y-.24), (x-.06, y-.34), (x-.17, y-.2)]); f.prism('trim', q, 0, .1, col)
    crown_ = Polygon([(a-.05, y+h+.08), (b+.05, y+h+.08), (b+.05, y+h+.3), (cx+.3, y+h+.3), *[(cx+.2*math.cos(t), y+h+.3+.17*math.sin(t)) for t in np.linspace(0, math.pi, 11)], (cx-.3, y+h+.3), (a-.05, y+h+.3)]).buffer(0); f.prism('trim', crown_, 0, .07, col)
    f.mould('trim', [(.07, y+h+.06), (.12, y+h+.08), (.12, y+h+.12), (0, y+h+.13)], a-.1, b+.1, col); f.sweep('trim', [(.07, -.025), (.095, 0), (.07, .025)], [(cx+.13*math.cos(t), y+h+.29+.11*math.sin(t)) for t in np.linspace(math.pi, 0, 9)], col)
    for s in (-1, 1): f.sweep('trim', [(.07, -.02), (.09, 0), (.07, .02)], [(cx+s*(.18+.3*t), y+h+.2+.05*math.sin(t*6)) for t in np.linspace(0, 1, 9)][::s], col)
    ap = Polygon([(a-.05, y-.06), (b+.05, y-.06), (b, y-.17), (cx+.16, y-.17), *[(cx+.14*math.cos(t), y-.17+.13*math.sin(t)) for t in np.linspace(0, -math.pi, 9)], (cx-.16, y-.17), (a, y-.17)]).buffer(0); f.prism('trim', ap, 0, .05, col)


def b107(k):
    A, Bq = np.array([46.0, -160.6]), np.array([54.2, -168.7]); L = float(np.hypot(*(Bq-A))); f = Frame(k, A, Bq-A, SB); E = 3.95; SM = '#f3b69c'; H = []; D = 18.6
    for cx in (1.5, 3.4, 5.8, 8.2, 10.1): H.append(window(f, cx, 1.62, .92, 1.38, 0, 2, (.33,), frame='#f0f0ee', depth=.08, sill=None, colw=(.45, .55), dark=4 if cx < 7 else 7)); nalichnik(f, cx, 1.62, .92, 1.38)
    f.wall('boards', box(0, .55, L, E), SM, H, step=.6); f.wall('concrete', box(0, 0, L, .52), '#eee7da', z=.12, step=.6); f.quad('trim', (0, .52, .16), (L, .52, .16), (L, .6, 0), (0, .6, 0), '#c79a4b'); f.box('trim', 0, .14, .55, E, 0, .03, SM); f.box('trim', L-.14, L, .55, E, 0, .03, SM)
    s = Frame(k, A-f.n*D, f.n, SB); H = []                                               # сторона проезда с крыльцом
    for cx in (1.3, 3.0, 8.0, 14.2, 16.6): H.append(window(s, cx, 1.62, .85, 1.3, 0, 2, (.33,), frame='#f0f0ee', depth=.08, sill=None)); nalichnik(s, cx, 1.62, .85, 1.3)
    H.append(box(9.4, .75, 10.5, 2.9)); s.face('dark', box(9.4, .75, 10.5, 2.9), -.1, '#17181a'); s.prism('wood2', box(9.45, .78, 10.45, 2.85), -.1, -.05, '#2a2b2d')
    s.wall('boards', box(0, .55, D, E), SM, H, step=.9); s.wall('concrete', box(0, 0, D, .52), '#eee7da', z=.12, step=1.0)
    s.box('boards', 7.4, 10.9, .55, .72, 0, 1.5, '#b98d72'); [s.box('boards', 10.9+i*.3, 11.2+i*.3, 0, .55-i*.17, .1, 1.45, '#9b7560') for i in range(3)]
    for x in (7.5, 10.8): s.box('trim', x-.06, x+.06, .7, 2.95, 1.35, 1.47, '#d98d72', back=True)
    s.quad('metal', (7.1, 2.95, 1.75), (11.2, 2.95, 1.75), (11.2, 3.45, 0), (7.1, 3.45, 0), '#c9d0d3', uv=[(0, 0), (4, 0), (4, 2), (0, 2)]); s.box('trim', 7.1, 11.2, 2.85, 2.97, 1.7, 1.75, '#d98d72')
    f.box('trim', .22, .62, 2.55, 2.92, .03, .05, '#eef0f0'); f.text('trim', '107', .42, 2.65, .17, .058, '#2b57a5', 'serif', maxw=.34)
    # крыша и подзор
    o = .5; y = E+.05; h = 2.1; m = L/2; a, b, c, d = (-o, y, o), (L+o, y, o), (m, y+h, -m), (m, y+h, -D+m)
    f.raw('metalred', [a, b, c], [np.array([0, m+o, h])/np.hypot(m+o, h)]*3, [[0, 1, 2]], '#c7a08e', uv=[(0, 0), (12.5, 0), (6.2, 6.6)], dirt=0)
    f.quad('metalred', (-o, y, -D-o), a, c, d, '#c7a08e', uv=[(0, 0), (19.6, 0), (13, 6.6), (6, 6.6)], dirt=0); f.quad('metalred', b, (L+o, y, -D-o), d, c, '#c7a08e', uv=[(0, 0), (19.6, 0), (13, 6.6), (6, 6.6)], dirt=0); f.raw('metalred', [(L+o, y, -D-o), (-o, y, -D-o), d], [np.array([0, m+o, -h])/np.hypot(m+o, h)]*3, [[0, 1, 2]], '#c7a08e', uv=[(0, 0), (12, 0), (6, 6)], dirt=0)
    for x in np.arange(.4, L, 1.25): t = min((x+o), (L+o-x))/(m+o); f.tube('zinc', [(x, y+.02, o), (x, y+h*t+.02, o+(-m-o)*t)], .018, '#6b3029', 4)
    f.quad('boards', (-o, E-.02, 0), (L+o, E-.02, 0), (L+o, y-.03, o), (-o, y-.03, o), '#cf8f78'); e = [box(-o, E-.12, L+o, E+.05)]+[ellipse(x, E-.13, .075, .07, 10) for x in np.arange(-o+.08, L+o, .16)]; f.prism('trim', unary_union(e), o-.02, o+.01, '#efeae0')
    e = [box(-.4, E-.12, D+.4, E+.05)]+[ellipse(x, E-.13, .075, .07, 8) for x in np.arange(-.3, D+.4, .16)]; s.prism('trim', unary_union(e), o-.02, o+.01, '#efeae0'); s.quad('boards', (-o, E-.02, 0), (D+o, E-.02, 0), (D+o, y-.03, o), (-o, y-.03, o), '#cf8f78')
    # слуховое окно
    q = f.sub(dz=-1.7); x = m-.1; P = [(x-.42, y+.7)]+[(x+.42*math.cos(t), y+1.25+.42*math.sin(t)) for t in np.linspace(math.pi, 0, 13)]+[(x+.42, y+.7)]; g = Polygon(P); q.prism('trim', g, -1.6, 0, '#8a3f34'); i = g.buffer(-.09); q.face('trim', i, .012, '#efece4'); q.sweep('trim', [(-1.6, 0), (.08, 0), (.08, .07), (-1.6, .07)], P, '#8a3f34')
    for yy in np.arange(y+.85, y+1.55, .085): q.quad('trim', (x-.27, yy, .05), (x+.27, yy, .05), (x+.27, yy+.07, .014), (x-.27, yy+.07, .014), '#d9d5ca')
    q.box('trim', x-.02, x+.02, y+.8, y+1.6, .02, .06, '#efece4')
    w = Frame(k, Bq, -f.n, SB); w.wall('boards', box(0, 0, D, E), SM, step=1.5); w = Frame(k, Bq-f.n*D, -f.t, SB); w.wall('boards', box(0, 0, L, E), SM, step=2)
    fl = Frame(k, f.o+f.t*.05+f.n*.1, -f.t, SB); fl.tube('zinc', [(0, 2.3, 0), (1.1, 3.5, 0)], .02, '#8a4a3a', 6)
    for j, c in enumerate(('#f2f2f0', '#2a4f9e', '#c8312f')):
        for a_ in range(9):
            u0, u1 = a_*.13, (a_+1)*.13; P = lambda u, v: (1.02-v*.62-u*.12, 3.42-v*.68-u*.95, .08*math.sin(u*6)); v0, v1 = j*.25, (j+1)*.25; fl.quad('cloth', P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), c, dirt=0)


def b97(k):
    """Розовый дом напротив через переулок: ритм и цвет, упрощённая резьба."""
    PK = '#e3b3b0'
    import json
    A = np.array([-46.0, -80.5]); t = np.array([-.71, .70]); return
