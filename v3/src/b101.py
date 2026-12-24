"""Советский проспект, 101/103. Ритм окон, лепнина, вывески записаны глазами с панорам Яндекса 22.12.2026;
длина от контура OSM, высоты и выносы на глаз."""
from kit import *

Y, WH, WH2 = '#f8da98', '#f8f6f0', '#efeee8'            # охра, побелка, побелка в тени
RED = '#8e2a2c'
C0 = np.array([-24.1, -92.8]); C1 = np.array([39.3, -155.9]); L = float(np.hypot(*(C1-C0))); T = (C1-C0)/L; NO = np.array([T[1], -T[0]])
R = 7.3; TURN = math.radians(101.8); TT = 9.0; ARC = R*TURN                     # скругление к Красному переулку
CC = C0+T*TT-NO*R
S0 = TT-ARC                                                                     # начало дуги (отрицательное x)


def bend(x):
    x = np.atleast_1d(np.asarray(x, float)); c = np.empty((len(x), 2)); n = np.empty((len(x), 2))
    a = np.clip((TT-x)/R, 0, TURN); ca, sa = np.cos(a), np.sin(a)
    n[:, 0] = NO[0]*ca+NO[1]*sa; n[:, 1] = -NO[0]*sa+NO[1]*ca                    # поворот нормали к северо-западу
    c[:] = CC+n*R; m = x > TT; c[m] = C0+x[m, None]*T; n[m] = NO
    m = x < S0; t = np.column_stack([-n[:, 1], n[:, 0]]); c[m] += t[m]*(x[m]-S0)[:, None]
    return c, n


def strips(x0, x1, ys, h=.085):
    n = max(1, math.ceil((x1-x0)/.45)) if x0 < TT else 1; e = np.linspace(x0, x1, n+1)               # на скруглении режем на куски
    return [box(a, y, b, y+h) for y in ys for a, b in zip(e[:-1], e[1:])]


def grooves(f, gs, col=Y, d=.045):
    for g in gs:
        for p in polys(g): f.face('paint', p, -d, col); f.edges('paint', p, -d, 0, WH, inward=True)


def ybase(f, x0, x1, h, z=.05):
    """Цоколь с выкрошившейся штукатуркой."""
    f.wall('paint', box(x0, 0, x1, h), Y, z=z, step=.5); f.quad('paint', (x0, h, z), (x1, h, z), (x1, h+.04, 0), (x0, h+.04, 0), Y)
    f.quad('paint', (x0, 0, 0), (x0, 0, z), (x0, h, z), (x0, h, 0), Y); f.quad('paint', (x1, 0, z), (x1, 0, 0), (x1, h, 0), (x1, h, z), Y)


def patch(f, cx, y, w, h, z=.052, seed=0):
    """Скол штукатурки до серой кладки: неровное пятно."""
    r = np.random.default_rng(seed); a = np.linspace(0, 2*math.pi, 49)[:-1]; q = 1+sum(r.normal(0, .16/k**.8)*np.cos(k*a+r.uniform(0, 6)) for k in range(2, 14))
    g = Polygon([(cx+w/2*k*math.cos(t), y+h/2*k*math.sin(t)) for k, t in zip(q, a)]).buffer(0).intersection(box(cx-w, .0, cx+w, 3)); f.face('concrete', g.buffer(.035), z, '#efe6d2'); f.face('brick', g, z+.006, '#d9d0c0')


def belt(f, x0, x1, y, h=.24, out=.17, col=WH, z=0.):
    f.mould('paint', [(z, y), (z+.05, y), (z+.05, y+h*.25), (z+out*.5, y+h*.38), (z+out*.55, y+h*.62), (z+out, y+h*.72), (z+out, y+h*.9), (z, y+h)], x0, x1, col)
    f.mould('zinc', [(z+out+.02, y+h*.9), (z+out+.02, y+h*.93), (z, y+h+.02)], x0, x1, '#c3c8c9', caps=False)


def thin(f, x0, x1, y, h=.09, out=.07, col=WH):
    f.mould('paint', [(0, y), (out*.6, y+h*.1), (out, y+h*.5), (out, y+h*.8), (0, y+h)], x0, x1, col)


def halfround(f, cx, y, r=.27):
    f.sweep('paint', [(0, .1), (.08, .1), (.1, .04), (.1, -.04), (0, -.04)][::-1], [(cx+r*math.cos(a), y+r*math.sin(a)) for a in np.linspace(math.pi, 0, 13)], WH)


def pilaster(f, cx, y0, y1, w=.72, d=.14, foot=.8, mid=None, cap=True):
    f.box('paint', cx-w*.62, cx+w*.62, y0, y0+foot-.12, 0, d+.05, WH, bottom=False); f.mould('paint', [(d+.05, y0+foot-.12), (d+.1, y0+foot-.09), (d+.1, y0+foot-.03), (d, y0+foot+.03)], cx-w*.66, cx+w*.66, WH)
    f.box('paint', cx-w/2, cx+w/2, y0+foot, y1, 0, d, WH, bottom=False, top=False, step=9)
    if mid: f.mould('paint', [(d, mid), (d+.06, mid+.04), (d+.06, mid+.1), (d+.02, mid+.14), (d+.05, mid+.17), (d+.05, mid+.21), (d, mid+.24)], cx-w*.56, cx+w*.56, WH)
    if cap: f.mould('paint', [(d, y1-.3), (d+.05, y1-.27), (d+.05, y1-.2), (d+.02, y1-.17), (d+.12, y1-.06), (d+.12, y1), (0, y1)], cx-w*.6, cx+w*.6, WH)


def colon(f, cx, y0, y1, w=.3, ball=False, ped=None):
    """Колонка-бусина у окна."""
    d = .1; f.box('paint', cx-w*.58, cx+w*.58, y0, y0+.55, 0, d+.03, WH); f.box('paint', cx-w*.42, cx+w*.42, y0+.55, y1-.12, 0, d, WH, step=9)
    f.mould('paint', [(d, y0+.55), (d+.06, y0+.6), (d+.06, y0+.68), (d, y0+.74)], cx-w*.62, cx+w*.62, WH); f.mould('paint', [(d, y1-.14), (d+.05, y1-.1), (d+.05, y1), (0, y1)], cx-w*.55, cx+w*.55, WH)
    if ball: f.lathe('paint', [(.02, 0), (.085, .05), (.1, .1), (.075, .17), (.01, .2)], cx, .05, WH, 8, half=True, y=y1)
    if ped: f.box('paint', cx-w*.72, cx+w*.72, ped, y0-.05, 0, d+.05, WH)


def inset(f, cx, y0, y1, w, iw, ih, col=Y):
    """Белая филёнка с охристой вставкой."""
    g = box(cx-w/2, y0, cx+w/2, y1); c = (y0+y1)/2; q = box(cx-iw/2, c-ih/2, cx+iw/2, c+ih/2)
    f.prism('paint', g.difference(q), 0, .06, WH); f.edges('paint', q, 0, .06, WH, inward=True); f.face('paint', q, .012, col)


