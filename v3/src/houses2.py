"""Дома от Красного переулка к собору: 99, 97, 95, 93, 91, 89, 68, 68А. Наблюдения глазами с панорам Яндекса 23.12.2026, контуры OSM, высоты на глаз."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../..'))
import json, os, sys
from kit import *
import b101 as Q
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'src'))
import build_city as bc
SB = .12; WH = '#f1efe8'
_osm = {}


def poly(i):
    if not _osm:
        for e in json.load(open(os.environ.get('USTYUG_OSM', _ROOT+'/work/ustyug.json')))['elements']:
            if 'building' in e.get('tags', {}): _osm[e['id']] = e
    return bc.area_of(_osm[i]).simplify(.05)


def edges(i):
    r = rings(poly(i))[0]; return [(a, b) for a, b in zip(r, np.roll(r, -1, 0))]


def facing(E, n):
    """Рёбра, что смотрят в сторону n, слева направо если стоять лицом к дому."""
    out = []
    for j, (a, b) in enumerate(E):
        d = (b-a)/np.hypot(*(b-a)); m = np.array([d[1], -d[0]])
        if m @ n > .9 and np.hypot(*(b-a)) > 3: out.append((float(((a+b)/2) @ n), j))
    return [j for _, j in sorted(out, reverse=True)]


def row(f, x0, x1, y, w, h, gap, z, col, mat='paint', z0=0.):
    """Ряд зубчиков или сухариков."""
    n = max(1, int(round((x1-x0)/(w+gap)))); s = (x1-x0)/n
    for i in range(n): f.box(mat, x0+s*(i+.5)-w/2, x0+s*(i+.5)+w/2, y, y+h, z0, z, col, top=False)


def band(f, x0, x1, y, h, z, col, mat='plaster', step=1.2): f.mould(mat, [(0, y), (z*.7, y+h*.12), (z, y+h*.3), (z, y+h*.82), (0, y+h)], x0, x1, col, step=step)


def hip(f, x0, x1, D, y, h, o, mat, col, seam=.62, seamcol='#7e868a', run=None):
    """Вальмовая крыша над прямоугольником фасада, конёк вдоль улицы."""
    r = run or D/2; X0, X1, Z0, Z1 = x0-o, x1+o, o, -D-o; zc = -D/2; k = min(r+o, (X1-X0)/2); q = [(X0+k, y+h, zc), (X1-k, y+h, zc)]; sl = math.hypot(D/2+o, h); W = X1-X0
    f.quad(mat, (X0, y, Z0), (X1, y, Z0), q[1], q[0], col, uv=[(0, 0), (W, 0), (W-k, sl), (k, sl)], dirt=0); f.quad(mat, (X1, y, Z1), (X0, y, Z1), q[0], q[1], col, uv=[(0, 0), (W, 0), (W-k, sl), (k, sl)], dirt=0); w = Z0-Z1; s2 = math.hypot(k, h)
    f.raw(mat, [(X0, y, Z1), (X0, y, Z0), q[0]], [np.array([-h, k, 0])/s2]*3, [[0, 1, 2]], col, uv=[(0, 0), (w, 0), (w/2, s2)], dirt=0); f.raw(mat, [(X1, y, Z0), (X1, y, Z1), q[1]], [np.array([h, k, 0])/s2]*3, [[0, 1, 2]], col, uv=[(0, 0), (w, 0), (w/2, s2)], dirt=0)
    if seam:
        for x in np.arange(X0+.3, X1-.1, seam): t = min(1, (x-X0)/k, (X1-x)/k); f.tube('zinc', [(x, y+.015, Z0), (x, y+.015+h*t, Z0+(zc-Z0)*t)], .013, seamcol, 4)
    f.quad('boards', (X0, y-.05, 0), (X1, y-.05, 0), (X1, y-.02, Z0), (X0, y-.02, Z0), '#cfc8ba')


def gutter(f, x0, x1, y, z, col): f.box('trim', x0, x1, y-.1, y+.05, z-.02, z+.03, col, step=3)


def shell(k, E, skip, H, mat, col, base=None, bh=.5, step=1.4, win=None):
    """Стены остальных сторон: ровные, с окнами через шаг, если win = (ширина, высота, [низ...], рама)."""
    for j, (a, b) in enumerate(E):
        L = float(np.hypot(*(b-a)))
        if j in skip or L < .5: continue
        f = Frame(k, a, b-a, SB); hs = []
        if win and L > 4:
            n = int(L/win[4] if len(win) > 4 else L/3.2)
            for i in range(n):
                for y in win[2]: hs.append(window(f, L*(i+.5)/n, y, win[0], win[1], 0, 2, (.33,), frame=win[3], depth=.12, sill='#c9cccd'))
        f.wall(mat, box(0, bh, L, H), col, hs, step=step); f.wall('concrete', box(0, -.5, L, bh), base or '#a8a49a', z=.05, step=2)


def chim(f, x, z, y0, y1, w=.55, col='#efece4', mat='brickw', cap='#3c3f41'):
    f.box(mat, x-w/2, x+w/2, y0, y1, z-w/2, z+w/2, col, back=True, bottom=False); f.box(mat, x-w/2-.06, x+w/2+.06, y1-.22, y1-.06, z-w/2-.06, z+w/2+.06, col, back=True)
    for a in (-1, 1): f.box('iron', x+a*(w/2-.03)-.02, x+a*(w/2-.03)+.02, y1, y1+.3, z-.03, z+.03, cap, back=True)
    f.quad('zinc', (x-w/2-.08, y1+.28, z+w/2+.06), (x+w/2+.08, y1+.28, z+w/2+.06), (x+w/2+.08, y1+.42, z), (x-w/2-.08, y1+.42, z), cap); f.quad('zinc', (x+w/2+.08, y1+.28, z-w/2-.06), (x-w/2-.08, y1+.28, z-w/2-.06), (x-w/2-.08, y1+.42, z), (x+w/2+.08, y1+.42, z), cap)


def quoin(f, x0, x1, y0, y1, h=.36, gap=.09, z=.05, col=WH, mat='plaster', saw=.0):
    for i, y in enumerate(np.arange(y0, y1-h*.6, h+gap)): d = saw*(i % 2); f.bevel(mat, box(x0+d, y, x1-d, min(y+h, y1)), 0, z, .02, col)


def plate(f, x, y, w, h, z, col, txt, tc='#ffffff', font='serif', sub=None):
    f.box('sign', x-w/2, x+w/2, y, y+h, z, z+.02, col); f.text('sign', txt, x, y+h*(.36 if sub else .24), h*(.42 if sub else .52), z+.026, tc, font, maxw=w*.8)
    if sub: f.text('sign', sub, x, y+h*.13, h*.12, z+.026, tc, 'pt', maxw=w*.84)


def carved(f, cx, y, w, h, rise=0., top=.42, col=WH):
    """Наличник дома 99: гребень, кисти по бокам, фартук."""
    a, b = cx-w/2, cx+w/2; o = arch(cx, y, w, h, rise); f.bevel('plaster', arch(cx, y-.05, w+.3, h+.2, rise+(.12 if rise else 0)).difference(o), 0, .07, .018, col)
    for s in (-1, 1):
        x = cx+s*(w/2+.17)
        for u, v in ((.0, .34), (h*.44, .3), (h-.42, .36)): f.bevel('plaster', box(x-.085, y+u, x+.085, y+u+v), 0, .11, .02, col); f.lathe('plaster', [(0, 0), (.05, .015), (.062, .05), (.03, .09), (0, .1)], x, .09, col, 8, half=True, y=y+u+v)
        q = Polygon([(x-.09, y-.04), (x+.09, y-.04), (x+.075, y-.24), (x, y-.33), (x-.075, y-.24)]); f.prism('plaster', q, 0, .1, col)
    Y = y+h+.12
    if rise < .01:
        f.box('plaster', a-.26, b+.26, Y, Y+.06, 0, .1, col); row(f, a-.2, b+.2, Y+.07, .085, .2, .055, .095, col, 'plaster'); f.box('plaster', a-.3, b+.3, Y+.28, Y+.35, 0, .15, col)
        cr = Polygon([(a-.26, Y+.35), (b+.26, Y+.35), (b+.2, Y+.42), (b-.02, Y+.41), (cx+.22, Y+.47), (cx+.12, Y+.58), (cx-.12, Y+.58), (cx-.22, Y+.47), (a+.02, Y+.41), (a-.2, Y+.42)]); f.bevel('plaster', cr, 0, .1, .02, col)
    else:
        cy = y+h-rise; n = 13
        for i in range(n):
            t = math.radians(8+164*i/(n-1)); r0, r1 = w/2+.16, w/2+.36; d = .075; f.prism('plaster', Polygon([(cx+r0*math.cos(t-d), cy+r0*math.sin(t-d)), (cx+r1*math.cos(t-d), cy+r1*math.sin(t-d)), (cx+r1*math.cos(t+d), cy+r1*math.sin(t+d)), (cx+r0*math.cos(t+d), cy+r0*math.sin(t+d))]), 0, .1, col)
        f.sweep('plaster', [(0, .34), (.12, .34), (.14, .4), (0, .42)][::-1], arc_path(cx, cy-.02, w, rise+.02, rise, 16)[::-1], col)
    ap = Polygon([(a-.06, y-.05), (b+.06, y-.05), (b-.02, y-.16), (cx+.18, y-.17), (cx, y-.27), (cx-.18, y-.17), (a+.02, y-.16)]); f.bevel('plaster', ap, 0, .07, .015, col)


def octa(cx, y0, w, h, c=.14):
    a, b = cx-w/2, cx+w/2; return Polygon([(a+c, y0), (b-c, y0), (b-c, y0+c), (b, y0+c), (b, y0+h-c), (b-c, y0+h-c), (b-c, y0+h), (a+c, y0+h), (a+c, y0+h-c), (a, y0+h-c), (a, y0+c), (a+c, y0+c)])


def cupola(f, x, z, y, w, col='#7a3530'):
    """Чешуйчатый колпак на тумбе."""
    p = [(.62, 0), (.66, .04), (.58, .13), (.5, .28), (.36, .42), (.2, .52), (.1, .56), (.1, .62), (.13, .66), (.06, .74), (0, .76)]; f.lathe('metalred', [(r*w, t*w*1.25) for r, t in p], x, z, col, 8, y=y)


def b99(k):
    E = edges(167953494); j = facing(E, Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f0 = Frame(k, a, b-a, SB); s = 7.3; f = Frame(k, a+f0.t*s, b-a, SB); W = L-s; PK = '#efbfb2'; H = []; BR = '#7c2f2a'; e = 7.95
    cx = (1.75, 3.35, 5.9, 8.45, 10.1)
    for i, x in enumerate(cx):
        if i == 2: H.append(window(f, x, 4.85, .95, 1.95, .475, 1, (), frame='#f4f3ef', depth=.16, sill='#a53a34')); carved(f, x, 4.85, .95, 1.95, .475)
        else: H.append(window(f, x, 4.85, .95, 1.62, 0, 1, (), frame='#f4f3ef', depth=.16, sill='#a53a34', dark=1)); carved(f, x, 4.85, .95, 1.62)
        if i != 2: H.append(window(f, x, .82, .98, 1.72, 0, 1, (), frame='#f4f3ef', depth=.16, sill='#a53a34', dark=6)); carved(f, x, .82, .98, 1.72)
    # дверь с полукруглым окном
    x = cx[2]; d = arch(x, .1, 1.5, 2.92, .75); H.append(d); f.edges('plaster', d, -.3, 0, WH, inward=True); f.prism('trim', arch(x, .1, 1.5, 2.92, .75).difference(arch(x, .1, 1.34, 2.82, .67)), -.3, -.12, '#f2f3f1'); f.box('trim', x-.75, x+.75, 2.12, 2.24, -.3, -.1, '#f2f3f1'); f.face('glass', arch(x, 2.2, 1.34, .74, .67), -.2, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]]))
    for u0, u1 in ((x-.67, x+.12), (x+.16, x+.67)):
        g = box(u0+.13, .95, u1-.13, 2.0); f.prism('trim', box(u0, .12, u1, 2.12).difference(g), -.3, -.14, '#f2f3f1'); f.face('glass', g, -.22, (1, 1, 1), uv=lambda q: np.column_stack([.52+(q[:, 0]-u0)*.1, .1+q[:, 1]*.1])); f.bevel('trim', box(u0+.14, .25, u1-.14, .82), -.14, -.12, .02, '#e6e8e5')
    f.box('sign', x-.42, x-.02, 1.05, 1.85, -.2, -.19, '#b8402f'); f.box('sign', x-.36, x-.08, 1.12, 1.7, -.19, -.186, '#e9b9a4'); f.tube('zinc', [(x+.1, .75, -.06), (x+.1, 1.35, -.06)], .015, '#e3e5e4', 6)
    f.sweep('plaster', [(0, .1), (.05, .1), (.05, 0), (0, 0)][::-1], arc_path(x, .1, 1.5, 2.92, .75, 14)[::-1], WH)
    f.wall('plaster', box(0, .55, W, e-.35), PK, H, step=.5, ys=(.9, 3.1, 4.3)); f.wall('brickp', box(0, -.4, W, .55).difference(d), '#a4473d', z=.08, step=.8); f.quad('concrete', (0, .55, .08), (W, .55, .08), (W, .6, 0), (0, .6, 0), '#8d3a33')
    for i in range(2): f.box('pavers', x-1.6+.3*i, x+1.6-.3*i, -.3, .02+.12*i, .05, 1.45-.45*i, '#d2cabd')
    # лопатки с восьмиугольными вставками
    for x0, x1 in ((.02, .92), (4.3, 5.02), (6.78, 7.5), (W-.92, W-.02)):
        c = (x0+x1)/2; w = x1-x0
        for y0, y1 in ((.6, 3.25), (4.5, e-.4)):
            g = box(x0, y0, x1, y1); o = octa(c, y0+(.55 if y0 < 1 else .28), w-.34, 1.85 if y0 < 1 else 2.2); f.prism('plaster', g.difference(o), 0, .09, WH); f.edges('plaster', o, .02, .09, WH, inward=True); f.face('plaster', o, .022, PK)
        f.box('plaster', x0-.05, x1+.05, 2.62, 2.74, 0, .13, WH); f.box('plaster', x0-.06, x1+.06, 3.1, 3.3, 0, .14, WH)
    # вывеска
    f.box('sign', .0, W+.08, 3.42, 4.42, .1, .24, '#c9603f', step=2, back=True); f.box('trim', 0, W+.08, 3.36, 3.43, .1, .27, BR, step=3); f.box('trim', 0, W+.08, 4.41, 4.48, .1, .27, BR, step=3); band(f, 0, W, 4.5, .18, .1, WH)
    for x, t in ((2.05, 'Ковры'), (5.95, 'Портьера'), (10.0, 'Люстры')): f.text('sign', t, x, 3.66, .5, .245, '#f3e6d8', 'script', maxw=2.9)
    f.box('sign', 9.62, 10.58, .86, 2.5, -.1, -.09, '#1d1e20')
    for t, y, h_, fn in (('1 этаж', 2.22, .1, 'pt'), ('СУВЕНИРЫ', 1.88, .2, 'slav'), ('Вологодские', 1.42, .13, 'slav'), ('СЛАДОСТИ', 1.2, .15, 'slav')): f.text('sign', t, 10.1, y, h_, -.085, '#f0ede4', fn, maxw=.84)
    plate(f, W-.45, 2.3, .62, .16, .1, '#efe9e2', 'Советский пр. 99', '#9a3b3b', 'pt'); f.box('sign', 7.05, 7.38, 1.7, 2.12, .1, .115, '#b3527d'); f.box('iron', 7.05, 7.4, -.05, .5, .3, .62, '#7d3327', back=True)
    # карниз, аттик, решётка
    f.mould('plaster', [(0, e-.4), (.08, e-.36), (.08, e-.24), (.16, e-.2), (.18, e-.1), (.3, e-.02), (.34, e+.04), (0, e+.05)], 0, W, WH); row(f, 4.3, 7.5, e-.62, .1, .2, .08, .1, WH, 'plaster'); f.box('metalred', -.05, W+.5, e+.05, e+.12, -.3, .58, '#b46a62', step=2); f.quad('boards', (0, e+.05, .0), (W+.5, e+.05, 0), (W+.5, e+.05, .56), (0, e+.05, .56), '#6d3a36')
    for x0, x1, top in ((4.3, 5.02, 1.35), (6.78, 7.5, 1.35), (.45, 1.25, 1.2), (W-1.25, W-.45, 1.2)):
        c = (x0+x1)/2; g = box(x0, e+.1, x1, e+top); o = octa(c, e+.42, x1-x0-.26, .52, .1); f.prism('plaster', g.difference(o), -.62, .2, WH); f.edges('plaster', o, .14, .2, WH, inward=True); f.face('plaster', o, .145, PK); f.box('plaster', x0-.08, x1+.08, e+top-.14, e+top, -.7, .28, WH, back=True); row(f, x0, x1, e+top-.26, .07, .11, .06, .25, WH, 'plaster', .2); cupola(f, c, -.2, e+top, (x1-x0)*.95)
    f.slab('plaster', box(5.02, e+.1, 6.78, e+1.2), -.4, .1, PK, .6); f.box('plaster', 5.02, 6.78, e+1.14, e+1.24, -.45, .2, WH, back=True); f.quad('plaster', (6.78, e+.1, -.4), (5.02, e+.1, -.4), (5.02, e+1.2, -.4), (6.78, e+1.2, -.4), PK)
    for x0, x1 in ((1.3, 4.25), (7.55, W-1.3)):
        for y in (e+.22, e+.74): f.tube('iron', [(x0, y, .12), (x1, y, .12)], .012, '#23262b', 5)
        n = int((x1-x0)/.42)
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n; f.tube('iron', [(x-.2, e+.22, .12), (x-.2, e+.74, .12)], .008, '#23262b', 4)
            for s_ in (-1, 1): f.tube('iron', [(x+s_*(.09+(.075-.007*i_)*math.cos(i_*.75)), e+.48+(.075-.007*i_)*math.sin(i_*.75)*1.5, .12) for i_ in range(9)], .007, '#23262b', 4)
    for x in (4.12, 7.68): pipe(f, x, .15, e+.1, '#7c2b28', .06, .16, zt=.5)
    # к переулку: та же стена, окна попроще; дальше двор
    j2 = (j+1) % len(E); a2, b2 = E[j2]; g = Frame(k, a2, b2-a2, SB); L2 = 15.6; H = []
    for i in range(5):
        for y, h_ in ((.82, 1.72), (4.85, 1.62)): x = 1.9+i*2.9; H.append(window(g, x, y, .98, h_, 0, 2, (.3,), frame='#f4f3ef', depth=.16, sill='#a53a34')); carved(g, x, y, .98, h_)
    g.wall('plaster', box(0, .55, L2, e-.35), PK, H, step=.7); g.wall('brickp', box(0, -.4, L2, .55), '#a4473d', z=.08, step=1); quoin(g, .05, .75, .6, e-.4, col=WH); g.mould('plaster', [(0, e-.4), (.08, e-.36), (.16, e-.2), (.3, e-.02), (.34, e+.04), (0, e+.05)], 0, L2, WH); g.box('metalred', -.4, L2, e+.05, e+.12, -.3, .56, '#b46a62', step=3)
    w = Frame(k, a-f0.n*14.9, f0.n, SB); w.wall('peel', box(0, -.4, 14.9, e+.2), '#efece3', step=1.2)                # глухая стена к арке
    r = Frame(k, a2+g.t*L2, -f0.t, SB); r.wall('plaster', box(0, -.4, L+4.2, e), '#e3cfc4', step=1.6)
    return f0, L, s


def b97(k):
    f, L, s = b99(k); e = 7.95; Y = '#efc95f'; CR = '#f1ead6'; H = []; mt = 'brickp'
    for x in (1.55, 3.75, 5.85):
        H.append(window(f, x, 4.75, 1.0, 1.82, .13, 2, (.36, .68), frame='#f6f6f3', depth=.17, reveal=CR, sill='#d9d6cc', dark=2)); f.bevel('plaster', arch(x, 4.68, 1.3, 2.05, .16).difference(arch(x, 4.75, 1.0, 1.82, .13)), 0, .05, .015, CR); f.mould('plaster', [(0, 6.86), (.1, 6.88), (.14, 6.94), (.14, 7.0), (0, 7.03)], x-.72, x+.72, CR)
    aw = []
    for x in (1.6, 6.0): H.append(window(f, x, .95, 1.1, 1.95, .55, 1, (.36,), frame='#f3f3f0', depth=.2, dark=5, sill=None)); aw.append(x)
    d = arch(3.85, .1, 1.25, 2.8, .5); H.append(d); f.edges('plaster', d, -.4, 0, CR, inward=True); f.face('dark', d, -.62, '#2a2926'); f.prism('trim', box(3.3, .15, 3.62, 2.2), -.2, -.05, '#e9ebe9'); f.box('trim', 3.22, 4.48, 2.2, 2.28, -.35, -.1, '#e6e8e6'); f.box('trim', 4.42, 4.47, .15, 2.2, -.1, .55, '#e9ebe9', back=True)
    f.wall(mt, box(0, .55, s, 3.35), Y, H, step=.5); f.wall(mt, box(0, 3.35, s, e-.3), CR, H, step=.55); f.wall('brickp', box(0, -.4, s, .55).difference(d), '#7d5145', z=.07, step=.8); f.quad('concrete', (0, .55, .07), (s, .55, .07), (s, .6, 0), (0, .6, 0), '#6f4a40')
    # русты: низ белые полосы, верх кирпичики вразбежку
    ho = unary_union([arch(x, .6, 1.62, 2.55, .81) for x in aw]+[arch(3.85, .1, 1.75, 3.0, .7)])
    for y in np.arange(.72, 3.2, .37):
        for p in polys(box(.03, y, s-.03, y+.19).difference(ho)): f.bevel(mt, p, 0, .045, .012, CR)
    for x, w, y0 in ((1.6, 1.1, 2.35), (6.0, 1.1, 2.35), (3.85, 1.25, 2.4)):
        f.sweep('plaster', [(0, .22), (.08, .22), (.1, .12), (.06, .03), (0, 0)][::-1], arc_path(x, 1.0 if w < 1.2 else .2, w, y0+w/2-(1.0 if w < 1.2 else .2), w/2 if w < 1.2 else .5, 16)[::-1], CR)
        for i in range(7): t = math.radians(18+24*i); c = (x, y0); r0, r1, d_ = w/2+.26, w/2+.62, .075; f.bevel(mt, Polygon([(c[0]+r0*math.cos(t-d_), c[1]+r0*math.sin(t-d_)), (c[0]+r1*math.cos(t-d_*.8), c[1]+r1*math.sin(t-d_*.8)), (c[0]+r1*math.cos(t+d_*.8), c[1]+r1*math.sin(t+d_*.8)), (c[0]+r0*math.cos(t+d_), c[1]+r0*math.sin(t+d_))]), 0, .06, .012, CR if i % 2 else Y)
    wo = unary_union([box(x-.8, 4.6, x+.8, 7.1) for x in (1.55, 3.75, 5.85)])
    for i, y in enumerate(np.arange(4.72, 6.9, .31)):
        for x in np.arange(.08-(i % 2)*.32, s, .66):
            for p in polys(box(max(.05, x), y, min(s-.05, x+.56), y+.22).difference(wo)):
                if p.area > .03: f.bevel(mt, p, 0, .04, .014, CR)
    g = box(1.0, 3.5, 6.55, 4.42); st = unary_union([box(1.25, 3.72, 5.95+.35, 4.2)]).difference(unary_union([box(2.5, 3.6, 5.1, 3.86), box(3.2, 3.6, 4.4, 4.4)])); f.prism('plaster', g.difference(st), 0, .07, CR); f.edges('plaster', st, .0, .07, CR, inward=True); f.face('plaster', st, .012, Y); band(f, .85, 6.7, 4.4, .16, .16, CR); band(f, .9, 6.6, 3.42, .1, .1, CR)
    # карниз
    f.mould('plaster', [(0, 7.12), (.07, 7.15), (.07, 7.26), (0, 7.28)], 0, s, CR); row(f, 0, s, 7.33, .13, .17, .13, .11, CR, mt); f.mould('plaster', [(0, 7.52), (.12, 7.54), (.14, 7.68), (.26, 7.78), (.36, 7.92), (.38, 8.02), (0, 8.04)], 0, s, CR); f.box('metalred', -.15, s, 8.04, 8.12, -.3, .56, '#7d4742', step=2); f.quad('boards', (0, 8.04, 0), (s, 8.04, 0), (s, 8.04, .55), (0, 8.04, .55), '#544a44')
    for i in range(30): x = .3+i*.235; f.tube('wire', [(x, 8.02, .5), (x+.02, 8.02-.12-.16*((i*7) % 5)/5, .5)], .005, '#d8d6cf', 3)
    # вывески
    f.box('iron', 3.02, 4.7, 2.72, 3.08, .12, .24, '#111214', back=True); f.text('glow', 'СУВЕНИРЫ', 3.86, 2.93, .1, .245, '#58d46a', 'pt', maxw=1.3); f.text('glow', '10:00 18:30', 3.86, 2.77, .09, .245, '#58a4e0', 'pt', maxw=1.1)
    f.quad('banner', (.75, .75, .07), (3.05, .75, .07), (3.05, 2.2, .07), (.75, 2.2, .07), '#ffffff', uv=[(.0, .0), (.02, 0), (.02, .02), (0, .02)]) if False else None
    f.box('sign', .72, 3.05, .72, 2.22, .02, .075, '#c5dfe2'); f.box('sign', .72, 3.05, 1.95, 2.22, .075, .08, '#d6b13c'); f.text('sign', 'Вологодские вкусняшки', 1.88, 2.02, .13, .085, '#4a2a1c', 'script', maxw=2.1); f.text('sign', 'СУВЕНИРЫ', 1.88, 1.45, .33, .08, '#c3262c', 'slav', maxw=2.0); f.face('sign', Polygon([(1.35, 1.0), (2.25, 1.0), (2.25, .9), (2.6, 1.1), (2.25, 1.3), (2.25, 1.2), (1.35, 1.2)]), .08, '#b8202a')
    f.box('sign', 4.75, 5.25, 1.05, 2.0, .03, .05, '#8d1f2a'); f.text('sign', 'ЛЕН', 5.0, 1.62, .13, .055, '#f2d37a', 'slav', maxw=.4); f.box('sign', 6.72, 7.16, 1.0, 1.9, .03, .05, '#e8c64a'); f.text('sign', '10-18.30', 6.94, 1.5, .1, .055, '#a03324', 'pt', maxw=.38); f.face('sign', arch(6.0, 2.36, 1.0, .5, .5), -.1, '#a3222c'); f.text('sign', 'СУВЕНИРЫ', 6.0, 2.5, .1, -.095, '#f2d37a', 'slav', maxw=.7)
    plate(f, .42, 2.32, .46, .44, .05, '#7d2434', '97', sub='Советский проспект'); f.tube('iron', [(.35, 4.0, .02), (.35, 4.0, .75)], .018, '#2b2522', 6); f.tube('iron', [(.35, 3.6, .02), (.35, 3.95, .6)], .014, '#2b2522', 5)
    f.box('sign', .3, .4, 2.75, 3.85, .15, .7, '#5b2424', back=True)
    for i in range(2): f.box('concrete', 3.05-.2*(1-i), 4.75+.2*(1-i), -.3, .02+.12*i, .05, 1.3-.45*i, '#aaa498')
    pipe(f, .16, .1, 8.0, '#d7b3a4', .06, .16, zt=.5); pipe(f, s-.1, .1, 8.0, '#d7b3a4', .06, .16, zt=.5)
    # крыша над 97 и 99
    hip(f, 0, L, 14.9, 8.1, 2.3, .5, 'metalred', '#a0504a', .62, '#6b2d2a'); q = f.sub(dz=-2.2, dx=5.4); P = Polygon([(-.75, 8.8), (.75, 8.8), (0, 9.75)]); q.prism('boardsv', P, -2.2, 0, '#b86a5a'); q.face('trim', Polygon([(-.45, 8.98), (.45, 8.98), (0, 9.5)]), .015, '#efece4')
    for x0, x1, y0, y1 in ((-.95, 0, 8.7, 9.95), (0, .95, 9.95, 8.7)): q.quad('metalred', (x0, y0, .25), (x1, y1, .25), (x1, y1, -2.4), (x0, y0, -2.4), '#a0504a', uv=[(0, 0), (1.5, 0), (1.5, 2.5), (0, 2.5)], dirt=0)


def arcade(k):
    """Побелённая кирпичная аркада между 97 и 95 и ротонда во дворе."""
    w = lambda x, z: Q.C0+Q.T*x+Q.NO*z
    for x0, n in ((-49.4, 3), (-59.5, 3)):
        f = Frame(k, w(x0, .35), Q.T, SB, dirt=True); s = 2.33; L = n*s-.35+.35; top = 3.55; H = [arch(.55+(s-.0)*i+.88, -.4, 1.62, 3.05, .81) for i in range(n)]; r = np.random.default_rng(5+n); X = np.arange(0, L+.01, .24); t = [(x, top-(.0 if i % 5 else .12)-.07*r.random()) for i, x in enumerate(X)]; g = Polygon([(0, -.4), *[(x, y) for x, y in [(0, top)]], *t[1:-1], (L, top), (L, -.4)]).buffer(0)
        f.wall('peel', g, '#f3f0e6', H, step=.5); G = g.difference(unary_union(H)); f.edges('brickw', G, -.55, 0, '#e7e1d4'); b = Frame(k, w(x0+L, .35-.55), -Q.T, SB); b.wall('peel', affinity.scale(g, -1, 1, origin=(L/2, 0)), '#efebe0', [affinity.scale(h, -1, 1, origin=(L/2, 0)) for h in H], step=.7)
        for i in range(n+1):
            c = .28+s*i if i < n else L-.1; a, d = max(.02, c-.24), min(L-.02, c+.24)
            f.box('brickw', a-.04, d+.04, 2.02, 2.16, 0, .07, '#efeade'); f.bevel('plasterw', box(a+.03, .25, d-.03, 1.9), 0, .03, .01, '#ecd48c')
        for h in H: c = h.centroid.x; f.sweep('brickw', [(0, .2), (.05, .2), (.05, 0), (0, 0)][::-1], [q for q in arc_path(c, 1.8, 1.62, .85, .81, 14)][::-1], '#efeade')
    c = w(-54.2, -25.4); f = Frame(k, c, Q.T, SB, dirt=False); R = 7.3; e = 6.1; f.lathe('brick', [(R, -.4), (R, 1.5), (R, 3.1), (R, 4.6), (R, e)], 0, 0, '#e08a6a', 48)
    for y in np.arange(.5, e, .42): f.lathe('brick', [(R, 0), (R+.035, .01), (R+.035, .2), (R, .21)], 0, 0, '#e2906f', 48, y=y)
    f.lathe('trim', [(R, 0), (R+.35, .1), (R+.42, .3), (R+.1, .32)], 0, 0, '#7a3a34', 48, y=e-.1); f.lathe('metalred', [((R+.35)*math.cos(t), 3.7*math.sin(t)) for t in np.linspace(0, math.pi/2-.02, 12)], 0, 0, '#9a4a48', 48, y=e+.22)
    for i in range(24): t = i*math.pi/12; f.tube('zinc', [((R+.36)*math.cos(u)*math.sin(t), e+.23+3.7*math.sin(u), (R+.36)*math.cos(u)*math.cos(t)) for u in np.linspace(0, 1.5, 9)], .025, '#6c2c2d', 4)
    bend = lambda ph: (lambda x: (np.array([c+Q.T*0+(Q.NO*math.cos(ph+v/R)+Q.T*math.sin(ph+v/R))*R for v in np.atleast_1d(x)]), np.array([Q.NO*math.cos(ph+v/R)+Q.T*math.sin(ph+v/R) for v in np.atleast_1d(x)])))
    for ph, y, wd, h in ((.1, 4.3, 1.3, .95), (.85, 4.3, .7, .6), (-.75, 4.3, .7, .6), (.62, 1.6, .75, 1.1), (1.2, 1.6, .75, 1.1)): g = Frame(k, c, Q.T, SB, bend=bend(ph), dirt=False); o = box(-wd/2, y, wd/2, y+h); g.prism('trim', o.buffer(.05, join_style=2).difference(box(-wd/2+.05, y+.05, wd/2-.05, y+h-.05)).union(box(-.03, y, .03, y+h)), 0, .1, '#f0f0ec'); g.face('glass', o, .045, (1, 1, 1), uv=lambda q: np.column_stack([.3+q[:, 0]*.05, .3+0*q[:, 1]]))
    g = Frame(k, c, Q.T, SB, bend=bend(.0), dirt=False); g.box('sign', -2.6, 2.6, 5.2, 5.75, .1, .13, '#eef0ee', step=.4); g.text('sign', 'Мебель на любой вкус', 0, 5.36, .24, .14, '#6b7074', 'script', maxw=3.8); g = Frame(k, c, Q.T, SB, bend=bend(-.35), dirt=False); g.box('sign', -1.3, 1.3, 2.7, 3.15, .1, .5, '#efe9dc', step=.4); g.text('sign', 'ГОРОД МАСТЕРОВ', 0, 2.83, .19, .51, '#8a2f33', 'pt', maxw=2.2); g.box('dark', -.75, .75, .5, 2.6, .02, .05, '#26282a'); [g.box('concrete', -1.6, 1.6, -.4, .5-.16*i, .1, .9+.3*i, '#9c8570') for i in range(3)]


def b95(k):
    E = edges(167953500); j = facing(E, Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, SB); C = '#f4f1ea'; m = 'brickw'; BR = '#8a3b2c'; e = 5.45; H = []; X = (2.85, 6.95, 11.1, 15.25, 19.35)
    for i, x in enumerate(X):
        if i == 2: continue
        g = window(f, x, 1.0, 1.95, 3.05, .975, 2 if i != 0 else 2, (.52,), frame=BR, depth=.24, bar=.1, reveal='#8a3b2c', wallmat='trim', sill=None, dark=(5, 6, 0, 4, 3)[i]); H.append(g); f.sweep('trim', [(0, .1), (.06, .1), (.06, 0), (0, 0)][::-1], arc_path(x, 1.0, 1.95, 3.05, .975, 16)[::-1], BR)
        for v in (-.33, .33): f.box('trim', x+v-.035, x+v+.035, 2.98, 3.72, -.22, -.12, BR)
        f.box('trim', x-1.08, x+1.08, .93, 1.02, -.1, .1, BR); [f.tube('iron', [(x-.95, 1.15+.09*q, .06), (x+.95, 1.15+.09*q, .06)], .008, BR, 4) for q in range(4 if i > 0 else 1)]
    x = X[2]; d = arch(x, .5, 1.95, 3.5, .975); H.append(d); f.edges('trim', d, -.4, 0, BR, inward=True); fr = unary_union([d.difference(d.buffer(-.13)), box(x-1, 2.95, x+1, 3.08), box(x-1, 2.5, x+1, 2.6), box(x-.36, 2.55, x-.3, 3.0), box(x+.3, 2.55, x+.36, 3.0), box(x-1, .5, x-.62, 2.5)]+[LineString([(x, 3.05), (x+math.cos(t), 3.05+math.sin(t))]).buffer(.03) for t in np.radians((45, 90, 135))]).intersection(d); f.prism('trim', fr, -.4, -.12, BR); f.face('glass', arch(x, 2.55, 1.9, 1.42, .95), -.2, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]])); f.face('dark', box(x-.95, .5, x+.95, 2.55), -.55, '#25211e'); f.box('trim', x+.86, x+.94, .52, 2.48, -.12, .75, BR, back=True); f.box('trim', x-.6, x-.52, .52, 2.48, -.4, -.12, '#ddd9d0')
    f.wall(m, box(0, .35, L, e), C, H, step=.5, ys=(1, 2.6, 3.0)); f.wall('concrete', box(0, -.5, L, .4), '#8f8f88', z=.09, step=.8); f.quad('concrete', (0, .4, .09), (L, .4, .09), (L, .46, 0), (0, .46, 0), '#8f8f88')
    P = ((.05, 1.0), (8.45, 9.75), (12.45, 13.75), (L-1.5, L-.05))
    for x0, x1 in P:                                                                        # пилоны с кирпичным кружевом
        c = (x0+x1)/2; f.box(m, x0, x1, -.4, 6.05, 0, .16, C, step=1, top=False); f.box(m, x0-.06, x1+.06, 6.0, 6.18, -.5, .24, C); f.box('metal', x0-.1, x1+.1, 6.18, 6.24, -.55, .3, '#d5d8d9'); n = arch(c, 5.05, .3, .62, .15); f.prism(m, box(x0+.12, 4.95, x1-.12, 5.8).difference(n), .16, .21, C); f.face('dark', n, .165, '#cfcabd')
        for i, y in enumerate(np.arange(.75, 4.7, .3)):
            for v in ((-.27, .0, .27) if i % 2 else (-.14, .14)): f.box(m, c+v-.085, c+v+.085, y, y+.17, .16, .205, C, top=False)
        row(f, x0+.1, x1-.1, 4.78, .1, .1, .1, .22, C, m, .16)
    for x0, x1 in ((1.0, 8.45), (9.75, 12.45), (13.75, L-1.5)):                                   # карниз: пояса зубчиков
        f.box(m, x0, x1, 5.3, 5.45, 0, .22, C, step=1.5); row(f, x0, x1, 5.12, .1, .18, .1, .17, C, m); f.box(m, x0, x1, 5.03, 5.11, 0, .11, C, step=1.5); row(f, x0, x1, 4.86, .1, .16, .13, .1, C, m); f.box(m, x0, x1, 4.77, 4.84, 0, .06, C, step=1.5)
        f.box('metal', x0-.02, x1+.02, 5.45, 5.5, -.3, .36, '#c3c8ca', step=2)
        free = box(x0, 2.6, x1, 3.05).difference(unary_union([box(q-1.12, 2, q+1.12, 4) for q in X]))
        for p in polys(free): u0, _, u1, _ = p.bounds; f.box(m, u0, u1, 2.95, 3.05, 0, .1, C, step=1); row(f, u0, u1, 2.78, .1, .16, .11, .08, C, m); f.box(m, u0, u1, 2.58, 2.68, 0, .07, C, step=1); row(f, u0, u1, 2.44, .1, .14, .13, .05, C, m)
    for x in X:                                                                              # веера над арками
        for i in range(21):
            t = math.radians(4+172*i/20); c = (x, 3.07 if x != X[2] else 3.03); dd = .042; r0, r1 = 1.16, 1.42; f.prism(m, Polygon([(c[0]+r0*math.cos(t-dd), c[1]+r0*math.sin(t-dd)), (c[0]+r1*math.cos(t-dd), c[1]+r1*math.sin(t-dd)), (c[0]+r1*math.cos(t+dd), c[1]+r1*math.sin(t+dd)), (c[0]+r0*math.cos(t+dd), c[1]+r0*math.sin(t+dd))]), 0, .09, C, front=True)
        f.sweep(m, [(0, .44), (.1, .44), (.1, .53), (0, .53)][::-1], arc_path(x, 3.02, 1.95, 1.02, .975, 20)[::-1], C); f.box(m, x-.14, x+.14, 4.12, 4.62, 0, .16, C)
        if x != X[2]: row(f, x-1.0, x+1.0, .72, .1, .14, .14, .08, C, m); row(f, x-1.0, x+1.0, .5, .1, .16, .14, .08, C, m); f.box(m, x-1.05, x+1.05, .86, .93, 0, .1, C)
    for c, y in ((4.9, 3.95), (17.3, 4.1)):                                                      # ромбики
        for dx, dy in ((-.75, .28), (0, .0), (.75, .28)):
            for u, v in ((0, -.2), (-.16, -.1), (.16, -.1), (-.32, 0), (.32, 0), (-.16, .1), (.16, .1), (0, .2)): f.box(m, c+dx*.8+u*.8-.055, c+dx*.8+u*.8+.055, y+dy+v-.04, y+dy+v+.04, 0, .045, C, top=False)
    for x0, x1 in ((9.85, 10.02), (12.18, 12.35)):
        for y in np.arange(.8, 2.4, .42): f.bevel(m, box(x0-.1, y, x1+.1, y+.26), 0, .04, .012, C)
    # аттик-полукруг с окном и вывеска
    c = X[2]; ring_ = arch(c, 5.45, 2.7, 2.1, 1.35); wn = ring_seg(c, 5.98, 0, .82, 0, 180); f.wall(m, ring_, C, [wn], z=.1, step=.5); f.edges(m, ring_, -.5, .1, C); f.edges('trim', wn, -.15, .1, BR, inward=True); f.prism('trim', unary_union([wn.difference(wn.buffer(-.07))]+[box(c+v-.025, 5.9, c+v+.025, 6.9) for v in (-.42, 0, .42)]+[box(c-1, 6.32, c+1, 6.37)]).intersection(wn), -.15, -.02, BR); f.face('glass', wn, -.1, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]]))
    f.sweep(m, [(.1, .02), (.2, .02), (.24, .14), (.1, .16)][::-1], arc_path(c, 5.9, 2.7, 1.65, 1.35, 20)[::-1], C); f.sweep('metal', [(-6, .1), (.3, .1), (.3, .16), (-6, .16)][::-1], arc_path(c, 5.95, 2.7, 1.6, 1.35, 14)[::-1], '#c3c8ca')
    for i in range(17): t = math.radians(6+168*i/16); r0, r1 = .95, 1.15; f.prism(m, Polygon([(c+r0*math.cos(t-.04), 5.98+r0*math.sin(t-.04)), (c+r1*math.cos(t-.04), 5.98+r1*math.sin(t-.04)), (c+r1*math.cos(t+.04), 5.98+r1*math.sin(t+.04)), (c+r0*math.cos(t+.04), 5.98+r0*math.sin(t+.04))]), .1, .16, C)
    f.box('sign', c-1.6, c+1.6, 4.68, 5.42, .26, .34, '#a58f8c', back=True); f.box('sign', c-1.52, c-.82, 4.74, 5.36, .34, .345, '#e6e2c4'); f.text('sign', 'И', c-1.17, 4.8, .5, .35, '#3b4aa8', 'script', maxw=.6); f.text('sign', 'НТЕРЬЕР', c+.36, 4.83, .36, .35, '#efeacb', 'serif', maxw=2.2); f.text('sign', 'магазин', c+1.05, 5.27, .1, .35, '#d4b63c', 'script', maxw=.8)
    x = X[1]; f.box('sign', x-.9, x+.9, 1.1, 2.94, -.17, -.16, '#3f8fc0'); f.text('sign', 'ТОВАРЫ', x, 2.45, .36, -.155, '#d63a32', 'narrow', maxw=1.5); f.text('sign', 'ДЛЯ ДОМА', x, 2.18, .14, -.155, '#e9c93f', 'pt', maxw=1.2); f.box('sign', x-.8, x-.06, 1.92, 2.08, -.16, -.155, '#e9c93f'); f.box('sign', x+.06, x+.8, 1.92, 2.08, -.16, -.155, '#e9c93f'); f.text('sign', 'ПОСУДА', x-.43, 1.96, .08, -.15, '#6b3a2a', 'pt', maxw=.6); f.text('sign', 'ХОЗТОВАРЫ', x+.43, 1.96, .08, -.15, '#6b3a2a', 'pt', maxw=.62); [f.face('sign', ellipse(x+u, 1.45+v, r_, r_*.8, 16), -.154+.001*i, c_) for i, (u, v, r_, c_) in enumerate(((-.5, 0, .28, '#d8455a'), (-.45, .15, .2, '#efe4cc'), (.1, -.1, .2, '#7fb84a'), (.5, .05, .3, '#e2b43a'), (.35, .2, .16, '#5b6fc0')))]
    x = X[4]; f.box('sign', x-.9, x+.9, 1.1, 2.94, -.17, -.16, '#8f8a63'); [f.face('sign', ellipse(x+u, 2.1+v, r_, r_*1.1, 16), -.155+.001*i, c_) for i, (u, v, r_, c_) in enumerate(((-.35, .1, .22, '#5b4632'), (.25, 0, .3, '#c9a58a'), (.2, .28, .24, '#4a3423'), (-.1, -.3, .3, '#b9584a'), (-.55, -.65, .25, '#3f6f8c')))]
    plate(f, L-1.62, 2.1, .5, .46, .17, '#7d2446', '95', sub='Советский проспект'); g = f.sub(dx=4.95, dz=.12, dy=3.55); g.prism('trim', arch(0, 0, .34, .5, .17), -.05, .22, BR)
    for i in range(3): f.box('pavers', 11.1-1.9+.28*i, 11.1+1.9-.28*i, -.4, .1+.16*i, .1, 1.55-.4*i, '#cdbb98', step=1.5)
    # остальное: стены, крыша, слуховые окна
    shell(k, E, {j}, e, m, '#ece8de', '#8f8f88', step=1.6); D = 12.6; hip(f, .3, L-.3, D-.3, 5.5, 2.5, .1, 'metal', '#c4cacd', .62)
    for x in (5.7, 17.0):
        q = f.sub(dx=x, dz=-1.3); q.prism('brickw', arch(0, 5.4, .72, 1.35, .3).difference(arch(0, 5.75, .42, .75, .2)), -1.5, 0, C); q.face('dark', arch(0, 5.75, .42, .75, .2), -.1, '#2a2522'); q.box('trim', -.02, .02, 5.75, 6.5, -.08, -.02, BR); q.box('trim', -.21, .21, 6.05, 6.09, -.08, -.02, BR); q.sweep('metal', [(-1.7, .02), (.1, .02), (.1, .06), (-1.7, .06)][::-1], arc_path(0, 5.9, .72, .85, .3, 8)[::-1], '#aeb4b7')


def b93(k):
    E = edges(167953490); j = facing(E, Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, SB-.05); e = 7.15; H = []; GN = '#ffffff'; W = L-1.05; WD = '#d9d2c0'
    for i in range(7):
        x = 1.75+i*(W-3.3)/6
        for y, h in ((.95, 1.95), (4.35, 1.95)):
            pv = i > 2; H.append(window(f, x, y, 1.12, h, 0, 2, (.3,) if i < 4 else (), frame='#f3f3f0', depth=.1, sill=None, reveal='#c8a98a' if i % 3 == 0 else '#efeee8', wallmat='trim', dark=(3, 3, 1, 7, 5, 4, 5)[i])); f.prism('wood2', box(x-.56-.17, y-.13, x+.56+.17, y+h+.15).difference(box(x-.56, y, x+.56, y+h)), 0, .045, WD); f.box('wood2', x-.78, x+.78, y+h+.13, y+h+.2, 0, .1, WD); f.box('wood2', x-.75, x+.75, y-.16, y-.1, 0, .08, WD)
    f.wall('boardp', box(0, .35, W, e), GN, H, step=.55); f.box('boards', -.02, .2, .35, e, 0, .035, '#b7bfae', step=1); f.box('boards', W-.2, W, .35, e, 0, .035, '#b7bfae'); f.box('boards', 0, W, .28, .42, 0, .14, '#a39c8c', step=2); f.wall('concrete', box(0, -.6, W, .3), '#b1a998', z=.05, step=.7)
    r = np.random.default_rng(4)
    for x in np.arange(.2, W-.4, .55): f.bevel('concrete', box(x, -.12+.05*r.random(), x+.42+.1*r.random(), .2+.06*r.random()), .05, .09+.05*r.random(), .03, ['#b7ab93', '#a89c88', '#c2b8a4'][int(r.integers(0, 3))])
    for x, y in ((2.7, 3.55), (9.2, 3.4)): f.tube('wire', [(x, e, .02), (x+.05, y+1.4, .02), (x+.12, y, .02)], .009, '#5b5f58', 4)
    # карниз с большим свесом, шифер
    f.quad('boards', (-.7, e-.08, 0), (L+.1, e-.08, 0), (L+.1, e+.02, .95), (-.7, e+.02, .95), '#a9b3a4'); f.box('wood2', -.7, L+.1, e-.02, e+.2, .93, .98, '#a9b1a3', step=2); f.box('boards', 0, W, e-.35, e-.12, 0, .1, '#aab3a4', step=2)
    D = 14.4; hip(f, -.2, L-.6, D, e+.18, 3.1, .95, 'slate', '#ffffff', 0); 
    # чердачок
    q = f.sub(dx=9.0, dz=-1.5); y = e+.75; g = Polygon([(-1.25, y), (1.25, y), (1.25, y+1.35), (0, y+2.05), (-1.25, y+1.35)]); ws = [box(-.78, y+.45, -.18, y+1.25), box(.18, y+.45, .78, y+1.25)]; q.prism('boardp', g.difference(unary_union(ws)), -3.4, 0, GN); [q.face('dark', w_, -.25, '#16130f') for w_ in ws]; [q.prism('wood2', w_.buffer(.09, join_style=2).difference(w_), 0, .04, WD) for w_ in ws]; [q.box('wood2', w_.centroid.x-.02, w_.centroid.x+.02, y+.45, y+1.25, -.1, -.05, WD) for w_ in ws]
    for p0, p1 in (((-1.6, y+1.12), (0, y+2.16)), ((0, y+2.16), (1.6, y+1.12))): q.quad('slate', (*p0, .4), (*p1, .4), (*p1, -3.6), (*p0, -3.6), '#ffffff', uv=[(0, 0), (1.9, 0), (1.9, 4), (0, 4)], dirt=0); q.quad('wood2', (*p0, .41), (*p1, .41), (p1[0], p1[1]-.14, .41), (p0[0], p0[1]-.14, .41), '#c3c4b4') if False else q.prism('wood2', Polygon([p0, p1, (p1[0], p1[1]-.15), (p0[0], p0[1]-.15)]), .34, .42, '#c5c6b8')
    for x, z, c in ((4.0, -5.5, '#e8d6c4'), (13.6, -4.4, '#e0cfae'), (16.5, -7, '#efece4')): chim(f, x, z, e+1.2, e+3.6, .6, c, 'peel')
    f.tube('iron', [(11.6, e+1.6, -3), (11.6, e+4.2, -3)], .03, '#5b5f63', 6); [f.box('iron', 11.6-.5, 11.6+.5, e+y_, e+y_+.05, -3.03, -2.97, '#5b5f63', back=True) for y_ in (3.4, 3.75, 4.05)]
    # брандмауэр
    g = Polygon([(W, -.5), (L, -.5), (L, 5.2), (L-.18, 5.3), (L-.18, e+1.0), (W+.1, e+1.0), (W+.1, e), (W, e)]); f.wall('peel', g, '#f2efe6', z=.45, step=.6); f.edges('peel', g, -D, .45, '#efece2'); plate(f, W-1.0, 3.45, .78, .72, .03, '#27408f', '93', font='pt'); f.box('zinc', W-.75, W-.4, 2.1, 2.6, .02, .12, '#c9ccc6')
    shell(k, E, {j}, e, 'boardp', GN, '#a69d8c', .35, 1.6, (1.05, 1.8, (1.0, 4.4), '#efeee8', 3.4))


def b91(k):
    E = edges(167953488); j = facing(E, Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, 0); e = 6.75; H = []; C = '#f4e2bd'; X = ((3.25, 0), (7.65, 1), (11.6, 0), (15.55, 1), (20.3, 0)); s = L/23.7
    for x, d in X:
        x *= s
        for y in (1.25, 4.3):
            w = 2.0 if d and y < 4 else 1.2
            if d and y > 4: H.append(window(f, x+.42, y+.15, 1.15, 1.45, 0, 2, (.4,), frame='#f2f1ec', depth=.16, sill=None, dark=4)); dr = box(x-.95, y-.75, x-.2, y+1.6); H.append(dr); f.edges('trim', dr, -.16, 0, '#efe6d2', inward=True); f.prism('trim', dr.difference(box(x-.83, y+.1, x-.32, y+1.45)), -.16, -.06, '#eceae2'); f.face('glass', box(x-.84, y+.05, x-.3, y+1.5), -.12, (1, 1, 1), uv=lambda q: np.column_stack([.55+0*q[:, 0], .3+0*q[:, 1]]))
            else: H.append(window(f, x, y, w, 1.6, 0, 2, (.36,), frame='#f2f1ec' if x > 12 else '#dcd8cb', depth=.16, sill=None, reveal='#efe0c0', dark=None)); f.box('plaster', x-w/2-.16, x+w/2+.16, y-.16, y-.05, 0, .1, '#e6cf9f')
    f.wall('plaster', box(0, .75, L, e), C, H, step=.6); f.wall('plaster', box(0, -.5, L, .75), '#efe3c8', z=.07, step=1); f.quad('plaster', (0, .75, .07), (L, .75, .07), (L, .82, 0), (0, .82, 0), '#e8d8b6')
    for x, d in X:
        if not d: continue
        x *= s; y = 3.42; f.box('concrete', x-1.35, x+1.35, y, y+.12, 0, 1.05, '#cfc6b2', back=False); f.box('zinc', x-1.38, x+1.38, y+.1, y+.14, 0, 1.09, '#8f979a'); W_ = '#f0efe9'
        for q in (-1.28, 1.28):
            f.tube('zinc', [(x+q, y+.12, 1.0), (x+q, e, 1.0)], .03, W_, 6); f.tube('zinc', [(x+q, y-.75, .02), (x+q, y, .85)], .025, W_, 5)
            for z in np.arange(.12, 1.0, .12): f.tube('zinc', [(x+q, y+.14, z), (x+q, y+1.05, z)], .008, W_, 4)
            f.tube('zinc', [(x+q, y+1.05, 0), (x+q, y+1.05, 1.0)], .016, W_, 5)
        for v in np.arange(-1.28, 1.3, .13): f.tube('zinc', [(x+v, y+.14, 1.0), (x+v, y+1.05, 1.0)], .008, W_, 4)
        f.tube('zinc', [(x-1.28, y+1.05, 1.0), (x+1.28, y+1.05, 1.0)], .018, W_, 5); f.box('metal', x-1.55, x+1.55, e+.02, e+.1, 0, 1.25, '#a7b0b4')
    f.quad('plaster', (-.55, e, 0), (L+.55, e, 0), (L+.55, e+.02, .55), (-.55, e+.02, .55), '#efe2c4'); gutter(f, -.55, L+.55, e+.12, .55, '#8d979c'); hip(f, 0, L, 17.2, e+.12, 2.7, .55, 'metal', '#a9b4ba', .62)
    for x in (4.2, 9.0, 13.4, 20.0): chim(f, x, -4.4 if x > 5 else -5, e+1.2, e+3.0)
    q = f.sub(dx=13.0, dz=-2.6); q.box('zinc', -1.1, 1.1, e+.9, e+1.9, -2.5, 0, '#8f999e'); [q.box('dark', -.75, .75, e+1.05+.1*i, e+1.1+.1*i, .0, .03, '#3d4448') for i in range(7)]; q.quad('metal', (-1.35, e+1.85, .3), (1.35, e+1.85, .3), (1.35, e+2.3, -2.6), (-1.35, e+2.3, -2.6), '#a9b4ba', uv=[(0, 0), (2.7, 0), (2.7, 3), (0, 3)], dirt=0)
    for y in (3.1, 4.0, 4.9): f.lathe('trim', [(.0, 0), (.2, .02), (.33, .08), (.42, .17)], 0, 0, '#eceae4', 14) if False else None
    g = Frame(k, b, -f.n, 0); [(g.tube('zinc', [(.35, y, 0), (.35, y, .3)], .02, '#8f9599', 5), Frame(k, b+f.t*.35-f.n*.35, f.n*.8+f.t*.6, 0).prism('trim', ellipse(0, y, .36, .42, 20), 0, .05, '#efede6')) for y in (3.05, 3.95, 4.85)]
    f.tube('wire', [(L*.62, 3.2, .02), (L*.62, 3.55, .02), (L-.1, 3.5, .02)], .008, '#4b4b48', 4); plate(f, L-1.0, 1.9, .5, .42, .02, '#f2f2ee', '91', '#33415c')
    shell(k, E, {j}, e, 'plaster', '#ecd9b4', '#e9dcc0', .75, 1.6, (1.05, 1.5, (1.25, 4.35), '#eceae2', 3.3))


def apron(f, x, y, w, col=WH):
    """Белый «фартук» со ступенькой между этажами."""
    f.bevel('plasterw', Polygon([(x-w/2, y), (x+w/2, y), (x+w/2, y+.42), (x+w*.27, y+.42), (x+w*.27, y+.62), (x-w*.27, y+.62), (x-w*.27, y+.42), (x-w/2, y+.42)]), 0, .05, .015, col)


def lace89(f, x, low, up, dl=4, du=3, y0=.72, y1=4.22):
    """Одна ось дома 89: нижнее окно в рамке с сандриком, фартук, верхнее окно с лучковым или арочным наличником. low, up: окно w, глухая ниша b, ничего ''. Возвращает проёмы."""
    H = []; W = 'plasterw'
    if low:
        o = box(x-.56, y0, x+.56, y0+1.47); f.bevel(W, box(x-.8, y0-.2, x+.8, y0+1.62).difference(o), 0, .07, .02, WH); f.mould(W, [(.05, y0+1.62), (.1, y0+1.65), (.1, y0+1.8), (.18, y0+1.85), (.18, y0+1.91), (0, y0+1.94)], x-.86, x+.86, WH)
        if low == 'w': H.append(window(f, x, y0, 1.12, 1.47, 0, 2, (.34,), frame='#eceae3', depth=.2, sill=None, dark=dl, reveal=WH))
    apron(f, x, y0+2.16, 1.55)
    if up == 'a':
        w = 1.06; h = 2.42; y = y1; H.append(window(f, x, y, w, h, w/2, 2, (.42,), frame='#eceae3', depth=.2, sill=None, reveal=WH, dark=du)); cy = y+h-w/2
        f.sweep(W, [(0, .12), (.06, .12), (.06, 0), (0, 0)][::-1], arc_path(x, y, w, h, w/2, 16)[::-1], WH); f.sweep(W, [(0, .36), (.12, .36), (.15, .42), (0, .45)][::-1], arc_path(x, cy-.05, w, w/2+.05, w/2, 18)[::-1], WH)
        for q in range(15): t = math.radians(5+170*q/14); r0, r1 = w/2+.15, w/2+.32; f.prism(W, Polygon([(x+r0*math.cos(t-.055), cy+r0*math.sin(t-.055)), (x+r1*math.cos(t-.055), cy+r1*math.sin(t-.055)), (x+r1*math.cos(t+.055), cy+r1*math.sin(t+.055)), (x+r0*math.cos(t+.055), cy+r0*math.sin(t+.055))]), 0, .09, WH)
        for sd in (-1, 1):
            c = x+sd*(w/2+.26); f.lathe(W, [(.1, 0), (.1, .08), (.07, .12), (.085, .2), (.08, .62), (.105, .67), (.105, .75), (.08, .79), (.075, cy-y-.35), (.1, cy-y-.3), (.13, cy-y-.18), (.13, cy-y-.06)], c, .07, WH, 10, half=True, y=y); f.box(W, c-.16, c+.16, cy-.1, cy+.04, 0, .24, WH); f.bevel(W, box(c-.12, y-.38, c+.12, y-.02), 0, .14, .03, WH)
        f.box(W, x-.86, x+.86, y-.15, y-.05, 0, .17, WH)
    elif up:
        w = 1.08; h = 2.0; y = y1; o = arch(x, y, w, h, .16); f.bevel(W, arch(x, y-.1, w+.4, h+.26, .18).difference(o), 0, .08, .02, WH); f.sweep(W, [(0, .02), (.16, .02), (.18, .1), (0, .14)][::-1], [(x-.84, y+h+.06), (x-.55, y+h+.16), (x, y+h+.26), (x+.55, y+h+.16), (x+.84, y+h+.06)][::-1], WH)
        if up == 'w': H.append(window(f, x, y, w, h, .16, 2, (.36,), frame='#eceae3', depth=.2, sill=None, reveal=WH, dark=du))
        for sd in (-1, 1): c = x+sd*.68; [f.bevel(W, box(c-.08, y+u, c+.08, y+u+v), 0, .12, .025, WH) for u, v in ((.05, .5), (.72, .42), (h-.62, .5))]; f.prism(W, Polygon([(c-.1, y-.1), (c+.1, y-.1), (c+.08, y-.3), (c, y-.42), (c-.08, y-.3)]), 0, .13, WH)
        f.bevel(W, Polygon([(x-.6, y-.1), (x+.6, y-.1), (x+.55, y-.22), *[(x+.36*q+.12*math.cos(t), y-.22-.08*math.sin(t)) for q in (1, 0, -1) for t in np.linspace(0, math.pi, 6)], (x-.55, y-.22)]).buffer(0), 0, .06, .012, WH)
    return H


def belt89(f, x0, x1, e):
    """Карниз дома 89: две тяги, белый фриз, сухарики, вынос, лампы."""
    f.mould('plasterw', [(0, e-1.18), (.1, e-1.16), (.12, e-1.08), (.05, e-1.04), (0, e-1.03)], x0, x1, WH); f.mould('plasterw', [(0, e-.86), (.12, e-.84), (.14, e-.75), (.05, e-.72)], x0, x1, WH); f.wall('plasterw', box(x0, e-.75, x1, e-.3), WH, z=.05, step=1); row(f, x0, x1, e-.5, .13, .15, .13, .2, WH, 'plasterw', .05)
    f.mould('plasterw', [(.05, e-.36), (.22, e-.34), (.24, e-.27), (.34, e-.17), (.44, e-.05), (.46, e+.02), (0, e+.04)], x0, x1, WH); f.box('metal', x0-.1, x1+.1, e+.04, e+.1, -.2, .58, '#9aa1a4', step=2)
    for x in np.arange(x0+1.2, x1, 2.5): f.box('trim', x-.09, x+.09, e-.86, e-.64, .05, .3, '#cfcabd', back=True)


def b89(k):
    """Дом Смолиных. Размеры в метрах решены 28.12.2026 по панораме 2025 (46.300695,60.760452): семь осей с равными окнами, контур по спутнику из game/data/outlines.json."""
    P = np.array(json.load(open(_ROOT+'/game/data/outlines.json'))['167953485']['p']); E = [(a, b) for a, b in zip(P, np.roll(P, -1, 0))]
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in E) < 0: P = P[::-1]; E = [(a, b) for a, b in zip(P, np.roll(P, -1, 0))]
    j = facing(E, Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, 0); e = 8.05; H = []; Y = '#f4ecca'; YL = '#ebcf8a'; X = np.array([1.97, 4.31, 6.63, 8.9, 11.1, 13.23, 15.4])*L/17.3
    for i, x in enumerate(X): H += lace89(f, x, 'w', 'a' if 2 <= i <= 4 else 'w', (4, 7, 4, 3, 4, 7, 4)[i], (3, 5, 5, 1, 0, 1, 7)[i])
    f.wall('brickp', box(0, .32, L, e-.7), Y, H, step=.55, ys=(3.0, 3.8)); f.wall('peel', box(0, -.6, L, .32), '#f0ede3', z=.08, step=.7); f.quad('plaster', (0, .32, .08), (L, .32, .08), (L, .38, 0), (0, .38, 0), WH); belt89(f, 0, L, e)
    for x0, x1 in ((.0, 5.8), (L-5.8, L)):                                                      # фронтоны
        c = (x0+x1)/2; h = 1.35; tp = Polygon([(x0+.35, e+.12), (x1-.35, e+.12), (c, e+h-.12)]); f.prism('brickp', tp, -.4, .1, Y)
        for p, q in (((x0-.1, e+.1), (c, e+h+.05)), ((c, e+h+.05), (x1+.1, e+.1))):
            d = np.subtract(q, p); ln = np.hypot(*d); n = np.array([-d[1], d[0]])/ln; f.prism('plasterw', Polygon([p, q, tuple(np.subtract(q, n*.3)), tuple(np.subtract(p, n*.3))]), -.4, .3, WH); f.prism('plasterw', Polygon([p, q, tuple(np.subtract(q, n*.12)), tuple(np.subtract(p, n*.12))]), .3, .5, WH)
            for t in np.arange(.12, .95, .3/ln*1.0): s_ = np.add(p, d*t)-n*.3; f.prism('plasterw', Polygon([tuple(s_), tuple(s_+d/ln*.13), tuple(s_+d/ln*.13-n*.13), tuple(s_-n*.13)]), .1, .22, WH)
            f.quad('metal', (p[0], p[1]+.02, .56), (q[0], q[1]+.02, .56), (q[0], q[1]+.02, -4.5), (p[0], p[1]+.02, -4.5), '#aeb4b6', uv=[(0, 0), (ln, 0), (ln, 5), (0, 5)], dirt=0)
    c = X[3]-.2; f.slab('plasterw', box(c-1.6, e+.1, c+1.6, e+.8), -.5, .12, WH, .6); row(f, c-1.6, c+1.6, e+.5, .12, .13, .13, .22, WH, 'plasterw', .12); f.mould('plasterw', [(.12, e+.68), (.28, e+.72), (.34, e+.84), (.36, e+.92), (-.5, e+.94)], c-1.7, c+1.7, WH); f.box('metal', c-1.8, c+1.8, e+.92, e+.98, -.6, .42, '#9aa1a4')
    f.box('zinc', 5.45, 5.54, 2.55, 6.9, .04, .13, '#e3cf98'); plate(f, L-.6, 2.3, .42, .38, .02, '#f1f1ee', '89', '#3a4f8f', 'pt'); f.box('sign', L-.86, L-.4, 1.45, 2.15, .02, .04, '#e4e6e4'); f.box('sign', L-.7, L-.56, 1.62, 1.76, .04, .045, '#33363a')
    f.box('sign', .42, .56, 4.05, 5.7, .15, .85, '#e9c48c', back=True); f.box('sign', .41, .57, 4.02, 5.73, .85, .9, '#f2f0ea', back=True); [f.tube('iron', [(.49, y, 0), (.49, y, .2)], .02, '#3a3a3a', 5) for y in (4.3, 5.4)]      # вывеска ателье поперёк стены
    g = Frame(k, np.array(a)+f.t*.41, f.n, 0); g.text('sign', 'АТЕЛЬЕ', .5, 4.75, .15, .008, '#a4462c', 'pt', maxw=.6); g = Frame(k, np.array(a)+f.t*.57+f.n*1.0, -f.n, 0); g.text('sign', 'АТЕЛЬЕ', .5, 4.75, .15, .008, '#a4462c', 'pt', maxw=.6)
    # стена к дому 87: пять жёлтых осей с той же лепниной, дальше белая часть
    i = min(range(4), key=lambda q: np.hypot(*(np.array(E[q][1])-a)) if q != j else 9e9); a1, b1 = E[i]; M = float(np.hypot(*(b1-a1))); g = Frame(k, a1, b1-a1, 0); H = []; S = lambda v: M-v; cut = S(13.4)
    for v, lo, up in ((11.5, '', 'w'), (9.05, 'w', 'w'), (6.7, 'b', 'b'), (4.4, 'w', 'w'), (2.1, 'b', 'w')): H += lace89(g, S(v), lo, up, 4, 3)
    x = S(11.5); H.append(box(x-.5, -.1, x+.5, 2.0)); g.edges('plaster', box(x-.5, -.1, x+.5, 2.0), -.2, 0, WH, inward=True); g.prism('zinc', box(x-.5, -.1, x+.5, 2.0), -.2, -.12, '#e6e8e8'); [g.box('zinc', x-.4, x+.4, y, y+.7, -.12, -.1, '#dadddd') for y in (.2, 1.1)]
    g.quad('metal', (x-.9, 2.5, .95), (x+.9, 2.5, .95), (x+.9, 2.95, 0), (x-.9, 2.95, 0), '#3b3f45'); g.quad('metal', (x+.9, 2.48, .95), (x-.9, 2.48, .95), (x-.9, 2.93, 0), (x+.9, 2.93, 0), '#3b3f45'); [g.tube('iron', [(x+q, 1.75, .02), (x+q, 2.1, .5), (x+q, 2.48, .9)], .02, '#2c2f33', 5) for q in (-.8, .8)]
    HW = []; [HW.append(window(g, S(v), y, 1.12, h, 0, 2, (.33,), frame='#e2e2dc', depth=.15, sill='#c9cccd')) for v in np.arange(15.4, M-1, 2.55) for y, h in ((.75, 1.9), (4.35, 2.0))]
    for v in np.arange(15.4, 29, 2.55): [g.box('iron', S(v)-.55, S(v)+.55, y, y+.03, .02, .05, '#c4c8c8') for y in np.arange(.8, 2.6, .2)]; [g.box('iron', S(v)+q-.012, S(v)+q+.012, .75, 2.65, .02, .05, '#c4c8c8') for q in (-.5, -.25, 0, .25, .5)]
    for v, y in ((16.6, 4.9), (16.6, 3.9), (18.9, 3.5)): g.box('trim', S(v)-.42, S(v)+.42, y, y+.62, .15, .5, '#e4e4de', back=True); g.prism('dark', ellipse(S(v)-.1, y+.31, .24, .24), .5, .505, '#2c3032')
    g.wall('brickp', box(cut, .32, M, e-.7), YL, H, step=.55, ys=(3.0, 3.8)); g.wall('plaster', box(0, .32, cut, e-.7), '#f1eee4', HW, step=.8); g.box('plaster', cut-.8, cut, .32, e-.75, 0, .08, '#f1eee4'); g.wall('peel', box(0, -.6, M, .32), '#b9b3a2', [box(x-.5, -.6, x+.5, .32)], z=.06, step=.8); belt89(g, 0, M, e)
    shell(k, E, {j, i}, e, 'plaster', '#f1ecdc', '#d9d2c0', .35, 1.8, (1.1, 1.8, (.8, 4.3), '#eceae3', 3.1)); D = M; h = 3.0; y = e+.1; o = .5; X0, X1, Z0, Z1 = -o, L+o, 0.4, -D-o; c = L/2; r = L/2+o
    U = '#b4babc'; f.raw('metal', [(X0, y, Z0), (X1, y, Z0), (c, y+h, Z0-r)], [np.array([0, r, h])/math.hypot(r, h)]*3, [[0, 1, 2]], U, uv=[(0, 0), (L, 0), (c, 10)], dirt=0); f.raw('metal', [(X1, y, Z1), (X0, y, Z1), (c, y+h, Z1+r)], [np.array([0, r, -h])/math.hypot(r, h)]*3, [[0, 1, 2]], U, uv=[(0, 0), (L, 0), (c, 10)], dirt=0)
    f.quad('metal', (X0, y, Z1), (X0, y, Z0), (c, y+h, Z0-r), (c, y+h, Z1+r), U, uv=[(0, 0), (37, 0), (27, 10), (10, 10)], dirt=0); f.quad('metal', (X1, y, Z0), (X1, y, Z1), (c, y+h, Z1+r), (c, y+h, Z0-r), U, uv=[(0, 0), (37, 0), (27, 10), (10, 10)], dirt=0)
    for x, z in ((13.5, -11), (15.0, -20)): chim(f, x, z, e+.9, e+3.0)
    f.box('zinc', 1.7, 2.5, e+.4, e+2.0, -9.4, -8.6, '#b9c0c4', back=True); f.lathe('zinc', [(.3, 0), (.3, .35), (.42, .36), (.42, .8), (0, .81)], 2.1, -9.0, '#a9b0b4', 14, y=e+2.0); f.tube('iron', [(3.6, e+1, -9), (3.6, e+5.2, -9)], .03, '#4a4e50', 5); [f.tube('iron', [(3.6-w, y_, -9), (3.6+w, y_, -9)], .015, '#4a4e50', 4) for w, y_ in ((.7, e+5.0), (.5, e+4.6), (.8, e+4.2))]


def b68(k):
    """Школа/колледж: ризалит в 5 осей с высоким аттиком, два крыла."""
    E = edges(96052015); C = '#efe8d2'; W_ = '#f3f1ea'; RD = '#a65049'; js = [j for j in facing(E, -Q.NO) if np.hypot(*(E[j][1]-E[j][0])) > 15]; js = sorted(js, key=lambda j: -np.hypot(*(E[j][1]-E[j][0]))*0+(((E[j][0]+E[j][1])/2-Q.C0) @ Q.NO)); mid, wings = js[0], js[1:]; hw, hm = 7.55, 8.35
    a, b = E[mid]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, 0); H = []; X = [L*q for q in (.137, .32, .5, .68, .863)]
    for i, x in enumerate(X):
        H.append(window(f, x, 4.85, 2.05, 2.25, 0, 4, (.36,), frame='#f0efe9', depth=.18, sill=None, reveal=W_, colw=(1, 1.1, 1.1, 1), dark=1)); f.box('plaster', x-1.2, x+1.2, 4.62, 4.78, 0, .14, W_)
        if i != 2: H.append(window(f, x, 1.2, 2.05, 2.2, 0, 4, (.36,), frame='#f0efe9', depth=.18, sill=None, reveal=W_, colw=(1, 1.1, 1.1, 1), dark=5)); f.box('plaster', x-1.2, x+1.2, .98, 1.12, 0, .14, W_)
    x = X[2]; f.prism('plaster', box(x-1.25, 4.72, x+1.25, 7.32).difference(box(x-1.03, 4.85, x+1.03, 7.1)), 0, .06, W_); d = box(x-1.35, .55, x+1.35, 3.35); H.append(d); f.edges('plaster', d, -.35, 0, W_, inward=True); f.box('trim', x-1.35, x+1.35, 2.52, 2.62, -.35, -.1, '#e9e8e2'); f.face('glass', box(x-1.3, 2.6, x+1.3, 3.33), -.2, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]])); [f.box('trim', x+v-.03, x+v+.03, 2.6, 3.35, -.22, -.12, '#e9e8e2') for v in (-.6, .6)]
    f.prism('zinc', box(x-1.32, .56, x-.015, 2.5), -.3, -.18, '#6d7884'); f.prism('zinc', box(x+.015, .56, x+1.32, 2.5), -.3, -.18, '#6d7884'); f.bevel('plaster', box(x-1.7, .4, x+1.7, 3.62).difference(d), 0, .1, .02, W_); f.box('plaster', x-1.9, x+1.9, 3.62, 3.86, 0, .75, W_); f.box('zinc', x-1.95, x+1.95, 3.86, 3.9, 0, .8, '#c9ccc9')
    f.lathe('plaster', [(0, 0)], x, 0, W_, 8) if False else None; f.sweep('plaster', [(0, .06), (.1, .06), (.1, 0), (0, 0)][::-1], [(x+.3*math.cos(t), 4.24+.3*math.sin(t)) for t in np.linspace(2*math.pi, 0, 25)[:-1]], '#e3dfd2', closed=True, caps=False); f.prism('plaster', ellipse(x, 4.24, .27, .27), 0, .05, '#e9e5d8')
    f.wall('plaster', box(0, .7, L, hm-.7), C, H, step=.7); f.wall('plaster', box(0, -.5, L, .75), '#a9adb2', z=.08, step=1.2); f.box('plaster', 0, L, .75, .95, 0, .1, W_, step=2)
    P = [(0, 1.05), (X[0]+1.35, X[1]-1.35), (X[3]+1.35, X[4]-1.35), (L-1.05, L)]
    for x0, x1 in P: f.box('plaster', x0, x1, .75, hm-.6, 0, .1, W_, step=1.5); quoin(f, x0+.0, x1-.0, .95, hm-.75, .5, .06, .16, W_)
    f.wall('plaster', box(0, hm-.7, L, hm), W_, z=.12, step=1.2); f.mould('plaster', [(.12, hm-.3), (.3, hm-.25), (.34, hm-.12), (.55, hm-.02), (.6, hm+.08), (0, hm+.1)], 0, L, W_); f.box('metalred', -.1, L+.1, hm+.09, hm+.15, -.2, .72, RD, step=3)
    at = 1.95; f.wall('plaster', box(.35, hm+.1, L-.35, hm+at), W_, z=-.1, step=1.2); f.box('plaster', .3, L-.3, hm+at-.62, hm+at-.54, -.1, .0, W_, step=2); [f.box('plaster', q-.11, q+.11, hm+at-.45, hm+at-.2, -.1, .22, W_, top=False) for q in np.linspace(.7, L-.7, 17)]; f.mould('plaster', [(-.1, hm+at-.2), (.25, hm+at-.18), (.3, hm+at-.04), (.42, hm+at+.06), (-.1, hm+at+.08)], .3, L-.3, W_); f.box('metalred', .15, L-.15, hm+at+.07, hm+at+.13, -.8, .55, RD, step=3)
    for sd, x0 in ((-1, .35), (1, L-.35)): f.raw('plaster', [(x0, hm+.1, -8), (x0, hm+.1, -.1), (x0, hm+at, -.1), (x0, hm+at, -8)], [(sd, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]] if sd < 0 else [[0, 2, 1], [0, 3, 2]], W_)
    f.quad('metalred', (.15, hm+at+.1, -.2), (L-.15, hm+at+.1, -.2), (L-.15, hm+at-.2, -8), (.15, hm+at-.2, -8), RD, uv=[(0, 0), (L, 0), (L, 8), (0, 8)], dirt=0)
    for x in np.linspace(.6, L-.6, 6): f.box('trim', x-.13, x+.13, hm-.52, hm-.36, .12, .42, '#9aa0a3', back=True)
    for i, (x, w, y, c) in enumerate(((X[1]+.25, .8, 3.7, '#3f55a8'), (X[3]+1.7, .75, 1.95, '#3f55a8'), (L-.52, .72, 1.95, '#5a2f28'), (X[0]+1.75, .7, 2.35, '#eef0ee'), (X[0]+1.75, .7, 1.85, '#eef0ee'), (.5, .5, 1.9, '#e8eef0'))): f.box('sign', x-w/2, x+w/2, y, y+.5, .17, .19, c); f.box('sign', x-w*.35, x+w*.35, y+.3, y+.34, .19, .195, '#d8dce4' if i < 3 else '#4a78b0'); f.box('sign', x-w*.3, x+w*.3, y+.18, y+.21, .19, .195, '#d8dce4' if i < 3 else '#4a78b0')
    x = X[2]
    for i in range(4): f.box('concrete', x-2.9+.3*i, x+2.4-.25*i, -.5, .13*(i+1), 0, 2.6-.42*i, '#77766f', step=1.4)
    for z in (.9, 2.4): f.tube('zinc', [(x-2.7, .2, z), (x-2.7, 1.25, z), (x-5.5, .75, z), (x-5.5, 0, z)], .022, '#c4c8ca', 6)
    f.lathe('trim', [(.62, 0), (.62, .08), (0, .09)], X[3]+2.6, 1.35, '#dcdad2', 16); [f.lathe('trim', [(.17, 0), (.17, .245)], X[3]+2.6, 1.35, '#4c7a4e' if i % 2 else '#b5453d', 12, y=.08+i*.245) for i in range(8)]; f.lathe('trim', [(.17, 0), (.2, .05), (.0, .3)], X[3]+2.6, 1.35, '#b5453d', 12, y=2.04)
    for j in wings:
        a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, 0); H = []; left = ((a-Q.C0) @ Q.T) > -70; sx = (lambda v: v) if not left else (lambda v: L-v); S = [1.35+i*(L*.71-2.7)/5 for i in range(6)]
        for i, x in enumerate(S):
            x = sx(x); [(H.append(window(f, x, y, 1.12, 1.95, 0, 2, (.38,), frame='#f0efe9', depth=.18, sill=None, reveal=W_, dark=(1 if y > 3 else None))), f.box('plaster', x-.75, x+.75, y-.2, y-.07, 0, .12, W_)) for y in (1.25, 4.6)]
        f.wall('plaster', box(0, .7, L, hw-.7), C, H, step=.8); f.wall('plaster', box(0, -.5, L, .75), '#a9adb2', z=.08, step=1.2); f.box('plaster', 0, L, .75, .9, 0, .08, W_, step=2)
        for c in (S[2]+(S[3]-S[2])/2, L*.71, L-.4): c = sx(c); f.box('plaster', c-.36, c+.36, .75, hw-.6, 0, .08, W_, step=1.5); quoin(f, c-.36, c+.36, .9, hw-.75, .48, .06, .14, W_)
        c = sx(L*.71+(L*.29-.4)/2+.15); g = box(c-1.75, 1.9, c+1.75, 6.0); f.bevel('plaster', g.difference(box(c-1.55, 2.1, c+1.55, 5.8)), 0, .07, .02, W_); f.box('sign', c-1.3, c+1.3, 4.0, 5.65, .03, .07, '#23323f' if not left else '#c5d5df'); [f.face('sign', ellipse(c+u, 4.75+v, r_, r_*1.3, 16), .075+.002*q, c_) for q, (u, v, r_, c_) in enumerate(((-.6, .0, .3, '#4a6d86' if not left else '#6f8aa0'), (.1, .1, .32, '#8b6a50'), (.7, .2, .18, '#d8b84a')))]
        f.wall('plaster', box(0, hw-.7, L, hw), W_, z=.1, step=1.4); f.mould('plaster', [(.1, hw-.28), (.24, hw-.24), (.28, hw-.1), (.46, hw), (.5, hw+.08), (0, hw+.1)], 0, L, W_); f.box('metalred', -.1, L+.1, hw+.09, hw+.15, -.2, .62, RD, step=3)
        for x in np.linspace(.8, L-.8, 7): f.box('trim', x-.13, x+.13, hw-.5, hw-.34, .1, .4, '#9aa0a3', back=True)
        x0, x1 = sorted((sx(L), sx(L*.71))); f.box('plaster', x0+.1, x1-.1, hw+.15, hw+.62, -.9, .0, W_, back=True); f.box('metalred', x0, x1, hw+.62, hw+.68, -1.0, .12, RD)
        D = 12.4 if left else 14.9; hip(f, 0, L, D, hw+.12, 2.3, .3, 'metalred', '#b7706a', .7, '#7a3a36'); q = f.sub(dx=L*.45, dz=-2.2); q.box('metalred', -1, 1, hw+.5, hw+1.35, -2.2, 0, RD); [q.box('dark', -.6, .6, hw+.75+.1*i, hw+.8+.1*i, 0, .03, '#5d6468') for i in range(5)]
    shell(k, E, {mid, *wings}, hw, 'plaster', '#eae2cb', '#a9adb2', .75, 1.8, (1.3, 1.95, (1.25, 4.6), '#f0efe9', 3.3))


def b68a(k):
    """«Северный лён»: высокая зелёная вальма на белых столбах вокруг веранды."""
    g = poly(96051957); E = edges(96051957); j = facing(E, -Q.NO)[0]; a, b = E[j]; L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, 0); C = '#f2efe8'; GR = '#4f7d69'; in_ = [p for p in polys(g.buffer(-2.3, join_style=2))][0]; r = rings(in_)[0]; o = rings(polys(g.buffer(-.35, join_style=2))[0])[0]
    for p, q in zip(r, np.roll(r, -1, 0)):
        l = float(np.hypot(*(q-p)))
        if l < 1: continue
        w = Frame(k, p, q-p, .35); H = []; n = int(l/2.6)
        for i in range(n): x = l*(i+.5)/n; H.append(window(w, x, .55 if i % 3 else .02, 1.5, 1.75 if i % 3 else 2.28, .75, 3, (.35,), frame='#f0eee8', depth=.12, sill=None, reveal='#c9a878', dark=5))
        w.wall('brickp', box(0, 0, l, 2.75), '#d9b98a', H, step=.8)
    for p, q in zip(o, np.roll(o, -1, 0)):
        l = float(np.hypot(*(q-p)))
        if l < 1: continue
        w = Frame(k, p, q-p, 0); n = max(1, int(round(l/3.6)))
        for i in range(n+1):
            x = l*i/n; s = [(.52, 0), (.5, .3), (.42, .75), (.36, 1.3), (.35, 2.55)]
            for (h0, y0), (h1, y1) in zip(s[:-1], s[1:]):
                for sd in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    P = lambda h, y, u: (x+(sd[0]*h if sd[0] else u*h*(-1 if sd[1] < 0 else 1)), y, (sd[1]*h if sd[1] else u*h*(-1 if sd[0] > 0 else 1))-.1); w.quad('plaster', P(h0, y0, -1), P(h0, y0, 1), P(h1, y1, 1), P(h1, y1, -1), C)
        w.box('concrete', 0, l, -.4, .38, -2.2, .02, '#d8d4ca', step=2, bottom=False); w.box('plaster', -.3, l+.3, 2.5, 2.8, -.45, .3, C, step=2, back=True)
        for y in (.7, 1.0, 1.28): w.tube('zinc', [(.4, y, -.05), (l-.4, y, -.05)], .018, '#c3c8ca', 5)
        for x in np.arange(.6, l-.4, .62): w.tube('zinc', [(x, .38, -.05), (x, 1.28, -.05)], .012, '#c3c8ca', 4)
    # крыша: нижний скат положе, верхний круче, площадка сверху
    c = np.array(in_.centroid.coords[0]); lv = [(g.buffer(.75, join_style=2), 2.75), (g.buffer(-.9, join_style=2), 3.45), (g.buffer(-5.2, join_style=2), 7.7)]
    rs = [rings(polys(q)[0])[0] for q, _ in lv]; m = min(map(len, rs)); base = rings(g)[0]
    def off(d):
        n = len(base); out = []
        for i in range(n):
            p0, p1, p2 = base[i-1], base[i], base[(i+1) % n]; n1 = np.array([(p1-p0)[1], -(p1-p0)[0]])/np.hypot(*(p1-p0)); n2 = np.array([(p2-p1)[1], -(p2-p1)[0]])/np.hypot(*(p2-p1)); mt = (n1+n2)/(1+n1 @ n2); out.append(p1+mt*d)
        return np.array(out)
    rr = [(off(.75), 2.75), (off(-.7), 3.45)]; tp = c+(off(-.7)-c)*.36; rr.append((tp, 7.7)); kk = Frame(k, c, Q.T, 0, dirt=False)
    for (r0, y0), (r1, y1) in zip(rr[:-1], rr[1:]):
        for i in range(len(r0)):
            j_ = (i+1) % len(r0); w = Frame(k, r0[i], r0[j_]-r0[i], 0); l0 = float(np.hypot(*(r0[j_]-r0[i]))); P = lambda q, y: (float((q-r0[i]) @ w.t), y, float((q-r0[i]) @ w.n)); A, B, C_, D_ = P(r0[i], y0), P(r0[j_], y0), P(r1[j_], y1), P(r1[i], y1); sl = math.hypot(abs(C_[2]), y1-y0); w.quad('tile', A, B, C_, D_, GR, uv=[(A[0], 0), (B[0], 0), (C_[0], sl), (D_[0], sl)], dirt=0)
    v, ix = tri2(Polygon(tp)); k.add('tile', np.column_stack([v, np.full(len(v), 7.7)]), [[0, 0, 1]]*len(v), v, ix, hexc(GR)); v, ix = tri2(Polygon(off(.75))); k.add('boards', np.column_stack([v, np.full(len(v), 2.74)]), [[0, 0, -1]]*len(v), v, ix[:, ::-1], hexc('#d9d2c2'))
    for x in (.24, .36, .6, .7): q = f.sub(dx=L*x, dz=-3.0); y = 5.35; q.box('zinc', -.42, .42, y-.55, y+.55, -.35, .32, '#5b6166', bottom=False); q.quad('glass', (-.34, y-.48, .33), (.34, y-.48, .33), (.34, y+.48, .33), (-.34, y+.48, .33), (1, 1, 1), uv=[(.3, .3)]*4)
    f.box('sign', L*.72, L*1.02, 2.95, 3.75, .75, .85, '#2f86b8', back=True); f.text('sign', 'СЕВЕРНЫЙ ЛЁН', L*.87, 3.18, .33, .86, '#e2562e', 'slav', maxw=L*.27); f.box('sign', L*.14, L*.26, 2.95, 3.75, .75, .82, '#8f3a35', back=True); f.text('sign', 'Романтик', L*.2, 3.3, .18, .83, '#f0e4d4', 'script', maxw=1.5); f.box('sign', L*.29, L*.4, 2.95, 3.7, .75, .82, '#dfe3e2', back=True); f.box('sign', L*.755, L*.785, .75, 2.1, .32, .36, '#e2b43a'); f.text('sign', 'ЛЕН', L*.77, 1.95, .16, .37, '#2f6f94', 'slav', vertical=True); f.box('sign', L*.985, L*1.02, .8, 2.3, .45, .5, '#d9e3ea'); f.text('sign', 'ЛЕН', L*1.0025, 2.12, .17, .51, '#c8402c', 'slav', vertical=True)


def kiosk(k):
    f = Frame(k, Q.C0+Q.T*-55.4+Q.NO*21.6, -Q.T, .02); L, D, e = 3.9, 2.5, 2.35; C = '#e9e4c9'; PK = '#e0588f'
    for a, t, l in ((f.o, f.t, L), (f.o+f.t*L, -f.n, D), (f.o+f.t*L-f.n*D, -f.t, L), (f.o-f.n*D, f.n, D)):
        w = Frame(k, a, t, .02); H = [box(1.45, 1.05, 2.55, 2.1)] if l == L and a is f.o else []; w.wall('boardsv', box(0, 0, l, e), C, H, step=1.0); [w.box('trim', x-.06, x+.06, 0, e, 0, .06, '#f0eee4') for x in (.06, l-.06)]
        n = int(l/.32); [w.quad('cloth', (l*i/n, e-.05, .35), (l*(i+1)/n, e-.05, .35), (l*(i+1)/n, e+.55, .12), (l*i/n, e+.55, .12), PK if i % 2 else '#f0a8c4') for i in range(n)]; [w.prism('cloth', ellipse(l*(i+.5)/n, e-.05, l/n/2, .12, 10), .33, .36, PK if i % 2 else '#f0a8c4') for i in range(n)]
        w.text('sign', 'МОРОЖЕНОЕ', l/2, e+.1, .3, .4, '#f7f2f4', 'pt', depth=.02, maxw=l*.72)
    window(f, 2.0, 1.05, 1.1, 1.05, 0, 2, (.4,), frame='#f2f2ee', depth=.12, sill=None, dark=6); f.box('trim', 1.35, 2.65, .97, 1.05, 0, .22, '#f2f2ee')
    for x in (.7, 3.25): f.box('sign', x-.42, x+.42, .85, 2.15, .02, .05, PK); [f.face('sign', ellipse(x-.22+.22*i, 1.2+.33*q, .09, .11, 12), .055, ('#f3e6cf', '#f0c0d0', '#7a4a35', '#bfe0c8')[(i+q) % 4]) for i in range(3) for q in range(3)]; f.text('sign', 'МОРОЖЕНОЕ', x, 2.02, .08, .055, '#ffffff', 'pt', maxw=.7)
    v = [(-.1, e+.55, .12), (L+.1, e+.55, .12), (L+.1, e+.6, -D-.1), (-.1, e+.6, -D-.1)]; f.quad('trim', *v, '#e8a9c2')


ALL = (b97, b95, b93, b91, b89, b68, b68a, kiosk, arcade)
IDS = [167953494, 167953500, 167953490, 167953488, 167953485, 96052015, 96051957]