def door(f, cx, y, w, h, depth=.3):
    g = arch(cx, y, w, h, 0); f.edges('paint', g, -depth, 0, WH, inward=True); z = -depth
    f.prism('wood', g.difference(box(cx-w/2+.1, y, cx+w/2-.1, y+h-.1)), z, z+.1, '#e6b878')
    xm = cx-w*.12
    for a, b in ((cx-w/2+.1, xm-.01), (xm+.01, cx+w/2-.1)):
        o = box(a, y+.02, b, y+h-.1); gl = box(a+.12, y+h*.38, b-.12, y+h-.22); pn = box(a+.12, y+.16, b-.12, y+h*.33)
        f.prism('wood', o.difference(gl).difference(pn), z, z+.06, '#e6b878'); f.face('glass', gl, z+.02, (1, 1, 1), uv=lambda q: np.column_stack([.77+(q[:, 0]-a)*.1, .52+(q[:, 1]-y)*.15])); f.face('boards', pn, z+.03, '#d9b36a')
        for q in (gl, pn): f.edges('wood', q, z, z+.06, '#e6b878', inward=True)
    f.tube('zinc', [(xm+.07, y+.95, z+.06), (xm+.07, y+.98, z+.13), (xm+.07, y+1.3, z+.13), (xm+.07, y+1.33, z+.06)], .014, '#d8d8d4', 6)
    f.box('concrete', cx-w/2, cx+w/2, 0, y, -depth, .02, '#cfcac0')
    return g


def porch_pediment(f, cx, y, w, rise, pier=.52, base=.2):
    """Пилоны и треугольный сандрик над дверью."""
    for s in (-1, 1):
        x = cx+s*(w/2-pier*.75); f.box('paint', x-pier*.6, x+pier*.6, 0, .55, 0, .34, Y); g = box(x-pier/2, .55, x+pier/2, y-.35); q = box(x-.08, .85, x+.08, y-.62)
        f.prism('paint', g.difference(q), 0, .28, WH); f.edges('paint', q, .2, .28, WH, inward=True); f.face('paint', q, .2, Y)
        f.mould('paint', [(.28, .55), (.36, .55), (.36, .63), (.28, .7)], x-pier*.6, x+pier*.6, WH)
        f.mould('paint', [(.28, y-.42), (.33, y-.38), (.31, y-.3), (.4, y-.16), (.4, y-.08), (.44, y-.05), (.44, y+.03), (0, y+.03)], x-pier*.72, x+pier*.72, WH)
    A, B, C = (cx-w/2-.12, y), (cx+w/2+.12, y), (cx, y+rise)
    f.prism('paint', Polygon([A, B, C]), 0, .3, Y)
    for p, q in ((A, C), (C, B)):
        d = np.subtract(q, p); n = np.array([-d[1], d[0]])/np.hypot(*d)*.1
        f.prism('zinc', Polygon([p, q, tuple(np.add(q, n)), tuple(np.add(p, n))]), 0, .5, '#9aa3a8')
        f.prism('paint', Polygon([p, q, tuple(np.subtract(q, n*.8)), tuple(np.subtract(p, n*.8))]), .3, .4, WH)


def crown(f, cx, y, z):
    for d, h in ((-.2, .3), (-.07, .36), (.07, .36), (.2, .3)): f.tube('zinc', [(cx+d*.55, y, z), (cx+d*.8, y+h*.6, z+.03), (cx+d, y+h, z)], .016, '#b9b7af', 5)
    f.box('zinc', cx-.16, cx+.16, y-.08, y-.04, z-.02, z+.03, '#b9b7af')


def attic(f, cx, y, txt, w=4.95):
    """Барочный аттик: медальон под лучковым фронтоном, по бокам четвертные волюты."""
    d = .34; hw = 1.0; r = w/2-hw; f.box('paint', cx-w/2-.06, cx+w/2+.06, y, y+.1, -.25, d+.08, WH, back=True); y += .1
    # волюты
    for s in (-1, 1):
        o = (cx+s*hw, y); a = np.linspace(0, math.pi/2, 15); arcp = [(o[0]+s*r*math.cos(t), o[1]+r*.98*math.sin(t)) for t in a]
        g = Polygon([o, *arcp]).buffer(0); q = Polygon([o, *[(o[0]+s*r*.36*math.cos(t), o[1]+r*.33*math.sin(t)) for t in a]]).buffer(0)
        f.slab('paint', g.difference(q), -.22, d-.12, WH); f.face('paint', g, -.22, WH2); f.face('paint', q.buffer(-.04), d-.2, Y); f.edges('paint', q, d-.2, d-.12, WH, inward=True)
        P = [(z, k) for z, k in ((0, -.05), (.07, -.05), (.07, .05), (0, .05))]
        for k in (.52, .72, .9):                                                   # концентрические валики
            pth = [(o[0]+s*r*k*math.cos(t), o[1]+r*.98*k*math.sin(t)) for t in a]; pth = pth if s < 0 else pth[::-1]
            f.sweep('paint', [(d-.12+z, e) for z, e in P][::1], pth, WH)
        top = arcp if s < 0 else arcp[::-1]
        f.sweep('paint', [(-.26, .02), (d-.1, .0), (d+.02, .03), (d+.06, .1), (d+.06, .14)], top, WH); f.sweep('zinc', [(d+.08, .14), (d+.08, .155), (-.3, .155)][::1], top, '#8b9296', caps=False)
    # средний блок
    ht = 1.62; b = box(cx-hw, y, cx+hw, y+ht); my = y+.86; rr = .4; med = Point2(cx, my, rr)
    slots = [box(cx+s*.74-.055, y+.42, cx+s*.74+.055, y+1.36) for s in (-1, 1)]
    face = Polygon([(cx-.6, y+.12), (cx+.6, y+.12), (cx+.6, y+1.5), (cx-.6, y+1.5)])
    f.slab('paint', b.difference(face).difference(unary_union(slots)), -.25, d, WH); f.edges('paint', face, d-.07, d, WH, inward=True); f.face('paint', face, d-.07, Y); f.face('paint', b, -.25, WH2)
    for q in slots: f.edges('paint', q, d-.07, d, WH, inward=True); f.face('paint', q, d-.07, Y)
    f.sweep('paint', [(d-.07, .0), (d+.02, .0), (d+.05, .04), (d+.05, .1), (d-.07, .13)][::-1], [(cx+rr*math.cos(t), my+rr*math.sin(t)) for t in np.linspace(2*math.pi, 0, 33)[:-1]], WH, closed=True, caps=False)
    for t in np.radians((60, 90, 120)): c, s_ = math.cos(t), math.sin(t); f.prism('paint', Polygon([(cx+c*.52-s_*.05, my+s_*.52+c*.05), (cx+c*.52+s_*.05, my+s_*.52-c*.05), (cx+c*.72+s_*.07, my+s_*.72-c*.07), (cx+c*.72-s_*.07, my+s_*.72+c*.07)]), d-.07, d+.05, WH)
    f.text('paint', txt, cx, my-.14, .28, d-.07, WH, 'serif', .05)
    for s in (-1, 1): f.box('paint', cx+s*.62-.1, cx+s*.62+.1, y+1.36, y+1.62, d, d+.08, WH)
    # лучковый фронтон
    yt = y+ht; pr = [(cx+x, yt+.1+.62*(1-(x/1.2)**2)) for x in np.linspace(-1.2, 1.2, 21)]; seg = Polygon([(cx-1.2, yt), (cx+1.2, yt), *pr[::-1]])
    f.slab('paint', seg, -.27, d-.02, WH); f.face('paint', seg, -.27, WH2)
    f.sweep('paint', [(-.28, .0), (d+.1, .0), (d+.2, .06), (d+.2, .12)], pr, WH); f.sweep('zinc', [(d+.22, .12), (d+.22, .14), (-.32, .14)], pr, '#8b9296', caps=False)
    for k in (.45, .72): f.sweep('paint', [(d-.02, -.04), (d+.05, -.04), (d+.05, .04), (d-.02, .04)], [(cx+x*k, yt-.02+(y_-yt)*k) for x, y_ in ((q[0]-cx, q[1]) for q in pr)], WH)
    for s in (-1, 1): f.mould('paint', [(d, yt-.16), (d+.08, yt-.1), (d+.16, yt), (0, yt+.02)], cx+s*.88-.2, cx+s*.88+.2, WH)


def Point2(x, y, r): return ellipse(x, y, r, r)


def roofseg(f, x0, x1, y, depth, pitch, over=.35, z=0., mat='metal', rib=.62, col='#ffffff', hipL=False, hipR=False):
    """Скат с фальцами от карниза внутрь."""
    ov = over; a, b = ov+z, -depth; h = (a-b)*pitch
    f.quad(mat, (x0, y, a), (x1, y, a), (x1, y+h, b), (x0, y+h, b), col, uv=[(x0, 0), (x1, 0), (x1, a-b), (x0, a-b)], dirt=0)
    f.box('zinc', x0, x1, y-.07, y, a-.03, a+.005, '#7d868b', step=6)
    f.quad('boards', (x0, y-.07, z-.02), (x1, y-.07, z-.02), (x1, y-.05, a), (x0, y-.05, a), '#a9a59b')
    for x in np.arange(x0+rib/2, x1, rib):
        f.raw('zinc', [(x-.012, y, a), (x+.012, y, a), (x+.012, y+h, b), (x-.012, y+h, b), (x-.012, y+.035, a), (x+.012, y+.035, a), (x+.012, y+h+.035, b), (x-.012, y+h+.035, b)],
              [(-1, 0, 0), (1, 0, 0), (1, 0, 0), (-1, 0, 0)]*2, [[4, 5, 6], [4, 6, 7], [1, 2, 6], [1, 6, 5], [0, 4, 7], [0, 7, 3]], '#a7afb3', dirt=0)
    return h


def quoin(f, x0, x1, y0, y1, n):
    for i in range(n):
        y = y0+(y1-y0)*(i+.25)/n; f.box('paint', x0, x1, y, y+(y1-y0)/n*.45, 0, .1, WH)


def build(k):
    f = Frame(k, C0, T, .02, bend); p = Frame(k, C0, T, .02)
    H = []; f.wall('concrete', box(S0-53, -.6, TT+.5, .03), '#8a8780', z=-.02, step=1.0); p.quad('concrete', (TT, -.6, -.02), (L, -.6, -.02), (L, .03, -.02), (TT, .03, -.02), '#8a8780')
    # ================= часть 1: скруглённый угол, x от S0 до 18
    E = 9.85; B = 3.25; x0, x1 = S0-.9, 18.0
    up = []; lo = []; ga = []
    ax = [8.5, 5.95, 3.4, .85, -1.7]+[12.05, 14.1, 16.2]
    for cx in ax:
        up.append(window(f, cx, 3.85, .98, 2.1, .49, 2, (.42, .88), fan=True, frame='#e6e2d6')); surround(f, cx, 3.85, .98, 2.1, .49, .27, .07, WH, below=.22); f.box('paint', cx-.76, cx+.76, 3.6, 3.85, 0, .07, WH)
    for cx, w, c in ((8.5, .95, 2), (5.95, .95, 2), (3.4, 1.4, 3), (.85, .95, 2), (-1.7, .95, 2), (12.1, 1.45, 4), (16.2, 1.45, 4)):
        lo.append(window(f, cx, .85, w, 1.42, .12, c, (.32,) if c < 4 else (.3, .86))); surround(f, cx, .85, w, 1.42, .12, .24, .06, WH, below=.2, prof=[(0, 0), (.055, 0), (.055, .24), (0, .24)]); f.box('paint', cx-w/2-.27, cx+w/2+.27, .6, .85, 0, .07, WH)
        for j in range(5):                                                         # солнечная решётка
            a = math.radians(20+j*32); f.tube('iron', [(cx-w*.4, .9, -.06), (cx-w*.4+min(w*.86/max(math.cos(a), .3), 1.3)*math.cos(a), .9+min(1.3, w*1.1)*math.sin(a), -.06)], .008, '#d8d5cc', 5)
    ys = np.arange(.8, 2.95, .335)
    for a, b in ((-3.6, -2.5), (-.9, .05), (1.65, 2.35), (4.45, 5.15), (6.75, 7.7), (9.4, 11.0), (13.3, 14.95), (17.2, 18.0)): ga += strips(a, b, ys)
    ga += strips(S0, 11.0, [2.98], .06); f.wall('paint', box(x0, .5, x1, B), WH, lo+ga, step=.5); grooves(f, ga)
    f.wall('paint', box(x0, B, x1, E-.5), Y, up, step=.5)
    ybase(f, x0, x1, .52); patch(f, 17.4, .5, .5, .4, seed=3)
    belt(f, x0, x1, B, .26)
    f.mould('paint', [(0, E-.62), (.07, E-.58), (.07, E-.42), (.12, E-.36), (.12, E-.22), (.26, E-.08), (.26, E), (0, E)], x0, x1, WH, step=.6)
    for cx in (7.25, 4.7, 2.1, -.45, -3.05, 11.1, 13.05, 15.1, 17.05):
        pilaster(f, cx, B+.26, E-.55, .42, .1, .42); f.box('paint', cx-.3, cx+.3, E-.6, E-.05, .05, .33, WH)
    quoin(f, 9.55, 10.6, B+.3, E-.6, 17); quoin(f, 17.4, 18.0, B+.3, E-.6, 17); quoin(f, S0-.75, S0+.05, B+.3, E-.6, 17)
    # торец над соседней низкой частью
    f.box('paint', x1-.02, x1, 8.3, E, -4.5, 0, Y); f.box('paint', x0, x0+.02, 8.0, E, -4.5, 0, Y)
    pipe(f, 7.35, .1, E, zt=.45); pipe(f, 18.1, .1, 8.65, zt=.5); pipe(f, -3.3, .1, E, zt=.45)
    f.box('trim', 9.85, 10.35, 2.35, 3.0, 0, .03, '#ded9cd'); f.box('trim', 10.0, 10.2, 2.86, 2.95, .03, .032, '#c23b2e'); f.box('trim', 9.98, 10.2, 2.42, 2.6, .03, .032, '#55524c')
    # вывеска на кронштейнах поперёк фасада
    q = Frame(k, C0+T*10.08+NO*.18, NO, .02); q2 = Frame(k, C0+T*10.08+NO*2.2, -NO, .02)   # две стороны щита
    for fr, m in ((q, 1), (q2, -1)):
        c = .55 if m > 0 else 2.02-.55
        for i, ch in enumerate('ДЕДАМОРОЗА'):
            y = 8.55-i*.405-(.1 if i > 3 else 0); fr.box('trim', c-.2, c+.2, y-.2, y+.2, -.05, .05, RED); fr.text('trim', ch, c, y-.13, .27, .052, '#f4ede2', 'slav', .02)
        c2 = .78 if m > 0 else 2.02-.78
        fr.box('trim', c2-.78, c2+.78, 8.86, 9.3, -.05, .05, RED); fr.text('trim', 'ТЕАТР', c2, 8.95, .28, .052, '#f4ede2', 'slav', .02, maxw=1.4)
    for y in (4.9, 6.6, 8.2, 9.1): p.tube('iron', [(10.08, y, .02), (10.08, y, .7)], .018, '#3a3a3a', 6)

    # ================= часть 2: пять окон и кольца, 18..29.8
    a, b = 18.0, 29.8; E = 8.5; B = 3.3; up, lo, ga = [], [], []; g = p
    X = [19.6, 21.75, 23.9, 26.05, 28.2]
    for i, cx in enumerate(X):
        up.append(window(g, cx, 4.18, .95, 1.88, .14, 2, (.3, .87), frame='#d9d4c6', dark=[0, 4, 1, 5, 4][i])); surround(g, cx, 4.18, .95, 1.88, .14, .23, .09, WH, below=.12); g.box('paint', cx-.78, cx+.78, 4.0, 4.14, 0, .1, WH)
        g.bevel('paint', box(cx-.78, 3.62, cx+.78, 3.92), 0, .07, .025, WH)
        g.sweep('paint', [(0, -.1), (.08, -.1), (.1, -.03), (.1, .06), (0, .1)], [(cx+.27*math.cos(t), 7.13+.27*math.sin(t)) for t in np.linspace(2*math.pi, 0, 25)[:-1]], WH, closed=True, caps=False)
    for i in range(6):                                                               # белые русты между окнами
        l = a+.05 if i == 0 else X[i-1]+.8; r = b-.05 if i == 5 else X[i]-.8
        if r-l > .15:
            for y in np.linspace(4.12, 6.42, 8): g.mould('paint', [(0, y), (.05, y+.01), (.05, y+.075), (0, y+.095)], l, r, WH)
    for cx in (19.5, 23.9, 28.3): lo.append(window(g, cx, .98, 1.45, 1.55, .16, 4, (.28, .84))); surround(g, cx, .98, 1.45, 1.55, .16, .3, .05, WH, below=.26, prof=[(0, 0), (.045, 0), (.045, .3), (0, .3)]); g.box('paint', cx-1.02, cx+1.02, .7, .98, 0, .05, WH)
    ys = np.linspace(.86, 2.92, 7)
    for l, r in ((18, 18.35), (20.85, 22.55), (25.25, 26.95), (29.45, 29.8)): ga += strips(l, r, ys)
    g.wall('paint', box(a, .5, b, B), WH, lo+ga, step=.6); grooves(g, ga); g.wall('paint', box(a, B, b, E-.45), Y, up, step=.6)
    ybase(g, a, b, .52)
    for cx, w, h, sd in ((20.0, 1.2, .5, 1), (21.2, .8, .3, 2), (26.3, .5, .3, 5), (20.8, .5, .22, 7)): patch(g, cx, .28, w, h, seed=sd)
    belt(g, a, b, B, .24); thin(g, a, b, 6.62, .1, .08)
    for x in np.arange(a+.1, b, .165): g.box('paint', x, x+.085, 7.52, 7.66, 0, .09, WH, bottom=True); g.box('paint', x+.02, x+.065, 7.45, 7.52, 0, .06, WH)
    g.mould('paint', [(0, 7.66), (.13, 7.66), (.13, 7.74), (.17, 7.78), (.17, 7.86), (0, 7.88)], a, b, WH); g.wall('paint', box(a, 7.86, b, E-.38), Y, z=.0)
    g.mould('paint', [(0, E-.42), (.1, E-.38), (.14, E-.2), (.27, E-.1), (.27, E), (0, E)], a, b, WH)

    # ================= части 3 и 5: лопатки, тройной центр, аттик
    def grand(a, b, txt, gate):
        g = p.sub(dz=.14); E = 9.05; B = 3.52; W = b-a; up, lo, ga = [], [], []; pil = [a+.52, a+.52+(W-1.04)*.327, b-.52-(W-1.04)*.327, b-.52]; c = (pil[1]+pil[2])/2; SL = 4.55
        for l, r in ((pil[0], pil[1]), (pil[2], pil[3])):
            m = (l+r)/2
            for s in (-1, 1):
                cx = m+s*.8; up.append(window(g, cx, SL+.08, .82, 2.1, .1, 2, (.31, .62, .87), frame='#e2ddd0')); surround(g, cx, SL+.08, .82, 2.1, .1, .1, .04, WH, prof=[(0, 0), (.04, 0), (.04, .1), (0, .1)])
                inset(g, cx, B+.33, SL-.1, .62, .3, .17); g.box('paint', m+s*1.52-.05, m+s*1.52+.05, SL+.1, 6.85, 0, .06, WH)
                g.box('paint', m+s*1.36-.09, m+s*1.36+.09, B+.33, SL-.16, 0, .06, WH)
            colon(g, m, SL+.06, 6.95, .36, ped=B+.26); thin(g, l+.4, r-.4, 7.05, .08, .06); g.mould('paint', [(0, 7.4), (.1, 7.44), (.1, 7.5), (.05, 7.54), (0, 7.56)], l+.4, r-.4, WH); halfround(g, m, 7.56)
        up.append(window(g, c, SL+.08, 1.12, 2.68, .56, 2, (.43, .87), fan=True, frame='#e2ddd0')); surround(g, c, SL+.08, 1.12, 2.68, .56, .11, .05, WH)
        for s in (-1, 1):
            up.append(window(g, c+s*1.4, SL+.08, .5, 2.1, .0, 1, (.27, .52, .77), frame='#e2ddd0')); surround(g, c+s*1.4, SL+.08, .5, 2.1, .0, .1, .04, WH, prof=[(0, 0), (.04, 0), (.04, .1), (0, .1)])
            colon(g, c+s*.86, SL+.06, 6.95, .34, ped=B+.26); inset(g, c+s*1.4, B+.33, SL-.1, .5, .24, .17)
            thin(g, min(c+s*.8, c+s*1.62), max(c+s*.8, c+s*1.62), 7.05, .08, .06)
        inset(g, c, B+.33, SL-.1, 1.2, .95, .16)
        g.sweep('paint', [(0, -.04), (.07, -.02), (.07, .05), (0, .07)], [(c+.8*math.cos(t), 6.95+.8*math.sin(t)) for t in np.linspace(math.pi-.12, .12, 19)], WH)
        g.mould('paint', [(0, 7.78), (.1, 7.82), (.1, 7.88), (0, 7.92)], pil[1]+.4, pil[2]-.4, WH)
        for q in ([(c-.85, 7.92), (c, 8.18)], [(c, 8.18), (c+.85, 7.92)]): g.sweep('paint', [(0, -.05), (.1, -.05), (.12, .03), (0, .06)], q, WH)
        for x in pil: pilaster(g, x, B+.24, 8.42, .72, .14, .78, mid=5.45)
        for x in (pil[0], pil[3]): crown(g, x, 5.02, .16)
        # низ
        if gate:
            G = arch(c, 0, 3.1, 3.1, 1.3, 20); lo.append(G); g.edges('plaster', G, -2.2, 0, WH, inward=True)
            pth = arc_path(c, .0, 3.1, 3.1, 1.3, 40); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pth, axis=0).T))]); n = 25; pa = np.asarray(pth)
            at = lambda s: np.array([np.interp(s, d, pa[:, 0]), np.interp(s, d, pa[:, 1])])
            for i in range(n):                                                      # клинчатые камни арки
                s0, s1 = d[-1]*i/n+.02, d[-1]*(i+1)/n-.02; A, Bq = at(s0), at(s1); t = (Bq-A)/np.hypot(*(Bq-A)); no = np.array([-t[1], t[0]]); no = no if no @ (A-np.array([c, 1.0])) > 0 else -no; o = .46 if i % 2 == 0 else .36
                if i == n//2: o = .56
                nA = A-np.array([c, 1.3]); nB = Bq-np.array([c, 1.3]); nA = nA/np.hypot(*nA) if A[1] > 1.8 else no; nB = nB/np.hypot(*nB) if Bq[1] > 1.8 else no
                g.bevel('paint', Polygon([A, Bq, Bq+nB*o, A+nA*o]).buffer(0), 0, .09, .03, WH)
            gates(g, c, 3.1, 3.1, 1.3, -1.1)
            g.quad('plaster', (c-1.6, 0, -2.2), (c+1.6, 0, -2.2), (c+1.6, 3.2, -2.2), (c-1.6, 3.2, -2.2), '#4a4742')
            g.box('asphalt', c-1.55, c+1.55, -.02, .03, -2.2, .1, '#c9c5bd')
            lo.append(window(g, (pil[0]+pil[1])/2+.05, .98, 1.4, 1.55, .14, 4, (.28, .84))); surround(g, (pil[0]+pil[1])/2+.05, .98, 1.4, 1.55, .14, .26, .05, WH, below=.24, prof=[(0, 0), (.045, 0), (.045, .26), (0, .26)])
            cx = (pil[2]+pil[3])/2-.1; lo.append(window(g, cx, 1.12, 1.15, 1.45, 0, 2, (.33,))); surround(g, cx, 1.12, 1.15, 1.45, 0, .24, .03, WH, below=.2, prof=[(0, 0), (.03, 0), (.03, .24), (0, .24)])
            for l, r in ((a, a+.65), (pil[1]-.95, c-2.02), (c+2.02, pil[2]+.45), (pil[3]-.75, b)): ga += strips(l, r, np.linspace(1.0, 2.75, 6))
            ga += strips(a, c-1.4, [3.2], .07)+strips(c+1.2, b, [3.2], .07); ac(g, pil[2]-.25, 6.55, .85, .72, .2)
        else:
            m = (pil[0]+pil[1])/2; lo.append(door(g, m, .2, 1.55, 2.72)); porch_pediment(g, m, 3.08, 3.0, .55)
            for cx in (c+.1, pil[2]+.75): lo.append(window(g, cx, .98, 1.55, 1.5, 0, 3, (.3,), colw=(.3, .32, .38))); surround(g, cx, .98, 1.55, 1.5, 0, .14, .03, WH, prof=[(0, 0), (.03, 0), (.03, .14), (0, .14)])
            for l, r in ((a, a+.4), (pil[1]+.2, c-.95), (c+1.15, pil[2]-.2), (pil[2]+1.8, b)): ga += strips(l, r, np.linspace(.95, 2.7, 7))
            ga += strips(pil[1]+.3, b, [3.2], .07)
            g.box('concrete', m-1.75, m+1.75, 0, .17, -.2, 1.15, '#b9b4a9')
            for s in (-1, 1): bin_(g, m+s*1.32, .17, .75)
            x = pil[2]+2.2; g.prism('trim', ellipse(x, 3.02, .42, .13).union(ellipse(x, 3.12, .16, .2)).union(box(x-.4, 2.9, x+.4, 3.02)), 0, .04, '#22262a'); g.text('trim', 'ПАМЯТНИК АРХИТЕКТУРЫ', x, 2.96, .045, .042, '#c9c9c0', 'narrow', maxw=.7)
            g.bevel('plaster', box(x-.34, 2.35, x+.3, 2.75), 0, .04, .01, '#e8e4d8')
            for j in range(4): g.box('trim', x-.26, x+.22, 2.66-j*.07, 2.675-j*.07, .04, .042, '#8d877a')
            ac(g, pil[2]-.42, 2.55, .75, .55, .1); g.quad('zinc', (pil[2]-.9, 3.12, .6), (pil[2]+.05, 3.12, .6), (pil[2]+.05, 3.32, 0), (pil[2]-.9, 3.32, 0), '#cfd2d0'); g.quad('zinc', (pil[2]-.9, 3.3, 0), (pil[2]+.05, 3.3, 0), (pil[2]+.05, 3.1, .6), (pil[2]-.9, 3.1, .6), '#8e9290')
        g.wall('paint', box(a, .5, b, B).union(box(a, 0, b, .5)) if gate else box(a, .5, b, B), WH, lo+ga, step=.6); grooves(g, ga); g.wall('paint', box(a, B, b, E-.4), Y, up, step=.6)
        if gate: ybase(g, a, c-1.95, .55); ybase(g, c+1.95, b, .55); g.box('paint', c-2.0, c-1.55, 0, .56, 0, .1, Y); g.box('paint', c+1.55, c+2.0, 0, .56, 0, .1, Y)
        else: ybase(g, a, m-1.72, .6); ybase(g, m+1.72, b, .6)
        belt(g, a, b, B, .24, .17); thin(g, a, b, SL-.09, .11, .1)
        g.mould('paint', [(0, 8.4), (.18, 8.42), (.18, 8.5), (.24, 8.55), (.24, 8.63), (0, 8.66)], a, b, WH)
        for x in pil: g.box('paint', x-.42, x+.42, 8.38, 8.68, .1, .34, WH)
        for x in pil[1:3]+[pil[0], pil[3]]: g.box('paint', x-.3, x+.3, 8.66, E-.12, 0, .12, WH)
        g.mould('paint', [(0, E-.2), (.12, E-.16), (.24, E-.05), (.24, E), (0, E)], a, b, WH); attic(g, c, E-.05, txt)
        for x, s in ((a, 1), (b, -1)): g.box('paint', min(x, x+s*.01), max(x, x+s*.01), .5, E, -.3, 0, Y)
        return g, c
    grand(29.8, 42.6, '19', True)

    # ================= часть 4: пять окон с колонками, 42.6..54.6
    g = p; a, b = 42.6, 54.6; E = 8.5; B = 3.36; up, lo, ga = [], [], []; X = [43.75, 46.1, 48.45, 50.8, 53.15]; SL = 4.32
    for i, cx in enumerate(X):
        up.append(window(g, cx, SL+.08, 1.0, 2.0, .1, 2, (.31, .62, .87), frame='#e2ddd0')); surround(g, cx, SL+.08, 1.0, 2.0, .1, .1, .04, WH, prof=[(0, 0), (.04, 0), (.04, .1), (0, .1)])
        for s in (-1, 1): colon(g, cx+s*.8, SL+.06, 6.36, .32, True, ped=B+.24)
        inset(g, cx, B+.27, SL-.1, 1.15, .92, .17); thin(g, cx-.92, cx+.92, 6.78, .08, .06); g.mould('paint', [(0, 7.12), (.1, 7.16), (.1, 7.23), (.04, 7.27), (0, 7.29)], cx-.95, cx+.95, WH); halfround(g, cx, 7.29, .23)
        lo.append(window(g, cx, 1.0, 1.02, 1.5, 0, 2, (.33,))); surround(g, cx, 1.0, 1.02, 1.5, 0, .16, .03, WH, below=.1, prof=[(0, 0), (.03, 0), (.03, .16), (0, .16)])
        if i < 4: ga += strips(cx+.72, X[i+1]-.72, np.linspace(.9, 2.45, 6))
    ga += strips(a, a+.45, np.linspace(.9, 2.45, 6))+strips(b-.72, b, np.linspace(.9, 2.8, 7))+strips(a, 48.1, [3.05], .07)+strips(49.8, 51.5, [3.05], .07)+strips(45.0, 47.2, [2.72])+strips(49.6, 51.0, [2.72])
    g.wall('paint', box(a, .5, b, B), WH, lo+ga, step=.6); grooves(g, ga); g.wall('paint', box(a, B, b, E-.4), Y, up, step=.6); ybase(g, a, b, .55)
    belt(g, a, b, B, .22); thin(g, a, b, SL-.09, .1, .09)
    g.mould('paint', [(0, 7.86), (.1, 7.9), (.1, 8.0), (.2, 8.06), (.2, 8.14), (0, 8.16)], a, b, WH); g.mould('paint', [(0, E-.16), (.14, E-.1), (.22, E-.03), (0, E)], a, b, WH)
    ac(g, 49.4, 2.72, 1.0, .72, .1); ac(g, 43.4, 6.55, .85, .7, .15, '#c9c6ba')
    plate = lambda x, y, w, h, col, tx, tc='#e9dcc0': (g.box('trim', x-w/2, x+w/2, y, y+h, 0, .035, col), [g.text('trim', t, x, y+h-(j+1)*h/(len(tx)+.6), h/(len(tx)+.6)*.55, .037, tc, 'pt', maxw=w*.84) for j, t in enumerate(tx)])
    plate(52.0, 2.62, .46, .64, '#2f73b8', ['', 'ЕДИНАЯ', 'РОССИЯ', '', 'ОБЩЕСТВЕННАЯ', 'ПРИЁМНАЯ'], '#ffffff'); g.prism('trim', ellipse(52.0, 3.03, .09, .05), .036, .04, '#ffffff')
    plate(52.67, 2.82, .66, .46, '#6b2f38', ['АДМИНИСТРАЦИЯ', 'ВЕЛИКОУСТЮГСКОГО', 'МУНИЦИПАЛЬНОГО', 'ОКРУГА']); plate(53.4, 2.82, .66, .46, '#6b2f38', ['ВЕЛИКОУСТЮГСКАЯ', 'ДУМА', 'МУНИЦИПАЛЬНОГО', 'ОКРУГА'])
    pipe(g, 29.95, .1, 8.65, z=.36, zt=.55); pipe(g, 42.72, .1, 8.65, zt=.5); pipe(g, 54.48, .1, 8.65, zt=.5)
    grand(54.6, 66.5, '07г.', False)

    # ================= часть 6: три этажа, 66.5..89.45
    g = p.sub(dz=.45); a, b = 66.5, L; E = 10.35; B = 2.82; B2 = 6.68; up, lo, ga = [], [], []
    three(g, a, b, E, B, B2, [67.95, 70.55, 73.2, 81.35, 84.25, 87.1], 77.25, up, lo, ga)
    f1 = [67.95, 70.35, 73.15, 81.35, 84.25, 87.1]
    for cx in f1: lo.append(window(g, cx, .62, 1.12, 1.55, .14, 2, (.36,))); surround(g, cx, .62, 1.12, 1.55, .14, .16, .04, WH, prof=[(0, 0), (.04, 0), (.04, .16), (0, .16)])
    D = 76.6; lo.append(door(g, D, .16, 1.3, 2.05)); porch_pediment(g, D, 2.4, 2.5, .42, .44); g.box('concrete', D-1.3, D+1.3, 0, .13, -.2, .95, '#b9b4a9')
    cuts = [a, *sum([[c-.82, c+.82] for c in f1[:3]], []), D-1.3, D+1.3, *sum([[c-.82, c+.82] for c in f1[3:]], []), b]
    for l, r in zip(cuts[::2], cuts[1::2]):
        n = 2 if r-l > 3 else 1
        for i in range(n):
            w = (r-l)/n; ga += strips(l+w*i+(.0 if l == a else .12), l+w*(i+1)-(.0 if r == b else .12), np.linspace(.72, 2.35, 6))
    ga = [s for s in ga if not s.intersects(unary_union([box(85.2, 2.2, 86.0, 2.8), box(88.3, 2.2, 89.1, 2.8)]))]
    g.wall('paint', box(a, .4, b, B), WH, lo+ga, step=.6); grooves(g, ga); g.wall('paint', box(a, B, b, E-.1), Y, up, step=.7); ybase(g, a, D-1.25, .42); ybase(g, D+1.25, b, .42)
    for x, y in ((69.25, 4.95), (74.62, 5.2), (79.95, 5.15)): ac(g, x, y, .82, .58, .1)
    ac(g, 71.55, 2.1, 1.0, .75, .1); g.quad('zinc', (71.0, 2.98, .6), (72.1, 2.98, .6), (72.1, 3.05, 0), (71.0, 3.05, 0), '#cfd2d0')
    for x in (66.62, 72.0, 82.75, 89.3): pipe(g, x, .1, E+.05, zt=.68)
    g.bevel('plaster', box(85.25, 2.25, 85.95, 2.75), 0, .04, .01, '#e2dfd6')
    for j in range(5): g.box('trim', 85.33, 85.87, 2.65-j*.075, 2.662-j*.075, .04, .042, '#7d786c')
    g.box('trim', 88.45, 88.92, 2.25, 2.72, 0, .03, '#eef0f0'); g.sweep('trim', [(.03, -.008), (.033, 0), (.03, .008)], [(88.47, 2.27), (88.47, 2.70), (88.90, 2.70), (88.90, 2.27)][::1], '#2b57a5', closed=True, caps=False); g.text('trim', '103', 88.685, 2.38, .22, .032, '#2b57a5', 'serif', maxw=.38)
    crown(g, 67.0, 5.1, .02); crown(g, 88.75, 4.75, .02)
    g.box('paint', a-.0, a+.01, .4, E, -.9, 0, Y); g.box('paint', a, a+.01, 8.4, E, -11, 0, Y)
    # боковая стена к проезду и двор
    e = Frame(k, C1+NO*.45, -NO, .02); W2 = 14.2; up, lo, ga = [], [], []
    three(e, 0, W2, E, B, B2, [2.4, 9.8, 12.4], 6.6, up, lo, ga, brk=False)
    for cx in (6.0, 9.6, 12.4): lo.append(window(e, cx, .62, 1.12, 1.55, .14, 2, (.36,)))
    e.wall('paint', box(0, .4, W2, B), Y, lo, step=.8); e.wall('paint', box(0, B, W2, E-.1), Y, up, step=.8); ybase(e, 0, W2, .42)
    e.prism('iron', Polygon([(2.55, 1.35), (3.55, 1.4), (3.5, 2.45), (3.2, 2.55), (2.9, 2.42), (2.6, 2.5)]), 0, .05, '#2a2624'); e.lathe('iron', [(0, 0), (.13, .08), (.16, .22), (.11, .36), (0, .42)], 2.9, .03, '#2f2b28', 10, half=True, y=1.85)
    for j in range(5): e.box('iron', 3.1, 3.45, 2.25-j*.09, 2.28-j*.09, .05, .06, '#4a4440')
    ac(e, 4.35, 4.9, .85, .62, .1); ac(e, 4.6, 8.3, .8, .55, .1); e.lathe('trim', [(.2, 0), (.24, .02), (.24, .42), (.2, .45), (0, .45)], 4.25, .45, '#ece9e0', 14, y=5.6)
    # ================= крыши: в плане по изломам ската
    roofs(k, p, f)
    lane(k, f)
    # флаг и мачта
    flag(p, 60.0, 11.4, -.5, 2.7, 1.45)
    # гирлянда из прожекторов под карнизами
    for x in np.arange(19, 88, 2.35):
        z = .45 if x > 66.5 else .14 if (29.8 < x < 42.6 or 54.6 < x < 66.5) else 0; y = 10.0 if x > 66.5 else 7.9 if z == 0 else 8.7; p.box('zinc', x-.42, x+.42, y, y+.05, z+.2, z+.28, '#b9bcba'); p.box('trim', x+1.1, x+1.24, y+.02, y+.2, z+.2, z+.38, '#c9c3b4', back=True)


def gates(g, c, w, h, rise, z, col='#1d1f22'):
    """Кованые ворота."""
    G = arch(c, .05, w-.06, h-.1, rise, 20); top = lambda x: h-rise+rise*math.sqrt(max(0, 1-((x-c)/(w/2))**2)) if rise < w/2 else h
    g.sweep('iron', [(z-.03, -.03), (z+.03, -.03), (z+.03, .03), (z-.03, .03)], arc_path(c, .05, w-.1, h-.12, rise, 24), col)
    for x in (c-.03, c+.03): g.box('iron', x-.025, x+.025, .05, h-.1, z-.025, z+.025, col, back=True)
    for y in (.12, .42, 1.95): g.box('iron', c-w/2+.05, c+w/2-.05, y-.02, y+.02, z-.02, z+.02, col, back=True)
    for x in np.arange(c-w/2+.17, c+w/2, .125): g.tube('iron', [(x, .1, z), (x, min(1.95, top(x)-.1), z)], .009, col, 5)
    for s in (-1, 1):
        for r in (.45, .8, 1.15): g.tube('iron', [(c+s*r*math.cos(t), 1.95+r*.9*math.sin(t), z) for t in np.linspace(0, math.pi/2, 9)], .011, col, 5)
        for x in np.arange(.15, w/2-.15, .27): g.tube('iron', [(c+s*(x+.1*math.cos(t)), .27+.1*math.sin(t), z) for t in np.linspace(0, 2*math.pi, 11)], .008, col, 5)
        for a in np.radians((20, 45, 70)): g.tube('iron', [(c, 1.95, z), (c+s*1.2*math.cos(a), 1.95+1.08*math.sin(a), z)], .009, col, 5)


def bin_(g, x, y, z, col='#17181a'):
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g.tube('iron', [(x+a*.2, y, z+b*.15), (x+a*.17, y+.28, z+b*.13), (x+a*.17, y+.78, z+b*.13), (x+a*.2, y+.84, z+b*.15)], .012, col, 5)
    g.box('iron', x-.17, x+.17, y+.27, y+.74, z-.13, z+.13, col, back=True); g.box('iron', x-.13, x+.13, y+.735, y+.745, z-.1, z+.1, '#050505')


def sandrik(g, xs, y, w, h=.3, drop=.34, z=.12):
    """Деревянный козырёк-сандрик с висячими кистями. xs: оси кистей."""
    a, b = xs[0]-.12, xs[-1]+.12
    g.box('trim', a+.06, b-.06, y, y+h*.55, 0, z*.55, WH); g.mould('trim', [(z*.55, y+h*.5), (z*.8, y+h*.6), (z*.8, y+h*.72), (z*1.35, y+h*.86), (z*1.35, y+h), (0, y+h+.03)], a-.04, b+.04, WH); g.quad('zinc', (a-.05, y+h+.005, z*1.42), (b+.05, y+h+.005, z*1.42), (b+.05, y+h+.05, 0), (a-.05, y+h+.05, 0), '#aab0b0')
    for x in xs:
        s = box(x-.1, y-drop+.12, x+.1, y+.02).union(ellipse(x, y-drop+.1, .075, .1)).difference(ellipse(x-.12, y-drop+.2, .05, .06)).difference(ellipse(x+.12, y-drop+.2, .05, .06)); g.prism('trim', s, 0, z*.9, WH)


def three(g, a, b, E, B, B2, X, Tx, up, lo, ga, brk=True):
    def big(cx, w, cols):
        up.append(window(g, cx, 3.75, w, 2.2, .12 if cols > 1 else .06, cols, (.34, .66), frame='#e7e4da')); s = arch(cx, 3.6, w+.5, 2.6, 0).difference(arch(cx, 3.75, w, 2.2, .12 if cols > 1 else .06)); g.prism('trim', s, 0, .05, WH); g.box('trim', cx-w/2-.3, cx+w/2+.3, 3.52, 3.62, 0, .1, WH)
    def small(cx, w, cols):
        up.append(window(g, cx, 7.72, w, 1.25, 0, cols, (.36,), frame='#e7e4da')); s = box(cx-w/2-.24, 7.6, cx+w/2+.24, 9.3).difference(box(cx-w/2, 7.72, cx+w/2, 8.97)); g.prism('trim', s, 0, .05, WH); g.box('trim', cx-w/2-.28, cx+w/2+.28, 7.52, 7.62, 0, .09, WH)
    for cx in X: big(cx, 1.15, 2); sandrik(g, [cx-.86, cx+.86], 6.2, 0); small(cx, .84, 2); sandrik(g, [cx-.72, cx+.72], 9.3, 0, .28)
    if Tx:
        big(Tx, 1.12, 2); big(Tx-1.42, .72, 1); big(Tx+1.42, .72, 1); sandrik(g, [Tx-2.1, Tx-.78, Tx+.78, Tx+2.1], 6.2, 0)
        small(Tx, .84, 2); small(Tx-1.28, .55, 1); small(Tx+1.28, .55, 1); sandrik(g, [Tx-1.82, Tx-.68, Tx+.68, Tx+1.82], 9.3, 0, .28)
    belt(g, a, b, B, .22, .14); thin(g, a, b, B2, .16, .1)
    # фриз со ступенчатыми сухарями и широкий свес
    g.box('paint', a, b, E-.5, E-.08, 0, .05, '#dedbd0', step=1.5)
    for x in np.arange(a+.2, b-.2, .62):
        if int((x-a)/.62) % 4 < 3: g.box('paint', x, x+.34, E-.32, E-.2, .05, .13, WH); g.box('paint', x+.1, x+.24, E-.42, E-.32, .05, .1, WH)
    if brk:
        for x in np.arange(a+.3, b, 1.15): g.box('trim', x-.06, x+.06, E-.17, E-.05, .05, .66, '#cfcabd')


def flag(p, x, y, z, h, s=1):
    p.tube('zinc', [(x, y-1.2, z), (x, y+h, z)], .025, '#d8d8d4', 6)
    n = 14; X = np.linspace(0, 1.35*s, n); wv = lambda t: .12*math.sin(t*4.2)*min(1, t*2)
    for j, col in enumerate(('#c8312f', '#2a4f9e', '#f2f2f0')):
        H = .3*s; y0 = y+h-3.2*H+j*H
        for a, b in zip(X[:-1], X[1:]):
            q = [(x+a, y0-a*.45, z+wv(a)), (x+b, y0-b*.45, z+wv(b)), (x+b, y0+H-b*.45, z+wv(b)), (x+a, y0+H-a*.45, z+wv(a))]; p.quad('cloth', *q, col, dirt=0)


def roofs(k, p, f):
    """Скаты: у двухэтажной части глубина 7 м до конька, задний скат во двор."""
    def seg(a, b, y, z, depth=6.6, pitch=.42, over=.42, mat='metal'):
        h = roofseg(p, a, b, y, depth, pitch, over, z, mat); yy = y+h
        p.quad(mat, (b, yy, -depth), (a, yy, -depth), (a, y+.2, -depth*2-.2), (b, y+.2, -depth*2-.2), '#ffffff', uv=[(b, 0), (a, 0), (a, 7), (b, 7)], dirt=0)
        for x, s in ((a, -1), (b, 1)):                                                # торцы над соседом
            t = [(x, y-.3, z), (x, y-.3, -depth*2), (x, yy-.02, -depth)]; p.raw('paint', t, [(s, 0, 0)]*3, [[0, 1, 2]] if s < 0 else [[0, 2, 1]], Y)
        p.quad('paint', (b, 0, -depth*2), (a, 0, -depth*2), (a, y+.2, -depth*2), (b, y+.2, -depth*2), Y); return yy
    seg(18.0, 29.8, 8.5, 0, mat='metal'); seg(29.8, 42.6, 9.05, .14); seg(42.6, 54.6, 8.5, 0, mat='metalrust'); seg(54.6, 66.5, 9.05, .14); seg(9.0, 18.0, 9.88, 0, 5.2, .3, .3)
    # угол: веер фальцев к точке
    n = 26; xs = np.linspace(S0-.9, 9.0, n+1); c, nn = bend(xs); ap = CC-np.array(NO)*-0.0; z0, z1 = 9.88+.02, 9.88+.02+5.5*.3
    apx = CC+(-NO+np.array([-T[0], -T[1]])*0)*-1.2
    q = c+nn*.3; hub = CC+(CC-c.mean(0))*.35
    for i in range(n):
        A, Bq = q[i], q[i+1]; P = [(*A, z0), (*Bq, z0), (*hub, z1)]; nrm = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); nrm /= np.linalg.norm(nrm)
        k.add('metalrust' if i in (9, 10, 13, 14) else 'metal', P, [nrm]*3, [(xs[i], 0), (xs[i+1], 0), ((xs[i]+xs[i+1])/2, 6.5)], [[0, 1, 2]], (1, 1, 1))
    f.box('zinc', S0-.9, 9.0, 9.8, 9.9, .27, .31, '#7d868b', step=.5)
    # трёхэтажная часть: вальма
    a, b, y, o = 66.5, L, 10.35, .78; d = 15.0; zf = .45; A, Bq, C, D = (a-.5, zf+o), (b+o, zf+o), (b+o, zf-d-o), (a-.5, zf-d-o); m = zf-d/2; h = (d/2+o)*.38
    r0, r1 = (a-.5, m), (b-d/2+.4, m); P = lambda q, yy: (q[0], yy, q[1])
    p.quad('metal', P(A, y), P(Bq, y), P(r1, y+h), P(r0, y+h), '#ffffff', uv=[(A[0], 0), (Bq[0], 0), (r1[0], 9), (r0[0], 9)], dirt=0); p.quad('metal', P(C, y), P(D, y), P(r0, y+h), P(r1, y+h), '#ffffff', uv=[(C[0], 0), (D[0], 0), (r0[0], 9), (r1[0], 9)], dirt=0)
    v = np.array([P(Bq, y), P(C, y), P(r1, y+h)]); nr = np.cross(v[1]-v[0], v[2]-v[0]); p.raw('metal', v, [nr/np.linalg.norm(nr)]*3, [[0, 1, 2]], '#ffffff', uv=[(0, 0), (d+1.5, 0), (d/2, 9)], dirt=0)
    v = np.array([P(D, y), P(A, y), P(r0, y+h)]); p.raw('paint', v, [(-1, 0, 0)]*3, [[0, 1, 2]], Y)
    p.quad('boards', (A[0], y-.09, zf), (Bq[0], y-.09, zf), (Bq[0], y-.09, zf+o), (A[0], y-.09, zf+o), '#a19c90'); p.quad('boards', (b, y-.09, zf-d), (b+o, y-.09, zf-d), (b+o, y-.09, zf+o), (b, y-.09, zf+o), '#a19c90')
    p.box('zinc', A[0], b+o, y-.1, y+.02, zf+o-.02, zf+o+.015, '#c9cdcd', step=6); p.quad('zinc', (b+o+.01, y-.1, zf+o), (b+o+.01, y-.1, zf-d-o), (b+o+.01, y+.02, zf-d-o), (b+o+.01, y+.02, zf+o), '#c9cdcd')
    for x in np.arange(a, b+o, .62):
        t = max(0, min(1, (b+o-x)/(b+o-r1[0]))); p.tube('zinc', [(x, y+.02, zf+o), (x, y+.02+h*t, zf+o+(m-zf-o)*t)], .016, '#a7afb3', 4)
    p.quad('paint', (b, 0, zf-d), (a, 0, zf-d), (a, y, zf-d), (b, y, zf-d), Y)
    for x, z in ((71.5, -5.2), (76, -8.5), (83, -5.6)): p.box('brick', x-.35, x+.35, 11.5, 14.2, z-.3, z+.3, '#ffffff', back=True); p.box('zinc', x-.42, x+.42, 14.2, 14.28, z-.37, z+.37, '#8b9296')
    for x, z, yy in ((23, -4.5, 9.8), (37, -5.0, 10.5), (47.5, -4.6, 9.9), (60, -5.2, 10.5)): p.box('brick', x-.3, x+.3, yy, yy+1.6, z-.3, z+.3, '#ffffff', back=True)
    antenna(p, 60.2, 11.6, -4.0); antenna(p, 45.6, 10.0, -3.5)


def antenna(p, x, y, z):
    p.tube('zinc', [(x, y-1, z), (x, y+1.8, z)], .02, '#6d7072', 5)
    for i, l in enumerate((.7, .62, .55, .5, .45)): p.tube('zinc', [(x-l/2, y+1.6, z-.3+i*.18), (x+l/2, y+1.6, z-.3+i*.18)], .008, '#8b8e90', 4)
    p.tube('zinc', [(x, y+1.6, z-.35), (x, y+1.6, z+.55)], .01, '#8b8e90', 4)


def lane(k, f):
    """Сторона Красного переулка: те же мотивы, упрощённо (вид с перекрёстка)."""
    E, B = 8.3, 3.3; x1 = S0-.9; x0 = x1-52.; up, lo, ga = [], [], []; g = f; X = np.arange(x1-1.6, x0+1, -2.3)
    for i, cx in enumerate(X):
        up.append(window(g, cx, 4.18, .9, 1.85, .12, 2, (.3, .87), frame='#d9d4c6')); surround(g, cx, 4.18, .9, 1.85, .12, .2, .07, WH, below=.1, prof=[(0, 0), (.07, 0), (.07, .2), (0, .2)])
        lo.append(window(g, cx, .98, .95, 1.5, .12, 2, (.3,))); surround(g, cx, .98, .95, 1.5, .12, .2, .05, WH, below=.15, prof=[(0, 0), (.05, 0), (.05, .2), (0, .2)])
        if i < 9: g.sweep('paint', [(0, -.09), (.09, -.05), (.09, .05), (0, .09)], [(cx+.24*math.cos(t), 6.95+.24*math.sin(t)) for t in np.linspace(2*math.pi, 0, 17)[:-1]], WH, closed=True, caps=False)
        ga += strips(cx-1.6, cx-.72, np.linspace(.9, 2.9, 6))
    g.wall('paint', box(x0, .5, x1, B), WH, lo+ga, step=1.1); grooves(g, ga); g.wall('paint', box(x0, B, x1, E-.3), Y, up, step=1.1); ybase(g, x0, x1, .52); belt(g, x0, x1, B); thin(g, x0, x1, 6.4, .1, .07)
    g.mould('paint', [(0, 7.45), (.13, 7.5), (.13, 7.62), (.18, 7.7), (0, 7.72)], x0, x1, WH); g.mould('paint', [(0, E-.4), (.1, E-.36), (.26, E-.08), (.26, E), (0, E)], x0, x1, WH)
    for x in (x1-9, x1-21, x1-36): pipe(g, x, .1, E, zt=.45)
    roofseg(g, x0, x1, E, 6., .42, .42, 0, 'metal'); h = 6.42*.42
    g.quad('metal', (x1, E+h, -6), (x0, E+h, -6), (x0, E+.2, -12), (x1, E+.2, -12), '#ffffff', uv=[(0, 0), (52, 0), (52, 6.5), (0, 6.5)], dirt=0); g.quad('paint', (x1, 0, -12), (x0, 0, -12), (x0, E+.2, -12), (x1, E+.2, -12), Y)
    g.quad('paint', (x0, 0, -12), (x0, 0, 0), (x0, E, 0), (x0, E+2.3, -6), Y)
