"""Шестой круг у музея, с 28.12.2026: Красная 76 и дальше. Стены и камеры решены вместе по нескольким панорамам и спутнику z=21 (game/src/tools/bun.py), высоты от уровня моря: Z = земля у стены.
Помощники те же, что в houses3.py и houses4.py."""
from kit import *
from houses3 import P2, raw, slope, roof
from houses4 import wall_frame, both, ridge


def scallop(g, x0, x1, y, h=.2, z=0., col='#8b9dab', st=.26):
    """Жестяной подзор под свесом: зубчики вниз от y."""
    n = max(1, int(round((x1-x0)/st))); s = (x1-x0)/n; p = [(x0, y)]
    for i in range(n): a = x0+i*s; p += [(a+s*.08, y-h*.5), (a+s*.5, y-h), (a+s*.92, y-h*.5)]
    g.prism('zinc', Polygon(p+[(x1, y)]).buffer(0), z, z+.015, col)


def fall(g, x, y, z0, z1, col='#aeb6ba', r=.06, top=8.0):
    """Водосточная труба у стены с тягой: от желоба на вылете z1 к стене z0, внизу прямая до земли с коротким отводом."""
    g.lathe('zinc', [(r, 0), (r*2.1, .22), (r*2.2, .3)], x, z1, col, 10, y=top-.32); g.tube('zinc', [(x, top-.28, z1), (x, top-.42, z1), (x, top-1.15, z0), (x, y+.35, z0), (x, y+.18, z0+.14)], r, col)
    for q in np.arange(y+1., top-1.3, 1.9): g.lathe('zinc', [(r, 0), (r*1.22, .012), (r*1.22, .05), (r, .06)], x, z0, col, 8, y=q)


def tin(k, P, col, under, st=.56):
    """Скат из листов железа: полотно с подшивкой и стоячие фальцы по уклону через st."""
    both(k, P, col, 'seam', under); p = [np.array(q, float) for q in P]; n = np.cross(p[1]-p[0], p[2]-p[0]); n /= np.linalg.norm(n); n = -n if n[2] < 0 else n; x = np.cross([0, 0, 1.], n); l = np.linalg.norm(x)
    if l < .02: return
    x /= l; y = np.cross(n, x); o = p[0]; g = Polygon([(float((q-o)@x), float((q-o)@y)) for q in p]).buffer(0); a, b, c, d = g.bounds; dk_ = '#%02x%02x%02x' % tuple(int(int(col[i:i+2], 16)*.84) for i in (1, 3, 5))
    for u in np.arange(a+st*.5, c, st):
        for e in polys_l(g.intersection(shapely.LineString([(u, b-1), (u, d+1)]))):
            if e.length < .15: continue
            v0, v1 = sorted((e.coords[0][1], e.coords[-1][1])); A, B = o+x*u+y*v0+n*.004, o+x*u+y*v1+n*.004; w, h = x*.014, n*.032
            for q, m in (((A+w, B+w, B+w+h, A+w+h), x), ((B-w, A-w, A-w+h, B-w+h), -x), ((A-w+h, A+w+h, B+w+h, B-w+h), n)): raw(k, 'metal', q, m, dk_, [(0, 0), (1, 0), (1, .03), (0, .03)])


def polys_l(g): return [e for e in (g.geoms if hasattr(g, 'geoms') else [g]) if e.geom_type == 'LineString']


def rsign(k, p, n, Z, plan):
    """Дорожные знаки на столбе: plan = [(сторона +1/-1, высота, вид)]; вид: 'главная', 'переход', 'стоп' (остановка запрещена)."""
    t = np.array([-n[1], n[0]]); h = Frame(k, p, t, Z); h.lathe('zinc', [(.035, -.5), (.035, max(q[1] for q in plan)+.4)], 0, 0, '#9aa0a2', 8)
    for s, y, kind in plan:
        g = Frame(k, p, t*s, Z).sub(dz=.05); b = Frame(k, p+g.n*.04, -t*s, Z)
        if kind == 'главная': o = Polygon([(0, y-.48), (.48, y), (0, y+.48), (-.48, y)]); i = affinity.scale(o, .66, .66); L = ((o, '#e9ebe8'), (i, '#e8b721'))
        elif kind == 'переход': o = box(-.5, y-.5, .5, y+.5); L = ((o, '#d8e23a'), (box(-.38, y-.38, .38, y+.38), '#1f56a8'), (Polygon([(-.3, y-.28), (.3, y-.28), (0, y+.3)]), '#f1f3f5'), (ellipse(.0, y+.12, .035, .04, 8), '#1c1c1e'), (Polygon([(-.05, y+.08), (.05, y+.07), (.1, y-.24), (.05, y-.24), (0, y-.08), (-.08, y-.24), (-.13, y-.23), (-.04, y-.05)]), '#1c1c1e'))
        else: o = ellipse(0, y, .36, .36, 24); L = ((o, '#c8352f'), (ellipse(0, y, .29, .29, 24), '#2456ab'), (LineString([(-.24, y-.24), (.24, y+.24)]).buffer(.035, cap_style=2), '#c8352f'), (LineString([(-.24, y+.24), (.24, y-.24)]).buffer(.035, cap_style=2), '#c8352f'))
        [g.face('sign', q, .001*i_, c_) for i_, (q, c_) in enumerate(L)]; b.face('metal', affinity.scale(o, -1, 1, origin=(0, 0)), 0, '#8d9396')


def b76(k):
    """Красная 76, дом Нелединых: розовый двухэтажный дом с белым декором, срезанные углы с окном, мезонин в три арочных окна под фронтоном на обе стороны, балкон, двухэтажная пристройка сзади под косой крышей.
    Решено по 46.299738,60.762220 (2025), 46.299299,60.762432 и 46.298980,60.762600 (зима 2012, расположение окон), 46.299557,60.763154 (2025) и спутнику z=21."""
    Z = ZB['b76']; f, Q, S = wall_frame(k, (-235.16, 260.91), 47.95, Z); L, SW = 16.65, 12.28; c = 1.52; DD = SW+2*c; PK, WH, BR, RF, VL = '#e3bfb3', '#f3efe8', '#3f2a24', '#a9b9c3', '#8b9dab'; P = 'plaster'; PW = 'plasterw'
    TOP, BL = 8.0, 3.05
    def crown(g, x0, x1, e=(1, 1)):                                                                # широкий ступенчатый карниз
        x0, x1 = x0-.03*e[0], x1+.03*e[1]
        for y0, y1, o in ((7.1, 7.22, .06), (7.22, 7.38, .1), (7.38, 7.5, .17), (7.5, 7.66, .24), (7.66, 7.78, .33), (7.78, 7.9, .42), (7.9, 8.02, .5)): g.box(PW, x0-o*.41*e[0], x1+o*.41*e[1], y0, y1, 0, o, WH, step=2)
    def rib(g, x0, x1, low=True, z=.09):                                                          # пилястра во весь верх с раскреповкой карниза, ниже пояса её продолжение
        g.bevel(PW, box(x0, BL+.18, x1, 6.75), 0, z, .02, WH); g.box(PW, x0-.05, x1+.05, BL+.18, BL+.62, 0, z+.05, WH); g.box(PW, x0-.05, x1+.05, 6.62, 6.7, 0, z+.05, WH)
        for i in range(4): g.box(PW, x0-.02-.045*i, x1+.02+.045*i, 6.75+i*.1, 6.85+i*.1, 0, z+.03+.05*i, WH)
        for y0, y1, o in ((7.22, 7.5, .27), (7.5, 7.78, .43), (7.78, 8.0, .56)): g.box(PW, x0-.12, x1+.12, y0, y1, 0, o, WH)
        if low: g.box(PW, x0, x1, .1, 2.8, 0, z, WH)
    def quoin(g, x0, x1):                                                                          # руст угла внизу
        for i, y in enumerate(np.arange(.12, 2.75, .33)): g.bevel(PW, box(x0, y, x1-(.1 if i % 2 else 0), y+.27), 0, .07, .02, WH)
    def lamb(g, x, w, y):                                                                          # белый лепной фартук под окном
        h = w/2; g.bevel(PW, Polygon([(x-h, y), (x+h, y), (x+h, y-.12), (x+h*.86, y-.26), (x+h*.62, y-.22), (x+h*.45, y-.36), (x+h*.22, y-.46), (x, y-.52), (x-h*.22, y-.46), (x-h*.45, y-.36), (x-h*.62, y-.22), (x-h*.86, y-.26), (x-h, y-.12)]), 0, .06, .02, WH)
    def rwin(g, x, w=1.0, rel=False):                                                             # прямое окно верха в лепной раме с ушками
        q = window(g, x, 4.36, w, 1.92, 0, 2, (.36, .84), frame=BR, depth=.2, sill='#c9ced0', reveal=WH, wallmat=P, dark=1); a = w/2
        pts = [(a+.14, 4.3), (a+.3, 4.42), (a+.26, 4.75), (a+.33, 5.0), (a+.24, 5.3), (a+.24, 5.75), (a+.34, 5.95), (a+.36, 6.3), (a+.28, 6.45), (a+.3, 6.86), (0, 6.86)]
        fr = Polygon([(x+u, y) for u, y in pts]+[(x-u, y) for u, y in pts[-2::-1]]).buffer(0); g.bevel(PW, fr.difference(box(x-a-.07, 4.3, x+a+.07, 6.5)), 0, .055, .018, WH); g.box(PW, x-a-.36, x+a+.36, 6.86, 6.97, 0, .1, WH); lamb(g, x, w+.5, 4.3)
        if rel: g.box(P, x-a-.02, x+a+.02, 6.52, 6.8, .02, .035, '#e3d6c4'); [g.prism(PW, ellipse(x-a+.12+i*(w-.24)/4, 6.66+.03*(i % 2), .09, .07, 9), .03, .08, WH) for i in range(5)]
        return q
    def awin(g, x, y, h, w=1.02, door=False, up=True):                                             # арочное окно
        q = window(g, x, y, w, h, w*.48, 2, (.38, .84) if not door else (.62,), frame=BR, depth=.2, sill=None if door else '#c9ced0', reveal=WH, wallmat=P, fan=True, dark=1); a = w/2; t = y+h
        ou = arch(x, y-.02, w+.52, h+.3, w*.48+.22, 18); n_ = Polygon([(x-.24, t+.2), (x-.1, t+.42), (x, t+.5), (x+.1, t+.42), (x+.24, t+.2)]); fr = unary_union([ou, n_]).difference(arch(x, y-.05, w+.14, h+.12, w*.48+.05, 18)); g.bevel(PW, fr, 0, .055, .018, WH)
        for s in (-1, 1): g.bevel(PW, Polygon([(x+s*(a+.26), y+.45), (x+s*(a+.36), y+.6), (x+s*(a+.31), y+1.0), (x+s*(a+.38), t-.5), (x+s*(a+.26), t-.35)]).buffer(0), 0, .05, .015, WH)
        if not door and up: lamb(g, x, w+.42, y-.06)
        return q
    def gwin(g, x, w=.98, dark=2): g.box('zinc', x-w/2-.04, x+w/2+.04, .47, .52, 0, .08, '#c0c5c6'); return window(g, x, .52, w, 1.52, 0, 2, (.33,), frame=BR, depth=.24, sill=None, reveal='#e6d3c9', wallmat=P, dark=dark)
    def wall(g, l, q, e=(1, 1)):
        g.wall(P, box(0, .1, l, TOP), PK, q, step=.8); g.box('concrete', 0, l, -1.2, .1, -.03, .04, '#b9b3a8', step=2); x0, x1 = -.02, l+.02
        for y0, y1, o in ((2.8, 2.92, .07), (2.92, 3.08, .13), (3.08, 3.2, .09)): g.box(PW, x0, x1, y0, y1, 0, o, WH, step=2)
        crown(g, 0, l, e)
    # фасад к площади: 2 окна, 3 арки с балконом, 2 окна
    X = (1.45, 3.33); A = (6.3, 8.36, 10.42); M_ = L/2; q = [rwin(f, x) for x in (*X, L-X[1], L-X[0])]+[awin(f, A[0], 4.38, 2.33), awin(f, A[2], 4.38, 2.33), awin(f, A[1], 3.5, 3.25, door=True)]+[gwin(f, x) for x in (*X, *A, L-X[1], L-X[0])]
    wall(f, L, q); f.bevel('boardp', box(A[1]-.44, 3.52, A[1]+.44, 4.7), -.2, -.12, .02, BR)
    for x0, x1 in ((4.5, 4.88), (5.06, 5.42), (7.14, 7.48), (9.2, 9.54), (L-5.42, L-5.06), (L-4.88, L-4.5)): rib(f, x0, x1)
    for s in (0, L-.36): f.bevel(PW, box(s, BL+.18, s+.36, 7.12), 0, .06, .02, WH)
    quoin(f, .02, .45); [f.sub(dx=L-.47).bevel(PW, box(0 if i % 2 else .1, y, .45, y+.27), 0, .07, .02, WH) for i, y in enumerate(np.arange(.12, 2.75, .33))]
    # балкон: плита, кованая решётка, подкосы
    b0, b1, bz = 7.12, 9.6, 1.05; f.box('iron', b0, b1, 3.36, 3.5, 0, bz, '#2b2725'); F_ = lambda u0, d0, u1, d1: Frame(k, Q(u0, d0, 0)[:2], Q(u1, d1, 0)[:2]-Q(u0, d0, 0)[:2], Z)
    for g, l in ((F_(b0, bz-.03, b1, bz-.03), b1-b0), (F_(b0+.03, 0, b0+.03, bz), bz), (F_(b1-.03, bz, b1-.03, 0), bz)):
        for y in (3.56, 4.42, 4.6): g.tube('iron', [(0, y, 0), (l, y, 0)], .02, '#26211f', 5)
        for i in range(int(l/.13)+1): x = i*l/int(l/.13); g.tube('iron', [(x, 3.5, 0), (x, 4.6, 0)], .011, '#26211f', 4)
        for i in range(int(l/.4)): x = (i+.5)*l/int(l/.4); g.tube('iron', [(x+.13*math.cos(a), 4.0+.2*math.sin(a), .005) for a in np.linspace(0, 2*math.pi, 11)], .014, '#26211f', 4)
    for x in (b0+.1, b1-.1): f.tube('iron', [(x, 3.36, bz-.15), (x+.02, 2.95, .45), (x, 2.7, .02)], .022, '#26211f', 5)
    # срезанные углы: окно вверху, окно внизу, лепная вставка
    cl = c*math.sqrt(2); COR = [((-c, -c), (0, 0)), ((L, 0), (L+c, -c)), ((L+c, -c-SW), (L, -DD)), ((0, -DD), (-c, -c-SW))]
    for p, r in COR:
        g = F_(*p, *r); wall(g, cl, [rwin(g, cl/2, .98, True), gwin(g, cl/2)]); [g.bevel(PW, box(x, BL+.18, x+.3, 7.12), 0, .05, .02, WH) for x in (.02, cl-.32)]; quoin(g, .02, .36); [g.bevel(PW, box(cl-.38+(0 if i % 2 else .08), y, cl-.02, y+.27), 0, .07, .02, WH) for i, y in enumerate(np.arange(.12, 2.75, .33))]
        for x in (.05, cl-.05): fall(g, x, -.05, .2, .62)
    # бока: пять окон через пилястры, по краям связки из трёх; внизу три окна
    ax = (1.95, 4.05, 6.15, 8.25, 10.35)
    for g in (F_(-c, -c-SW, -c, -c), F_(L+c, -c, L+c, -c-SW)):
        wall(g, SW, [rwin(g, x, 1.0) for x in ax]+[gwin(g, ax[i]) for i in (0, 2, 4)]); [rib(g, x-.15, x+.15) for x in (3.0, 5.1, 7.2, 9.3)]; [rib(g, x, x+.24, z=.07+.03*(i % 2)) for i, x in enumerate((.12, .44, .76))]; [rib(g, SW-x-.24, SW-x, z=.07+.03*(i % 2)) for i, x in enumerate((.12, .44, .76))]
    bk = F_(L, -DD, 0, -DD); wall(bk, L, [rwin(bk, 1.45)])
    # крыша: вальмы к мезонину, срезанные углы треугольниками
    o, ze, zr = .62, 8.06, 10.45; e = [(-c-o, -c-SW-o*.41), (-c-o, -c+o*.41), (-o*.41, o), (L+o*.41, o), (L+c+o, -c+o*.41), (L+c+o, -c-SW-o*.41), (L+o*.41, -DD-o), (-o*.41, -DD-o)]
    m0, m1 = 4.42, L-4.42; h = [(m0, -4.7), (m1, -4.7), (m1, -DD+4.7), (m0, -DD+4.7)]; E_ = lambda i: Q(*e[i], ze); H = lambda i: Q(*h[i], zr); sf = '#d9cfc6'
    for t_ in ([E_(0), E_(1), H(0), H(3)], [E_(1), E_(2), H(0)], [E_(2), Q(m0, o, ze), Q(m0, 0, ze+.32), H(0)], [Q(m1, o, ze), E_(3), H(1), Q(m1, 0, ze+.32)], [E_(3), E_(4), H(1)], [E_(4), E_(5), H(2), H(1)], [E_(5), E_(6), H(2)], [E_(6), Q(m1, -DD-o, ze), Q(m1, -DD, ze+.32), H(2)], [Q(m0, -DD-o, ze), E_(7), H(3), Q(m0, -DD, ze+.32)], [E_(7), E_(0), H(3)]): tin(k, t_, RF, sf)
    for d0, d1 in ((o, 0), (-DD-o, -DD)): tin(k, [Q(m0, d0, ze), Q(m1, d0, ze), Q(m1, d1, ze+.32), Q(m0, d1, ze+.32)], RF, sf)
    for i, j in ((1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2), (7, 3), (0, 3)): ridge(k, E_(i), H(j), '#8c9ca6', .035)
    for i in range(8): g = F_(*e[i], *e[(i+1) % 8]); l = float(np.hypot(e[(i+1) % 8][0]-e[i][0], e[(i+1) % 8][1]-e[i][1])); g.box('zinc', 0, l, ze-.06, ze+.03, -.03, .03, '#7f919d', step=3); scallop(g, .02, l-.02, ze-.05, .2)
    # мезонин: стены, по три арочных окна спереди и сзади, фронтон с картушем
    w0, w1, ME = 4.5, L-4.5, 10.98
    for g in (f, F_(L, -DD, 0, -DD)):
        q = [awin(g, x, 8.48, y-8.48, .98, up=False) for x, y in ((6.18, 10.05), (L/2, 10.25), (L-6.18, 10.05))]; g.wall(P, box(w0, 7.9, w1, ME), PK, q, step=.8)
        for x0, x1, z in ((w0, w0+.36, .05), (4.95, 5.27, .09), (7.05, 7.35, .09), (L-7.35, L-7.05, .09), (L-5.27, L-4.95, .09), (w1-.36, w1, .05)): g.bevel(PW, box(x0, 8.1, x1, 10.5), 0, z, .02, WH); [g.box(PW, x0-.02-.03*i, x1+.02+.03*i, 10.5+.09*i, 10.59+.09*i, 0, z+.03+.035*i, WH) for i in range(3)]
        for y0, y1, u in ((10.77, 10.86, .16), (10.86, 10.98, .26)): g.box(PW, w0-u, w1+u, y0, y1, 0, u, WH, step=2)
        ap = 13.12; g.wall(P, Polygon([(w0, ME), (w1, ME), (L/2, ap-.05)]), PK, step=1); g.box('zinc', w0-.42, w1+.42, ME, ME+.05, 0, .42, VL, step=2); scallop(g, w0-.4, w1+.4, ME+.02, .1, .4)
        cx = L/2; hs = Polygon([(cx-.92, 11.2), (cx+.92, 11.2), (cx+.92, 11.98), (cx, 12.42), (cx-.92, 11.98)]); g.bevel(PW, hs.difference(hs.buffer(-.09, join_style=2)), 0, .06, .015, WH); g.bevel(PW, ellipse(cx, 11.7, .4, .46).difference(ellipse(cx, 11.7, .3, .36)), 0, .07, .02, WH); [g.prism(PW, ellipse(cx+.36*math.cos(a), 11.7+.42*math.sin(a), .07, .07, 8), .02, .09, WH) for a in np.arange(.3, 6.3, .63)]
        for s in (-1, 1): [g.prism(PW, ellipse(cx+s*(1.3+.32*i), 11.34+.05*(i % 2), .15-.02*i, .07, 9), 0, .05, WH) for i in range(4)]; g.prism('zinc', Polygon([(cx+s*4.3, ME+.02), (cx, ap+.2), (cx, ap-.02), (cx+s*4.3, ME-.2)]).buffer(0), .44, .5, VL)
    for g in (F_(w0, -DD, w0, 0), F_(w1, 0, w1, -DD)): g.wall(P, box(0, 7.9, DD, ME), PK, step=1); g.box(PW, 0, DD, 10.8, ME, 0, .16, WH, step=2); [g.bevel(PW, box(x, 8.0, x+.4, 10.8), 0, .05, .02, WH) for x in (0, DD-.4)]; scallop(g, -.5, DD+.5, ME-.02, .2, .42)
    for s in (-1, 1): tin(k, [Q(L/2+s*4.36, .5, ME-.02), Q(L/2, .5, 13.32), Q(L/2, -DD-.5, 13.32), Q(L/2+s*4.36, -DD-.5, ME-.02)], RF, sf)
    ridge(k, Q(L/2, .5, 13.32), Q(L/2, -DD-.5, 13.32), '#8c9ca6', .06)
    # слуховые окна полубочкой на боковых скатах, трубы
    for s, u in (('l', .1), ('r', L-.1)):
        g = S(u, -8.6, s) if s == 'l' else S(u, -6.8, s); a_ = arch(.9, 8.5, 1.8, 1.42, .5, 14); w_ = window(g, .9, 8.95, .8, .7, 0, 2, (), frame='#d5d9da', depth=.1, sill=None, reveal='#c9ced0', wallmat='boardp', dark=1); g.wall('boardp', a_, '#c5cacb', [w_], step=1); g.edges('seam', arch(.9, 8.4, 2.06, 1.68, .55, 14), -4.0, .22, RF); g.prism('zinc', arch(.9, 8.5, 2.06, 1.58, .55, 14).difference(a_), .16, .22, VL)
    for u, d, y in ((3.2, -5.6, 11.2), (3.7, -10.4, 11.9), (13.2, -5.2, 11.0)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.lathe('zinc', [(.13, 9.6), (.13, y), (.2, y+.02), (.2, y+.12), (.02, y+.26)], 0, 0, '#b3bcc1', 12)
    # пристройка сзади: гребень поперёк, короткий скат к Красной, длинный к двору
    a0, a1, dd = 0., 13.9, -DD-3.8; rg, zg, zn, zs = 9.5, 7.25, 6.35, 3.0; top = lambda u: zs+(zg-zs)*(u-a0+.4)/(rg-a0+.4) if u < rg else zg-(zg-zn)*(u-rg)/(a1+.4-rg)
    ne = F_(a1, -DD, a1, dd); nw = F_(a1, dd, a0, dd); sw = F_(a0, dd, a0, -DD); pw = Polygon([(0, .1), (a1, .1), (a1, top(a0)), (a1-rg, zg), (0, top(a1))])
    nq = [window(nw, x, 4.05, .62, 1.5, 0, 1, (.3,), frame=BR, depth=.14, sill='#c9ced0', reveal=WH, wallmat=P, dark=1) for x in (1.9, 3.3, 4.7)]+[window(nw, x, .9, .62, .9, 0, 1, (), frame=BR, depth=.14, sill='#c9ced0', reveal=WH, wallmat=P, dark=2) for x in (1.9, 3.3)]+[window(nw, x, .8, .9, 1.2, 0, 2, (.3,), frame=BR, depth=.14, sill='#c9ced0', reveal=WH, wallmat=P, dark=1) for x in (7.2, 10.2)]
    nw.wall(P, pw, PK, nq, step=1); ne.wall(P, box(0, .1, 3.8, top(a1)), PK, step=1)
    dr = box(2.3, .1, 3.2, 2.15); sw.wall(P, box(0, .1, 3.8, top(a0)), '#e6dccd', [window(sw, 1.05, .95, .8, 1.15, 0, 2, (), frame=BR, depth=.12, sill='#c9ced0', reveal=WH, wallmat=P, dark=1), dr], step=1); sw.face('boardp', dr, -.08, '#c9b98a'); sw.edges('trim', dr, -.08, .03, '#d8cba8', inward=True)
    for g, l in ((ne, 3.8), (nw, a1), (sw, 3.8)): g.box('concrete', 0, l, -1.2, .1, -.03, .04, '#b9b3a8', step=2); g.box(PW, 0, l if g is not nw else 8.5, 2.34, 2.46, 0, .05, WH, step=2) if g is not sw else None
    ne.bevel(PW, box(2.86, .1, 3.82, top(a1)), 0, .05, .02, WH); nw.bevel(PW, box(0, .1, .5, top(a1)-.05), 0, .05, .02, WH); ne.box('sign', 3.08, 3.6, 1.95, 2.42, .05, .075, '#6d2a31'); ne.text('sign', '76', 3.34, 2.08, .24, .08, '#f0ece8', maxw=.4); ne.text('sign', 'ул. Красная', 3.34, 1.99, .06, .08, '#e8e0dc', maxw=.44)
    y1, y0 = -DD+.02, dd-.45; tin(k, [Q(rg, y0, zg+.05), Q(rg, y1, zg+.05), Q(a1+.4, y1, zn+.05), Q(a1+.4, y0, zn+.05)], RF, sf); tin(k, [Q(a0-.4, y0, zs+.05), Q(a0-.4, y1, zs+.05), Q(rg, y1, zg+.05), Q(rg, y0, zg+.05)], RF, sf); ridge(k, Q(rg, y0, zg+.06), Q(rg, y1, zg+.06), '#8c9ca6', .05)
    scallop(F_(a1+.4, y1, a1+.4, y0), 0, y1-y0, zn+.04, .22); v = F_(a1+.4, y0, a0-.4, y0); [v.prism('zinc', Polygon([(p[0], p[1]+.06), (r[0], r[1]+.06), (r[0], r[1]-.2), (p[0], p[1]-.2)]), 0, .04, VL) for p, r in (((0, zn), (a1+.4-rg, zg)), ((a1+.4-rg, zg), (a1+.8-a0, zs)))]
    fall(nw, .25, .1, .12, .4, top=zn); g = Frame(k, Q(11.6, -DD-1.4, 0)[:2], f.t, Z); g.lathe('zinc', [(.14, 6.4), (.14, 8.5), (.22, 8.52), (.22, 8.66), (.02, 8.8)], 0, 0, '#b3bcc1', 12)


def patches(g, x0, x1, seed, y0=.05, hi=(.35, .95), n=None, cols=('#a39584', '#8f8272', '#b3a694'), holes=()):
    """Отбитая штукатурка у земли: неровные пятна над цоколем, мимо проёмов."""
    R = np.random.default_rng(seed); n = n or int((x1-x0)/1.3); bad = unary_union([h.buffer(.1) for h in holes]) if holes else None
    for i in range(n):
        c = x0+(i+R.uniform(.1, .9))*(x1-x0)/n; w = R.uniform(.35, 1.0); h = R.uniform(*hi); m = 9; a = np.linspace(-1, 1, m); p = [(c-w, y0)]+[(c+w*q, y0+h*max(.12, (1-q*q)**.6)*R.uniform(.55, 1.)) for q in a[1:-1]]+[(c+w, y0)]; q = Polygon(p).buffer(0).intersection(box(x0, 0, x1, 9)); q = q.difference(bad) if bad is not None else q
        for r in polys(q):
            if r.area > .02: g.face('peel2', r, .004+.0006*(i % 3), cols[i % 3])


def b78(k):
    """Красная 78 на углу с Красноармейской, «Олимп»: длинный белёный одноэтажный дом буквой Г, серая крыша из железа, облупленный низ, козырьки над дверями, заложенные окна, вывески.
    Решено по семи кадрам 2025 с четырёх точек (46.299955,60.762970; 46.300150,60.762876; 46.300350,60.762780; 46.300600,60.762640; 46.300215,60.762403) и спутнику z=21; двор только сверху."""
    Z = ZB['b78']; f, Q, S = wall_frame(k, (-164.58, 257.81), -44.85, Z); g, V, U = wall_frame(k, (-186.68, 240.58), 52.05, Z); LK, LM, DK, DM = 45.8, 28.03, 12.4, 11.2; W, PL, GY, RF, WF = '#ebe8e1', '#968f83', '#8c9aa3', '#a9b7be', '#f2f3f1'; P = 'peel2'; H = 3.3
    def win(h, x, y0, y1, w, arc=False, d=.16, dark=None, sur=True):
        q = window(h, x, y0, w, y1-y0, .1 if arc else 0, 2, (.33,), frame=WF, depth=d, sill='#d5d8d8', reveal='#d3d0c8', wallmat=P, dark=dark if dark is not None else (2, 1, 5, 2)[int(x) % 4])
        if sur and arc: h.bevel(P, arch(x, y0-.02, w+.3, y1-y0+.2, .16, 10).difference(arch(x, y0-.1, w+.04, y1-y0+.12, .11, 10)), 0, .035, .012, '#e6e4de')
        elif sur: [h.box(P, x+s*(w/2+.09)-.07, x+s*(w/2+.09)+.07, y0, y1+.06, 0, .03, '#e4e2dc') for s in (-1, 1)]; h.box(P, x-w/2-.22, x+w/2+.22, y1+.05, y1+.12, 0, .05, '#e6e4de')
        return q
    def blind(h, x, y0, y1, w): q = box(x-w/2, y0, x+w/2, y1); h.edges(P, q, -.1, 0, '#cfccc4', inward=True); h.face(P, q, -.1, '#d6d4cd'); h.box('zinc', x-w/2-.05, x+w/2+.05, y0-.05, y0, -.1, .06, '#cfd2d2'); return q
    def door(h, x0, x1, y0, y1, col, swing=1.15, side=1):                                          # железная дверь, отворённая наружу
        q = box(x0, y0, x1, y1); h.edges(P, q, -.3, 0, '#5d5a55', inward=True); h.face('dark', q, -.3, '#26211d'); h.box('iron', x0, x1, y1-.32, y1, -.12, -.06, col); h.box('boardp', x0+.02, x0+.42, y0, y1-.32, -.28, -.22, '#6b4a35'); a = math.radians(-62)*side; w = (x1-x0)*.62
        o = h.o+h.t*(x1 if side > 0 else x0)+h.n*.02; t = -h.t*side*math.cos(abs(a))+h.n*math.sin(abs(a)); l = Frame(k, o, t, Z); l.box('iron', 0, w, y0+.03, y1-.34, -.025, .025, col, back=True); l.box('sign', w*.35, w*.62, y0+1.05, y0+1.5, .026, .03, '#d9cf3e'); Frame(k, o+t*w, -t, Z).box('sign', w*.35, w*.62, y0+1.05, y0+1.5, .026, .03, '#d9cf3e'); return q
    def canopy(h, x0, x1, y, top, d=1.0):                                                          # гнутый козырёк щипцом на кованых кронштейнах
        cx = (x0+x1)/2
        for s in (-1, 1):
            e = x0 if s < 0 else x1; p = [(cx, top-.3, d), (e, y, d), (e, top-.02, .02), (cx, top, .02)]; h.quad('metal', *(p if s < 0 else p[::-1]), '#7f8a90') ; h.quad('metal', *([(a, b-.03, c) for a, b, c in (p[::-1] if s < 0 else p)]), '#5e676c'); h.tube('iron', [(e+s*-.12, y-.03, .95), (e-s*.12, y-.32, .45), (e-s*.12, y-.85, .03)], .02, '#4a4440', 5); h.tube('iron', [(e-s*.12, y-.03, .03), (e-s*.12, y-.9, .03)], .018, '#4a4440', 5); h.tube('iron', [(e-s*.12+0*a_, y-.28+.14*math.sin(a_), .3+.14*math.cos(a_)) for a_ in np.linspace(0, 6.28, 9)], .012, '#4a4440', 4)
        h.prism('boards', Polygon([(x0+.05, y), (x1-.05, y), (cx, top-.33)]), d-.06, d-.03, '#6f5f50'); h.box('metal', x0, x1, y-.04, y+.02, d-.02, d+.02, '#6c767c')
    def vent(h, x, y): h.lathe('zinc', [(.17, 0), (.19, .05), (.17, .22), (.1, .32), (.02, .36)], x, .2, '#a9aea9', 12, y=y-.1); h.lathe('dark', [(.02, 0), (.16, .001)], x, .2, '#2b2a28', 12, y=y-.105)
    # стена к Красной
    qs = [win(f, 3.08, .5, 2.1, .95), win(f, 6.58, .62, 2.2, 1.0), door(f, 8.5, 9.62, .06, 2.42, '#5f6468'), win(f, 11.66, .66, 2.27, 1.13), win(f, 14.26, .68, 2.25, .9), blind(f, 17.3, .45, 2.05, .95), win(f, 20.0, .46, 2.08, .95, True), win(f, 22.0, .46, 2.08, 1.02, True), blind(f, 24.14, .48, 2.08, .98), win(f, 27.74, .58, 2.0, .84), win(f, 31.05, .62, 2.05, .86), win(f, 34.16, .62, 2.05, .86), blind(f, 36.4, .6, 2.1, .85), win(f, 38.77, .62, 2.05, .86), win(f, 41.1, .66, 2.08, .84), win(f, 43.42, .66, 2.08, .82)]
    f.wall(P, box(0, .28, LK, H), W, qs, step=.8); f.box('concrete', 0, LK, -1.2, .28, -.05, .045, PL, step=1.6); patches(f, .1, LK-.1, 78, .26, (.25, .75), 40, holes=qs)
    for x0, x1, y0, y1, z in ((0, 2.2, 2.98, 3.08, .05), (2.2, 8.0, 2.62, 2.7, .04), (10.2, 11.0, 2.05, 2.15, .05), (10.2, 11.0, 1.8, 1.9, .05), (10.2, 11.0, 1.55, 1.65, .05), (0, 8.2, 1.52, 1.58, .03), (22.95, 25.1, 2.62, 2.7, .05), (22.95, 23.12, .3, 2.7, .05), (24.92, 25.1, .3, 2.7, .05), (26.2, 30.4, 1.92, 1.97, .03), (0, LK, 3.12, 3.2, .05)): f.box(P, x0, x1, y0, y1, 0, z, '#e2e0da', step=2)
    for x in (.0, 10.95, 14.98, LK-.4): f.box(P, x, x+.38, .28, 3.12, 0, .045, '#e0ded8')
    for x in (27.74, 31.05, 34.16, 38.77, 41.1, 43.42): f.box('dark', x-.45, x+.45, .06, .3, .035, .05, '#4a463f')      # продухи в цоколе
    vent(f, 25.8, 2.4); vent(f, 37.4, 2.5); canopy(f, 7.9, 10.1, 2.46, 3.14); f.box('concrete', 8.0, 10.1, -.3, .1, .05, 1.2, '#9b968d', back=True)
    # вывески
    def board(h, x0, x1, y0, y1, col, z=.1): h.box('sign', x0, x1, y0, y1, .02, z, col)
    for h, x0, x1 in ((f, .08, 2.34), (g, LM-3.1, LM-.25)):
        d_ = x1-x0; board(h, x0, x1, 2.36, 2.94, '#2b2f86'); [(h.box('sign', a, a+.24, 2.38, 2.92, .1, .108, '#e9c62f'), [h.text('sign', c_, a+.12, 2.76-.17*i, .12, .112, '#2b2f86') for i, c_ in enumerate('ТВЦ')]) for a in (x0+.02, x1-.26)]; h.text('sign', 'ОЛИМП', (x0+x1)/2, 2.49, .33, .112, '#f0d22e', maxw=d_-.6)
        a = x0+(.55 if h is f else .9); board(h, a, x1-.02, 1.84, 2.31, '#6a2440', .08); h.text('sign', 'ПОДРОСТКОВАЯ', a+(x1-a)*.45, 2.12, .11, .086, '#efc53a', maxw=(x1-a)*.8); h.text('sign', 'ДЕТСКАЯ ОДЕЖДА', a+(x1-a)*.45, 1.93, .11, .086, '#efc53a', maxw=(x1-a)*.8); h.prism('sign', ellipse(x1-.2, 2.08, .13, .16), .08, .084, '#e2b79c')
    f.box('sign', .1, .5, 1.92, 2.27, .02, .045, '#eef1f4'); f.text('sign', '78', .3, 2.04, .17, .05, '#2f4f9a', maxw=.32); f.text('sign', 'ул. Красная', .3, 1.96, .05, .05, '#2f4f9a', maxw=.34)
    board(f, 10.98, 13.5, 2.58, 2.98, '#c4452f', .07); f.text('sign', 'КАНЦТОВАРЫ', 12.35, 2.68, .2, .076, '#f2ece4', maxw=2.05); f.prism('sign', ellipse(11.13, 2.78, .12, .16), .07, .075, '#6fa0b8')
    board(f, 38.05, 43.05, 2.32, 3.03, '#51607e', .08); f.text('sign', 'ПЛАТЬЯ БЛУЗКИ ЮБКИ', 40.55, 2.81, .16, .086, '#eef0f2', maxw=3.1); f.text('sign', 'БРЮКИ ДЖИНСЫ', 40.55, 2.59, .16, .086, '#eef0f2', maxw=2.3); f.box('sign', 38.8, 42.2, 2.36, 2.52, .08, .085, '#e9e9ea'); f.text('sign', 'ЖЕНСКАЯ И МОЛОДЕЖНАЯ ОДЕЖДА', 40.5, 2.39, .1, .09, '#c23a38', maxw=3.3)
    for x, c_ in ((38.25, '#c9574a'), (38.42, '#e8e2dc'), (38.6, '#8fb0c8'), (42.45, '#e4ded6'), (42.65, '#d8c4b4'), (42.85, '#b9c2cc')): f.prism('sign', Polygon([(x-.07, 2.38), (x+.07, 2.38), (x+.06, 2.8), (x, 2.92), (x-.06, 2.8)]), .08, .084, c_)
    rsign(k, Q(2.8, 4.2, 0)[:2], f.t, Z-.05, [(1, 3.68, 'главная'), (1, 2.62, 'переход'), (-1, 3.57, 'стоп'), (-1, 2.52, 'переход')])
    # выносной щит у входа
    a = Frame(k, Q(5.95, 1.6, 0)[:2], f.t*.35+f.n*.94, Z); [a.quad('sign', *(p if s > 0 else p[::-1]), '#2f2b2c') for s in (1, -1) for p in [((-.3, .05, s*.3), (.3, .05, s*.3), (.3, 1.15, s*.03), (-.3, 1.15, s*.03))]]; a.sub(dz=.17).text('sign', 'ОДЕЖДА', 0, .75, .1, .03, '#c9574a', maxw=.5)
    # стена к Красноармейской
    qm = [door(g, 1.71, 3.0, -.1, 2.02, '#aeb6b6', side=1), win(g, 4.03, .5, 2.04, 1.09), win(g, 7.22, .56, 2.03, 1.03), win(g, 8.67, .58, 2.06, 1.0), win(g, 13.94, .74, 2.24, .92), win(g, 15.34, .75, 2.25, .84), blind(g, 17.75, .84, 2.36, .95), blind(g, 19.24, .84, 2.36, 1.0), win(g, 21.4, .93, 2.38, .82), win(g, 22.85, .95, 2.4, .8)]
    g.wall(P, box(0, .28, LM, H), W, qm, step=.8); g.box('concrete', 0, LM, -1.2, .28, -.05, .045, PL, step=1.6); patches(g, .1, LM-.1, 15, .26, (.2, .6), 24, holes=qm)
    for x0, x1, y0, y1 in ((0, 1.6, 1.58, 1.66), (4.75, 6.2, 1.58, 1.66), (9.4, 13.3, 1.58, 1.66), (6.2, 11.6, 2.6, 2.7), (6.1, 6.24, .4, 2.7), (9.45, 9.57, .4, 2.35), (13.3, 16.0, 2.5, 2.6), (12.2, 24.0, 1.72, 1.78), (0, LM, 3.12, 3.2)): g.box(P, x0, x1, y0, y1, 0, .05, '#e2e0da', step=2)
    for y0, y1 in ((1.75, 2.42), (.62, 1.3)): o = box(9.75, y0, 10.95, y1); g.bevel(P, o.difference(o.buffer(-.09, join_style=2)), 0, .04, .012, '#e4e2dc')
    canopy(g, 1.6, 3.3, 2.5, 2.95, 1.0); g.box('concrete', 1.4, 3.4, -.5, -.04, .05, 1.1, '#9b968d', back=True); g.box('sign', .1, .36, 1.75, 1.85, .02, .03, '#cfd6e4')
    # торцы и двор
    n = S(LK, 0, 'r'); n.wall(P, box(0, -1.2, DK, H), W, [win(n, x, .7, 2.1, .9) for x in (3.0, 6.2, 9.4)], step=1); w = Frame(k, V(0, -DM, 0)[:2], g.n, Z); w.wall(P, box(0, -1.2, DM, H), W, [win(w, x, .6, 2.0, .9) for x in (3.0, 7.5)], step=1)
    P1 = Q(0, 0, 0)[:2]; ik = Q(LK, -DK, 0)[:2]; im = V(0, -DM, 0)[:2]; den = np.linalg.solve(np.array([f.t, -g.t]).T, im-ik); ic = ik+f.t*den[0]                # внутренний угол
    for p, r in ((ik, ic), (ic, im)):
        h = Frame(k, p, r-p, Z); l = float(np.hypot(*(r-p))); h.wall(P, box(0, -1.2, l, H), W, [win(h, x, .7, 2.1, .9) for x in np.arange(2.5, l-1.5, 3.6)], step=1)
    h = Frame(k, Q(35.3, -DK-1.3, 0)[:2], -f.t, Z); h.wall(P, box(0, -1.2, 7.1, 2.7), W, [win(h, 2.0, .7, 1.9, .8), win(h, 5.0, .7, 1.9, .8)], step=1); [Frame(k, *q_, Z).wall(P, box(0, -1.2, 1.3, 2.75), W) for q_ in ((Q(35.3, -DK, 0)[:2], -f.n), (Q(28.2, -DK-1.3, 0)[:2], f.n))]
    # крыша: угловая часть выше, дальняя вдоль Красной чуть ниже
    o, ze, r1, r2, us, dk, dm = .45, H+.02, 7.4, 6.98, 17.0, -DK/2, -DM/2; E = lambda u, d, z: Q(u, d, z); M = lambda u, d, z: V(u, d, z); mk = lambda s_: tin(k, s_, RF, '#cfcdc6')
    rs = np.random.default_rng(5); rz = lambda d: ze+(r1-ze)*(o-d)/(o-dm)
    for i in range(26): u_ = rs.uniform(8.5, 18.5); d_ = rs.uniform(-4.6, -1.2); w_ = rs.uniform(.3, .56); slope(k, [M(u_, d_, rz(d_)+.012), M(u_+w_, d_, rz(d_)+.012), M(u_+w_, d_-.16, rz(d_-.16)+.012), M(u_, d_-.16, rz(d_-.16)+.012)], '#a8764f', 'metal')
    # точки: угол свеса, стык коньков, внутренний угол свеса
    cc = np.linalg.solve(np.array([f.t, -g.t]).T, (V(0, o, 0)-Q(0, o, 0))[:2]); C_ = Q(cc[0], o, ze); jj = np.linalg.solve(np.array([f.t, -g.t]).T, (V(0, dm, 0)-Q(0, dk, 0))[:2]); J = Q(jj[0], dk, r1); vv = np.linalg.solve(np.array([f.t, -g.t]).T, (V(0, -DM-o, 0)-Q(0, -DK-o, 0))[:2]); I_ = Q(vv[0], -DK-o, ze)
    M0, Ms, Mb = M(5.6, dm, r1), M(-o, o, ze), M(-o, -DM-o, ze)
    mk([Ms, C_, J, M0]); mk([M0, J, I_, Mb]); mk([Mb, Ms, M0]); mk([C_, E(us, o, ze), E(us, dk, r1), J]); mk([J, E(us, dk, r1), E(us, -DK-o, ze), I_])
    mk([E(us, o, ze-.03), E(LK+o, o, ze-.03), E(LK-5.9, dk, r2), E(us, dk, r2)]); mk([E(LK+o, o, ze-.03), E(LK+o, -DK-o, ze-.03), E(LK-5.9, dk, r2)]); mk([E(LK+o, -DK-o, ze-.03), E(us, -DK-o, ze-.03), E(us, dk, r2), E(LK-5.9, dk, r2)]); st = Frame(k, Q(us, -DK-o, 0)[:2], f.n, Z)
    st.face('metal', Polygon([(0, ze-.05), (DK/2+o, r2-.03), (DK+2*o, ze-.05), (DK+2*o, ze+.06), (DK/2+o, r1+.05), (0, ze+.06)]), .02, '#a7b3ba')
    mk([E(28.0, -DK-o, ze-.04), E(35.5, -DK-o, ze-.04), E(35.5, -DK-o-1.35, ze-.75), E(28.0, -DK-o-1.35, ze-.75)])
    for a_, b_ in ((Ms, M0), (Mb, M0), (M0, J), (C_, J), (J, E(us, dk, r1)), (E(us, dk, r2), E(LK-5.9, dk, r2)), (E(LK+o, o, ze), E(LK-5.9, dk, r2)), (E(LK+o, -DK-o, ze), E(LK-5.9, dk, r2))): ridge(k, a_, b_, '#7f8c95', .045)
    for h, a0, a1 in ((f, cc[0], LK+o), (g, -o, cc[1]), (n, -o, DK+o), (w, -o, DM+o)): h.box('zinc', a0, a1, ze-.2, ze+.02, o-.03, o+.02, '#7f8c93', step=3); h.box('boards', a0, a1, ze-.12, ze-.08, 0, o, '#b9b5ab', step=3)
    for h, a0, a1 in ((f, .6, LK-.6), (g, .6, LM-.6)): s_ = .62; [h.tube('iron', [(x, ze+.55+dy, -.35-dy*.2) for x in np.linspace(a0, a1, int((a1-a0)/3)+1)], .018, '#59636a', 4) for dy in (0, .12)]; [h.tube('iron', [(x, ze+.38, -.35), (x, ze+.68, -.38)], .02, '#59636a', 4) for x in np.arange(a0, a1, 1.2)]   # снегозадержатели
    for p, y0, y1, s_ in ((Q(31.65, -5.0, 0), 6.0, 8.35, .36), (Q(12.9, -14.9, 0), 4.5, 7.6, .4), (V(5.2, -6.3, 0), 6.6, 8.3, .22)): h = Frame(k, p[:2], f.t, Z); h.box('zinc', -s_, s_, y0, y1, -s_, s_, '#a3b0b6', back=True); [h.box('zinc', -s_-.06, s_+.06, y1+.02+i*.1, y1+.06+i*.1, -s_-.06, s_+.06, '#7f8d95', back=True) for i in range(2)]; [h.quad('metal', *q_, '#8f9ca4') for q_ in [[(a*(s_+.12), y1+.22, b*(s_+.12)) for a, b in e_]+[(0, y1+.5, 0), (0, y1+.5, 0)] for e_ in (((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)))]]


def pillar(k, p, t, Z, w, h, top):
    """Кирпичный столб ограды: песочный, с филёнкой, розовый цоколь, зелёный шатёр с подзором."""
    for i in range(4):
        a = i*math.pi/2; d = t*math.cos(a)+np.array([t[1], -t[0]])*math.sin(a); g = Frame(k, p, d, Z).sub(dz=w/2); g.box('plaster', -w/2, w/2, -.4, h, -.02, 0, '#e5d5ae'); g.box('plaster', -w/2-.05, w/2+.05, -.4, .16, -.02, .05, '#cba08e'); q = box(-w*.24, h*.24, w*.24, h*.88); g.edges('plaster', q, -.0, .012, '#cfae90', inward=True); g.face('plaster', q, .013, '#dcb996'); g.box('plaster', -w/2-.04, w/2+.04, h-.1, h, -.02, .04, '#eadcb8')
        e = w/2+.1; f = Frame(k, p, d, Z); scallop(f.sub(dz=e), -e, e, h+.06, .11, 0, '#1d5a49', .1); f.quad('metal', (-e, h+.05, e), (e, h+.05, e), (0, top, 0), (0, top, 0), '#1f6350')


def ironwork(g, x0, x1, y0, y1, arc=0., col='#1d1b1b'):
    """Кованая секция: два прогона, пики, завитки поверху; arc: подъём дуги к x1."""
    l = x1-x0; yy = lambda x: y1+arc*math.sin((x-x0)/l*math.pi/2) if arc else y1; n = max(2, int(l/.14))
    for y in (y0+.05, y0+(y1-y0)*.45): g.tube('iron', [(x0, y, 0), (x1, y, 0)], .016, col, 5)
    g.tube('iron', [(x, yy(x)-.12, 0) for x in np.linspace(x0, x1, 9 if arc else 2)], .018, col, 5)
    for i in range(n+1): x = x0+l*i/n; g.tube('iron', [(x, y0, 0), (x, yy(x), 0)], .009, col, 4)
    for i in range(max(1, int(l/.55))): c = x0+(i+.5)*l/max(1, int(l/.55)); g.tube('iron', [(c+.17*math.cos(a), y0+(y1-y0)*.68+.13*math.sin(a), .012) for a in np.linspace(0, 2*math.pi, 11)], .012, col, 4)


def lattice17(g, x0, x1, y0, y1, col='#6b4030', st=.16):
    """Решётка из реек крест-накрест в раме."""
    b_ = box(x0, y0, x1, y1); L = [shapely.LineString([(x0+u, y0), (x0+u+(y1-y0)*s, y1)]) for s in (1, -1) for u in np.arange(-(y1-y0) if s > 0 else 0, (x1-x0)+(0 if s > 0 else (y1-y0)), st)]; q = unary_union([l.buffer(.018, cap_style=2) for l in L]).intersection(b_).union(b_.difference(b_.buffer(-.05, join_style=2)))
    for s in (1, -1): (g if s > 0 else Frame(g.k, g.o+g.t*0, -g.t, g.base).sub(dz=-g.oz)).face('boardp', q if s > 0 else affinity.scale(q, -1, 1, origin=(0, 0)), .012, col)


def table(k, p, t, Z, l=1.6):
    """Стол с двумя лавками из тёмных досок."""
    g = Frame(k, p, t, Z); C_ = '#6a4a34'; g.box('boardp', -l/2, l/2, .7, .76, -.35, .35, C_, back=True)
    for s in (-1, 1): g.box('boardp', -l/2, l/2, .4, .45, s*.68-.14, s*.68+.14, C_, back=True); [g.box('boardp', x-.05, x+.05, 0, .72, s*.3-.05, s*.3+.05, C_, back=True) for x in (-l*.38, l*.38)]; [g.box('boardp', x-.04, x+.04, 0, .41, s*.68-.1, s*.68+.1, C_, back=True) for x in (-l*.38, l*.38)]


def b17(k):
    """Красноармейская 17, «Летнее кафе» во дворе между домами 15 и 78: длинный навес под зелёной крышей, закрытая веранда напротив, ограда с воротами, клумба с шарами-фонарями.
    Места по спутнику z=21, высоты по панорамам 46.299738,60.762220 (азимуты 330 и 350) и 46.299984,60.762316. Под деревьями середина навеса не видна, она по шагу."""
    Z = ZB['b17']; GR, WT, BW = '#1f7a5c', '#e9e9e4', '#6b4030'; ld = np.array([math.sin(math.radians(52.05)), math.cos(math.radians(52.05))]); M0 = np.array([-186.68, 240.58]); T = lambda s_: M0-ld*s_
    # ограда вдоль улицы: s от угла дома 78
    sA, sB, sC, sD, sE, sF, sG, sH = PS17; F_ = lambda a, b, z=Z: Frame(k, np.array(a, float), np.array(b, float)-np.array(a, float), z)
    for s_, w, h, top in ((sA, .8, 1.4, 1.88), (sB, .8, 1.45, 1.92), (sC, .92, 2.1, 2.68), (sD, .92, 2.15, 2.76), (sE, .74, 1.45, 1.92), (sF, .74, 1.45, 1.92), (sG, .74, 1.45, 1.92), (sH, .74, 1.45, 1.92)): pillar(k, T(s_), ld, Z, w, h, top)
    P = lambda s0, s1: Frame(k, T(s0), ld, Z)                                                     # слева направо с улицы
    for a, b, wa, wb in ((sB, sC, .4, .46), (sD, sE, .46, .37), (sE, sF, .37, .37), (sF, sG, .37, .37), (sG, sH, .37, .37)):
        g = P(a, b); l = a-b; g.box('plaster', wa, l-wb, -.4, .26, -.15, .15, '#cfa795', back=True); ironwork(g, wa, l-wb, .26, 1.32)
    inn = np.array([-ld[1], ld[0]])                                                               # внутрь двора
    for s_, w, l, dr in ((sA, .4, 2.0, .25), (sB, -.4, 2.0, -.15)): p = T(s_)+ld*w; ironwork(F_(p, p+inn+ld*dr*.6), 0, l, .12, 1.45, .5)
    p = T(sC)+ld*.46; g = F_(p, p+inn+ld*.12); lattice17(g, .05, 1.7, .15, 1.95); ironwork(g, 0, 1.75, .08, 1.5, .4); p = T(sD)-ld*.46; g = F_(p, p+inn*.9-ld*.75); lattice17(g, .05, 1.9, .15, 1.85); ironwork(g, 0, 1.95, .08, 1.5, .4)
    # вывески у ворот: меню на столбе, короб «КАФЕ» на кронштейне
    g = Frame(k, T(sD), ld, Z).sub(dz=.47); g.box('sign', -.2, .2, .62, 1.72, 0, .03, '#5a3226'); [g.text('sign', c_, 0, y, h_, .035, '#e8ddd0', maxw=.34) for c_, y, h_ in (('Летнее', 1.3, .1), ('КАФЕ', 1.14, .12), ('12.00', .95, .08), ('до', .84, .05), ('2.00', .7, .08))]; g.prism('sign', ellipse(0, 1.54, .11, .11), .03, .036, '#d9cbbb')
    q = T(sD)+ld*1.7+inn*1.5; k_ = Frame(k, q, ld, Z)
    for s_ in (1, -1): h = Frame(k, q, ld*s_, Z).sub(dz=.07); h.box('sign', -.75, .75, 2.55, 3.25, -.07, 0, '#ecebe6'); h.box('sign', -.75, .75, 2.55, 2.6, 0, .005, '#2a2624'); h.text('sign', 'Летнее', -.1, 2.98, .16, .005, '#3a3330', maxw=1.0); h.text('sign', 'КАФЕ', .0, 2.68, .22, .005, '#2a2624', maxw=1.2)
    k_.tube('iron', [(-.8, 0, 0), (-.8, 3.35, 0), (.95, 3.35, 0)], .03, '#2b2a2a', 6)
    # клумба с белёным бордюром и четырьмя фонарями
    bed = [(-212.7, 238.5), (-213.8, 236.5), (-213.0, 234.6), (-206.5, 225.9), (-205.0, 226.6), (-203.4, 227.9), (-211.0, 238.3)]; pl = Polygon(bed); rim = pl.buffer(.08).difference(pl.buffer(-.09)); f0 = Frame(k, (0, 0), (1, 0), Z)
    for p, q in zip(bed, bed[1:]+bed[:1]): g = F_(p, q); l = float(np.hypot(*(np.array(q)-p))); g.box('concrete', 0, l, -.3, .22, -.09, .09, '#e6e3da', back=True)
    for p in ((-212.2, 236.9), (-210.2, 234.4), (-207.2, 231.0), (-204.6, 227.7)):
        g = Frame(k, p, ld, Z); g.lathe('iron', [(.09, -.2), (.09, .12), (.05, .2), (.038, .9), (.05, .95), (.032, 1.0), (.03, 2.85), (.06, 2.9), (.09, 2.95)], 0, 0, '#1f1e1e', 10); g.lathe('glassl', [(.02, 2.95), (.13, 2.98), (.2, 3.1), (.22, 3.2), (.19, 3.33), (.1, 3.41), (.01, 3.43)], 0, 0, '#e9e2cf', 14)
    for c, a_ in (((-208.5, 236.2), 0), ((-207.1, 234.1), 0)): g = Frame(k, c, np.array([.63, -.777]), Z); [g.box('boardp', -.85, .85, .42, .46, -.2+.14*i, -.09+.14*i, '#5a3a2a', back=True) for i in range(3)]; [g.box('boardp', -.85, .85, .58+.13*i, .68+.13*i, .24, .27, '#5a3a2a', back=True) for i in range(2)]; [g.tube('iron', [(x, 0, -.18), (x, .42, -.18), (x, .42, .24), (x, .85, .28)], .018, '#222020', 5) for x in (-.7, .7)]
    # закрытая веранда: белёный низ, плёнка в рамах, односкатная зелёная крыша
    a, b = np.array([-222.8, 248.0]), np.array([-214.5, 237.4]); f = F_(a, b); L = float(np.hypot(*(b-a))); D = 2.35; bk = Frame(k, b-f.n*D, -f.t, Z); en = Frame(k, b, -f.n, Z); e2 = Frame(k, a-f.n*D, f.n, Z); FL = '#c9bd94'
    for g, l, h0, h1 in ((f, L, 2.12, 2.12), (en, D, 2.12, 2.5), (e2, D, 2.5, 2.12)):
        g.wall('boards', box(0, -.3, l, .98), WT, step=1); [g.box('boards', 0, l, y-.01, y+.01, 0, .008, '#c4c4be') for y in np.arange(.15, .95, .2)]; top = Polygon([(0, .98), (l, .98), (l, h1), (0, h0)]); g.face('glassl', top, -.03, FL); n = max(2, int(round(l/1.35)))
        for i in range(n+1): x = l*i/n; h_ = h0+(h1-h0)*x/l; g.box('trim', x-.05, x+.05, .95, h_, -.05, .03, '#f1f1ed')
        g.box('trim', 0, l, .94, 1.02, -.05, .05, '#f1f1ed', step=2)
    bk.wall('boards', box(0, -.3, L, .9), WT, step=1); [bk.box('trim', x-.05, x+.05, .9, 2.5, -.05, .03, '#f1f1ed', back=True) for x in np.linspace(0, L, 8)]
    r = [f.o+f.t*(-.35)+f.n*.45, f.o+f.t*(L+.35)+f.n*.45, f.o+f.t*(L+.35)-f.n*(D+.35), f.o+f.t*(-.35)-f.n*(D+.35)]; y_ = (2.08, 2.08, 2.62, 2.62); both(k, [np.array([*p, Z+y]) for p, y in zip(r, y_)], GR, 'prof', '#3a3431', .1)
    for g, l, y0, y1 in ((Frame(k, r[0], f.t, Z), L+.7, 2.08, 2.08), (Frame(k, r[1], -f.n, Z), D+.8, 2.08, 2.62), (Frame(k, r[3], f.n, Z), D+.8, 2.62, 2.08)): g.prism('trim', Polygon([(0, y0-.12), (l, y1-.12), (l, y1), (0, y0)]), -.02, .02, WT if g.t@f.t > .9 else '#3b3633')
    # терраса за верандой: белая загородка со стёклами, столы
    a2 = np.array([-230.6, 258.9]); g = F_(a2, a); l = float(np.hypot(*(a-a2))); g.box('boards', 0, l, -.3, .5, -.04, .04, WT, back=True, step=2); g.face('glassl', box(0, .5, l, 1.15), 0, '#b9c7c6'); g.box('trim', 0, l, 1.12, 1.2, -.04, .04, '#f3f3ef', back=True); [g.box('trim', x-.04, x+.04, .45, 1.2, -.04, .05, '#f3f3ef', back=True) for x in np.linspace(0, l, 11)]
    tt = np.array([.777, .63]); [table(k, np.array([-216.1, 249.9])*(1-i/5)+np.array([-211.0, 242.7])*i/5, tt, Z, 1.5) for i in range(6)]; [table(k, np.array([-229.0, 259.2])*(1-i/5)+np.array([-222.6, 250.6])*i/5, tt, Z, 1.5) for i in range(5)]
    # навес кафе: щипцовая зелёная крыша, вдоль двора открытая веранда на белых столбах, за ней стена с бурыми решётками
    o = np.array([-223.7, 264.2]); t = np.array([16.4, -20.3]); LC = float(np.hypot(*t)); f = Frame(k, o, t, Z); W = 7.7; I = lambda x, d, y: np.array([*(f.o+f.t*x-f.n*d), Z+y]); LF = LC+8.6
    for x0, x1, W_, e0, rg, e1 in ((0, LC, W, 2.38, 3.62, 2.62), (LC, LF, 6.2, 2.25, 3.2, 2.4)):
        m = W_*.45; both(k, [I(x0-.3, -.4, e0), I(x1+.3, -.4, e0), I(x1+.3, m, rg), I(x0-.3, m, rg)], GR, 'prof', '#cfcbbf'); both(k, [I(x0-.3, m, rg), I(x1+.3, m, rg), I(x1+.3, W_+.3, e1), I(x0-.3, W_+.3, e1)], '#1b6f54', 'prof', '#cfcbbf'); ridge(k, I(x0-.3, m, rg+.02), I(x1+.3, m, rg+.02), '#175f48', .06)
        f.sub(dz=.4).box('trim', x0-.3, x1+.3, e0-.16, e0, -.02, .02, '#f0f0ec', step=3)
        for x, s_ in ((x0-.28, -1), (x1+.28, 1)): g = Frame(k, f.o+f.t*x-(f.n*W_ if s_ < 0 else 0), f.n if s_ < 0 else -f.n, Z); p = [(0, e1), (W_-m, rg), (W_, e0)] if s_ < 0 else [(0, e0), (m, rg), (W_, e1)]; g.face('boards', Polygon([(p[0][0], p[0][1]-.05), (p[2][0], p[2][1]-.05), (p[1][0], p[1][1]-.02)]), 0, '#e4e2da')
    DV = 2.7; n = int(LC/2.15)
    for i in range(n+1): x = LC*i/n; f.box('trim', x-.05, x+.05, -.2, 2.3, -.1, 0, '#f3f3ef', back=True)
    f.box('boards', 0, LC, -.4, .12, -DV, 0, '#8b7258', step=2); wl_ = f.sub(dz=-DV); ops = [box(x-.55, .95, x+.55, 2.0) for x in np.arange(12.5, LC-1, 3.1)]; wl_.wall('boards', box(0, 0, LC, 2.9), WT, ops, step=1.5); [window(wl_, (q.bounds[0]+q.bounds[2])/2, .95, 1.1, 1.05, 0, 2, (), frame='#f1f1ed', depth=.1, sill=None, reveal=WT, wallmat='boards', dark=2) for q in ops]
    for i in range(n):
        x0, x1 = LC*i/n+.06, LC*(i+1)/n-.06; g = f.sub(dz=-.05)
        if i in (0, 1, 2, 4): lattice17(g, x0, x1, .12, .95, '#d9d2c2', .14)
        elif i in (6, 7, 9): lattice17(f.sub(dz=-DV+.06), x0, x1, .15, 2.15, BW, .2); table(k, (I((x0+x1)/2, 1.3, 0))[:2], f.t, Z+.12, 1.3)
        elif i != 3: g.box('boards', x0, x1, .12, .8, -.03, .03, '#8a5a40', back=True); table(k, (I((x0+x1)/2, 1.3, 0))[:2], f.t, Z+.12, 1.3)
    # вход посередине: козырёк щипцом на фермах, щит с афишами
    x = LC*3.5/n; g = f.sub(dz=1.0); both(k, [I(x-1.1, -1.3, 2.55), I(x-1.1, .1, 2.6), I(x, .1, 3.0), I(x, -1.3, 2.95)], GR, 'prof', '#cfcbbf'); both(k, [I(x, -1.3, 2.95), I(x, .1, 3.0), I(x+1.1, .1, 2.6), I(x+1.1, -1.3, 2.55)], GR, 'prof', '#cfcbbf')
    for s_ in (-1, 1): [g.tube('iron', [(x+s_*.95+dx, 0, dz_), (x+s_*.95+dx, 2.55, dz_)], .018, '#c9cdce', 5) for dx in (0, .22) for dz_ in (0, .22)]; [g.tube('iron', [(x+s_*.95+(.22 if j % 2 else 0), .25*j, .22), (x+s_*.95+(0 if j % 2 else .22), .25*(j+1), .22)], .01, '#c9cdce', 4) for j in range(10)]
    g.box('sign', x+1.35, x+2.75, .5, 2.05, -.03, .03, '#eceae4', back=True); R = np.random.default_rng(3); [g.box('sign', x+1.42+.33*i, x+1.7+.33*i, .58+.36*j, .88+.36*j, .03, .036, ('#c9a27a', '#9fb0b8', '#d9c9a0', '#b87a62')[int(R.integers(4))]) for i in range(4) for j in range(4)]
    # торец к улице: вывеска «Летнее кафе», афиши по коньку; передняя часть закрытая, белая, с плёнкой в окнах
    g = f.sub(dz=.42); g.box('sign', LC-2.6, LC+.2, 2.35, 3.05, -.03, .03, '#5b3427', back=True); g.text('sign', 'Летнее', LC-1.5, 2.78, .17, .035, '#efe6d8', 'slav', maxw=1.2); g.text('sign', 'КАФЕ', LC-1.2, 2.45, .24, .035, '#efe6d8', maxw=1.5); g.prism('sign', ellipse(LC-.35, 2.86, .14, .14), .03, .036, '#d9cbbb')
    [g.box('sign', LC-.4+1.05*i, LC+.6+1.05*i, 2.42, 3.05, -.45, -.4, ('#d8c4ae', '#c98a70', '#e2dccf', '#b9a184', '#d9b7a0')[i]) for i in range(5)]
    g = f.sub(dx=LC); l = LF-LC; q = [box(.5+1.75*i, .95, 1.95+1.75*i, 1.95) for i in range(4)]; g.wall('boards', box(0, -.3, l, 2.35), WT, q, step=1); [(g.face('glassl', p, -.05, '#9aa39a'), g.edges('trim', p, -.06, .02, '#f3f3ef', inward=True)) for p in q]
    g = Frame(k, f.o+f.t*LF, -f.n, Z); q = [box(.6, .95, 2.4, 1.95), box(3.4, .95, 5.2, 1.95)]; g.wall('boards', box(0, -.3, 6.2, 2.35), WT, q, step=1); [(g.face('glassl', p, -.05, '#9aa39a'), g.edges('trim', p, -.06, .02, '#f3f3ef', inward=True)) for p in q]
    g = Frame(k, f.o+f.t*LF-f.n*6.2, -f.t, Z); g.wall('boards', box(0, -.3, LF-LC, 2.5), WT, step=2); g = Frame(k, f.o+f.t*LC-f.n*W, -f.t, Z); g.wall('boards', box(0, -.3, LC, 2.7), '#d9d7cf', step=2); g = Frame(k, f.o-f.n*W, f.n, Z); g.wall('boards', box(0, -.3, W, 2.7), WT, step=2)
    both(k, [I(9.0, W+.2, 2.6), I(LC, W+.2, 2.6), I(LC, W+1.5, 2.25), I(9.0, W+1.5, 2.25)], '#5fa3b0', 'metal', '#8fc0c6')
    # северо-восточный торец гостиницы, Красноармейская 15: железная лестница на два верхних этажа, дверь, окна, вывеска столбиком (46.299984,60.762316; bun, 2025)
    g, _, _ = wall_frame(k, (-210.3, 222.4), 323.05, 60.05); IR, YL, PV = '#6f757a', '#dcbc70', '#f0f0ee'
    def owin(x0, x1, y0, y1, door=False):                                                          # накладное окно или дверь: стена гостиницы сделана генератором
        b_, c = box(x0-.16, y0-(0 if door else .16), x1+.16, y1+.16), box(x0, y0, x1, y1); g.bevel('trim', b_.difference(c), 0, .05, .01, YL); g.face('trim', c, .012, PV); v = c.buffer(-.07, join_style=2); g.face('trim' if door else 'glassl', v, .016, '#dfe3e4' if door else '#7f8c94'); g.box('trim', x0-.05, x1+.05, y0-.06, y0, 0, .12, '#4a5254') if not door else None
        if not door: g.box('trim', (x0+x1)/2-.03, (x0+x1)/2+.03, y0, y1, .016, .03, PV)
    owin(7.02, 7.72, 4.4, 6.3, True); [owin(*q_) for q_ in ((9.72, 10.36, 5.33, 6.68), (13.15, 13.98, 6.8, 8.22), (13.15, 13.98, 3.7, 5.13), (11.2, 11.86, 2.27, 3.65))]
    g.box('sign', 2.02, 2.88, 6.92, 7.2, 0, .05, '#5a2226'); g.box('metal', 3.2, 3.95, 6.9, 7.4, .1, .42, '#dfe1de'); g.box('dark', 3.42, 3.86, 6.96, 7.34, .42, .43, '#4a4f52')
    [g.text('sign', c_, 1.5, 7.85-.31*i, .27, .06, '#a83236') for i, c_ in enumerate('ГОСТИНИЦА')]; g.tube('zinc', [(.2, 8.3, .1), (.2, .3, .1)], .06, '#a9b0b5', 7)
    def flight(xa, ya, xb, yb, z0=.25, z1=1.15):
        n_ = max(3, int(round(abs(ya-yb)/.2))); sx = 1 if xb > xa else -1
        for z in (z0, z1): g.tube('iron', [(xa, ya-.08, z), (xb, yb-.08, z)], .055, IR, 4)
        [g.box('iron', *sorted((xa+(xb-xa)*(i+.5)/n_-.11, xa+(xb-xa)*(i+.5)/n_+.11)), ya+(yb-ya)*(i+.5)/n_-.015, ya+(yb-ya)*(i+.5)/n_+.015, z0, z1, IR, back=True) for i in range(n_)]
        g.tube('iron', [(xa, ya+.95, z1), (xb, yb+.95, z1)], .02, IR, 5); [g.tube('iron', [(xa+(xb-xa)*t_, ya+(yb-ya)*t_, z1), (xa+(xb-xa)*t_, ya+(yb-ya)*t_+.95, z1)], .015, IR, 4) for t_ in (0, .5, 1)]
    def plat(x0, x1, y):
        g.box('iron', x0, x1, y-.14, y, .02, 1.2, IR, back=True); [g.tube('iron', [(x, y-.1, 1.1), (x, y-.75, .03)], .025, IR, 4) for x in (x0+.3, x1-.3)]; g.tube('iron', [(x0, y+.95, 1.17), (x1, y+.95, 1.17)], .02, IR, 5); g.tube('iron', [(x0, y+.5, 1.17), (x1, y+.5, 1.17)], .012, IR, 4); [g.tube('iron', [(x, y, 1.17), (x, y+.95, 1.17)], .018, IR, 4) for x in np.linspace(x0, x1, 4)]
    plat(6.2, 8.75, 7.82); plat(3.2, 4.75, 5.95); plat(5.7, 8.9, 4.34); flight(6.2, 7.82, 4.55, 5.95); flight(4.6, 5.95, 5.9, 4.34); flight(8.6, 4.34, 11.6, .1)



def swin(g, x0, x1, y0, y1, cs, fc='#e6e4dc', top=.29, mid=.5, sill=True, dark=None, case=.09):
    """Окно налоговой: цельная фрамуга сверху, две створки с перекладиной; наличник из узкой доски."""
    x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, 1, (top,), frame=fc, depth=.09, sill=None, reveal=fc, wallmat='trim', dark=dark); g.box('trim', x-.05, x+.05, y0, y1-h*top, -.09, -.015, fc); g.box('trim', x0, x1, y1-h*mid-.02, y1-h*mid+.02, -.09, -.025, fc)
    g.bevel('trim', box(x0-case, y0-case, x1+case, y1+case).difference(q), 0, .035, .01, cs); g.box('zinc', x0-case-.02, x1+case+.02, y0-case-.03, y0-case, 0, .07, cs) if sill else None; return q


def shut(g, x0, x1, y0, y1, col='#cbbdb1', hd='#bbaca0', st=.075):
    """Рольставня: полотно с рёбрами, направляющие и короб сверху."""
    n = int((y1-y0)/st); s = (y1-y0)/n
    for i in range(n): y = y0+i*s; g.quad('paint', (x0, y, .045), (x1, y, .045), (x1, y+s*.8, .03), (x0, y+s*.8, .03), col); g.quad('paint', (x0, y+s*.8, .03), (x1, y+s*.8, .03), (x1, y+s, .045), (x0, y+s, .045), '#8f8176')
    for x in (x0-.07, x1): g.box('paint', x, x+.07, y0-.03, y1, 0, .07, hd)
    g.box('paint', x0-.07, x1+.07, y0-.06, y0-.01, 0, .06, hd); g.bevel('paint', box(x0-.14, y1, x1+.14, y1+.17), 0, .17, .02, hd)


def b70(k):
    """Красная 70, налоговая: длинный двухэтажный дом под бежевым сайдингом, два выступа со щипцами к улице, вход между ними под синей вывеской, бирюзовая черепица, рольставни внизу.
    Решено по 46.298758,60.763534, 46.298961,60.763437 и 46.299164,60.763340 (2025) и спутнику z=21. Дальние окна юго-восточной стены (за липами) и задний торец по шагу."""
    Z = ZB['b70']; f, Q, S = wall_frame(k, (-250.73, 344.97), 315.13, Z); L, D, E, B = 10.7, 37.8, 6.66, .7; a, b = 3.78, 6.86; WL, TR, FC, RF, SF, W = '#c3bba9', '#b3ada0', '#c9c6bd', '#36877c', '#a39a86', 'boards'
    def skin(g, w, holes, e=(1, 1)):
        g.wall(W, box(0, .1, w, E+.05), WL, holes, step=.8); g.quad('metal', (0, .02, .1), (w, .02, .1), (w, .14, 0), (0, .14, 0), '#7f8483'); g.box('concrete', 0, w, -1.2, .06, -.05, .03, '#8d857a', step=2)
        for x, o in ((0, e[0]), (w, e[1])): g.box('trim', x-.07*(x > 0), x+.07*(x == 0), .1, E, 0, .035, TR) if o else None
    # улица: выступы, ниша со входом
    up, lo = (4.26, 5.78), (.8, 2.32); fw = lambda g, xs, y, fn: [fn(g, x0, x1, *y, TR) if fn is swin else fn(g, x0, x1, *y) for x0, x1 in xs]
    m = f.sub(dz=0); w1, w2 = f, f.sub(dx=b); skin(w1, a, fw(w1, ((.68, 1.5), (2.23, 3.06)), up, swin)); fw(w1, ((.58, 1.42), (2.18, 3.02)), lo, shut)
    skin(w2, L-b, fw(w2, ((7.6-b, 8.42-b), (9.18-b, 9.98-b)), up, swin)); fw(w2, ((7.47-b, 8.32-b), (9.08-b, 9.92-b)), (.72, 2.24), shut)
    for u, d_ in ((a, 'r'), (b, 'l')): g = S(u, 0 if d_ == 'r' else -B, d_); skin(g, B, [])
    n = f.sub(dx=a, dz=-B); wn = b-a; q = window(n, 5.3-a, 4.2, 1.9, 1.5, 0, 3, (.33,), frame='#e6e4dc', depth=.09, sill=None, reveal='#e6e4dc', wallmat='trim', dark=1); n.box('trim', 4.35-a, 6.25-a, 4.82, 4.86, -.09, -.025, '#e6e4dc'); n.bevel('trim', q.buffer(.09, join_style=2).difference(q), 0, .035, .01, TR); n.box('trim', 5.0-a, 5.6-a, 5.12, 5.2, -.02, .0, '#e6e4dc'); skin(n, wn, [q], (0, 0))
    shut(n, 4.32-a, 5.86-a, .16, 2.36, '#c3c8cd', '#a9a49c', .06); n.box('sign', 6.12-a, 6.7-a, .95, 2.45, 0, .05, '#1c5fab', back=True)
    for y, h_ in ((2.2, .12), (1.95, .05), (1.85, .05), (1.45, .05), (1.3, .04), (1.15, .04)): n.box('sign', 6.2-a, 6.62-a, y, y+h_, .05, .054, '#c8d8ea')
    n.box('sign', 3.92-a, 4.2-a, 1.75, 2.2, 0, .03, '#4d3a22', back=True)
    # вывеска, козырёк на два ската, водостоки, ступени
    g = f.sub(dz=.86); c = 5.33; g.box('sign', 3.8, 6.84, 2.72, 3.38, -.16, 0, '#1a64b8', back=True); g.box('sign', 3.8, 6.84, 2.72, 2.86, 0, .004, '#1553a0'); g.text('sign', 'Федеральная налоговая служба', c, 3.02, .2, .012, '#7b5a48', maxw=2.3)
    for e_, u in ((-1, 3.7), (1, 6.95)): both(k, [Q(u, .7, 2.74), Q(c, .7, 3.34), Q(c, -B, 3.34), Q(u, -B, 2.74)], RF, 'tile', '#5b5a52'); f.box('zinc', u-.05, u+.05, 2.66, 2.74, -.1, .75, '#6d7471')
    f.box('trim', 3.75, 6.9, 2.66, 2.72, -B, .7, '#5b5a52')
    for u, s_ in ((3.66, -1), (6.98, 1)): f.lathe('zinc', [(.06, 0), (.13, .16), (.13, .22)], u, .55, '#8d979c', 10, y=2.5); f.tube('zinc', [(u, 2.55, .55), (u, 2.35, .5), (u, 2.1, .14), (u, .55, .14), (u, .4, .2), (u-.12, .25, .5)], .055, '#8d979c')
    f.box('concrete', 3.35, 7.0, -.5, .1, -B, .6, '#8f887c', step=1); f.box('concrete', 3.1, 6.95, -.5, -.06, .6, 1.0, '#857e73', step=1); n.box('cloth', .55, 1.95, .1, .115, .05, .55, '#2b2b2c')
    # табличка дома, круглая вывеска поперёк фасада, фонарь на углу
    f.box('sign', 10.22, 10.6, 1.8, 2.2, 0, .03, '#e3e6ee'); f.text('sign', '70', 10.41, 1.89, .22, .034, '#2a3580', maxw=.32); f.box('sign', 10.36, 10.46, 2.34, 2.44, .0, .03, '#dfe2e6'); f.box('sign', 10.4, 10.62, 2.75, 3.32, .02, .2, '#2063b0', back=True)
    for d_, dx in (('l', 10.44), ('r', 10.62)):
        g = S(dx, 0 if d_ == 'r' else 1.0, d_); x = .62 if d_ == 'r' else 1.0-.62; x = -.62 if d_ == 'r' else x; g.prism('metal', ellipse(x, 3.05, .42, .42), -.18, 0, '#aab0b4'); g.face('sign', ellipse(x, 3.05, .38, .38), .006, '#c9ced4'); g.face('sign', ellipse(x, 3.05, .31, .31).difference(ellipse(x, 3.05, .29, .29)), .01, '#7f93b8'); g.face('sign', unary_union([ellipse(x, 3.05, .07, .16), Polygon([(x-.17, 3.17), (x, 3.0), (x+.17, 3.17), (x+.12, 2.95), (x, 2.9), (x-.12, 2.95)]), box(x-.05, 3.19, x+.05, 3.27)]), .012, '#75787c')
    def lamp_(p, t_): h = Frame(k, p, t_, Z); h.box('zinc', -.06, .06, 4.2, 4.36, 0, .08, '#c9ccca'); h.tube('zinc', [(0, 4.28, .06), (0, 4.5, .3)], .03, '#c9ccca', 6); h.lathe('zinc', [(.02, 0), (.1, .06), (.12, .22), (.05, .34)], 0, .42, '#d3d6d4', 10, y=4.46)
    lamp_(Q(0, -.4, 0)[:2], S(0, 0, 'l').t); lamp_(Q(L, -.75, 0)[:2], S(L, 0, 'r').t)
    # бок к проезду
    r = S(L, 0, 'r'); ru = ((1.3, 2.1), (7.95, 8.8), (11.95, 12.75), (13.65, 14.45), (15.35, 16.2), (18.2, 19.05), (21.0, 21.85), (22.7, 23.5), (27.9, 28.7), (32.0, 32.85), (35.2, 36.0))
    rl = ((1.0, 1.85), (11.95, 12.8), (14.2, 15.05), (17.5, 18.35), (20.4, 21.2), (28.0, 28.8), (32.0, 32.8), (35.2, 36.0)); dr = box(23.4, .15, 24.4, 2.3)
    skin(r, D, fw(r, ru, (4.16, 5.66), swin)+[dr]); fw(r, rl, (.55, 2.05), shut); r.face('boardp', dr, -.06, '#8a7f72'); r.edges('trim', dr, -.06, .03, TR, inward=True)
    for x, y, w in ((2.85, 3.42, .9), (2.9, 1.98, .92), (15.9, 3.3, .9), (18.9, 3.15, .85), (17.0, 2.35, .85), (17.0, 1.6, .85)): ac(r, x, y, w, .62, .16, '#d9d6cc'); r.box('boards', x-.6, x+.5, y-.12, y-.05, 0, .42, '#9b907c')
    for x in (3.05, 6.95, 10.6): r.box('trim', x-.03, x+.03, .1, E, 0, .02, WL)
    r.box('trim', 2.45, 2.6, 4.05, E, 0, .09, TR); r.box('trim', 26.0, 26.16, .2, E, 0, .1, TR)
    both(k, [Q(L+1.05, -22.7, 2.3), Q(L+1.05, -25.0, 2.3), Q(L, -25.0, 2.75), Q(L, -22.7, 2.75)], RF, 'tile', '#5b5a52'); [r.tube('iron', [(x, 2.3, .95), (x, 2.28, .5), (x, 1.75, .03)], .015, '#2b2b2b', 5) for x in (22.8, 24.9)]
    # бок к дому 72 (рамка идёт от заднего угла к улице), задний торец
    l = S(0, -D, 'l'); lx = (1.35, 3.0, 5.65, 8.0, 10.3, 12.6, 14.6, 16.4, 19.0, 21.4, 24.0, 26.6, 29.2, 31.8, 35.0); I = lambda xs, w=.86: [(D-x-w, D-x) for x in xs]
    skin(l, D, fw(l, I(lx), (4.3, 5.86), swin)+fw(l, I((1.35,)), (.85, 2.35), swin)); fw(l, I((3.15, 5.65, 8.0, 10.3, 12.6, 16.4, 19.0, 21.4, 24.0, 26.6, 29.2, 31.8, 35.0)), (.8, 2.32), shut); l.bevel('trim', box(D-2.35, 2.42, D-1.2, 2.54), 0, .1, .02, TR)
    for x, y in ((5.1, 3.45), (5.0, 1.95), (17.6, 3.35)): ac(l, D-x, y, .88, .62, .16, '#d9d6cc'); l.box('boards', D-x-.55, D-x+.55, y-.12, y-.05, 0, .42, '#9b907c')
    l.box('trim', D-4.95, D-4.8, .2, E, 0, .1, TR); l.box('trim', D-3.94, D-3.88, .1, E, 0, .02, WL); l.box('trim', D-1.6, D-1.57, 2.6, 6.6, 0, .015, '#8f897d')
    bk = S(L, -D, 'b'); skin(bk, L, fw(bk, ((1.6, 2.45), (4.0, 4.85), (6.0, 6.85), (8.3, 9.15)), (4.3, 5.8), swin)); fw(bk, ((1.6, 2.45), (4.0, 4.85), (8.3, 9.15)), (.8, 2.3), shut)
    # крыша: общая вальма, у щипцов выступов наружный скат общий с ней
    s, o, of, ze = .415, .7, .57, 7.02; hg = 2.66; zg, zm = ze+s*hg, ze+s*(L/2+o); xm = L/2; dg, dm = of-hg, of-(xm+o); rr = -D-o; P = lambda *v: both(k, [Q(*p) for p in v], RF, 'tile', SF)
    for e_, x in ((1, lambda u: u), (-1, lambda u: L-u)):
        P((x(-o), of, ze), (x(hg-o), of, zg), (x(hg-o), dg, zg)); P((x(-o), of, ze), (x(hg-o), dg, zg), (x(xm), dm, zm)); P((x(-o), of, ze), (x(xm), dm, zm), (x(xm), rr+xm+o, zm), (x(-o), rr, ze))
        P((x(hg-o), of, zg), (x(2*hg-o), of, ze), (x(hg-o), dg, zg)); P((x(2*hg-o), of, ze), (x(xm), of, ze), (x(xm), dm, zm), (x(hg-o), dg, zg)); ridge(k, Q(x(hg-o), of, zg), Q(x(hg-o), dg, zg), '#2f7269', .07); ridge(k, Q(x(-o), rr, ze), Q(xm, rr+xm+o, zm), '#2f7269', .07); ridge(k, Q(x(hg-o), dg, zg), Q(xm, dm, zm), '#2f7269', .05)
        g = f.sub(dz=0); u0, u1, um = sorted((x(-o), x(2*hg-o)))+[x(hg-o)]; g.wall(W, Polygon([(u0+.75, ze+.02), (u1-.75, ze+.02), (um, zg-.38)]), WL, step=.8); f.quad('tile', (u0, ze-.02, of), (u1, ze-.02, of), (u1-.5, ze+.22, 0), (u0+.5, ze+.22, 0), '#2f6f66')      # щипец и узкий скат под ним
        for v in (-1, 1): f.prism('trim', Polygon([(um+v*(hg+.04), ze-.0), (um, zg+.04), (um, zg-.16), (um+v*(hg+.04), ze-.2)]).buffer(0), of-.04, of+.02, FC)
        f.box('trim', u0, u1, E, ze-.04, of-.04, of, FC, step=2); f.box('boards', u0, u1, E-.02, E+.03, 0, of, SF, step=2)
    P((-o, rr, ze), (L+o, rr, ze), (xm, rr+xm+o, zm)); ridge(k, Q(xm, dm, zm), Q(xm, rr+xm+o, zm), '#2f7269', .08); f.box('trim', 2*hg-o, L+o-2*hg, E+.05, ze-.02, of-.05, of-.02, FC); f.box('boards', 2*hg-o-.1, L+o-2*hg+.1, E-.02, E+.03, -B, of, SF)
    for g, w in ((S(L+o, of, 'r'), of-rr), (S(-o, rr, 'l'), of-rr), (S(L+o, rr, 'b'), L+2*o)): g.box('trim', 0, w, E, ze-.02, -.04, 0, FC, step=3); g.box('boards', 0, w, E-.02, E+.03, -o, 0, SF, step=3)
    # слуховые окна: одно к улице, по одному на боковых скатах и сзади; трубы и жестяные кожухи
    def dorm(g, yb, w, h, back, col=WL):
        ov = .3; zt = yb+h; g.wall(W, Polygon([(-w, yb-.6), (w, yb-.6), (w, zt), (0, zt+w*.62), (-w, zt)]), col, step=.8); [Frame(k, g.W([(v*w, 0, 0)])[0][:2] if v > 0 else g.W([(v*w, 0, -back)])[0][:2], -g.n if v > 0 else g.n, Z).wall(W, box(0, yb-.6, back, zt), col, step=1) for v in (-1, 1)]
        I_ = lambda x, y, z: g.W([(x, y, z)])[0]
        for v in (-1, 1): both(k, [I_(v*(w+ov), zt-ov*.62, .35), I_(0, zt+w*.62, .35), I_(0, zt+w*.62, -back-.6), I_(v*(w+ov), zt-ov*.62, -back+.4)], RF, 'tile', SF); g.prism('trim', Polygon([(v*(w+ov), zt-ov*.62+.03), (0, zt+w*.62+.03), (0, zt+w*.62-.13), (v*(w+ov), zt-ov*.62-.13)]).buffer(0), .32, .37, FC)
    g = Frame(k, Q(5.45, -1.3, 0)[:2], f.t, Z); dorm(g, 7.85, .82, .75, 3.0); g.box('boards', -.5, .5, 7.9, 8.4, 0, .02, '#9a6a3e'); g.box('metal', -1.15, -.7, 7.75, 8.35, .1, .5, '#7e868c', back=True)
    for (u, d_, dr_) in ((L-.35, -17.0, 'r'), (.35, -17.4, 'l'), (xm+.6, -D+.9, 'b')): p = Q(u, d_, 0)[:2]; g = Frame(k, p, S(0, 0, dr_).t, Z); dorm(g, 7.5, .62, .5, 1.6); g.box('boardp', -.35, .35, 7.55, 7.95, 0, .02, '#6f665a')
    for u, d_, h_ in ((4.4, -32.2, 10.0), (4.0, -36.0, 8.9), (3.3, -20.5, 9.4)): g = Frame(k, Q(u, d_, 0)[:2], f.t, Z); g.box('zinc', -.3, .3, 8.0, h_, -.3, .3, '#c9ced0', back=True); g.box('zinc', -.4, .4, h_, h_+.08, -.4, .4, '#8d9599', back=True)
    for w_, x0, x1 in ((S(L+o, of, 'r'), 9.0, 36.0),): [w_.tube('zinc', [(x0, ze+.35+.1*i, -.55), (x1, ze+.35+.1*i, -.55)], .02, '#aab2b5', 5) for i in range(2)]


def pwin(g, x0, x1, y0, y1, cs, fc='#eceeec', cw=.12, bar=None, dark=None, split=.5, top=None):
    """Пластиковое окно в две створки в старом дощатом наличнике. bar: у какой створки перекладина (0 левая, 1 правая); top: доля фрамуги."""
    x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, 1 if top else 2, (top,) if top else (), frame=fc, depth=.07, sill=None, reveal=fc, wallmat='trim', dark=dark, colw=None if top else (split, 1-split)); m = x0+w*split
    if top: g.box('trim', x-.025, x+.025, y0, y1-h*top, -.07, -.02, fc); g.box('trim', x0, x1, y0+h*.33, y0+h*.33+.04, -.07, -.025, fc) if bar == 1 else None
    elif bar is not None: a, b = (x0, m) if bar == 0 else (m, x1); g.box('trim', a, b, y0+h*.48, y0+h*.48+.05, -.07, -.015, fc)
    g.bevel('trim', box(x0-cw, y0-cw, x1+cw, y1+cw).difference(q), 0, .04, .01, cs); g.box('zinc', x0-.03, x1+.03, y0-.05, y0, 0, .08, '#d9dcdc'); return q


def dish(k, p, n, z, r, col='#d3d5d3', arm=.35):
    """Спутниковая тарелка: p точка на стене, n направление зеркала (в плане), z высота центра."""
    n = np.array(n, float); n /= np.hypot(*n); c = np.array(p, float)+n*arm; g = Frame(k, c, np.array([-n[1], n[0]]), 0); g.base = 0
    rs = np.linspace(0, r, 5); a = np.linspace(0, 2*math.pi, 21)
    for r0, r1 in zip(rs, rs[1:]):
        for a0, a1 in zip(a, a[1:]):
            v = lambda q, b: (q*math.cos(b), z+q*math.sin(b), .16*(q/r)**2*r)
            for s_ in (1, -1): p_ = [v(r0, a0), v(r1, a0), v(r1, a1), v(r0, a1)]; p_ = p_ if r0 > 0 else p_; g.quad('metal', *(p_ if s_ > 0 else p_[::-1]), col)
    g.tube('zinc', [(0, z-r, .1), (0, z-r*.75, r*.9), (0, z-.02, r*1.0)], .012, '#6c7072', 5); g.tube('zinc', [(0, z, -.02), (0, z-.15, -arm)], .025, '#6c7072', 5)


def stack(k, p, t, w, d, z0, z1, col='#d9d8d3'):
    """Белёная труба с жестяным колпаком на ножках."""
    h = Frame(k, p, t, 0); h.box('plaster', -w/2, w/2, z0, z1, -d/2, d/2, col, back=True); h.box('plaster', -w/2-.03, w/2+.03, z1-.55, z1-.5, -d/2-.03, d/2+.03, col, back=True)
    for a in (-1, 1):
        for b in (-1, 1): h.box('iron', a*(w/2-.05)-.012, a*(w/2-.05)+.012, z1, z1+.24, b*(d/2-.05)-.012, b*(d/2-.05)+.012, '#33363a', back=True)
        h.quad('metal', *(((a*(w/2+.14), z1+.22, d/2+.14), (a*(w/2+.14), z1+.22, -d/2-.14), (0, z1+.36, -d/2-.14), (0, z1+.36, d/2+.14))[::a]), '#565d62'); h.quad('metal', *(((a*(w/2+.14), z1+.215, d/2+.14), (a*(w/2+.14), z1+.215, -d/2-.14), (0, z1+.355, -d/2-.14), (0, z1+.355, d/2+.14))[::-a]), '#3f454a')


def b73(k):
    """Красная 73: двухэтажный дом под узкой доской, лицо выцвело до серо-бурого, бока розовые; вальмовая железная крыша, два входа под навесами с северо-западного бока.
    Решено по 46.299557,60.763154, 46.299366,60.763244 и 46.299776,60.763047 (2025) и спутнику z=21. Дальняя часть бока к дому 75 за берёзой и задний торец не видны: там стена без окон."""
    Z = ZB['b73']; f, Q, S = wall_frame(k, (-209.31, 334.05), 133.74, Z); L, D, E, W = 15.53, 26.4, 5.98, 'boards'; BR, RD, PK, OR, CS, FS, SF, RF = '#766a61', '#7f6051', '#a98579', '#b0764e', '#a39a8c', '#7f8b92', '#bdb9ae', '#aab6bc'
    def base(g, w, c): g.box('trim', 0, w, -.18, .02, 0, .02, OR if c else '#8c776d', step=2); g.quad('metal', (-.05, -.32, .32), (w+.05, -.32, .32), (w+.05, -.18, .02), (-.05, -.18, .02), '#a7adae'); g.box('concrete', 0, w, -1.4, -.33, -.05, .14, '#8e877d', step=2)
    def cor(g, w): [g.box('trim', x, x+.13, -.18, E, 0, .03, '#87786e') for x in (0, w-.13)]
    WX = ((1.28, 2.41, None), (3.17, 4.32, None), (5.33, 6.47, 0), (7.31, 8.44, 1), (10.1, 11.22, 0), (12.93, 14.04, None)); SX = ((1.27, 2.4, 0), (3.15, 4.33, None), (5.34, 6.5, None), (7.32, 8.46, None), (10.11, 11.23, None), (12.93, 14.09, None))
    q = [pwin(f, a, b, 3.92, 5.4, CS, bar=c) for a, b, c in WX]+[pwin(f, a, b, .85, 2.33, CS, bar=c) for a, b, c in SX]
    lo, hi = box(0, -.18, L, 3.35), box(0, 3.35, L, E+.05); f.wall(W, lo, BR, [x for x in q if x.bounds[1] < 3], step=.7); f.wall(W, hi, RD, [x for x in q if x.bounds[1] > 3], step=.7); base(f, L, 1); cor(f, L)
    f.box('sign', .33, .67, 1.62, 1.98, 0, .02, '#cbb48a'); f.text('sign', '73', .5, 1.7, .17, .024, '#8b6f4d'); f.box('sign', .2, .36, 1.02, 1.24, 0, .02, '#d9b93a'); f.box('trim', 2.72, 2.92, 4.42, 4.66, 0, .16, '#3b3532'); f.tube('zinc', [(11.95, 1.1, .015), (11.92, 3.9, .015)], .01, '#8d8578', 4)
    # бок к проезду (северо-запад): рамка идёт от заднего угла к улице, s от улицы
    l = S(0, -D, 'l'); I = lambda s, w: (D-s-w/2, D-s+w/2); OF = '#5a3f36'
    up = ((4.35, .95, 1), (6.0, .95, 1), (7.95, .95, 1), (10.0, .9, 0), (13.0, .9, 0), (15.9, .85, 0), (17.9, .85, 0), (20.1, .85, 0), (22.9, .8, 2), (24.8, .8, 2)); dn = ((4.3, .95, 1), (5.95, .95, 1), (7.85, .95, 1), (13.0, .9, 2), (15.9, .85, 2), (17.9, .85, 2), (22.9, .8, 2), (24.8, .8, 2)); FC = ('#5a3f36', '#eceeec', '#cfccc4')
    q = [pwin(l, *I(s, w), 3.9, 5.32, CS, FC[c], bar=0 if c != 0 else None) for s, w, c in up]+[pwin(l, *I(s, w), .86, 2.3, CS, FC[c]) for s, w, c in dn]; dr = [box(D-s-.5, .05, D-s+.5, 2.1) for s in (10.0, 19.5)]
    l.wall(W, box(0, 0, D, E+.05), PK, q+dr, step=.8); base(l, D, 0); cor(l, D)
    for d_ in dr:
        x = (d_.bounds[0]+d_.bounds[2])/2; l.face('trim', d_, -.08, '#3f322d'); l.edges('trim', d_, -.08, .03, CS, inward=True); l.box('trim', x-.5, x+.5, 2.1, 2.42, 0, .02, '#7f9094'); l.quad('metal', (x-1.0, 1.95, 1.95), (x+1.0, 1.95, 1.95), (x+1.0, 2.38, .02), (x-1.0, 2.38, .02), '#6d757a'); l.quad('metal', (x+1.0, 1.93, 1.95), (x-1.0, 1.93, 1.95), (x-1.0, 2.36, .02), (x+1.0, 2.36, .02), '#4a4f53')
        for e in (-.92, .92): l.box('trim', x+e-.05, x+e+.05, -.3, 1.95, 1.78, 1.88, '#8f867a', back=True); l.tube('iron', [(x+e, 1.95, 1.8), (x+e, 1.25, .03)], .02, '#4b4743', 5)
        l.box('boards', x-.75, x+.75, -.6, 0, 0, 1.3, '#8b8378'); l.box('boards', x-.75, x+.75, -.6, -.2, 1.3, 1.6, '#8b8378'); l.box('trim', x-1.0, x-.72, 0, .95, .1, 1.3, '#5b3530', back=True)
    l.tube('zinc', [(D-3.3, .3, .02), (D-3.3, 2.62, .02), (D-6.8, 2.62, .02), (D-6.8, 5.6, .02)], .012, '#9b8478', 4); l.box('zinc', D-2.05, D-1.85, 4.75, 5.15, 0, .15, '#8d8f88')
    # бок к дому 75, задний торец
    r = S(L, 0, 'r'); q = [pwin(r, s-.6, s+.6, 4.02, 5.48, CS, bar=(1, 0, 0, 0, None, None)[i]) for i, s in enumerate((1.83, 8.93, 11.0, 13.95, 18.4, 20.7))]+[pwin(r, s-.6, s+.6, .86, 2.44, CS, c) for s, c in ((1.9, '#eceeec'), (8.98, '#7b4a3a'), (11.05, '#7b4a3a'), (14.0, '#7b4a3a'), (18.5, '#cfccc4'), (20.7, '#cfccc4'))]
    r.wall(W, box(0, 0, D, E+.05), PK, q, step=.8); base(r, D, 0); cor(r, D); ac(r, 7.85, 5.1, .8, .55, .12); b = S(L, -D, 'b'); b.wall(W, box(0, 0, L, E+.05), PK, step=1); base(b, L, 0)
    # крыша
    o, ze, zr = .75, 6.25, 10.08; xm = L/2; a0, a1 = o-(xm+o), -D-o+xm+o; e = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; A, B_ = Q(xm, a0, zr), Q(xm, a1, zr)
    for t_ in ([e[0], e[1], A], [e[1], e[2], B_, A], [e[2], e[3], B_], [e[3], e[0], A, B_]): tin(k, t_, RF, SF, .9)
    for i, h in ((0, A), (1, A), (2, B_), (3, B_)): ridge(k, e[i], h, '#93a0a7', .04)
    ridge(k, A, B_, '#93a0a7', .05); zz = lambda d: ze+(zr-ze)*d/(xm+o)                          # d от кромки свеса
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o), (S(-o, -D-o, 'l'), D+2*o)):
        g.box('metal', 0, w, E, ze-.01, -.04, 0, FS, step=2); g.box('boards', 0, w, E-.02, E+.03, -o, 0, SF, step=3); [g.tube('zinc', [(.9, zz(.75)+.05+.12*i, -.75), (w-.9, zz(.75)+.05+.12*i, -.75)], .016, '#9aa3a8', 5) for i in (0, 1)]; [g.tube('zinc', [(x, zz(.75)-.02, -.8), (x, zz(.75)+.2, -.74)], .012, '#9aa3a8', 4) for x in np.arange(.9, w-.8, 1.1)]
    # слуховые окна: длинные, с пологой крышей от конька; трубы рядом
    def dorm(u, d, s_):                                                                            # s_ = -1 левый скат, 1 правый
        g = S(u, d, 'l' if s_ < 0 else 'r'); w = .75; zf = zz(u+o if s_ < 0 else L+o-u); top = zf+1.0; dp = abs(xm-u); g.wall('metal', box(-w, zf-.1, w, top), '#9fabb1', step=1); wq = box(-.32, zf+.18, .32, zf+.78); g.face('trim', box(-.42, zf+.08, .42, zf+.88), .01, '#e2e4e2'); g.face('glassl', wq, .02, '#5d676c'); g.box('trim', -.03, .03, zf+.18, zf+.78, .015, .035, '#e2e4e2')
        P_ = lambda x, y, z: g.W([(x, y, z)])[0]; tin(k, [P_(-w-.12, top, .25), P_(w+.12, top, .25), P_(w+.12, zr+.02, -dp), P_(-w-.12, zr+.02, -dp)], '#9eaab0', SF, .8)
        for v in (-1, 1): raw(k, 'metal', [P_(v*w, zf-.1, 0), P_(v*w, top, 0), P_(v*w, zr, -dp)], (g.t[0]*v, g.t[1]*v, 0), '#97a3a9', [(0, 0), (1, 0), (1, 1)])
    dorm(2.6, -10.1, -1); dorm(2.7, -16.9, -1); dorm(L-1.55, -11.4, 1)
    for u, d, w, dp, z1 in ((7.0, -7.9, .85, .55, 10.75), (12.95, -4.9, 1.0, .55, 9.4), (13.9, -13.4, .55, 1.1, 9.55), (8.2, -15.0, .55, 1.1, 10.85), (8.4, -24.4, .55, 1.1, 9.2)): stack(k, Q(u, d, 0)[:2], f.t, w, dp, Z+zz(min(u+o, L+o-u, -(-d)*1.0+o if d > -9 else 99, D+o+d))-.4, Z+z1)
    h = Frame(k, Q(7.95, -7.8, 0)[:2], f.t, Z); h.tube('zinc', [(0, 9.9, 0), (0, 10.95, 0)], .06, '#9a5a3c', 7)
    n = f.n; [dish(k, Q(u, d, 0)[:2], v, Z+z_, r_, arm=a_) for u, d, v, z_, r_, a_ in ((8.9, 0, n+f.t*.55, 3.95, .38, .45), (14.75, 0, n+f.t*.8, 5.55, .34, .4), (L+.0, -.05, f.t+n*.35, 4.45, .36, .35), (6.55, -7.62, n-f.t*.2, 10.35, .3, .2), (7.25, -7.62, n+f.t*.1, 10.45, .36, .2))]


def b75(k):
    """Красная 75: одноэтажный обшитый дом с высокой средней частью под щипцом, по бокам низкие железные скаты, поперечный щипец на обе стороны, сбоку крыльцо-пристройка с дверью.
    Решено по 46.299776,60.763047 и 46.299955,60.762970 (2025) и спутнику z=21. Бок к дому 73 дальше крыльца виден плохо, задний торец не виден."""
    Z = ZB['b75']; f, Q, S = wall_frame(k, (-189.46, 314.88), 136.11, Z); L, D, W = 10.06, 19.7, 'boards'; Y, GY, WH, TY, RB, SL, MT, SF = '#b9af8a', '#b3aea2', '#d9d7cf', '#6f5d42', '#6b3526', '#8a8780', '#98a5ac', '#c4bea6'
    u0, u1, EL, EU = 2.47, 7.6, 3.72, 6.18
    def low(g, w): g.box('plasterw', 0, w, -1.0, .22, -.04, .05, WH, step=1.5); g.quad('zinc', (0, .22, .09), (w, .22, .09), (w, .3, 0), (0, .3, 0), '#8d8a80'); [g.box('trim', x, x+.13, .22, EL, 0, .03, '#cdc49c') for x in (0, w-.13)]
    q = [pwin(f, a, a+.86, 1.42, 2.98, GY, top=.27, bar=1 if i in (1, 4) else None) for i, a in enumerate((.92, 2.85, 4.65, 6.5, 8.32))]; f.wall(W, box(0, .2, L, EL+.05), Y, q, step=.7)
    q = [swin(f, a, a+.84, 4.5, 5.69, GY, RB, .33, .33, dark=1) for a in (3.21, 4.64, 6.07)]; [f.box('trim', c-.04, c+.04, 5.28, 5.69, -.09, -.02, RB) for c in (3.63, 5.06, 6.49)]; f.wall(W, box(u0, EL, u1, EU+.05), Y, q, step=.7); low(f, L); [f.box('trim', x, x+.12, 4.0, EU, 0, .03, '#cdc49c') for x in (u0, u1-.12)]
    f.box('sign', .2, .56, 2.26, 2.62, 0, .025, '#dcd6d2'); f.text('sign', '75', .38, 2.35, .18, .03, '#9a4b44'); f.box('sign', .1, .26, 1.0, 1.25, 0, .02, '#d9b93a'); f.box('sign', L-.3, L-.16, 1.2, 1.42, 0, .02, '#d9b93a'); f.text('sign', 'PhotoXXX', 7.55, .72, .26, .006, '#5d5c55', maxw=1.75)
    # боковые стены высокой части и низкие боковые стены
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); S(u1, 0, 'r').wall(W, box(0, EL, D, EU+.05), Y, step=.8); S(u0, -D, 'l').wall(W, box(0, EL, D, EU+.05), Y, step=.8)
    rx = ((3.05, 3.95, 1.4, 2.95), (6.2, 7.05, 1.38, 2.93), (8.45, 9.25, 1.38, 2.9), (10.8, 11.6, 1.38, 2.88), (13.2, 13.95, 1.32, 2.4), (15.2, 15.9, 1.3, 2.4)); q = [pwin(r, a, c, y0, y1, '#c9c6ba', top=.27 if i < 4 else None) for i, (a, c, y0, y1) in enumerate(rx)]; bd = box(.98, 1.4, 1.9, 3.02)
    r.wall(W, box(0, .2, D, EL+.05), Y, q+[bd], step=.8); low(r, D); r.face('boards', bd, -.02, '#8a5a34'); r.bevel('trim', bd.buffer(.1, join_style=2).difference(bd), 0, .035, .01, '#c9c6ba'); r.tube('zinc', [(5.35, .3, .03), (5.35, 3.2, .03), (2.7, 3.3, .03)], .025, '#6a5a4a', 5)
    q = [pwin(l, D-s-.8, D-s, 1.4, 2.95, '#c9c6ba', top=.27) for s in (9.2, 12.0, 15.0)]; l.wall(W, box(0, .2, D, EL+.05), Y, q, step=.8); low(l, D); b.wall(W, box(0, .2, L, EL+.05), Y, step=1); b.wall(W, box(L-u1, EL, L-u0, EU+.05), Y, step=1); low(b, L)
    # щипец к улице: стена в глубине свеса, тёмная доска, узкий ржавый скат понизу, слуховое окошко
    of, os = .56, .68; xm = (u0+u1)/2; hw = (u1-u0)/2; za = 8.05; sl = (za-EU-.05)/(hw+os); zu = EU+.05; ap = zu+sl*hw+.0
    for g, rear in ((f, 0), (b, 1)):
        c = xm if not rear else L-xm; g.wall(W, Polygon([(c-hw, zu), (c+hw, zu), (c, za-.12)]), TY, step=.7); g.quad('metal', (c-hw-os, zu, of), (c+hw+os, zu, of), (c+hw, zu+.3, 0), (c-hw, zu+.3, 0), '#6d4a3c'); g.box('trim', c-hw-os, c+hw+os, EU-.02, zu+.0, of-.05, of, '#9d9581', step=2); g.box('boards', c-hw-os, c+hw+os, EU-.03, EU+.02, 0, of, SF, step=2)
        for v in (-1, 1): g.prism('trim', Polygon([(c+v*(hw+os), zu-.02), (c, za+.02), (c, za-.17), (c+v*(hw+os-.25), zu-.02)]).buffer(0), of-.03, of+.02, '#6f6350')
    f.prism('trim', ellipse(xm+.02, 7.3, .2, .2).difference(ellipse(xm+.02, 7.3, .13, .13)), 0, .04, '#4a4236'); f.face('glassl', ellipse(xm+.02, 7.3, .13, .13), .01, '#59605f')
    for v in (-1, 1):
        x = xm+v*(hw+os); P_ = [Q(x, of, zu), Q(xm, of, za), Q(xm, -D-of, za), Q(x, -D-of, zu)]; both(k, P_, SL, 'slate', '#a79f86'); g = S(x, of, 'r') if v > 0 else S(x, -D-of, 'l'); g.box('trim', 0, D+2*of, EU-.05, zu+.0, -.05, 0, '#9d9581', step=3); g.box('boards', 0, D+2*of, EU-.03, EU+.01, -os, 0, SF, step=3)
    ridge(k, Q(xm, of, za), Q(xm, -D-of, za), '#77736b', .07)
    # низкие скаты: спереди и сзади вальма, посередине поперечный щипец
    o, zl, zw = .6, 3.84, 4.78; sc, sw, za2 = 8.4, 6.1, 6.0
    for v, ue, uw in ((1, L, u1), (-1, 0, u0)):
        x = ue+v*o; run = abs(uw-x); hp = run*(1.0); T = lambda *p: tin(k, [Q(*q_) for q_ in p], MT, SF, .8); d1, d2 = -sc+sw, -sc-sw
        T((uw, .5, zl), (x, .5, zl), (uw, -2.0, zw)); T((x, .5, zl), (x, d1, zl), (uw, d1, zw), (uw, -2.0, zw)); T((uw, -D-.5, zl), (x, -D-.5, zl), (uw, -D+2.0, zw)); T((x, -D-.5, zl), (x, d2, zl), (uw, d2, zw), (uw, -D+2.0, zw))
        xe = ue+v*.45; yy = lambda d: zl-.05+(za2-zl+.05)*(1-abs(d+sc)/sw)
        for s_ in (-1, 1): T((xe, -sc+s_*sw, zl-.05), (xe, -sc, za2), (xm+v*(hw-.3), -sc, za2), (xm+v*(hw-.3), -sc+s_*sw, zl-.05))
        g = S(ue, 0, 'r') if v > 0 else S(ue, -D, 'l'); c = sc if v > 0 else D-sc; wq = swin(g, c-.55, c+.35, 4.55, 5.3, '#c9c6ba', '#d9d8d2', .0001, .5); g.wall(W, Polygon([(c-sw+.7, zl+.1), (c+sw-.7, zl+.1), (c, za2-.2)]), Y, [wq], step=.8); g.box('trim', c-.5, c+.3, 4.08, 4.45, 0, .03, '#6b3a2c')
        g.quad('metal', (c-sw+.3, zl-.02, .5), (c+sw-.3, zl-.02, .5), (c+sw-.5, zl+.22, 0), (c-sw+.5, zl+.22, 0), '#5a4a42')
        for s_ in (-1, 1): g.prism('zinc', Polygon([(c+s_*sw, zl-.08), (c, za2+.03), (c, za2-.17), (c+s_*(sw-.45), zl-.08)]).buffer(0), .42, .48, '#aab6bc'); g.quad('boards', *((( c+s_*(sw-.2), zl-.1, .44), (c, za2-.1, .44), (c, za2-.1, 0), (c+s_*(sw-.2), zl-.1, 0))[::-s_]), '#9a937f')
        for g, w0, w1 in ((S(ue, 0, 'r') if v > 0 else S(ue, -D, 'l'), -.5, D+.5),): g.box('trim', w0, w1, EL-.03, zl-.02, o-.05, o, '#968d79', step=3); g.box('boards', w0, w1, EL-.05, EL, 0, o, SF, step=3)
        for g, a_, b_ in ((f, *sorted((uw, x))), (b, *sorted((L-uw, L-x)))): g.box('trim', a_, b_, EL-.03, zl-.02, .45, .5, '#968d79'); g.box('boards', a_, b_, EL-.05, EL, 0, .5, SF)
        ww = S(u1, 0, 'r') if v > 0 else S(u0, -D, 'l'); m = (lambda s: s) if v > 0 else (lambda s: D-s); ww.prism('zinc', LineString([(m(0), 4.1), (m(2.0), zw+.05), (m(3.4), zw+.05), (m(6.9), EU-.05)]).buffer(.09, cap_style=2), 0, .03, '#a9b6bc')
    # крыльцо-пристройка слева, трубы нет, антенны и тарелки
    dp0, dp1, pu = -2.45, -7.9, -1.52; g = Frame(k, Q(pu, dp0, 0)[:2], f.t, Z); w = -pu; dr = box(.5, .55, 1.32, 2.5); g.wall(W, Polygon([(0, -.2), (w, -.2), (w, 3.5), (0, 2.98)]), Y, [dr], step=.7); g.face('trim', dr, -.05, '#5a3024'); g.face('glassl', box(.66, 1.65, 1.16, 2.35), -.045, '#7d7a5c'); [g.box('trim', x-.02, x+.02, 1.65, 2.35, -.05, -.03, '#5a3024') for x in (.82, 1.0)]; g.bevel('trim', dr.buffer(.09, join_style=2).difference(dr), 0, .03, .01, GY); g.box('boards', .3, 1.5, -.5, .5, 0, .9, '#8b8272'); g.box('boards', .3, 1.5, -.5, .2, .9, 1.25, '#8b8272')
    h = S(pu, dp1, 'l'); h.wall(W, box(0, -.2, dp0-dp1, 3.0), Y, step=.8); h = S(0, dp1, 'b'); h.wall(W, Polygon([(0, -.2), (w, -.2), (w, 2.98), (0, 3.5)]), Y, step=1); both(k, [Q(pu-.35, dp0+.4, 2.86), Q(0, dp0+.4, 3.55), Q(0, dp1-.2, 3.55), Q(pu-.35, dp1-.2, 2.86)], '#5b5450', 'metal', '#8a7f66'); g.sub(dz=.4).box('trim', -.35, w, 2.76, 2.8, -.02, .0, '#8a7f66')
    n = f.n; dish(k, Q(u1-.1, 0, 0)[:2], n+f.t*.25, Z+5.84, .3, '#dfe0de', .35); dish(k, Q(u1, -1.75, 0)[:2], f.t+n*.6, Z+5.42, .32, '#d9dad8', .3)
    for u, d, z1, a in ((u1-1.1, -3.5, 10.3, .5), (u1-.9, -7.5, 10.4, .7)):
        h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.tube('zinc', [(0, 7.3, 0), (0, z1, 0)], .02, '#5d6264', 5); [h.tube('zinc', [(-a*j, z1-.12*i, 0), (a*j, z1-.12*i, .05)], .008, '#5d6264', 4) for i, j in enumerate((1, .8, .8, .6))]


def b71(k):
    """Красная 71, «Щит»: двухэтажный дощатый дом с третьим этажом под щипцом посередине, низ фасада под зелёным сайдингом, вывеска во всю ширину, полукруглое крыльцо, щиты с рекламой, шифер.
    Решено по 46.298961,60.763437, 46.299164,60.763340, 46.298758,60.763534 (2025); бок к дому 73 по 46.299366,60.763244 сквозь берёзы, ближние к улице окна там по шагу. Бок к дому 69 за рябиной и задний торец не видны, окна там условные."""
    Z = ZB['b71']; f, Q, S = wall_frame(k, (-232.56, 356.41), 134.51, Z); L, D, W = 11.43, 27.3, 'boards'; UP, SD, NW_, GR, CS, WT, SF, SL = '#847d69', '#a3aaa8', '#74776e', '#a9b69c', '#a29c8d', '#eceeec', '#837b66', '#8d877f'
    u0, u1, EL, EU = 3.16, 8.28, 5.95, 8.5; xm = (u0+u1)/2; r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b')
    # лицо: сайдинг снизу, доска выше
    d2 = [pwin(f, a, c, 3.93, 5.31, CS, split=.5, dark=1) for a, c in ((1.3, 2.39), (3.22, 4.27), (5.17, 6.23), (7.2, 8.22), (9.08, 10.1))]; f.wall(W, box(0, 3.38, L, EL+.1), UP, d2, step=.7)
    d3 = [pwin(f, a, a+.86, 6.7, 8.15, CS, split=.5, dark=1) for a in (3.68, 5.23, 6.75)]; f.wall(W, box(u0, EL, u1, EU+.05), UP, d3, step=.7); [f.box('trim', x, x+.13, 3.4, EL, 0, .03, '#7a7564') for x in (0, L-.13)]; [f.box('trim', x, x+.12, 6.2, EU, 0, .03, '#8b8778') for x in (u0, u1-.12)]; f.box('trim', u0, u1, 5.98, 6.08, 0, .03, '#948f80')
    dr = box(5.27, .42, 6.17, 2.52); bw = window(f, 9.61, 1.14, 1.2, 1.5, 0, 1, (.4,), frame=WT, depth=.08, sill='#d9dcdc', reveal=WT, wallmat='trim', dark=1); g = f.sub(dz=.05); g.wall(W, box(0, -.2, L, 3.4), GR, [dr, bw], step=.7); g.edges('trim', box(0, -.2, L, 3.4), -.05, 0, '#e3e6df'); f.box('brickp', 0, L, -1.4, -.2, -.05, .02, '#7d6f64', step=2)
    [g.box('trim', x-.025, x+.025, -.2, 3.1, 0, .02, '#e6e9e2') for x in (.03, 3.73, 7.75, L-.03)]; g.box('trim', 0, L, -.22, -.15, 0, .03, '#e6e9e2'); g.edges('trim', dr, -.12, .02, '#4a4d4e', inward=True); g.face('metal', dr, -.08, '#33343a'); g.box('trim', 5.3, 5.42, 1.35, 1.42, -.08, -.02, '#c9ccce') ; g.box('trim', 6.0, 6.08, 1.35, 1.42, -.08, -.02, '#c9ccce')
    shut(g, 1.24, 2.49, 1.0, 2.55, '#d6d9da', '#dcdedd', .07); g.box('trim', 8.86, 10.3, 2.66, 2.82, 0, .14, '#5a5048'); g.box('sign', 9.05, 10.18, 1.62, 1.95, -.03, -.02, '#b8b4b2'); g.text('sign', 'ЖАЛЮЗИ', 9.61, 1.68, .22, -.015, '#b52a35', maxw=1.05)
    # вывеска
    g.box('sign', 1.2, 10.17, 3.09, 3.57, 0, .1, '#2f7d9a', back=True); g.box('sign', 3.55, 7.75, 3.09, 3.57, .1, .104, '#3d525e'); g.text('sign', 'НАЛОГОВАЯ ОТЧЕТНОСТЬ', 5.62, 3.19, .27, .108, '#e4e8ea', maxw=3.7); [g.text('sign', '«ЩИТ»', x, 3.21, .25, .108, '#dfeaf0', maxw=1.0) for x in (2.65, 8.75)]
    for x in (1.55, 9.85): g.prism('sign', Polygon([(x-.17, 3.5), (x+.17, 3.5), (x+.16, 3.28), (x, 3.13), (x-.16, 3.28)]), .1, .108, '#dfe9ee'); g.prism('sign', Polygon([(x-.13, 3.47), (x+.13, 3.47), (x+.12, 3.3), (x, 3.18), (x-.12, 3.3)]), .108, .112, '#2b5f78')
    # щиты, таблички
    g.box('sign', 3.78, 4.69, 1.01, 2.49, 0, .04, '#2f5f70'); g.text('sign', '«ЩИТ»', 4.3, 2.27, .15, .045, '#e6eef0', maxw=.6); [g.box('sign', 4.24-w/2, 4.24+w/2, y, y+.05, .04, .044, '#c4d4d8') for y, w in ((2.1, .7), (1.99, .55), (1.85, .72), (1.7, .5), (1.6, .6), (1.45, .55), (1.35, .6), (1.2, .5))]
    g.box('sign', .48, .94, 1.82, 2.56, 0, .03, '#d5d2bd'); [g.box('sign', .55, .87, y, y+.03, .03, .033, '#a29d87') for y in np.arange(1.95, 2.5, .09)]; g.prism('sign', ellipse(.72, 1.51, .15, .2, 14), 0, .02, '#d2b377'); g.text('sign', '71', .72, 1.44, .13, .024, '#5a4630'); g.box('sign', 4.91, 5.17, 1.79, 2.2, 0, .03, '#2f7a55')
    for x0, x1, y0, y1, a, b_, c in ((6.75, 7.65, 1.05, 2.52, 'ГАРАЖНЫЕ', 'ВОРОТА', '#6fa6cf'), (7.82, 8.82, 1.09, 2.55, 'ОКНА', 'БАЛКОНЫ', '#8fb8d2'), (10.28, 11.3, 1.19, 2.6, 'НАТЯЖНЫЕ', 'ПОТОЛКИ', '#7fa9c4')):
        g.box('sign', x0, x1, y0, y1, 0, .03, '#eceae2'); g.box('sign', x0, x1, y1-.08, y1, .03, .033, '#e0b545'); m = (x0+x1)/2; g.text('sign', a, m, y1-.27, .14, .034, '#33363a', maxw=x1-x0-.14); g.text('sign', b_, m, y1-.45, .14, .034, '#33363a', maxw=x1-x0-.2); g.box('sign', x0+.03, x1-.03, y0+.22, y1-.52, .03, .033, c)
    g.prism('sign', Polygon([(6.85, 1.62), (7.2, 1.85), (7.55, 1.62), (7.5, 1.62), (7.5, 1.3), (6.9, 1.3), (6.9, 1.62)]), .033, .036, '#e9eef2'); g.box('sign', 7.03, 7.37, 1.3, 1.58, .036, .04, '#f7f8f8'); g.box('sign', 8.35, 8.79, 1.32, 1.95, .033, .036, '#dfe7ea'); [g.prism('sign', ellipse(x, y, .09, .11, 12), .033, .037, c) for x, y, c in ((10.85, 1.92, '#d23a35'), (10.98, 1.98, '#5aa04a'), (10.92, 1.82, '#e6c13c'))]; g.box('metal', 10.4, 11.12, 2.66, 3.0, 0, .12, '#3a3338')
    for dr_, d_, col in (('r', 1.02, '#e9edef'), ('l', .22, '#3f78a8')): h = S(.09, d_, dr_); h.box('sign', 0, .8, 1.95, 3.3, 0, .05, col, back=True); [h.text('sign', t_, .4, y, .24, .055, '#31414c' if dr_ == 'r' else '#e8f0f4', maxw=.5) for t_, y in (('ЭКО', 3.03), ('О', 2.77), ('К', 2.52), ('Н', 2.27), ('А', 2.02))]
    # козырёк лучковый, кованые завитки, крыльцо
    for i in range(8):
        a0, a1 = [(-1+2*(i+j)/8) for j in (0, 1)]; P_ = lambda a, d: (5.73+a*1.12, 2.74+.22*(1-a*a), d); f.quad('metal', P_(a0, .85), P_(a1, .85), P_(a1, .05), P_(a0, .05), '#2f6a50'); f.quad('metal', P_(a1, .85), P_(a0, .85), P_(a0, .05), P_(a1, .05), '#3a5a4a')
    for x in (4.72, 6.74):
        f.tube('iron', [(x, 2.72, .8), (x, 2.7, .06), (x, 1.55, .06)], .014, '#26241f', 5); [f.tube('iron', [(x, y+rr*math.sin(a)*(1-a/9), z_+rr*math.cos(a)*(1-a/9)) for a in np.linspace(0, 6.5, 16)], .01, '#26241f', 4) for y, z_, rr in ((2.52, .55, .17), (2.45, .22, .13), (2.0, .2, .13))]
    for w, d, y in ((2.75, 2.05, -.17), (2.3, 1.7, .02), (1.85, 1.35, .21), (1.4, 1.0, .4)):
        pl = [(-w, 0), (-w, d*.45), (-w*.62, d), (w*.62, d), (w, d*.45), (w, 0)]; A_ = [Q(5.72+a, c, y) for a, c in pl]; slope(k, A_, '#a9a59d', 'concrete')
        for p_, q_ in zip(pl, pl[1:]): e = Frame(k, Q(5.72+p_[0], p_[1], 0)[:2], np.array(Q(5.72+q_[0], q_[1], 0)[:2])-np.array(Q(5.72+p_[0], p_[1], 0)[:2]), Z); w_ = math.hypot(q_[0]-p_[0], q_[1]-p_[1]); e.box('concrete', 0, w_, y-.24 if y > -.1 else -.9, y, -.02, 0, '#b9b5ac', step=.6)
    # бока: к дому 73 светлый, к дому 69 тёмный
    up = ((1.9, WT), (4.3, WT), (6.7, WT), (9.4, '#6b3a30'), (11.7, WT), (13.55, WT), (16.05, WT), (17.85, WT), (20.4, WT), (23.0, WT), (25.4, WT))
    q = [pwin(r, s_-.5, s_+.5, 3.88, 5.07, '#c9cbc6', c, bar=0 if i % 2 else None) for i, (s_, c) in enumerate(up)]+[pwin(r, s_-.52, s_+.52, 1.2, 2.45, '#c9cbc6', WT) for s_, c in up if s_ not in (6.7,)]; r.wall(W, box(0, -.2, D, EL+.1), SD, q, step=.8); r.tube('zinc', [(8.2, 3.0, .12), (D-.2, 3.0, .12)], .035, '#c9a63a', 6)
    q = [pwin(l, D-s_-.48, D-s_+.48, 3.9, 5.2, '#8b8778', '#6b4a40' if i % 3 == 0 else '#cfccc4') for i, s_ in enumerate((2.1, 6.0, 9.6, 13.2, 17.0, 20.8, 24.6))]; l.wall(W, box(0, -.2, D, EL+.1), NW_, q, step=.8); [shut(l, D-s_-.5, D-s_+.5, 1.0, 2.5, '#8f8a80', '#a29a8c') for s_ in (2.9, 5.6, 8.3, 13.2, 17.0)]
    b.wall(W, box(0, -.2, L, EL+.1), SD, step=1); b.wall(W, box(L-u1, EL, L-u0, EU+.05), SD, step=1)
    for g, w in ((r, D), (l, D), (b, L)): g.box('brickp', 0, w, -1.4, -.2, -.05, .02, '#7d6f64', step=2); g.box('trim', 0, w, -.22, -.1, 0, .04, '#7d7a70', step=2)
    # третий этаж: боковые стены с окошками, рыжая обшивка внизу
    zl, zw, o = 6.05, 7.62, .5; g = S(u1, 0, 'r'); q = [pwin(g, x, x+.95, 7.78, 8.32, '#6b4032', WT) for x in (8.2, 13.5, 19.0)]; g.wall(W, box(0, EL, D, EU+.05), SD, q, step=.8); g.box('trim', 6.0, D-.5, 7.5, 7.74, 0, .03, '#7a4a36', step=2); h = S(u0, -D, 'l'); q = [pwin(h, D-s_-.45, D-s_+.45, 7.76, 8.3, '#5a4a40', '#4a3a34') for s_ in (4.6, 12.0, 19.0)]; h.wall(W, box(0, EL, D, EU+.05), NW_, q, step=.8)
    # щипец
    of, os = .45, .66; hw = (u1-u0)/2; za, zu = 10.66, 8.58; ze = 8.58
    for g, c in ((f, xm), (b, L-xm)):
        g.wall(W, Polygon([(c-hw, zu), (c+hw, zu), (c, za-.14)]), '#6f6c58', step=.7); g.box('trim', c-hw-os, c+hw+os, zu-.1, zu, of-.05, of, '#837b66', step=2); g.box('boards', c-hw-os, c+hw+os, EU-.02, EU+.03, 0, of, SF, step=2); g.quad('metal', (c-hw-os, zu, of), (c+hw+os, zu, of), (c+hw, zu+.12, 0), (c-hw, zu+.12, 0), '#5f594e')
        for v in (-1, 1): g.prism('trim', Polygon([(c+v*(hw+os), ze-.02), (c, za+.02), (c, za-.2), (c+v*(hw+os-.3), ze-.02)]).buffer(0), of-.03, of+.02, '#746c58')
    a_ = arch(xm+.02, 9.66, .5, .3, .25, 12); f.bevel('trim', arch(xm+.02, 9.6, .66, .44, .33, 12).difference(a_), 0, .05, .01, '#a39c86'); f.face('glassl', a_, .01, '#3f4340')
    for v in (-1, 1): x = xm+v*(hw+os); both(k, [Q(x, of, ze), Q(xm, of, za), Q(xm, -D-of, za), Q(x, -D-of, ze)], SL, 'slate', SF); g = S(x, of, 'r') if v > 0 else S(x, -D-of, 'l'); g.box('trim', 0, D+2*of, ze-.1, ze, -.05, 0, '#837b66', step=3); g.box('boards', 0, D+2*of, EU-.02, EU+.02, -os, 0, SF, step=3)
    ridge(k, Q(xm, of, za), Q(xm, -D-of, za), '#a9adae', .08)
    # низкие скаты с вальмой спереди и сзади
    for v, ue, uw in ((1, L, u1), (-1, 0, u0)):
        x = ue+v*o; run = abs(uw-x); T = lambda *p: both(k, [Q(*q_) for q_ in p], SL, 'slate', SF); dh = .4-run
        T((uw, .4, zl), (x, .4, zl), (uw, dh, zw)); T((x, .4, zl), (x, -D-.4, zl), (uw, -D-dh, zw), (uw, dh, zw)); T((x, -D-.4, zl), (uw, -D-.4, zl), (uw, -D-dh, zw)); ridge(k, Q(x, .4, zl), Q(uw, dh, zw), '#a9b0b2', .06)
        g = S(x, .4, 'r') if v > 0 else S(x, -D-.4, 'l'); g.box('trim', 0, D+.8, EL-.02, zl, -.05, 0, '#837b66', step=3); g.box('boards', 0, D+.8, EL-.04, EL+.01, -o, 0, SF, step=3); ww = S(u1, 0, 'r') if v > 0 else S(u0, -D, 'l'); m = (lambda s_: s_) if v > 0 else (lambda s_: D-s_); ww.prism('zinc', LineString([(m(0), 6.24), (m(-dh), zw+.05)]).buffer(.07, cap_style=2), 0, .03, '#b3aa9c')
        for g, a0, a1 in ((f, *sorted((uw, x))), (b, *sorted((L-uw, L-x)))): g.box('trim', a0, a1, EL-.02, zl, .35, .4, '#837b66'); g.box('boards', a0, a1, EL-.04, EL+.01, 0, .4, SF)
    # трубы жёлтого кирпича с рыжим низом, тарелки, антенна
    for u, d, z1 in ((6.3, -5.2, 11.4), (6.3, -7.2, 11.35), (5.6, -16.3, 11.5), (7.6, -17.2, 10.7), (3.6, -14.4, 10.6)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); zb = za-(za-ze)*abs(u-xm)/(hw+os); g.box('brickp', -.42, .42, zb-.4, zb+.3, -.32, .32, '#8a4a38', back=True); g.box('brickp', -.38, .38, zb+.3, z1, -.28, .28, '#c2b08c', back=True); g.box('brickp', -.43, .43, z1-.12, z1, -.33, .33, '#b8a684', back=True)
    n = f.n; dish(k, Q(6.95, 0, 0)[:2], n+f.t*.5, Z+4.24, .33, '#d9dbd9', .45); dish(k, Q(L, -10.9, 0)[:2], f.t+n*.2, Z+4.2, .38, '#d3d5d3', .35); dish(k, Q(L, -13.0, 0)[:2], f.t+n*.3, Z+2.75, .38, '#d3d5d3', .35); dish(k, Q(u1, -14.9, 0)[:2], f.t+n*.2, Z+8.15, .3, '#d3d5d3', .3)
    g = Frame(k, Q(xm+1.0, -2.6, 0)[:2], f.t, Z); g.tube('zinc', [(0, 9.8, 0), (0, 12.0, 0)], .02, '#5d6264', 5); [g.tube('zinc', [(-a*.6, y, 0), (a*.6, y, .1)], .008, '#5d6264', 4) for a, y in ((1, 11.9), (.8, 11.7))]


def b69(k):
    """Красная 69: старый дощатый дом, одноэтажный, с высокой средней частью под щипцом, широкие пилястры на углах, между этажами узкий железный скат, поперечный щипец вбок, крыльцо под шиферным навесом.
    Решено по 46.298555,60.763631 и 46.298758,60.763534 (2025) и спутнику z=21. Бок к дому 67 за деревьями и задний торец не видны, окна там условные; низ двух средних окон закрыт остановкой."""
    Z = ZB['b69']; f, Q, S = wall_frame(k, (-259.85, 382.95), 136.28, Z); L, D, W = 10.2, 17.7, 'boards'; Y, LO, GY, PL, TY, FR, MT, RF, SF = '#957d59', '#746d5f', '#a39b8c', '#73664f', '#8a6844', '#7a4536', '#a9b4ba', '#75504a', '#a89c86'
    u0, u1, EL, EU = 2.58, 7.65, 3.36, 6.5; xm = (u0+u1)/2; r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b')
    def low(g, w): g.box('boards', 0, w, -.05, .62, 0, .012, LO, step=1.5); g.box('trim', 0, w, -.2, .0, 0, .09, '#8d8576', step=2); g.box('concrete', 0, w, -1.3, -.12, -.05, .03, '#8b8378', step=2)
    def pil(g, x0, x1, y0, y1, z=.07): n = max(2, int(round((x1-x0)/.13))); [g.box('trim', x0+(x1-x0)*i/n+.006, x0+(x1-x0)*(i+1)/n-.006, y0, y1, 0, z, PL) for i in range(n)]
    def win(g, x0, x1, y0, y1, n=1, cs=GY, fc=WT69, dark=None, top=None, mid=None):                    # узкая рама, внутри бурая коробка, снаружи серый наличник с карнизной доской
        x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, n, (top,) if top else (), frame=fc, depth=.08, sill=None, reveal=fc, wallmat='trim', dark=dark); o1 = box(x0-.07, y0-.07, x1+.07, y1+.1); g.prism('trim', o1.difference(q), 0, .012, FR); g.bevel('trim', box(x0-.19, y0-.19, x1+.19, y1+.2).difference(o1), 0, .045, .01, cs)
        if mid: g.box('trim', x0, x1, y0+h*mid-.02, y0+h*mid+.02, -.08, -.02, fc)
        return q
    q = [win(f, 1.04, 2.0, 1.16, 2.77), win(f, 2.9, 3.8, 1.16, 2.74), win(f, 4.71, 5.61, 1.2, 2.71, 2, mid=.42), win(f, 6.63, 7.5, 1.22, 2.83, dark=1), win(f, 8.46, 9.33, 1.24, 2.83, dark=1)]; f.wall(W, box(0, 0, L, EL+.05), Y, q, step=.7); low(f, L); [pil(f, a, c, -.02, EL) for a, c in ((0, .57), (4.06, 4.4), (L-.57, L))]
    q = [win(f, a, c, 4.67, 5.66, mid=m, dark=1) for a, c, m in ((3.4, 4.22, None), (4.79, 5.6, .52), (6.2, 6.98, None))]; f.wall(W, box(u0, 3.9, u1, EU+.05), Y, q, step=.7); f.box('boards', u0, u1, 3.95, 4.5, 0, .012, LO, step=1.2); [pil(f, a, a+.48, 3.95, EU) for a in (u0, u1-.48)]
    f.box('sign', 9.44, 9.66, 1.84, 2.13, .0, .03, '#cbbf9f'); f.text('sign', '69', 9.55, 1.92, .13, .034, '#6a5236'); f.box('sign', 7.72, 8.22, 1.3, 1.62, 0, .025, '#c8442f'); f.box('sign', 7.76, 8.18, 1.4, 1.52, .025, .028, '#dcb53f')
    # боковые стены
    ww = S(u1, 0, 'r'); q = [win(ww, .55, 1.32, 4.66, 5.6, dark=1), win(ww, 12.0, 12.8, 5.3, 6.1)]; ww.wall(W, box(0, 3.3, D, EU+.05), Y, q[:1], step=.8); pil(ww, 0, .48, 3.95, EU); pil(ww, 5.7, 5.95, 5.2, EU); ac(ww, 2.5, 5.66, .8, .55, .12); S(u0, -D, 'l').wall(W, box(0, 3.3, D, EU+.05), Y, step=.8); pil(S(u0, -D, 'l'), D-.48, D, 3.95, EU)
    dr = box(6.3, .6, 7.5, 2.85); q = [win(r, .96, 1.95, 1.25, 2.85, 2, fc='#7d6a50', top=.36), win(r, 3.98, 4.87, 1.28, 2.88, top=.27, mid=.35)]+[win(r, a, a+w, 1.3, 2.88, top=.27, mid=.35) for a, w in ((9.6, .7), (10.75, .7), (12.5, .95), (14.3, .95))]; r.wall(W, box(0, 0, D, EL+.05), Y, q+[dr], step=.8); low(r, D); pil(r, 0, .57, -.02, EL); pil(r, D-.4, D, -.02, EL)
    r.face('trim', dr, -.35, '#42312a'); r.edges('trim', dr, -.35, .03, '#6b5a48', inward=True); r.box('trim', 6.86, 6.92, .6, 2.85, -.35, -.3, '#2f2520'); r.box('boards', 5.3, 9.0, -.6, .55, 0, 1.35, '#8a7a66', step=1.2)
    for x in (5.45, 7.15, 8.85): r.box('trim', x-.06, x+.06, .5, 2.62, 1.2, 1.32, '#7e4a30', back=True)
    for y in (.85, 1.35): r.box('trim', 5.45, 7.15, y, y+.07, 1.23, 1.29, '#7e4a30', back=True); r.box('trim', 7.15, 8.85, y, y+.07, 1.23, 1.29, '#7e4a30', back=True)
    P_ = lambda x, y, z: r.W([(x, y, z)])[0]; both(k, [P_(5.1, 2.6, 1.65), P_(9.2, 2.6, 1.65), P_(9.2, 3.12, .02), P_(5.1, 3.12, .02)], '#8d8a84', 'slate', '#7c705c')
    q = [win(l, D-s_-.45, D-s_+.45, 1.25, 2.85, top=.27) for s_ in (2.0, 5.0, 8.4, 11.6, 14.6)]; l.wall(W, box(0, 0, D, EL+.05), Y, q, step=.8); low(l, D); pil(l, D-.57, D, -.02, EL); b.wall(W, box(0, 0, L, EL+.05), Y, step=1); low(b, L); b.wall(W, box(L-u1, 3.3, L-u0, EU+.05), Y, step=1)
    # щипец к улице
    of, os, za, zu = .6, .55, 8.21, 6.55; hw = (u1-u0)/2
    for g, c in ((f, xm), (b, L-xm)):
        g.wall(W, Polygon([(c-hw, zu), (c+hw, zu), (c, za-.12)]), TY, step=.7); g.quad('metal', (c-hw-os, zu, of), (c+hw+os, zu, of), (c+hw, zu+.3, 0), (c-hw, zu+.3, 0), '#6f4a42'); g.box('trim', c-hw-os, c+hw+os, EU-.08, zu, of-.05, of, '#7f7768', step=2); g.box('boards', c-hw-os, c+hw+os, EU-.05, EU, 0, of, SF, step=2)
        for v in (-1, 1): g.prism('trim', Polygon([(c+v*(hw+os), zu-.02), (c, za+.02), (c, za-.17), (c+v*(hw+os-.25), zu-.02)]).buffer(0), of-.03, of+.02, '#665c4d')
    f.prism('dark', ellipse(xm, 7.6, .14, .14, 14), 0, .02, '#1f1c1a')
    for v in (-1, 1): x = xm+v*(hw+os); tin(k, [Q(x, of, zu), Q(xm, of, za), Q(xm, -D-of, za), Q(x, -D-of, zu)], RF, SF, .62); g = S(x, of, 'r') if v > 0 else S(x, -D-of, 'l'); g.box('trim', 0, D+2*of, EU-.08, zu, -.05, 0, '#7f7768', step=3); g.box('boards', 0, D+2*of, EU-.05, EU, -os, 0, SF, step=3)
    ridge(k, Q(xm, of, za), Q(xm, -D-of, za), '#5f403b', .06)
    # узкий скат между этажами, низкие боковые скаты с вальмой, поперечный щипец
    o, zl, zw = .7, 3.74, 5.42; both(k, [Q(u0, o, zl), Q(u1, o, zl), Q(u1, 0, 4.03), Q(u0, 0, 4.03)], '#a6a595', 'seam', SF); both(k, [Q(u0, -D, 4.03), Q(u1, -D, 4.03), Q(u1, -D-o, zl), Q(u0, -D-o, zl)], '#a6a595', 'seam', SF); sc, sw, za2 = 8.3, 6.6, 6.45
    for v, ue, uw in ((1, L, u1), (-1, 0, u0)):
        x = ue+v*o; run = abs(uw-x); T = lambda *p: tin(k, [Q(*q_) for q_ in p], MT, SF, .8); dh = o-run; d1, d2 = -sc+sw, -sc-sw
        T((uw, o, zl), (x, o, zl), (uw, dh, zw)); T((x, o, zl), (x, d1, zl), (uw, d1, zw), (uw, dh, zw)); T((uw, -D-o, zl), (x, -D-o, zl), (uw, -D-dh, zw)); T((x, -D-o, zl), (x, d2, zl), (uw, d2, zw), (uw, -D-dh, zw)); ridge(k, Q(x, o, zl), Q(uw, dh, zw), '#93a0a7', .04)
        xe = ue+v*.55
        for s_ in (-1, 1): T((xe, -sc+s_*sw, zl-.0), (xe, -sc, za2), (uw-v*.3, -sc, za2), (uw-v*.3, -sc+s_*sw, zl-.0))
        g = S(ue, 0, 'r') if v > 0 else S(ue, -D, 'l'); c = sc if v > 0 else D-sc; a_ = arch(c-.1, 4.5, .85, .85, .4, 12); g.prism('trim', a_.difference(a_.buffer(-.07, join_style=2)), -.05, .02, '#6a4032'); g.face('glassl', a_, -.04, '#545b5e'); g.box('trim', c-.13, c-.07, 4.5, 5.35, -.04, 0, '#6a4032'); g.box('trim', c-.5, c+.3, 4.85, 4.9, -.04, 0, '#6a4032'); g.bevel('trim', arch(c-.1, 4.4, 1.05, 1.05, .5, 12).difference(a_), 0, .04, .01, '#665c4d'); g.wall(W, Polygon([(c-sw+.8, zl+.1), (c+sw-.8, zl+.1), (c, za2-.2)]), TY, [a_], step=.8)
        both(k, [Q(xe, -sc-sw+.3, zl+.0), Q(xe, -sc+sw-.3, zl+.0), Q(ue, -sc+sw-1.4, zl+.32), Q(ue, -sc-sw+1.4, zl+.32)], '#7e8789', 'seam', SF)
        for s_ in (-1, 1): g.prism('trim', Polygon([(c+s_*sw, zl-.06), (c, za2+.03), (c, za2-.17), (c+s_*(sw-.45), zl-.06)]).buffer(0), .5, .56, '#b9b3a4'); g.quad('boards', *(((c+s_*(sw-.2), zl-.05, .52), (c, za2-.1, .52), (c, za2-.1, 0), (c+s_*(sw-.2), zl-.05, 0))[::-s_]), '#9a907c')
        g.box('trim', -o, D+o, EL-.02, zl-.02, o-.05, o, '#7f7768', step=3); g.box('boards', -o, D+o, EL-.05, EL, 0, o, SF, step=3); m = (lambda s_: s_) if v > 0 else (lambda s_: D-s_); w_ = S(u1, 0, 'r') if v > 0 else S(u0, -D, 'l'); w_.prism('zinc', LineString([(m(0), 4.05), (m(-dh), zw+.04), (m(-d1+1.2), zw+.04), (m(sc), za2-.1)]).buffer(.09, cap_style=2), 0, .03, '#a9b0b2')
    for g in (f, b): g.box('trim', -o, L+o, EL-.02, zl-.02, o-.05, o, '#7f7768', step=2); g.box('boards', -o, L+o, EL-.05, EL, 0, o, SF, step=2)
    for v, xa, xb in ((1, u1+.2, L+.3), (-1, -.3, u0-.2)):
        for i in (0, 1): f.tube('zinc', [(xa, zl+.28+.11*i, .25), (xb, zl+.28+.11*i, .25)], .014, '#aab2b5', 5)
    # трубы, антенны
    zr = lambda u: za-(za-zu)*abs(u-xm)/(hw+os); g = Frame(k, Q(5.5, -10.9, 0)[:2], f.t, Z); g.box('brickp', -.3, .3, zr(5.5)-.4, 9.0, -.28, .28, '#7d3f35', back=True); g.box('brickp', -.35, .35, 8.88, 9.0, -.33, .33, '#743a31', back=True); [Frame(k, Q(u, d, 0)[:2], f.t, Z).lathe('zinc', [(.12, 0), (.12, .5), (.2, .52), (.03, .65)], 0, 0, c, 10, y=zr(u)-.1) for u, d, c in ((3.4, -6.0, '#c9cdcf'), (3.9, -1.6, '#9a4a3a'))]
    for u, d, z1, a in ((6.0, -3.2, 9.0, .7), (5.6, -11.6, 10.2, .4)): h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.tube('zinc', [(0, 7.4, 0), (0, z1, 0)], .018, '#4d5254', 5); [h.tube('zinc', [(-a*j, z1-.1*i, 0), (a*j, z1-.1*i, .05)], .008, '#4d5254', 4) for i, j in enumerate((1, .7, .7))]
    dish(k, Q(7.4, -9.6, 0)[:2], f.t+f.n*.4, Z+7.35, .28, '#c9cccc', .2)


def b68(k):
    """Красная 68: двухэтажный некрашеный дощатый дом, серо-зелёный, с дощатыми лопатками, бурыми рамами и широким шиферным свесом; справа пристройка со входом под навесом, слева такая же высокая пристройка за берёзами.
    Решено по 46.298555,60.763631, 46.298352,60.763728 и 46.298758,60.763534 (2025) и спутнику z=21. Левый бок за берёзами почти не виден, задний торец не виден: окна там по шагу."""
    Z = ZB['b68']; f, Q, S = wall_frame(k, (-269.43, 363.5), 315.5, Z); L, D, E, W = 10.7, 20.3, 6.45, 'boards'; WL, SD, LO, PL, CS, FR, SF, SL = '#777562', '#717565', '#6c6857', '#7b7966', '#958c7c', '#5f3a2f', '#7d7048', '#83827b'
    def pil(g, x0, x1, y1=E): n = max(2, int(round((x1-x0)/.15))); [g.box('boards', x0+(x1-x0)*i/n+.004, x0+(x1-x0)*(i+1)/n-.004, .0, y1, 0, .075, PL) for i in range(n)]
    def win(g, x0, x1, y0, y1, dark=None, fc=FR, low=.2):                                          # фрамуга на три стекла, две створки с низкой перекладиной
        q = swin(g, x0, x1, y0, y1, CS, fc, .34, .34, dark=dark, case=.13); h = y1-y0; w = x1-x0; [g.box('trim', x0+w*t_-.014, x0+w*t_+.014, y1-h*.34, y1, -.08, -.03, fc) for t_ in (.34, .66)]
        if low: g.box('trim', x0, x1, y0+h*low-.013, y0+h*low+.013, -.08, -.03, fc)
        return q
    def low(g, w): g.box('boards', 0, w, -.12, .22, 0, .03, LO, step=2); g.box('concrete', 0, w, -1.3, -.12, -.05, .02, '#77736a', step=2)
    q = [win(f, a, c, .87, 2.55, dark=1 if i < 2 else None) for i, (a, c) in enumerate(((.8, 1.78), (2.38, 3.35), (4.57, 5.44), (6.73, 7.6), (8.82, 9.67)))]+[win(f, a, c, 4.1, 5.82, dark=1 if i in (0, 2) else None) for i, (a, c) in enumerate(((.86, 1.83), (2.46, 3.43), (4.61, 5.58), (6.78, 7.72), (8.94, 9.79)))]
    f.wall(W, box(0, 0, L, E+.05), WL, q, step=.7); low(f, L); [pil(f, a, c) for a, c in ((0, .32), (3.83, 4.13), (L-.32, L))]
    f.box('sign', 9.98, 10.32, 2.22, 2.62, 0, .02, '#e9ebee'); f.box('sign', 10.0, 10.3, 2.24, 2.6, .02, .024, '#2f55a8'); f.text('sign', '68', 10.15, 2.31, .21, .028, '#f2f3f5'); f.box('sign', 10.5, 10.6, 1.9, 2.02, .075, .1, '#e6e8ea')
    # бок со двором и входом (северо-запад), s от улицы
    r = S(L, 0, 'r'); q = [win(r, 1.0, 1.9, .82, 2.33), win(r, 3.03, 3.9, .8, 2.33), win(r, 1.0, 1.9, 4.05, 5.67, dark=1), win(r, 3.05, 3.94, 4.05, 5.67)]
    v1, v2 = box(7.1, 3.87, 8.75, 5.5), box(7.0, 1.05, 8.75, 2.28); r.face('glassl', v1, -.08, '#3c4241'); r.face('glassl', v2, -.08, '#4d625d')
    for v_, c_, nx in ((v1, FR, 4), (v2, '#3f6f68', 3)):
        x0, y0, x1, y1 = v_.bounds; r.edges('trim', v_, -.08, .02, c_, inward=True); [r.box('trim', x0+(x1-x0)*i/nx-.02, x0+(x1-x0)*i/nx+.02, y0, y1, -.08, -.03, c_) for i in range(1, nx)]; r.box('trim', x0, x1, y0+(y1-y0)*.62, y0+(y1-y0)*.62+.04, -.08, -.03, c_); r.bevel('trim', v_.buffer(.12, join_style=2).difference(v_), 0, .035, .01, CS if c_ == FR else '#7f8579')
    [r.box('sign', a, a+.21, 1.45, 1.75, -.075, -.07, '#dfe2e0') for a in (7.45, 8.05, 8.4)]
    r.wall(W, box(0, 0, D, E+.05), SD, q+[v1, v2, box(9.4, -.1, 17.0, 5.6)], step=.8); low(r, 9.4); [pil(r, a, c) for a, c in ((0, .32), (6.3, 6.65), (D-.32, D))]
    # пристройка со входом
    X2, E2 = 3.3, 5.85; g = S(L, -9.4, 'f'); d1, d2 = box(.25, .02, 1.05, 2.1), box(1.4, .02, 2.62, 2.1); q = [win(g, .62, 1.46, 3.78, 5.25, dark=1, low=0)]; g.wall(W, box(0, 0, X2, E2+.05), SD, q+[d1, d2], step=.7); low(g, X2); pil(g, X2-.34, X2, E2)
    g.face('dark', d1, -.5, '#191614'); g.box('boards', .25, .8, .02, 2.05, -.05, .0, '#8a4a38'); g.face('boards', d2, -.05, '#8f4d3a'); [g.edges('trim', d_, -.06, .03, '#7b7966', inward=True) for d_ in (d1, d2)]; g.box('trim', 1.99, 2.03, .02, 2.1, -.05, -.02, '#5a2d22'); g.box('sign', .38, .58, 1.15, 1.45, .0, .07, '#39618f'); g.box('sign', 2.2, 2.38, 1.35, 1.65, -.05, .02, '#39618f'); g.box('concrete', 0, 2.8, -.4, 0, 0, 1.1, '#8b877c')
    P_ = lambda x, y, z: g.W([(x, y, z)])[0]; both(k, [P_(-.6, 2.4, 1.35), P_(2.95, 2.4, 1.35), P_(2.95, 3.02, .02), P_(0, 3.02, .02)], '#6f6e63', 'slate', '#5c4f3c'); g.quad('zinc', (0, 2.98, .1), (2.95, 2.98, .1), (2.95, 3.16, .02), (0, 3.16, .02), '#98a0a4'); g.box('boards', -.5, 2.95, 2.3, 2.38, 1.2, 1.28, '#5c4f3c', back=True); [g.tube('iron', [(x, 2.36, 1.2), (x, 1.5, .04)], .035, '#5c4f3c', 4) for x in (.12, 1.25, 2.8)]
    h = S(L+X2, -9.4, 'r'); w2 = 7.6; q = [win(h, a, a+.85, 3.75, 5.2, low=0) for a in (2.9, 5.2)]; h.wall(W, box(0, 0, w2, E2+.05), SD, q, step=.8); low(h, w2); [pil(h, a, a+.32, E2) for a in (0, 2.2, w2-.32)]; h = S(L+X2, -17.0, 'b'); h.wall(W, box(0, 0, X2, E2+.05), SD, step=1); low(h, X2)
    ze2, ue, i_ = 6.12, L+X2+.62, L-.3; a0, a1, b0, b1_ = -8.75, -17.65, -10.9, -15.4; zt = 7.0; RQ = lambda *p: both(k, [Q(*x) for x in p], '#74736b', 'slate', SF)
    RQ((ue, a0, ze2), (ue, a1, ze2), (i_, b1_, zt), (i_, b0, zt)); RQ((i_, a0, ze2), (ue, a0, ze2), (i_, b0, zt)); RQ((ue, a1, ze2), (i_, a1, ze2), (i_, b1_, zt)); ridge(k, Q(ue, a0, ze2), Q(i_, b0, zt), '#a3abb0', .05); ridge(k, Q(ue, a1, ze2), Q(i_, b1_, zt), '#a3abb0', .05)
    both(k, [Q(L, -9.4, E2), Q(L+X2, -9.4, E2), Q(ue, a0, ze2-.04), Q(L, a0, ze2-.04)], SF, 'boards', SF); both(k, [Q(L+X2, -9.4, E2), Q(L+X2, -17.0, E2), Q(ue, a1, ze2-.04), Q(ue, a0, ze2-.04)], SF, 'boards', SF)
    # левая пристройка за берёзами и сам левый бок
    XL, dA, dB = 6.25, -7.2, -14.4; g = S(-XL, dA, 'f'); q = [win(g, a, a+.85, y0, y1) for a in (.75, 2.35, 3.95) for y0, y1 in ((.87, 2.5), (4.1, 5.75))]; g.wall(W, box(0, 0, XL, E+.05), WL, q, step=.7); low(g, XL); pil(g, 0, .32); h = S(-XL, dB, 'l'); w3 = dA-dB
    q = [win(h, a, a+.85, y0, y1) for a in (1.2, 3.2, 5.2) for y0, y1 in ((.87, 2.5), (4.1, 5.75))]; h.wall(W, box(0, 0, w3, E+.05), SD, q, step=.8); low(h, w3); [pil(h, a, a+.32) for a in (0, w3-.32)]; h = S(0, dB, 'b'); h.wall(W, box(0, 0, XL, E+.05), SD, step=1); low(h, XL)
    l = S(0, -D, 'l'); q = [win(l, D-s_-.45, D-s_+.45, y0, y1, dark=1) for s_ in (1.75, 4.6) for y0, y1 in ((.87, 2.5), (4.1, 5.75))]; l.wall(W, box(0, 0, D, E+.05), SD, q+[box(D+dB+.05, -.1, D+dA-.05, E)], step=.8); low(l, D); [pil(l, a, a+.32) for a in (0, D-.32)]; b = S(L, -D, 'b'); q = [win(b, a, a+.9, y0, y1) for a in (1.4, 4.9, 8.4) for y0, y1 in ((.87, 2.5), (4.1, 5.75))]; b.wall(W, box(0, 0, L, E+.05), SD, q, step=1); low(b, L)
    # шиферная вальма, свес подшит доской с наклоном
    o, ze, m = .7, 6.92, .42; xm = L/2; hw = xm+o; zr = ze+hw*m; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; A, B_ = Q(xm, o-hw, zr), Q(xm, -D-o+hw, zr)
    for t_ in ([c[0], c[1], A], [c[1], c[2], B_, A], [c[2], c[3], B_], [c[3], c[0], A, B_]): both(k, t_, SL, 'slate', SF)
    for i, h_ in ((0, A), (1, A), (2, B_), (3, B_)): ridge(k, c[i], h_, '#a3abb0', .055)
    ridge(k, A, B_, '#a3abb0', .06); wq = [Q(0, 0, E), Q(L, 0, E), Q(L, -D, E), Q(0, -D, E)]; cq = [Q(-o, o, ze-.05), Q(L+o, o, ze-.05), Q(L+o, -D-o, ze-.05), Q(-o, -D-o, ze-.05)]; [both(k, [wq[i], wq[(i+1) % 4], cq[(i+1) % 4], cq[i]], SF, 'boards', SF) for i in range(4)]
    ya, yb, ux = dA+o, dB-o, -XL-o; hh = (ya-yb)/2; ym = (ya+yb)/2; z3 = ze+hh*m; RQ((ux, yb, ze), (ux, ya, ze), (ux+hh, ym, z3)); RQ((ux, ya, ze), (-o, ya, ze), (-o+hh, ym, z3), (ux+hh, ym, z3)); RQ((-o, yb, ze), (ux, yb, ze), (ux+hh, ym, z3), (-o+hh, ym, z3)); [ridge(k, Q(ux, y_, ze), Q(ux+hh, ym, z3), '#a3abb0', .05) for y_ in (ya, yb)]; ridge(k, Q(ux+hh, ym, z3), Q(-o+hh, ym, z3), '#a3abb0', .055)
    pw, pc = [(0, dA), (-XL, dA), (-XL, dB), (0, dB)], [(-o, ya), (ux, ya), (ux, yb), (-o, yb)]; [both(k, [Q(*pw[i], E), Q(*pw[i+1], E), Q(*pc[i+1], ze-.05), Q(*pc[i], ze-.05)], SF, 'boards', SF) for i in range(3)]
    for u, d, w_, z1 in ((4.0, -6.4, .62, 10.0), (6.2, -14.3, .7, 10.45), (-1.6, -11.6, .5, 9.6)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('zinc', -w_/2-.06, w_/2+.06, 8.0, z1-.75, -w_/2-.06, w_/2+.06, '#8e979b', back=True); g.box('brickp', -w_/2, w_/2, 8.0, z1, -w_/2, w_/2, '#8a6454', back=True); g.box('brickp', -w_/2-.05, w_/2+.05, z1-.14, z1, -w_/2-.05, w_/2+.05, '#7d5a4b', back=True)


def b67(k):
    """Красная 67: маленький одноэтажный дом под серо-зелёной доской, пять окон в красных резных наличниках с белым узором, вальмовая красная железная крыша, справа поднятая часть под своим щипцом.
    Решено по 46.298352,60.763728 и 46.298127,60.763837 (2025) и спутнику z=21. Бока закрыты заборами и деревьями, задняя сторона не видна: окна там условные."""
    Z = ZB['b67']; f, Q, S = wall_frame(k, (-275.8, 397.85), 134.6, Z); L, D, E, W = 10.2, 12.2, 2.8, 'boards'; WL, LO, RD, WH, R1, R2, GB, SF = '#747860', '#6a6a58', '#7a2a27', '#e9e6df', '#a05f4e', '#7b5e53', '#8f8a80', '#6f6a5c'
    def base(g, w): g.box('boards', 0, w, -.75, -.2, 0, .04, LO, step=2); g.box('concrete', 0, w, -1.8, -.75, -.05, .03, '#6f6a60', step=2); [g.box('boards', x, x+.14, -.2, E, 0, .03, '#6c7059') for x in (0, w-.14)]
    def win(g, x0, x1, y0, y1, lace=True):
        x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, 1, (), frame=WH, depth=.07, sill=None, reveal=WH, wallmat='trim'); g.box('trim', x-.025, x+.025, y0, y1, -.07, -.015, WH); g.box('trim', x0, x1, y0+h*.66, y0+h*.66+.045, -.07, -.018, WH)
        c = .13; o_ = box(x0-c, y0-.2, x1+c, y1+.2); g.bevel('trim', o_.difference(q), 0, .05, .012, RD); g.box('trim', x0-c-.03, x1+c+.03, y1+.2, y1+.24, 0, .09, RD); g.box('trim', x0-c-.02, x1+c+.02, y0-.24, y0-.2, 0, .08, RD)
        if not lace: return q
        D_ = lambda cx, cy, a, b_: Polygon([(cx-a, cy), (cx, cy-b_), (cx+a, cy), (cx, cy+b_)])
        for v in (x0-c/2, x1+c/2): [g.prism('trim', D_(v, y0+h*t_, .035, h*.2), .05, .056, WH) for t_ in (.27, .74)]; g.prism('trim', D_(v, y0+h*.5, .03, .05), .05, .058, '#4a1f1d'); g.prism('trim', D_(v, y0-.11, .045, .055), .05, .056, WH)
        [g.prism('trim', D_(x+t_*w*.27, y0-.11, w*.2, .03), .05, .056, WH) for t_ in (-1, 1)]; g.prism('trim', D_(x, y0-.11, .04, .05), .05, .057, WH)
        n = 9; b_ = shapely.union_all([box(x0-c+.02, y1+.03, x1+c-.02, y1+.055)]+[ellipse(x0-c+.06+(w+2*c-.12)*i/(n-1), y1+.075, .033, .03+.045*(1-abs(2*i/(n-1)-1)), 8) for i in range(n)]); g.prism('trim', b_, .05, .062, WH); return q
    q = [win(f, a, c, .34, 1.83) for a, c in ((.81, 1.75), (2.53, 3.45), (4.79, 5.75), (6.53, 7.43), (8.24, 9.13))]; f.wall(W, box(0, -.2, L, E+.05), WL, q, step=.7); base(f, L)
    f.box('sign', .2, .56, 1.22, 1.62, 0, .02, '#e4e5e2'); f.text('sign', '67', .38, 1.32, .2, .024, '#2b3040'); f.box('trim', 8.0, 8.04, -.2, E, 0, .012, '#5e614f'); f.box('trim', 9.5, 9.54, 2.0, E, 0, .012, '#5e614f'); f.tube('iron', [(9.62, 2.22, .03), (10.0, 2.48, .16)], .02, '#6b6152', 5); [f.lathe('zinc', [(.03, 0), (.045, .03), (.03, .08), (.01, .1)], x, z_, '#dfe3e2', 8, y=y_) for x, y_, z_ in ((9.68, 2.12, .06), (10.0, 2.5, .16))]
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); q = [win(r, a, a+.9, .34, 1.83, False) for a in (1.4, 9.4)]; r.wall(W, box(0, -.2, D, E+.05), WL, q, step=.8); base(r, D); q = [win(l, D-s_-.45, D-s_+.45, .34, 1.83, False) for s_ in (1.8, 4.4, 8.0)]; l.wall(W, box(0, -.2, D, E+.05), WL, q, step=.8); base(l, D); b.wall(W, box(0, -.2, L, E+.05), WL, step=1); base(b, L)
    # вальма: перед и правый скат красные, левый и задний потемнели
    o, ze, m = .5, 3.07, .5; xm = L/2; hw = xm+o; zr = ze+hw*m; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; A, B_ = Q(xm, o-hw, zr), Q(xm, -D-o+hw, zr)
    for t_, cl in (([c[0], c[1], A], R1), ([c[1], c[2], B_, A], R1), ([c[2], c[3], B_], R2), ([c[3], c[0], A, B_], R2)): tin(k, t_, cl, SF, .62)
    for i, h_ in ((0, A), (1, A), (2, B_), (3, B_)): ridge(k, c[i], h_, '#8f5848', .04)
    ridge(k, A, B_, '#8f5848', .05)
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o), (S(-o, -D-o, 'l'), D+2*o)): g.box('trim', 0, w, E+.02, ze-.01, -.05, 0, GB, step=2); g.box('boards', 0, w, E-.02, E+.03, -o, 0, SF, step=2)
    # поднятая часть справа: щипец вбок
    d0, d1, e1 = -4.0, -7.6, 4.62; dm = (d0+d1)/2; zq = 5.72; ux = L+.45; g = S(L, 0, 'r'); g.wall(W, Polygon([(-d0, E), (-d1, E), (-d1, e1), (-dm, zq-.12), (-d0, e1)]), '#5d5b4c', step=.8); g.box('trim', -dm-.35, -dm+.35, 3.5, 4.3, 0, .03, '#4a463b'); g.face('glassl', box(-dm-.27, 3.58, -dm+.27, 4.22), .035, '#4c5355')
    h = S(xm, d0, 'f'); h.wall(W, box(0, 3.4, L-xm, e1), '#4f4a3f', step=.8); h = S(L, d1, 'b'); h.wall(W, box(0, 3.4, L-xm, e1), '#4f4a3f', step=.8)
    for s_, cl in ((1, R1), (-1, R2)): de = dm+s_*2.2; ze_ = zq-2.2*(zq-e1)/1.8; tin(k, [Q(xm-.2, de, ze_), Q(ux, de, ze_), Q(ux, dm, zq), Q(xm-.2, dm, zq)], cl, SF, .62)
    ridge(k, Q(xm-.2, dm, zq), Q(ux, dm, zq), '#8f5848', .04); g = S(ux, 0, 'r')
    for s_ in (-1, 1): g.prism('trim', Polygon([(-dm+s_*2.2, zq-2.2*(zq-e1)/1.8-.02), (-dm, zq+.02), (-dm, zq-.14), (-dm+s_*2.05, zq-2.2*(zq-e1)/1.8-.02)]).buffer(0), -.03, .02, '#6a6154')
    for u, d, z1, w_ in ((4.75, -4.4, 6.75, .5), (6.0, -7.3, 6.5, .5)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('brickp', -w_/2, w_/2, 4.6, z1, -w_/2, w_/2, '#b9ab93', back=True); g.box('brickp', -w_/2-.05, w_/2+.05, z1-.14, z1, -w_/2-.05, w_/2+.05, '#a8987f', back=True)


def lace(g, x0, x1, y0, y1, col='#e8e5dd', shutter=False):
    """Резной белый наличник: ушки из завитков по углам, высокий кокошник, провисающий низ; мелкие сквозные дырки."""
    xm, w = (x0+x1)/2, x1-x0; q = box(x0, y0, x1, y1); C_ = lambda x, y, r: ellipse(x, y, r, r, 10); P = [box(x0-.09, y0-.09, x1+.09, y1+.09)]; H = []
    for v, e in ((x0, -1), (x1, 1)):
        for ya, k_ in ((y1+.06, -1), (y0-.03, 1)):
            for i, r in enumerate((.085, .08, .07, .055)): c = (v+e*(.13-.012*i), ya+k_*.115*i); P.append(C_(*c, r)); H.append(C_(*c, .02))
    n = 7 if w > 1 else 5
    for i in range(n):
        t_ = 2*i/(n-1)-1; a = 1-abs(t_); x = xm+t_*(w/2+.05); r = .075+.03*a
        for j in range(1+int(a*2.4)): c = (x, y1+.13+a*.26-j*.13); P.append(C_(*c, r)); H.append(C_(*c, .024))
        c = (x, y0-.11-.09*math.sqrt(max(a, 0))); P += [C_(*c, .07), box(x-.05, c[1], x+.05, y0)]; H.append(C_(*c, .02))
    if shutter: P = [p_ for p_ in P if p_.centroid.y < y1+.02 or p_.bounds[3] > y1+.14 or p_.area > .3]
    g.prism('trim', shapely.union_all(P).difference(shapely.union_all(H)).difference(q), 0, .035, col); return q


def b64a(k):
    """Красная 64А, «Росгосстрах»: ярко-синий обшитый дом, белые углы и карниз, резные белые наличники, рольставни внизу, вывеска, три люка в подвал, вход справа под навесом, сзади поперечная часть.
    Решено по 46.297920,60.763930 (азимуты 215 и 265), 46.297720,60.764030 и 46.297380,60.764190 (2025) и спутнику z=21. Задняя сторона и пристройка сзади видны только сверху: высоты и окна там условные."""
    Z = ZB['b64a']; f, Q, S = wall_frame(k, (-311.15, 403.06), 314.66, Z); L, D1, D, E, W = 8.45, 6.3, 12.2, 6.05, 'boards'; BL, WH, RF, BK, SH = '#3b87c6', '#dddcd6', '#b4bec5', '#8c5f4a', '#d6d4cf'; UR = 12.7
    def skirt(g, w): g.box('brick', 0, w, -1.3, .08, -.04, .0, BK, step=2); g.box('trim', 0, w, .2, .34, 0, .03, WH, step=2); g.quad('metal', (-.03, .1, .13), (w+.03, .1, .13), (w+.03, .22, .02), (-.03, .22, .02), '#b9bdbc')
    def cor(g, w, y1=E): [g.box('trim', x, x+.26, .2, y1, 0, .04, WH) for x in (0, w-.26)]
    def up(g, x0, x1, y0=4.3, y1=5.42, lc=True): q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, 2, (), frame='#efefec', depth=.05, sill=None, reveal='#efefec', wallmat='trim', colw=(.58, .42)); lace(g, x0, x1, y0, y1) if lc else g.bevel('trim', box(x0-.1, y0-.1, x1+.1, y1+.1).difference(q), 0, .03, .01, WH); return q
    def dn(g, x0, x1, y0=1.16, y1=2.55): lace(g, x0, x1, y0, y1, shutter=True); shut(g, x0, x1, y0, y1, SH, '#dad8d2', .06)
    q = [up(f, a, a+1.2) for a in (1.31, 3.6, 5.98)]; f.wall(W, box(0, .1, L, E+.3), BL, q, step=.7); [dn(f, a, a+1.5) for a in (1.12, 3.46, 5.86)]; cor(f, L); skirt(f, L)
    f.box('sign', 1.15, 7.4, 3.03, 3.76, .02, .1, '#dfdcdb'); f.text('sign', 'РОСГОССТРАХ', 4.28, 3.14, .52, .16, '#bf2833', maxw=4.1); f.box('sign', .28, .42, 3.05, 3.25, 0, .06, '#dcdcd8'); f.box('sign', .32, .38, 3.14, 3.2, .06, .07, '#b52a2a'); f.box('dark', 4.1, 4.4, 3.86, 3.95, .05, .2, '#2a2c2e')
    for a in (1.05, 3.4, 5.85):                                                                    # люки в подвал: наклонная крышка на кирпичном коробе
        b_ = a+1.5; f.box('brick', a+.05, b_-.05, -.8, .1, 0, 1.4, BK, back=False); f.quad('metal', (a, .14, 1.5), (b_, .14, 1.5), (b_, .4, .05), (a, .4, .05), '#8f979b'); f.box('metal', a, b_, .1, .14, 1.45, 1.5, '#7f878b'); [S(x, 1.4, 'r' if v > 0 else 'r').quad('brick', *(((0, -.1, 0), (1.4, -.1, 0), (1.4, .38, 0), (0, .13, 0))[::v]), BK) for x, v in ((b_-.05, 1), (a+.05, -1))]
    # юго-восточный бок целиком до задней части, s от улицы; остальные стены
    l = S(0, -D, 'l'); q = [up(l, D-2.47, D-1.27), up(l, D-7.75, D-6.95)]; l.wall(W, box(0, .1, D, E+.3), BL, q, step=.8); dn(l, D-2.7, D-1.2, 1.2, 2.48); dn(l, D-7.9, D-7.05, 1.2, 2.48); cor(l, D); skirt(l, D); l.box('iron', D-.62, D-.58, .3, 2.6, 0, .04, '#2a6fae')
    r = S(L, 0, 'r'); d_ = box(3.0, .55, 4.25, 2.7); r.wall(W, box(0, .1, D1, E+.3), BL, [up(r, .4, 1.6), d_], step=.8); dn(r, .35, 1.6, 1.16, 2.5); r.box('trim', 0, .26, .2, E, 0, .04, WH); skirt(r, D1); r.face('metal', d_, -.05, '#3a2a26'); r.box('dark', 3.6, 3.64, .55, 2.7, -.05, -.03, '#1d1614'); r.box('sign', 2.55, 2.85, 1.5, 1.95, 0, .02, '#cfd3d5')
    g = S(L, -D1, 'f'); w = UR-L; q = [up(g, .5, 1.1)]; g.wall(W, box(0, .1, w, E+.3), BL, q, step=.7); g.box('trim', w-.26, w, .2, E, 0, .04, WH); skirt(g, w); g.box('sign', 2.1, 3.98, 2.42, 5.2, .02, .05, '#dfe2e4'); [g.box('sign', 2.25, 3.0+.15*(i % 2), 4.85-.33*i, 4.93-.33*i, .05, .054, '#5a6bb0') for i in range(6)]; [g.box('sign', 3.35, 3.85, y, y+.3, .05, .054, c_) for y, c_ in ((4.6, '#8d959b'), (3.85, '#a9b0b5'), (3.35, '#d9b84a'), (2.95, '#7f8a92'))]; g.box('sign', 2.25, 3.8, 2.75, 2.88, .05, .054, '#7a3f78')
    h = S(UR, -D1, 'r'); w = D-D1; h.wall(W, box(0, .1, w, E+.3), BL, step=.8); cor(h, w); skirt(h, w); [(h.box('trim', .8, 1.42, y, y+.56, 0, .035, WH), h.face('glassl', box(.92, y+.12, 1.3, y+.44), .037, '#4a5256'), h.box('trim', 1.09, 1.13, y+.12, y+.44, .037, .045, WH)) for y in (4.78, 1.8)]
    b = S(UR, -D, 'b'); q = [up(b, a, a+1.1, y0, y0+1.2, False) for a in (1.2, 3.4, 10.5) for y0 in (1.25, 4.25)]; b.wall(W, box(0, .1, UR, E+.3), BL, q, step=.8); cor(b, UR); skirt(b, UR)
    # крыши: передняя часть щипцом к улице, задняя поперёк, гребни сходятся
    o, ze = .48, 6.5; xm = L/2; zr = 8.45; dm = -(D1+D)/2; hw, hd = xm+o, (D-D1)/2+o; T = lambda *p_: tin(k, [Q(*q_) for q_ in p_], RF, WH, .62); u0, u1 = -o, UR+o; ya = -D1+o
    T((-o, o, ze), (xm, o, zr), (xm, dm, zr), (-o, ya, ze)); T((L+o, o, ze), (xm, o, zr), (xm, dm, zr), (L+o, ya, ze)); T((u0, ya, ze), (xm, dm, zr), (u0, dm, zr)); T((L+o, ya, ze), (u1, ya, ze), (u1, dm, zr), (xm, dm, zr)); T((u0, -D-o, ze), (u1, -D-o, ze), (u1, dm, zr), (u0, dm, zr))
    ridge(k, Q(xm, o, zr), Q(xm, dm, zr), '#aab4bb', .05); ridge(k, Q(u0, dm, zr), Q(u1, dm, zr), '#aab4bb', .05)
    f.wall(W, Polygon([(0, E+.3), (L, E+.3), (xm, zr-.12)]), '#337bb8', step=.7); f.box('dark', xm-.28, xm+.28, 7.15, 7.6, 0, .015, '#1f3040'); [f.box('boards', xm-.28, xm+.28, 7.2+.1*i, 7.24+.1*i, .015, .05, '#2f74ae') for i in range(4)]
    f.quad('metal', (-o, ze, o), (L+o, ze, o), (L+o-.2, ze+.12, 0), (-o+.2, ze+.12, 0), '#a9b2b7')
    for g, a_, b_ in ((f, -o, L+o), (S(L, -D1, 'f'), o, UR-L+o), (S(0, -D, 'l'), -o, D+o), (S(L, 0, 'r'), -o, D1-o), (S(UR, -D1, 'r'), -o, D-D1+o), (S(UR, -D, 'b'), -o, UR+o)): g.box('trim', a_, b_, E+.1, ze-.02, o-.05, o, WH, step=2); g.box('trim', a_, b_, E+.06, E+.12, 0, o, WH, step=2); g.box('trim', a_+o, b_-o, E-.12, E+.08, 0, .06, WH, step=2) if b_-a_ > 2*o else None
    for v in (-1, 1): f.prism('trim', Polygon([(xm+v*hw, ze-.0), (xm, zr+.02), (xm, zr-.2), (xm+v*(hw-.4), ze-.0)]).buffer(0), o-.03, o+.02, WH)
    for g, v in ((S(0, -D, 'l'), -1), (S(UR, -D1, 'r'), 1)):
        w = D-D1; c = w/2; g.wall(W, Polygon([(0, E+.3), (w, E+.3), (c, zr-.12)]), BL, step=.8); [g.prism('trim', Polygon([(c+e*(c+o), ze), (c, zr+.02), (c, zr-.2), (c+e*(c+o-.32), ze)]).buffer(0), o-.03, o+.02, WH) for e in (-1, 1)]
    for u, d, z1 in ((1.1, -5.6, 8.3), (10.8, -7.5, 8.9)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('zinc', -.24, .24, 6.6, z1, -.24, .24, '#9ba5ac', back=True); g.box('zinc', -.3, .3, z1, z1+.06, -.3, .3, '#7f898f', back=True)
    # вход справа: галерея с тремя арками на столбах, дальше закрытая часть с окном; один пологий скат
    X = 2.5; h = S(L+X, 0, 'r'); wd = D1; cl = ((0, .24), (1.02, 1.22), (2.12, 2.32), (3.2, 3.4)); ar = shapely.union_all([arch((a1+b0)/2, .3, b0-a1, 2.35, .42, 12) for (_, a1), (b0, _) in zip(cl, cl[1:])]); v = Polygon([(0, .3), (3.4, .3), (3.4, 3.2), (0, 3.2)]).difference(ar)
    h.prism('boards', v, -.18, 0, BL); m = Frame(k, Q(L+X-.18, -3.4, 0)[:2], -np.array(h.t), Z); m.face('boards', affinity.scale(v, -1, 1, origin=(1.7, 0)), 0, '#2f6fa6')
    h.wall(W, box(3.3, .1, wd, 3.2), BL, step=.8); dn(h, 3.95, 5.3, 1.05, 2.35); h.box('trim', 3.32, 3.56, .1, 2.6, 0, .05, WH); h.box('trim', 3.3, wd, .2, .34, 0, .03, WH); h.box('brick', 3.3, wd, -1.3, .08, -.04, 0, BK); m = S(L, -3.4, 'f'); m.wall(W, box(0, .1, X, 3.5), '#2f6fa6', step=.8)
    g = S(L, 0, 'f'); g.box('boards', X-.24, X, -.5, 2.7, -.2, 0, BL); g.wall(W, Polygon([(0, 2.75), (X, 2.75), (X, 3.2), (0, 3.7)]), BL, step=.6)
    for i in range(3): h.box('concrete', .02, 3.3, -.7, -.2+.22*i, -X+.05, -.32*i+.12, ('#8b8a84', '#8a4a3a', '#8a4a3a')[i], back=False)
    tin(k, [Q(L-.02, .42, 3.72), Q(L+X+.4, .42, 3.2), Q(L+X+.4, -D1+.02, 3.2), Q(L-.02, -D1+.02, 3.72)], RF, WH, .62); e = S(L, .42, 'f'); e.prism('trim', Polygon([(0, 3.7), (X+.4, 3.18), (X+.4, 3.02), (0, 3.54)]), -.04, 0, WH); S(L+X+.4, .42, 'r').box('trim', 0, D1+.4, 3.02, 3.18, -.04, 0, WH, step=2)
    # пристройка сзади
    a0, a1, dz = 3.5, 7.4, 5.8; g = S(a0, -D-dz, 'l'); g.wall(W, box(0, 0, dz, 3.1), BL, [up(g, 2.2, 3.3, 1.2, 2.4, False)], step=.8); skirt(g, dz); g = S(a1, -D, 'r'); g.wall(W, box(0, 0, dz, 3.1), BL, step=.8); skirt(g, dz); g = S(a1, -D-dz, 'b'); w = a1-a0; g.wall(W, Polygon([(0, 0), (w, 0), (w, 3.1), (w/2, 4.3), (0, 3.1)]), BL, step=.8); skirt(g, w)
    c = (a0+a1)/2; [tin(k, [Q(c+v*2.35, -D, 2.95), Q(c+v*2.35, -D-dz-.4, 2.95), Q(c, -D-dz-.4, 4.4), Q(c, -D, 4.4)], RF, WH, .62) for v in (-1, 1)]


def b65(k):
    """Красная 65: двухэтажный некрашеный дощатый дом под вальмовой железной крышей, пояса стоячей доски под окнами, белёные трубы с колпаками, со двора вход под навесом.
    Решено по 46.297920,60.763930 и 46.297720,60.764030 (2025) и спутнику z=21. Верх лица закрыт рябиной и берёзами; бок к дому 67 виден сквозь ветки с 46.298127,60.763837, задний торец не виден: окна там по шагу."""
    Z = ZB['b65']; f, Q, S = wall_frame(k, (-298.12, 419.75), 135.23, Z); L, D, E, W = 12.2, 19.2, 5.5, 'boards'; WL, SD, VB, LO, CS, FR, FS, RF, SF = '#817a64', '#7f785f', '#79735e', '#66614f', '#8d8577', '#583a31', '#7e8a84', '#b1bcc3', '#a8a596'
    def vert(g, w, y0, y1, col, x0=0): g.box('boards', x0, w, y0, y1, 0, .02, col, step=2); [g.box('boards', x, x+.012, y0, y1, .02, .026, '#5b5646') for x in np.arange(x0+.16, w, .19)]
    def dress(g, w): vert(g, w, -.6, .64, LO); vert(g, w, 2.24, 3.4, VB); g.box('concrete', 0, w, -1.6, -.6, -.05, .05, '#77736a', step=2); [g.box('trim', 0, w, y, y+.05, 0, .05, '#8b846f', step=2) for y in (.64, 2.2, 3.38)]; [g.box('boards', x, x+.12, .64, E, 0, .03, '#8b846f') for x in (0, w-.12)]
    def win(g, x0, x1, y0, y1, white=False, dark=None):
        fc = '#e9e9e5' if white else FR; q = swin(g, x0, x1, y0, y1, '#cfccc3' if white else CS, fc, .0001 if white else .34, .0001 if white else .34, dark=dark, case=.12, sill=False); g.box('zinc', x0-.12, x1+.12, y0-.15, y0-.12, 0, .07, '#8b8577')
        return q
    U = ((1.26, 2.07, 0), (3.16, 4.0, 0), (5.16, 5.98, 0), (7.56, 8.4, 1), (9.86, 10.62, 1)); q = [win(f, a, c, .76, 2.08, w_) for a, c, w_ in U]+[win(f, a, c, 3.55, 4.86, w_) for a, c, w_ in U]; f.wall(W, box(0, -.6, L, E+.05), WL, q, step=.7); dress(f, L); f.box('boards', 3.04, 3.09, -.4, 5.3, .02, .06, '#8b846f')
    f.box('sign', .38, .7, 1.48, 1.92, .0, .02, '#c9cbc8'); f.text('sign', '65', .54, 1.6, .2, .024, '#55595a'); f.box('sign', .2, .87, .9, 1.38, 0, .03, '#c23b2c'); f.box('sign', .25, .82, 1.02, 1.24, .03, .034, '#d8bf3c'); f.text('sign', 'ВНИМАНИЕ', .535, 1.27, .075, .036, '#f1e9d8', maxw=.55); f.text('sign', 'НЕ СТАВИТЬ', .535, .93, .07, .036, '#f1e9d8', maxw=.55)
    # двор, северо-западный бок: s от улицы
    l = S(0, -D, 'l'); I = lambda a, c: (D-c, D-a); q = [win(l, *I(a, c), .76, 2.06) for a, c in ((1.32, 2.22), (7.8, 8.45), (17.5, 18.6))]+[win(l, *I(a, c), y0, y1, w_) for a, c, y0, y1, w_ in ((1.32, 2.2, 3.62, 5.02, 1), (5.3, 6.9, 3.55, 4.98, 1), (7.9, 8.55, 3.5, 4.88, 0), (9.5, 10.3, 3.5, 4.88, 0), (11.8, 13.4, 3.5, 4.9, 0), (14.3, 15.1, 3.5, 4.9, 0), (18.0, 18.8, 3.5, 4.88, 1))]+[win(l, *I(5.3, 6.9), .76, 2.06)]
    dr = box(*(lambda a: (a[0], -.3, a[1], 1.85))(I(9.2, 10.2))); l.wall(W, box(0, -.6, D, E+.05), SD, q+[dr], step=.8); dress(l, D); l.face('boards', dr, -.1, '#4a3228'); l.edges('trim', dr, -.1, .06, '#5b5042', inward=True); l.box('metal', D-14.1, D-13.55, 4.45, 4.95, .02, .3, '#d5d6d1'); l.box('sign', D-5.05, D-4.1, .75, 1.35, .02, .05, '#a9bcc8'); l.tube('zinc', [(D-13.8, 2.0, .06), (D-13.8, 4.4, .06)], .05, '#7f8a92', 6)
    pa, pb, pw = D-10.75, D-8.35, 2.1; P_ = lambda x, y, z: l.W([(x, y, z)])[0]; both(k, [P_(pa-.15, 2.0, pw+.35), P_(pb+.15, 2.0, pw+.35), P_(pb+.15, 2.72, .02), P_(pa-.15, 2.72, .02)], '#a3aeb4', 'prof', '#6b6353')
    for x in (pa, pb):                                                                             # крыльцо: глухие дощатые щёки понизу, стойки, подкосы
        l.box('boards', x-.05, x+.05, -.55, 2.15, pw-.1, pw, '#5f5140', back=True)
        raw(k, 'boards', [P_(x, -.55, 0), P_(x, -.55, pw), P_(x, .75, pw), P_(x, .75, 0)], (l.t[0], l.t[1], 0), '#6b5f4e', [(0, 0), (2, 0), (2, 1.3), (0, 1.3)]); raw(k, 'boards', [P_(x, -.55, pw), P_(x, -.55, 0), P_(x, .75, 0), P_(x, .75, pw)], (-l.t[0], -l.t[1], 0), '#6b5f4e', [(0, 0), (2, 0), (2, 1.3), (0, 1.3)])
        l.tube('iron', [(x, 1.95, pw-.05), (x, 1.1, .05)], .035, '#5f5140', 4)
    l.box('boards', pa, pb, -.55, -.3, 0, pw, '#7a7060'); l.box('boards', pa+.4, pb-.4, -.6, -.42, pw, pw+.5, '#7a7060'); l.box('boards', pa+1.2, pb, -.3, 1.95, pw-.06, pw-.02, '#5b4a3a', back=True)
    r = S(L, 0, 'r'); q = [win(r, a, a+.85, y0, y1, 1) for a in (1.4, 3.7, 6.9, 9.6, 13.4, 14.9) for y0, y1 in ((.76, 2.06), (3.55, 4.88))]; r.wall(W, box(0, -.6, D, E+.05), '#8f8769', q, step=.8); dress(r, D); b = S(L, -D, 'b'); q = [win(b, a, a+.85, y0, y1) for a in (1.5, 4.4, 7.2, 10.0) for y0, y1 in ((.76, 2.06), (3.55, 4.88))]; b.wall(W, box(0, -.6, L, E+.05), SD, q, step=1); dress(b, L)
    # крыша
    o, ze, zr = .62, 5.86, 8.87; xm = L/2; hw = xm+o; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; A, B_ = Q(xm, o-hw, zr), Q(xm, -D-o+hw, zr)
    for t_ in ([c[0], c[1], A], [c[1], c[2], B_, A], [c[2], c[3], B_], [c[3], c[0], A, B_]): both(k, t_, RF, 'prof', SF)
    for i, h_ in ((0, A), (1, A), (2, B_), (3, B_)): ridge(k, c[i], h_, '#9eabb3', .05)
    ridge(k, A, B_, '#9eabb3', .06); zz = lambda d: ze+(zr-ze)*d/hw
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o), (S(-o, -D-o, 'l'), D+2*o)): g.box('metal', 0, w, ze-.24, ze-.01, -.04, 0, FS, step=2); g.box('boards', 0, w, E+.02, E+.08, -o, 0, SF, step=3); g.tube('zinc', [(.9, zz(.7)+.12, -.7), (w-.9, zz(.7)+.12, -.7)], .016, '#9aa3a8', 5)
    for u, d, z1 in ((3.06, -3.82, 8.95), (2.22, -6.86, 8.4), (2.38, -12.1, 8.5), (3.17, -15.1, 8.95)): stack(k, Q(u, d, 0)[:2], f.t, .62, 1.0, Z+zz(min(u+o, o-d, D+o+d))-.3, Z+z1)
    for u, d, sd in ((xm, -3.6, 'f'), (xm, -D+3.6, 'b')):                                          # слуховые окна на вальмах, с пологой крышей от гребня
        g = S(u, d, sd); w = .6; zf = zz(3.6+o); top = zf+.95; dp = (zr-.02-zf)/(zr-ze)*hw; g.wall('metal', box(-w, zf-.1, w, top), '#9fabb1', step=1); wq = box(-.3, zf+.2, .3, zf+.72); g.face('trim', box(-.38, zf+.12, .38, zf+.8), .01, '#d9dcda'); g.face('glassl', wq, .02, '#5d676c')
        G_ = lambda x, y, z: g.W([(x, y, z)])[0]; both(k, [G_(-w-.12, top, .25), G_(w+.12, top, .25), G_(w+.12, zr+.02, -dp), G_(-w-.12, zr+.02, -dp)], '#a6b2b9', 'prof', SF)
        for v in (-1, 1): raw(k, 'metal', [G_(v*w, zf-.1, 0), G_(v*w, top, 0), G_(v*w, zr, -dp)], (g.t[0]*v, g.t[1]*v, 0), '#97a3a9', [(0, 0), (1, 0), (1, 1)])


def b63v(k):
    """Красная 63 (Виноградова 16): угловой двухэтажный дом, обшитый голубой доской ёлочкой, лопатки с рамками, витые колонки у окон, пояса, железная вальмовая крыша, слуховое окно, кирпичные трубы. Окна затянуты плёнкой с напечатанными окнами, одно настоящее, одно забито досками.
    Решено по 46.297490,60.764140; 46.297250,60.764260 и 46.297500,60.764400 (2025) и спутнику z=21. Двор, пристройка за домом и дальний торец видны только сверху: стены там условные."""
    Z = ZB['b63v']; f, Q, S = wall_frame(k, (-323.10, 443.86), 135.47, Z); L, D, E = 17.06, 10.9, 5.18; F0, F1, LO, TR, PC, DK, RF, RB, SF = ('#515d66', '#333d45'), ('#6c889a', '#475a68'), '#675d53', '#857c6c', '#5f7280', '#2f3a42', '#7b483d', '#5a483f', '#a59d8c'
    B1, B2, B3, TP = (.2, 1.5), (1.64, 2.88), (3.0, 4.84), 4.93
    def herr(g, x0, x1, y0, y1, c, s=.16):                                                       # ёлочка: доски сходятся вверх к середине
        p = box(x0, y0, x1, y1); g.face('trim', p, .012, c[0]); m = (x0+x1)/2; w = (x1-x0)/2; w_ = w*.95; [[g.face('dark', e, .015, c[1]) for e in polys(LineString([(x0-.02, y-w_-.02), (m, y), (x1+.02, y-w_-.02)]).buffer(.014, cap_style=2).intersection(p))] for y in np.arange(y0+.05, y1+w_, s)]
    def pil(g, x0, x1, c):                                                                         # лопатка с тонкими рамками по ярусам
        g.box('boards', x0, x1, -.5, E, 0, .09, c[0]); [g.face('trim', box(x0+.06, a, x1-.06, b_).difference(box(x0+.1, a+.04, x1-.1, b_-.04)), .095, TR) for a, b_ in ((.3, 1.35), (1.78, 2.75), (3.25, 4.6))]; [g.box('trim', x0-.03, x1+.03, y, y+.07, 0, .13, TR) for y in (.12, 1.54, 2.9, 4.86)]
    def film(g, x0, x1, y0, y1, c0, kind=0):                                                       # плёнка с напечатанным окном; 1 настоящее пластиковое; 2 забито
        for x in (x0-.1, x1+.02): g.box('trim', x, x+.08, y0-.06, y1+.08, 0, .07, '#a39a88'); [g.face('dark', Polygon([(x, y), (x+.08, y+.07), (x+.08, y+.095), (x, y+.025)]), .074, '#6f6656') for y in np.arange(y0-.02, y1, .1)]
        if kind == 1: q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, 2, (), frame='#eceeec', depth=.05, sill=None, reveal='#eceeec', wallmat='trim', dark=1, colw=(.45, .55)); return q
        o = box(x0, y0, x1, y1)
        if kind == 2: g.face('boards', o, .03, '#a8775b'); [g.box('dark', x0, x1, y, y+.012, .03, .034, '#7d533d') for y in np.arange(y0+.12, y1, .13)]; return None
        g.box('trim', x0, x1, y0, y1, 0, .035, c0); h, m = y1-y0, (x0+x1)/2; g.face('trim', box(x0+.07, y1-.3*h, x1-.07, y1-.06), .037, '#5f8288')
        for a, b_, v in ((x0+.07, m-.04, 1), (m+.04, x1-.07, -1)): g.face('trim', box(a, y0+.18*h, b_, y1-.36*h), .037, '#8d9c9d'); g.face('trim', box(a, y0+.05, b_, y0+.16*h), .037, '#8d9c9d'); xi = b_ if v > 0 else a; g.face('trim', Polygon([(xi, y1-.38*h), (xi, y0+.06), (xi-v*.17, y0+.06)]), .039, '#5b767c')
        [g.box('trim', *q_, .037, .042, '#a9a9a1') for q_ in ((x0+.05, x1-.05, y1-.34*h, y1-.31*h), (m-.03, m+.03, y0+.05, y1-.34*h))]; return None
    def side(g, w, P, W1, W2, c, kinds={}):
        holes = []; ws = lambda A: [(a, b_) for a, b_ in A]
        for row, (y0, y1), yw in ((W1, B1, (.24, 1.47)), (W2, B3, (3.06, 4.81))):
            for i, (a, b_) in enumerate(row): q = film(g, a, b_, *yw, '#a5a69d' if row is W1 else '#9d9a89', kinds.get((row is W2, i), 0)); holes.append(q) if q is not None else None
            xs = sorted([(a, b_) for a, b_ in P]+[(a-.1, b_+.1) for a, b_ in row]); [herr(g, a1, b0, y0, y1, c) for (_, a1), (b0, _) in zip(xs, xs[1:]) if b0-a1 > .12]
        for (_, a1), (b0, _) in zip(P, P[1:]): n = max(1, sum(1 for a, b_ in W1 if a1 < a < b0)); [herr(g, a1+(b0-a1)*i/n, a1+(b0-a1)*(i+1)/n, *B2, c) for i in range(n)]
        g.wall('boards', box(0, -.1, w, E+.02), c[0], holes, step=.8); [pil(g, a, b_, c) for a, b_ in P]; g.box('boards', 0, w, -.55, .12, 0, .05, LO, step=2); [g.box('dark', 0, w, y, y+.015, .05, .056, '#433c35') for y in (-.4, -.22, -.05)]; g.box('concrete', 0, w, -1.5, -.55, -.05, .02, '#6f6a62', step=2)
        [g.box('trim', 0, w, y, y+.07, 0, .06, TR, step=2) for y in (.12, 1.54, 2.9, 4.86)]; [g.box('dark', 0, w, y, y+.012, .0, .014, c[1]) for y in (4.98, 5.07)]
    side(f, L, ((0, .42), (4.02, 4.39), (12.64, 12.98), (16.62, 17.06)), ((.88, 1.76), (2.55, 3.42), (5.0, 5.88), (7.04, 7.9), (9.11, 10.0), (11.17, 12.04), (13.56, 14.38), (15.29, 16.1)), ((.92, 1.78), (2.58, 3.42), (4.97, 5.88), (7.05, 7.93), (9.14, 10.02), (11.17, 12.04), (13.53, 14.36), (15.28, 16.13)), F0)
    l = S(0, -D, 'l'); side(l, D, ((0, .3), (3.5, 3.8), (10.5, D)), ((.52, 1.32), (2.15, 2.97), (4.56, 5.42), (6.95, 7.7), (9.27, 10.04)), ((.52, 1.33), (2.2, 3.03), (4.59, 5.48), (6.9, 7.79), (9.24, 10.09)), F1, {(False, 0): 2, (True, 2): 1})
    o_ = Polygon([(1.2, 2.18), (1.62, 2.18), (1.62, 2.5), (1.41, 2.62), (1.2, 2.5)]); f.prism('sign', o_, .0, .05, '#c9bfa0'); f.prism('sign', box(.98, 1.92, 1.84, 2.12), 0, .06, '#d2c9ab'); l.box('sign', 10.12, 10.46, 1.86, 2.24, .02, .05, '#e9ebec'); l.text('sign', '16', 10.29, 1.95, .2, .054, '#2c3442'); l.box('sign', 10.6, 10.8, .5, 1.12, .09, .11, '#d8b63a'); f.box('sign', 16.72, 16.86, 1.3, 1.44, .09, .1, '#c8762f')
    r, b = S(L, 0, 'r'), S(L, -D, 'b'); q = [window(r, x, y, .85, 1.5, 0, 1, (.3,), frame='#b9b6a4', depth=.07, sill=None, wallmat='trim') for x in (1.9, 4.4, 6.9, 9.2) for y in (.3, 3.1)]; r.wall('boards', box(0, -.1, D, E+.02), F0[0], q, step=.8); [pil(r, a, b_, F0) for a, b_ in ((0, .42), (D-.42, D))]
    q = [window(b, x, y, .85, 1.5, 0, 1, (.3,), frame='#b9b6a4', depth=.07, sill=None, wallmat='trim') for x in (8.6, 11.2, 13.8, 15.6) for y in (.3, 3.1)]; b.wall('boards', box(0, -.1, L, E+.02), F0[0], q, step=.8)
    for g, w in ((r, D), (b, L)): g.box('boards', 0, w, -.55, .12, 0, .05, LO, step=2); g.box('concrete', 0, w, -1.5, -.55, -.05, .02, '#6f6a62', step=2); [g.box('trim', 0, w, y, y+.07, 0, .06, TR, step=2) for y in (.12, 1.54, 2.9, 4.86)]
    # крыша
    o, ze, zr = .85, 5.45, 8.0; hw = D/2+o; dm = -D/2; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; A, B_ = Q(hw-o, dm, zr), Q(L+o-hw, dm, zr); zz = lambda d_: ze+(zr-ze)*d_/hw
    for t_, cl in (([c[0], c[1], B_, A], RF), ([c[1], c[2], B_], RF), ([c[2], c[3], A, B_], RB), ([c[3], c[0], A], RB)): tin(k, t_, cl, SF, 1.05)
    for i, h_ in ((0, A), (1, B_), (2, B_), (3, A)): ridge(k, c[i], h_, '#5f3a32', .035)
    ridge(k, A, B_, '#5f3a32', .04)
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o), (S(-o, -D-o, 'l'), D+2*o)): g.box('boards', 0, w, ze-.2, ze-.07, -.05, 0, '#857d6f', step=2); g.box('dark', 0, w, ze-.07, ze-.01, -.05, .01, '#3b2d28', step=2); g.box('boards', 0, w, E, E+.05, -o, 0, SF, step=3)
    g = S(7.25, -2.55, 'f'); w = .72; zf = zz(2.55+o); g.wall('metal', box(-w, zf-.15, w, 7.55), '#6b352b', step=1); g.face('boards', box(-w+.1, zf+.12, w-.1, 7.45), .02, '#8d8370'); G_ = lambda x, y, z: g.W([(x, y, z)])[0]
    for v in (-1, 1): raw(k, 'metal', [G_(v*w, zf-.15, 0), G_(v*w, 7.55, 0), G_(v*w, 7.55, -2.6), G_(v*w, zf-.15, -2.6)], (g.t[0]*v, g.t[1]*v, 0), '#5a2c24', [(0, 0), (1, 0), (1, 1), (0, 1)]); both(k, [G_(v*(w+.3), 7.5, .35), G_(0, 7.82, .35), G_(0, 7.82, -3.2), G_(v*(w+.3), 7.5, -3.0)], '#5f3027', 'seam', SF)
    g.prism('metal', Polygon([(-w-.3, 7.42), (w+.3, 7.42), (w+.3, 7.5), (0, 7.84), (-w-.3, 7.5)]), .3, .36, '#5a2c24')
    for u, d, z1, w_ in ((4.13, -5.05, 9.3, .62), (8.7, -5.3, 9.15, .5), (13.02, -8.2, 9.5, .62), (7.64, -8.98, 9.6, .6)):
        g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('brickp', -w_/2, w_/2, 6.3, z1, -w_/2, w_/2, '#8b5647', back=True); g.box('brickp', -w_/2-.05, w_/2+.05, z1-.62, z1-.5, -w_/2-.05, w_/2+.05, '#9c8573', back=True); g.box('brickp', -w_/2-.09, w_/2+.09, z1-.16, z1, -w_/2-.09, w_/2+.09, '#8f8375', back=True)
    for u, d, z1, a in ((5.6, -5.4, 10.0, .5), (10.9, -5.5, 9.6, .12), (3.7, -5.3, 9.7, .55)): h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.tube('zinc', [(0, 7.3, 0), (0, z1, 0)], .016, '#4d5254', 5); [h.tube('zinc', [(-a*j, z1-.1*i, 0), (a*j, z1-.1*i, .05)], .008, '#4d5254', 4) for i, j in enumerate((1, .7))]
    # пристройка во двор: двухэтажная часть под щипцом и низкий сарай за ней
    u0, u1, d1 = 10.4, 14.4, -13.3; g = S(u1, d1, 'b'); w = u1-u0; g.wall('boards', Polygon([(0, -.6), (w, -.6), (w, 5.0), (w/2, 6.3), (0, 5.0)]), '#6b6358', step=.8); S(u1, -D, 'r').wall('boards', box(0, -.6, -D-d1, 5.0), '#6b6358', step=.8); S(u0, d1, 'l').wall('boards', box(0, -.6, -D-d1, 5.0), '#6b6358', step=.8); [tin(k, [Q((u0+u1)/2+v*2.4, d1-.3, 4.9), Q((u0+u1)/2, d1-.3, 6.45), Q((u0+u1)/2, -D+1.6, 6.45), Q((u0+u1)/2+v*2.4, -D, 4.9)], RB, SF, 1.05) for v in (-1, 1)]
    for g, w in ((S(16.4, d1, 'r'), 2.7), (S(16.4, d1-2.7, 'b'), 6.2), (S(10.2, d1-2.7, 'l'), 2.7), (S(14.4, d1, 'f'), 2.0)): g.wall('boards', box(0, -.6, w, 2.9), '#6b6358', step=1)
    both(k, [Q(10.0, d1+.1, 3.5), Q(16.7, d1+.1, 3.5), Q(16.7, d1-3.0, 2.7), Q(10.0, d1-3.0, 2.7)], '#5f5a48', 'slate', SF)
    # перекрёсток: светофор со знаками, знаки у переходов
    h = Frame(k, Q(4.2, 3.7, 0)[:2], f.t, Z); h.lathe('zinc', [(.06, -.6), (.06, 3.9)], 0, 0, '#7d868a', 8)
    for dr, y in ((-f.t, 2.75), (f.n, 2.75)):
        t_ = np.array([-dr[1], dr[0]]); e = Frame(k, Q(4.2, 3.7, 0)[:2]+dr*.12, t_, Z); e.box('metal', -.16, .16, y-.45, y+.45, 0, .2, '#4a4f4c', back=True); [e.face('dark' if i != 2 else 'sign', ellipse(0, y+.29-.29*i, .1, .1, 14), .21, ('#4a2320', '#4a4222', '#2fa36a')[i]) for i in range(3)]
    rsign(k, Q(3.95, 3.85, 0)[:2], -f.t, Z, [(1, 3.95, 'главная'), (1, 2.05, 'переход'), (-1, 2.05, 'переход')]); rsign(k, Q(1.6, 3.1, 0)[:2], -f.t, Z, [(1, 1.95, 'переход'), (-1, 1.95, 'переход')]); rsign(k, Q(-2.5, -8.7, 0)[:2], f.n, Z, [(1, 2.1, 'стоп')])


def b64m(k):
    """Красная 64 (Виноградова 14), «Магнит» и «Империя мебели»: двухэтажный торговый дом крестом: высокий зал с рустованными лопатками и арочными окнами, четыре низких угла с железным отливом над выступающим низом из розового кирпича, фронтоны посреди сторон, железные вальмовые крыши, вывески, входной тамбур, два спуска в подвал.
    Решено по шести точкам 2025 (46.297250,60.764260; 46.297030,60.764100; 46.296900,60.764010; 46.296780,60.763930; 46.297490,60.764140; 46.297620,60.764080) с остатком 1-2 px и спутнику z=21. Дворовая сторона видна наполовину: дальние окна повторяют уличную."""
    Z = ZB['b64m']; f, Q, S = wall_frame(k, (-327.15, 417.8), 315.71, Z); L, D = 15.6, 30.4; WH, W2, PK, BW, FR, ZN, RF, SF, SN = '#e9e7e1', '#efede8', '#bf988f', '#d9d5ca', '#a89a80', '#8d979c', '#b7c4cc', '#c9ccca', '#c9cfd1'; PL, BR = 'peel2', 'brickp'
    HT, PT = 8.95, 7.2                                                                             # верх стен зала и углов
    def hood(g, cx, y, w, h, r, z=.05, col=W2, mat='trim', key=True, d=.17):                       # наличник только над дугой, замковая чёрточка
        o = arch(cx, y, w+2*d, h+d, r+d*.8, 16).difference(arch(cx, y-.1, w+.04, h+.12, r+.01, 16)).intersection(box(cx-w, y+h-r-.12, cx+w, y+h+1)); g.prism(mat, o, 0, z, col) if o.geom_type == 'Polygon' else [g.prism(mat, e, 0, z, col) for e in o.geoms]
        if key: g.box(mat, cx-.035, cx+.035, y+h+d+.02, y+h+d+.2, 0, z*.7, col)
    def hw(g, cx, w=1.42, top=7.53):                                                               # высокое окно зала с фартуком и желобками под ним
        h = top-4.87; r = w*.49; q = window(g, cx, 4.87, w, h, r, 2, ((r+.02)/h, .54), frame=FR, depth=.2, sill=None, reveal='#d5cfc2', wallmat=PL, dark=5); hood(g, cx, 4.87, w, h, r, .07, d=.2, key=False); g.box('trim', cx-w/2-.1, cx+w/2+.1, 4.74, 4.84, 0, .1, '#c9c4b8'); g.bevel('trim', box(cx-w/2+.06, 4.27, cx+w/2-.06, 4.66), 0, .05, .015, W2); [g.box('trim', x, x+.055, 3.62, 4.0, 0, .04, W2) for x in np.linspace(cx-w/2-.03, cx+w/2-.03, 13)]; return q
    def lw(g, cx, w=1.42, y=1.6, top=2.96):                                                        # пластиковое окно низа с белой накладкой в дуге
        h = top-y; r = .35; q = window(g, cx, y, w, h, r, 2, (r/h,), frame='#eef0ef', depth=.16, sill='#aab0b2', reveal='#c7b4ad', wallmat=BR, dark=5); g.face('trim', arch(cx, y, w-.1, h-.05, r, 12).intersection(box(cx-w, top-r-.02, cx+w, top)), -.08, '#dfe1e0'); hood(g, cx, y, w, h, r, .04, '#b08478', BR); return q
    def pw(g, cx, y, w=.92, h=1.1, brick=False, dark=None, tint=None):                             # малое окно углов
        r = .27; q = window(g, cx, y, w, h, r, 2, (.3,), frame=FR, depth=.17, sill='#b9b6ac' if not brick else '#aab0b2', reveal='#d5cfc2' if not brick else '#a9857d', wallmat=PL if not brick else BR, dark=dark); hood(g, cx, y, w, h, r, .045 if not brick else .035, W2 if not brick else '#b08478', 'trim' if not brick else BR)
        if tint: g.face('cloth', box(cx-w/2+.08, y+.08, cx+w/2-.08, y+h*.68), -.145, tint)
        return q
    def side(g, w, a, b, up0, up1, UH, LH, lo0, lo1, extra=(), pil=1.02):                           # одна сторона: левый угол 0..a, лопатка, зал, лопатка, правый угол b..w
        lo, hi, gu, gp = g.sub(dz=.06), g, g.sub(dz=-.12), None
        # низ: розовый кирпич, белёные кирпичные лопатки, бетонный цоколь
        ho = [lw(lo, c) for c in LH]+[pw(lo, c, 1.5, h=1.14, brick=True, tint=t_) for c, t_ in lo0+lo1]+[e for e in extra]
        sh = unary_union([box(-.06, .72, a+.02, 3.22), box(a, .72, b, 3.56), box(b-.02, .72, w+.06, 3.22)]); lo.wall(BR, sh, PK, ho, step=.8); lo.box('concrete', -.08, w+.08, -1.4, .72, -.05, .05, '#7d786e', step=1.6)
        for x0, x1 in ((a-.1, a+pil+.12), (b-pil-.12, b+.1)): lo.box(BR, x0, x1, .5, 4.02, 0, .12, BW, step=.8)
        # верх зала: стена, рустованные лопатки, карниз, подоконный пояс
        hi.wall(PL, box(a, 3.55, b, HT), WH, [hw(hi, c, *r_) for c, *r_ in UH], step=.8)
        for x0, x1 in ((a, a+pil), (b-pil, b)):
            hi.box(PL, x0, x1, 3.95, HT, 0, .07, '#cfccc3'); Y = (4.02, 4.33, 4.82, 5.31, 5.79, 6.27, 6.76, 7.24, 7.86); [hi.box(PL, x0-.03, x1+.03, y0+.03, y1-.02, .0, .14, WH) for y0, y1 in zip(Y, Y[1:])]; hi.box(PL, x0-.03, x1+.03, 8.38, HT, 0, .13, WH)
        for x0, x1, e in ((a, b, 0), (a-.05, a+pil+.05, .1), (b-pil-.05, b+.05, .1)): hi.box('trim', x0, x1, 8.08, 8.2, 0, .07+e, W2, step=2); hi.box('trim', x0, x1, 8.2, 8.34, 0, .13+e, W2, step=2)
        hi.box('trim', a+pil, b-pil, 3.98, 4.07, 0, .09, W2, step=2); hi.box('trim', a+pil, b-pil, 3.54, 3.62, 0, .12, W2, step=2)
        xs = sorted([a+pil]+[v for c, *r_ in UH for v in (c-(r_[0] if r_ else 1.42)/2-.2, c+(r_[0] if r_ else 1.42)/2+.2)]+[b-pil]); [hi.box('trim', x0, x1, 6.84, 6.97, 0, .06, W2, step=2) for x0, x1 in zip(xs[::2], xs[1::2]) if x1-x0 > .1]
        # углы: гладкая стена, ступенчатый пояс над кирпичом, железный отлив с подзором
        for x0, x1, W_, s in ((0, a, up0, 1), (b, w, up1, -1)):
            gu.wall(PL, box(x0+.12*(s > 0), 3.9, x1-.12*(s < 0), PT), WH, [pw(gu, c, 4.84) for c in W_], step=.8); e = lambda o: (x0-(o if s > 0 else 0), x1+(o if s < 0 else 0))
            for y0, y1, o in ((3.2, 3.3, .1), (3.3, 3.41, .15), (3.41, 3.52, .2), (3.52, 3.63, .25), (3.63, 3.98, .22)): g.box('trim', *e(o), y0, y1, 0, o, W2 if y0 < 3.6 else WH, step=2)
            q0, q1 = e(.36); i0, i1 = e(-.12); g.quad('metal', (q0, 3.99, .36), (q1, 3.99, .36), (i1, 4.2, -.12), (i0, 4.2, -.12), '#8a9499'); scallop(g, q0, q1, 4.0, .1, .36, '#a9b2b5', .17)
        for x, z1 in ((.18 if a > 0 else 0, 0),):
            fall(g, x-.02, .3, .1, .42, '#a7afb3', .055, 7.15)
    def tab(g, x0, x1, y0, y1, col, z=.1): g.box('sign', x0, x1, y0, y1, .0, z, col)
    # ---- Красная
    ex = [box(4.78, 1.48, 5.83, 2.5), box(6.0, .6, 6.8, 2.58), box(7.0, .6, 8.7, 2.9)]; side(f, L, 2.9, 13.12, [1.72], [14.1], [(5.38, 1.2, 7.28), (8.06, 1.2, 7.28), (10.5, 1.2, 7.28)], [], [(1.72, None)], [(14.08, '#cdbf52')], ex, 1.0)
    lo = f.sub(dz=.06); lo.face('glassl', ex[0], -.1, '#8d9290'); lo.edges(BR, ex[0], -.12, 0, '#a9857d', inward=True); [lo.box('trim', a_, b_, 1.48, 2.5, -.1, -.03, FR) for a_, b_ in ((4.78, 4.86), (5.75, 5.83), (5.27, 5.34))]; lo.box('zinc', 4.7, 5.9, 1.4, 1.48, 0, .12, '#b5babc'); [lo.prism('cloth', ellipse(x, 1.75, .11, .22, 10), -.095, -.09, c_) for x, c_ in ((5.0, '#c98a92'), (5.55, '#d8cfc2'))]
    lo.edges(BR, ex[1], -.12, 0, '#8d6a62', inward=True); lo.box('trim', 6.0, 6.8, .6, 2.58, -.1, -.03, '#e6e7e5'); lo.face('sign', box(6.13, 1.4, 6.67, 2.4), -.025, '#c9a93a'); lo.box('sign', 6.2, 6.6, 2.1, 2.3, -.025, -.02, '#5a5038'); lo.edges(BR, ex[2], -.6, 0, '#6d5a55', inward=True); lo.face('dark', ex[2], -.6, '#211e1d')
    q = lw(lo, 10.42, .95, 1.5, 2.88)
    def logo(g, x0, x1, y0, y1, z, s=1.):                                                          # знак «Магнита»: скруглённая рамка с буквой
        o = box(x0, y0, x1, y1).buffer(-.16*s).buffer(.16*s); i = o.buffer(-.1*s); g.prism('sign', o.difference(i), z, z+.07, '#eeebe6'); g.text('sign', 'М', (x0+x1)/2, y0+(y1-y0)*.3, (y1-y0)*.4, z+.05, '#eeebe6', maxw=(x1-x0)*.55)
    def word(g, txt, x0, x1, y, h_, z, col, font='pt'):                                           # слово на всю ширину: буквы вразрядку по месту
        n_ = len(txt); [g.text('sign', c_, x0+(x1-x0)*(i+.5)/n_, y, h_, z, col, font, maxw=(x1-x0)/n_*.94) for i, c_ in enumerate(txt)]
    def magnit(g, x0, x1, y0, y1, z, lx, tx0, tx1, ty0, th): g.box('sign', x0, x1, y0, y1, 0, z, '#c3231f'); logo(g, lx, lx+(y1-y0)*.76, y0+(y1-y0)*.16, y0+(y1-y0)*.88, z, (y1-y0)/1.08); word(g, 'МАГНИТ', tx0, tx1, ty0, th, z+.08, '#eeebe6')
    magnit(f, 3.8, 12.15, 3.1, 4.2, .42, 5.76, 6.85, 9.9, 3.45, .45); [f.box('sign', a_, b_, 3.33, 3.41, .42, .45, '#e8e3de') for a_, b_ in ((3.82, 5.74), (10.02, 12.1))]
    g = f.sub(dz=.16); BN, CR = '#4d3730', '#cfcac4'; tab(g, 4.37, 11.42, 4.3, 6.68, BN, .1); b_ = box(4.5, 4.42, 11.3, 6.56); g.face('sign', b_.difference(b_.buffer(-.025, join_style=2)), .104, CR); g.text('sign', 'ИМПЕРИЯ', 7.6, 5.68, .66, .106, CR, 'serif', maxw=3.85); g.text('sign', 'МЕБЕЛИ', 8.4, 4.68, .66, .106, CR, 'serif', maxw=3.1)
    ln = lambda P_, r=.014: g.tube('sign', [(x, y, .112) for x, y in P_], r, CR, 4); arc_ = lambda cx, cy, rx, ry, a0, a1, n_=14: [(cx+rx*math.cos(a), cy+ry*math.sin(a)) for a in np.linspace(a0, a1, n_)]
    ln([(4.62, 5.62)]+arc_(4.75, 5.55, .14, .14, 3.1, -1.2, 10)+[(4.86, 5.2), (4.9, 4.98), (6.6, 4.98), (6.62, 5.15)]+arc_(6.62, 5.25, .11, .11, -1.4, 3.6, 10)); ln([(4.88, 5.55), (5.05, 5.8), (5.35, 5.9), (5.7, 5.75), (6.0, 5.55), (6.4, 5.45), (6.55, 5.36)]); ln([(4.9, 5.2), (6.55, 5.18)]); [ln([(x, 4.98), (x+.07*s, 4.8), (x-.03*s, 4.62)]) for x, s in ((4.95, -1), (6.52, 1))]; ln([(5.0, 5.28)]+arc_(5.12, 5.36, .12, .1, -2, 4, 10))                    # кушетка
    ln(arc_(10.62, 5.72, .3, .5, -.4, 3.54, 16)); ln([(10.34, 5.5), (10.2, 5.48), (10.22, 5.2), (10.3, 5.02), (10.94, 5.02), (11.02, 5.2), (11.04, 5.48), (10.9, 5.5)]); ln([(10.3, 5.2), (10.94, 5.2)]); [ln([(x, 5.02), (x+.05*s, 4.8), (x, 4.6)]) for x, s in ((10.33, -1), (10.91, 1))]; [g.prism('sign', ellipse(x, y, .02, .02, 6), .104, .11, CR) for x, y in ((10.5, 5.95), (10.62, 5.9), (10.74, 5.95), (10.56, 5.68), (10.68, 5.68))]                    # кресло
    for x, y, sx, sy in ((4.62, 6.44, 1, -1), (11.18, 6.44, -1, -1), (4.62, 4.54, 1, 1), (11.18, 4.54, -1, 1)): ln([(x+sx*u, y+sy*v) for u, v in ((0, .42), (.06, .3), (0, .18), (.02, .02), (.2, .0), (.32, .06), (.5, .0))], .018)
    for x0, x1 in ((12.28, 13.1), (2.96, 3.78)): tab(g, x0, x1, 4.22, 8.02, BN, .1); [g.text('sign', c_, (x0+x1)/2, 7.42-.6*i, .42, .106, '#cbbf9f', 'serif', maxw=.5) for i, c_ in enumerate('МЕБЕЛЬ')]
    f.box('sign', 5.6, 10.45, 7.62, 8.36, .1, .16, '#c9ccae'); f.text('sign', 'ТЦ КРАСНАЯ 64', 8.02, 7.78, .44, .166, '#a83a34', 'slav', maxw=4.6)
    h = f.sub(dz=.2); tab(h, .25, 3.12, 3.36, 4.0, '#23273f', .08); h.text('sign', 'Аниме-Shop', 1.55, 3.62, .23, .086, '#d6d7de', maxw=1.95); h.text('sign', 'ул. Красная, 64, цокольный этаж', 1.55, 3.46, .07, .086, '#b9bcc9', maxw=1.95); h.prism('sign', ellipse(2.85, 3.68, .17, .25, 12), .08, .086, '#8c93b4')
    h = f.sub(dz=.08); tab(h, .15, 3.02, 2.6, 3.13, '#bf2b2e', .08); h.text('sign', 'АПТЕКА', 1.32, 2.76, .23, .086, '#efe4e0', maxw=1.15); [h.prism('sign', ellipse(x, 2.86, .11, .15, 12), .08, .085, '#d98a86') for x in (.4, 2.75)]
    h = f.sub(dz=.2); tab(h, 13.2, 15.66, 3.24, 3.9, '#2f6fb2', .08); h.text('sign', 'ЧЁРНЫЙ КОТ', 14.62, 3.42, .27, .086, '#eef1f4', maxw=1.75); h.text('sign', 'магазин', 14.1, 3.77, .07, .086, '#eef1f4'); h.prism('sign', ellipse(13.5, 3.5, .17, .2, 12), .08, .086, '#15181f'); [h.prism('sign', Polygon([(x, 3.62), (x+.1, 3.62), (x+.05, 3.8)]), .08, .087, '#15181f') for x in (13.36, 13.54)]
    h = f.sub(dz=.08); tab(h, 13.2, 15.32, 2.58, 3.12, '#cbbb3c', .08); h.text('sign', 'СУВЕНИРЫ', 14.26, 2.82, .23, .086, '#a5552f', 'slav', maxw=1.9); h.text('sign', 'из Великого Устюга', 14.5, 2.66, .09, .086, '#7d4326', maxw=1.4); tab(h, 15.35, 15.62, 2.68, 3.02, '#dfe3e8', .05); h.text('sign', '64', 15.485, 2.77, .16, .055, '#2b3550')
    [h.box('sign', a_, b_, y0, y1, .0, .06, c_) for a_, b_, y0, y1, c_ in ((3.87, 6.5, 2.52, 3.06, '#d5d6d3'), (3.87, 4.6, 1.38, 2.48, '#3b8fb4'))]; [h.text('sign', t_, 4.235, y, .11, .066, '#1f3140', maxw=.64) for t_, y in (('ПРЕДМЕТЫ', 2.1), ('ИНТЕРЬЕРА', 1.76))]
    h.prism('sign', ellipse(4.25, 2.86, .09, .13, 12), .06, .065, '#5a49a8'); h.text('sign', 'Ростелеком', 4.25, 2.6, .055, .066, '#33363a', maxw=.6); h.text('sign', 'Y', 4.85, 2.72, .2, .066, '#39a9c9'); h.text('sign', 'Yota', 4.85, 2.6, .055, .066, '#39a9c9'); h.box('sign', 5.12, 5.37, 2.68, 2.93, .06, .066, '#c5302b'); h.prism('sign', ellipse(5.245, 2.805, .07, .08, 12), .066, .07, '#eceae6'); h.text('sign', 'МТС', 5.63, 2.73, .14, .066, '#33363a'); h.box('sign', 5.95, 6.42, 2.64, 2.9, .06, .066, '#221e22'); h.box('sign', 6.0, 6.14, 2.7, 2.84, .066, .07, '#c04a94'); h.text('sign', 't2', 6.28, 2.71, .1, .07, '#e8e6e8')
    # тамбур «Магнита» с рекламой, бетонное крыльцо
    u0, u1, dz, y0, y1 = 6.8, 8.98, 1.5, .86, 2.86; h = S(0, dz, 'f'); WT = '#e4e5e3'; h.wall('trim', box(u0, y0, u1, y1), WT, step=1); h.box('metal', u0-.3, u1+.25, y1+.0, y1+.05, -.1, .12, '#7b7f77')
    for a_, b_, c0, c1, c_ in ((6.98, 7.88, 2.25, 2.76, '#2b2d2c'), (6.98, 7.88, 1.68, 2.22, '#2c78ab'), (8.02, 8.9, 1.7, 2.76, '#c5282b'), (6.98, 7.88, .94, 1.6, '#c23034'), (8.02, 8.9, .94, 1.6, '#c23034')): h.box('sign', a_, b_, c0, c1, 0, .02, c_)
    [h.text('sign', t_, 7.32, y, .07, .026, '#e3e5e4', maxw=.55) for t_, y in (('КУПИТЕ', 2.62), ('SIM-КАРТУ', 2.52), ('ЗДЕСЬ', 2.42))]; h.box('sign', 7.55, 7.78, 2.3, 2.52, .02, .026, '#8bb33f'); h.text('sign', 't2', 7.13, 2.29, .1, .026, '#e3e5e4'); h.text('sign', 'СУВЕНИРЫ', 7.42, 2.02, .1, .026, '#e8eef2', maxw=.75); h.text('sign', 'БИЖУТЕРИЯ', 7.42, 1.81, .1, .026, '#e8eef2', maxw=.75)
    h.text('sign', 'ДЕНЕЖНЫЕ', 8.46, 2.62, .1, .026, '#f0e8e4', maxw=.78); h.text('sign', 'ЗАЙМЫ', 8.46, 2.4, .17, .026, '#f0e8e4', maxw=.78); h.box('sign', 8.32, 8.84, 1.75, 2.34, .02, .026, '#ece9e4'); h.text('sign', '10-19', 8.6, 2.12, .13, .03, '#2a2628', maxw=.4); h.text('sign', '10-18', 8.6, 1.86, .13, .03, '#b8282c', maxw=.4)
    [h.box('sign', a_+.05+.11*i+.05*(j % 2), a_+.12+.11*i+.05*(j % 2), 1.0+.1*j, 1.018+.1*j, .02, .024, '#e6c4c0') for a_ in (6.98, 8.02) for i in range(7) for j in range(6)]
    g = S(u1, dz, 'r'); g.wall('trim', box(0, y0, dz, y1), WT, step=1); g = S(u0, 0, 'l'); g.wall('trim', Polygon([(.0, y0), (dz, y0), (dz, y1), (0, y1)]).difference(box(.12, y0, 1.05, 2.55)), WT, step=1); g.face('dark', box(.12, y0, 1.05, 2.55), -.3, '#24211f'); g.box('sign', 1.08, 1.46, 1.3, 2.5, 0, .02, '#c93a34'); g.box('sign', 1.1, 1.44, 1.32, 1.75, .02, .026, '#d9c24a'); g.text('sign', '08:00', 1.27, 2.2, .09, .026, '#f2ebe6', maxw=.3); g.text('sign', '22:00', 1.27, 2.02, .09, .026, '#f2ebe6', maxw=.3)
    both(k, [Q(u0-.35, dz+.18, y1+.04), Q(u1+.3, dz+.18, y1+.04), Q(u1+.3, .05, y1+.3), Q(u0-.35, .05, y1+.3)], '#7f8378', 'slate', '#a6a79f'); f.sub(dz=.1).box('sign', 6.85, 9.0, 3.0, 3.1, 0, .04, '#c5302b')
    CN = '#98938a'; f.box('concrete', 6.2, 9.3, -.8, y0, 0, 1.66, CN); f.quad('concrete', (5.9, -.3, 2.55), (9.65, -.3, 2.55), (9.3, y0, 1.66), (6.2, y0, 1.66), CN); f.quad('concrete', (9.65, -.3, 2.55), (9.65, -.3, 0), (9.3, y0, 0), (9.3, y0, 1.66), CN); f.quad('concrete', (5.9, -.3, 0), (5.9, -.3, 2.55), (6.2, y0, 1.66), (6.2, y0, 0), CN); [f.box('concrete', 9.3, 9.6+.33*i, -.8, .82-.16*i, .06, 1.45, '#8f8a81') for i in range(1, 4)]; [f.box('concrete', 6.2-.33*i, 6.3, -.8, .82-.16*i, .06, 1.45, '#8f8a81') for i in range(1, 4)]
    f.box('zinc', 12.5, 12.85, .35, 1.3, .55, .9, '#c4c8c8', back=True)
    # флажок «Империя мебели» у угла
    c = Q(15.2, .0, 0)[:2]; [(e.box('sign', *x_, 4.5, 5.55, .0, .06, '#5a1c30'), e.text('sign', 'Империя', sum(x_)/2, 5.2, .15, .065, '#d9c3c6', 'slav', maxw=.72), e.text('sign', 'Мебели', sum(x_)/2, 4.95, .15, .065, '#d9c3c6', 'slav', maxw=.62), e.text('sign', '2 этаж', sum(x_)/2, 4.68, .08, .065, '#d9c3c6')) for e, x_ in ((Frame(k, c, f.n, Z), (.2, 1.08)), (Frame(k, c-f.t*.02, -f.n, Z), (-1.08, -.2)))]; [f.sub(dx=15.2).tube('iron', [(0, y, -.1), (0, y, .3)], .02, '#6a5a50', 5) for y in (4.75, 5.3)]
    # ---- Виноградова
    v = S(L, 0, 'r'); VH = (10.67, 13.63, 16.72, 19.82); dr = box(25.12, .78, 26.42, 2.92)
    side(v, D, 5.4, 25.0, [2.05, 4.63], [25.86, 28.36], [(c,) for c in VH], VH, [(2.05, '#6f9a9c'), (4.67, '#6f9a9c')], [(28.38, None)], [dr])
    lo = v.sub(dz=.06); lo.edges(BR, dr, -.14, 0, '#8d6a62', inward=True); lo.box('metal', 25.12, 26.42, .78, 2.92, -.14, -.08, '#4b2e2b'); lo.box('sign', 25.45, 25.9, 2.5, 2.62, -.08, -.07, '#c9c1bb'); lo.box('iron', 26.2, 26.24, 1.7, 1.95, -.08, -.02, '#a9a49e'); lo.quad('metal', (24.95, 2.92, .75), (27.05, 2.92, .75), (26.95, 3.2, .05), (25.0, 3.2, .05), '#7f8a8c'); lo.quad('metal', (27.05, 2.9, .75), (24.95, 2.9, .75), (25.0, 3.18, .05), (26.95, 3.18, .05), '#5c6467'); [lo.tube('iron', [(x, 2.92, .7), (x, 2.3, .05)], .015, '#4a4a48', 4) for x in (25.0, 26.9)]
    lo.box('sign', 26.53, 27.92, 1.8, 2.48, 0, .05, '#262523'); lo.box('sign', 26.56, 27.89, 1.83, 2.1, .05, .054, '#d5b93a'); lo.text('sign', 'ЗОНА ВЫГРУЗКИ', 27.22, 1.89, .15, .058, '#262523', maxw=1.22); lo.text('sign', 'МАШИНЫ', 27.22, 2.33, .1, .056, '#e4e0d4', maxw=.75); lo.text('sign', 'НЕ СТАВИТЬ!', 27.22, 2.16, .12, .056, '#e4e0d4', maxw=1.05); [lo.face('sign', Polygon([(x+.06*i*s, 2.3), (x+(.06*i+.03)*s, 2.3), (x+(.06*i+.13)*s, 2.44), (x+(.06*i+.1)*s, 2.44)]).buffer(0), .055, '#d5b93a') for x, s in ((26.58, 1), (27.87, -1)) for i in range(4)]
    [v.box('concrete', 24.95, 27.0+.15*i, -.5, .62-.2*i, .05, .75+.3*i, '#8a7f70') for i in range(2)]
    h = v.sub(dz=.2); magnit(h, 1.16, 4.84, 3.14, 4.0, .14, 1.25, 2.1, 4.6, 3.42, .38); h = v.sub(dz=.1); tab(h, 1.78, 4.86, 2.55, 3.13, '#cbb63a', .08); h.text('sign', 'СУВЕНИРЫ', 3.65, 2.82, .23, .086, '#a5482f', 'slav', maxw=2.0); h.text('sign', 'из Великого Устюга', 3.65, 2.63, .11, .086, '#31508c', 'slav', maxw=2.0); h.prism('sign', ellipse(2.15, 2.84, .22, .24, 14), .08, .086, '#e9e2da'); h.prism('sign', ellipse(2.15, 2.98, .15, .1, 12), .086, .09, '#bb3a35')
    lo.box('sign', .42, .8, 2.3, 2.62, 0, .03, '#e6e8ec'); lo.text('sign', '14', .61, 2.38, .18, .035, '#2b3550'); lo.box('sign', .38, .84, 2.12, 2.24, 0, .025, '#dfe1e4'); lo.box('sign', 6.03, 6.22, 1.75, 2.12, .12, .13, '#cdb93e')
    g = Frame(k, Q(L, -6.08, 0)[:2]+v.n*.2, v.n, Z); o_ = box(0, 3.3, .62, 3.95).buffer(-.13).buffer(.13); g.prism('sign', o_, -.09, .09, '#c3231f'); Frame(k, Q(L, -6.08, 0)[:2]+v.n*.82, -v.n, Z).prism('sign', o_, -.09, .09, '#c3231f'); logo(g, .1, .52, 3.42, 3.83, .06, .5)
    def ac(g, x, y, w=.95, h_=.85): g.box('metal', x, x+w, y, y+h_, .12, .46, '#dcdad0', back=True); g.prism('dark', ellipse(x+w*.42, y+h_*.5, .3, .32, 20), .46, .465, '#7d7d76'); g.prism('metal', ellipse(x+w*.42, y+h_*.5, .1, .1, 12), .465, .47, '#cfcdc4'); [g.box('iron', x+.1, x+.14, y-.12, y, .0, .42, '#55585a') for x in (x, x+w-.25)]
    ac(lo, 8.22, .98); [lo.box('metal', x, x+.32, 3.35, 3.43, .05, .3, '#d5d8d8') for x in (12.85, 16.3)]
    # ---- к стоянке, юго-запад
    s_ = S(L, -D, 'b'); d2_ = box(7.75, .85, 9.2, 3.1); side(s_, L, 3.2, 13.75, [1.48], [14.75], [(5.75, 1.2, 7.4), (8.38, 1.2, 7.4), (11.0, 1.2, 7.4)], [5.72], [(1.5, None)], [(14.7, None), (10.95, None)], [d2_], 1.05)
    lo = s_.sub(dz=.06); lo.edges(BR, d2_, -.12, 0, '#a9857d', inward=True); lo.box('metal', 7.75, 9.2, .85, 3.1, -.12, -.07, '#d5d4cd'); lo.box('dark', 8.46, 8.49, .85, 3.1, -.07, -.06, '#8a8a84'); [lo.tube('iron', [(x, 1.55, .02), (x, 2.55, .02)], .01, '#4c4a45', 4) for x in np.arange(10.6, 11.35, .14)]; lo.quad('metal', (7.2, 3.36, 1.5), (9.8, 3.36, 1.5), (9.8, 3.6, .05), (7.2, 3.6, .05), '#8b959a'); lo.quad('metal', (9.8, 3.33, 1.5), (7.2, 3.33, 1.5), (7.2, 3.57, .05), (9.8, 3.57, .05), '#6b7174'); [lo.tube('iron', [(x, 3.35, 1.45), (x, .3, 1.45)], .025, '#55585a', 5) for x in (7.25, 9.75)]; s_.box('concrete', 7.1, 10.2, -.6, .8, .05, 1.6, '#8f8a81'); [s_.box('concrete', 10.2, 10.2+.35*i, -.6, .8-.2*i, .05, 1.6, '#8f8a81') for i in range(1, 4)]; [s_.tube('iron', [(7.15, y, 1.55), (10.15, y, 1.55)], .02, '#5a5d5e', 5) for y in (1.3, 1.75)]; [s_.tube('iron', [(x, .8, 1.55), (x, 1.75, 1.55)], .02, '#5a5d5e', 5) for x in (7.15, 8.65, 10.15)]
    # спуск в подвал с навесом
    def pit(g, a, b, d_, ya, yb, col, under, ph=.45):                                               # навес над лестницей: от a (высоко) к b (низко), борта из бетона
        s = 1 if b > a else -1; P_ = [(a, ya, .06), (b, yb, .06), (b, yb, d_), (a, ya, d_)]; P_ = P_ if s < 0 else P_[::-1]; g.quad('metal', *P_, col); g.quad('metal', *[(x, y-.05, z) for x, y, z in P_[::-1]], under); g.box('metal', *sorted((a, a+.06*s)), ya-.12, ya+.01, .06, d_, col)
        for t_ in (0.02, .33, .66, .98): x = a+(b-a)*t_; g.tube('iron', [(x, ya+(yb-ya)*t_-.05, d_-.08), (x, .1, d_-.08)], .025, '#4a4744', 5)
        g.box('concrete', *sorted((a, b)), -1.4, ph, d_-.14, d_, '#a19c92', back=True); g.box('concrete', *sorted((b, b+.12*s)), -1.4, ph, .05, d_, '#a19c92', back=True); g.box('dark', *sorted((a+.05*s, b)), -.1, .02, .06, d_-.14, '#24211f')
        [g.box('concrete', *sorted((b+(a-b)*(i/9), b+(a-b)*((i+1)/9))), -.4, .3-.04*i, .06, d_-.14, '#8b867d') for i in range(3)]
    pit(s_, .5, 5.0, 2.2, 2.17, .9, '#8b959a', '#b5b2ab'); g = Frame(k, Q(L, -D, 0)[:2]-f.t*.5+(-f.n)*0, -f.n, Z); g = Frame(k, s_.o+s_.t*.5+s_.n*2.1, -s_.n, Z); [g.tube('iron', [(x, .1, 0), (x, 1.6, 0)], .012, '#3a3634', 4) for x in np.arange(.85, 1.95, .12)]; [g.tube('iron', [(.85, y, 0), (1.95, y, 0)], .018, '#3a3634', 4) for y in (.12, .85, 1.6)]; g.box('trim', .1, .85, -.4, 1.75, -.06, 0, '#d8d6cf', back=True)
    # ---- двор, юго-восток
    e_ = S(0, -D, 'l'); EH = tuple(D-c for c in VH[::-1]); side(e_, D, 5.4, 25.0, [2.05, 4.55], [25.86, 28.62], [(c,) for c in EH], [EH[0], EH[1], 16.85, 19.85], [(2.05, None), (4.6, None)], [(26.0, None), (28.6, None)])
    h = e_.sub(dz=.1); tab(h, 25.95, 29.0, 2.58, 3.22, '#cbb63a', .08); h.text('sign', 'СУВЕНИРЫ', 27.75, 2.87, .24, .086, '#a5482f', 'slav', maxw=2.0); h.text('sign', 'из Великого Устюга', 27.75, 2.67, .11, .086, '#31508c', 'slav', maxw=2.0); h.prism('sign', ellipse(26.32, 2.88, .22, .24, 14), .08, .086, '#e9e2da')
    h.box('sign', 29.12, 30.15, 2.12, 2.48, 0, .06, '#dfe6e6'); h.box('sign', 29.2, 30.05, 2.36, 2.44, .06, .064, '#6fae4a'); h.box('metal', 29.15, 30.1, 1.08, 2.12, 0, .42, '#d9e1e6'); h.box('dark', 29.24, 29.62, 1.2, 1.85, .42, .425, '#23282d'); h.text('sign', 'ВОДА', 29.86, 1.5, .1, .425, '#2f74b0', maxw=.35); ac(e_.sub(dz=.06), 17.65, 1.75, .85, .7); ac(e_.sub(dz=.06), 20.6, 1.75, .85, .7); [e_.quad('metal', (c-.75, 3.12, .75), (c+.75, 3.12, .75), (c+.75, 3.35, .06), (c-.75, 3.35, .06), '#8b959a') for c in (16.85, 19.85)]
    pit(e_, 27.25, 19.6, 2.3, 2.24, .62, '#7a5a48', '#8a6a55', .4)
    # ---- крыши: главная вальма по залу, поперечная ниже, четыре угла
    T = lambda *p_, c=RF, st=.62: tin(k, [Q(*q_) for q_ in p_], c, SF, st); ze, zm, zn, xr = 9.0, 13.0, 11.25, 7.75; u0, u1, d0, d1 = -.5, L+.5, -5.0, -25.4; m0, m1 = -12.4, -18.2
    T((u1, d0, ze), (u1, d1, ze), (xr, m1, zm), (xr, m0, zm)); T((u0, d1, ze), (u0, d0, ze), (xr, m0, zm), (xr, m1, zm)); T((u0, d0, ze), (u1, d0, ze), (xr, m0, zm)); T((u1, d1, ze), (u0, d1, ze), (xr, m1, zm))
    n0, n1 = 2.45, 13.6; T((n0, .5, ze), (n1, .5, ze), (xr, -3.9, zn)); T((n1, -D-.5, ze), (n0, -D-.5, ze), (xr, -28.6+1.9, zn)); T((n1, .5, ze), (n1, -9.3, ze), (xr, -9.3, zn), (xr, -3.9, zn)); T((n0, -9.3, ze), (n0, .5, ze), (xr, -3.9, zn), (xr, -9.3, zn)); T((n1, -21, ze), (n1, -D-.5, ze), (xr, -26.7, zn), (xr, -21, zn)); T((n0, -D-.5, ze), (n0, -21, ze), (xr, -21, zn), (xr, -26.7, zn))
    RD = '#8d999f'; [ridge(k, Q(*a_), Q(*b_), RD, .04) for a_, b_ in (((xr, m0, zm), (xr, m1, zm)), ((u1, d0, ze), (xr, m0, zm)), ((u0, d0, ze), (xr, m0, zm)), ((u1, d1, ze), (xr, m1, zm)), ((u0, d1, ze), (xr, m1, zm)), ((xr, -3.9, zn), (xr, -9.5, zn)), ((xr, -21, zn), (xr, -26.7, zn)), ((n0, .5, ze), (xr, -3.9, zn)), ((n1, .5, ze), (xr, -3.9, zn)), ((n0, -D-.5, ze), (xr, -26.7, zn)), ((n1, -D-.5, ze), (xr, -26.7, zn)))]
    pz = 7.28; PV = 1.42
    over = []
    for su, sd in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        X = lambda a_: (L-a_) if su > 0 else a_; Y_ = lambda b_: -b_ if sd > 0 else -(D-b_); w_ = (L-13.1 if su > 0 else 2.9) if sd > 0 else (3.2 if su > 0 else L-13.75); dp = 5.43; o = .42; zc = pz+(w_+o)*.5; A_, B_, C_, D_, E_ = (X(-o), Y_(-o), pz), (X(w_), Y_(-o), pz), (X(w_), Y_(w_), zc), (X(w_), Y_(dp), zc), (X(-o), Y_(dp), pz); fl = su*sd > 0
        T(*((B_, A_, C_) if fl else (A_, B_, C_))); T(*((A_, E_, D_, C_) if fl else (E_, A_, C_, D_))); ridge(k, Q(*A_), Q(*C_), RD, .035)
        # стены зала над углами: у лопатки белёные, дальше серое железо
        yb = pz-.4; a0, a1 = sorted((Y_(0), Y_(dp))); g = Frame(k, Q(X(w_), a1 if su > 0 else a0, 0)[:2], -f.n if su > 0 else f.n, Z); l_ = a1-a0; r0, r1 = ((0, 1.1), (1.1, l_)) if (sd > 0) == (su > 0) else ((l_-1.1, l_), (0, l_-1.1)); g.wall(PL, box(r0[0], yb-3, r0[1], HT), WH, step=1); g.wall('metal', box(r1[0], yb-3, r1[1], HT), SN, step=1); over.append((g, l_))
        b0, b1 = sorted((X(0), X(w_))); g = Frame(k, Q(b0 if sd > 0 else b1, Y_(dp), 0)[:2], f.t if sd > 0 else -f.t, Z); l_ = b1-b0; r0, r1 = ((l_-1.1, l_), (0, l_-1.1)) if su > 0 and sd > 0 or su < 0 and sd < 0 else ((0, 1.1), (1.1, l_)); g.wall(PL, box(r0[0], yb-3, r0[1], HT), WH, step=1); g.wall('metal', box(r1[0], yb-3, r1[1], HT), SN, step=1); over.append((g, l_))
    # свесы с жёлобом и подзором: зал и углы
    def eave(g, x0, x1, y, o): g.box('zinc', x0, x1, y-.1, y+.03, o-.04, o+.02, '#7d868a', step=3); scallop(g, x0, x1, y-.08, .15, o-.02, '#b3babd', .22); g.box('boards', x0, x1, y-.1, y-.06, -.1, o-.04, '#b9b6ae', step=3)
    [eave(g, -.05, l_+.05, ze, .48) for g, l_ in over]
    for g, w, a, b, gp in ((f, L, 2.9, 13.12, (5.75, 10.25)), (v, D, 5.4, 25.0, (12.7, 17.52)), (s_, L, 3.2, 13.75, (6.1, 10.7)), (e_, D, 5.4, 25.0, (12.7, 17.7))):
        [eave(g, x0, x1, ze, .48) for x0, x1 in ((a-.42, gp[0]), (gp[1], b+.42))]; [eave(g, x0, x1, pz, .4) for x0, x1 in ((-.42, a), (b, w+.42))]; [g.sub(dx=x).tube('zinc', [(0, 8.85, .42), (0, 8.6, .42), (0, 7.75, .1), (0, 7.4, .1)], .05, '#a7afb3', 7) for x in (a-.16, b+.16)]
    # ---- фронтоны
    def louver(g, cx, y0, w, h): o = arch(cx, y0, w, h, w*.45, 12); g.face('dark', o, .012, '#2e2a27'); [g.box('boardp', cx-w/2+.03, cx+w/2-.03, y, y+.05, .012, .05, '#5b5048') for y in np.arange(y0+.06, y0+h-.12, .11)]; g.prism('trim', arch(cx, y0-.02, w+.4, h+.22, w*.45+.14, 12).difference(arch(cx, y0-.05, w+.08, h+.08, w*.45+.02, 12)), 0, .06, W2)
    c = 15.11; v.wall(PL, Polygon([(12.72, 8.9), (17.5, 8.9), (17.5, 10.2), (16.9, 10.35), (c, 10.92), (13.33, 10.35), (12.72, 10.2)]), WH, step=.8); louver(v, 15.05, 9.08, .64, 1.0); v.box('trim', 12.72, 17.5, 8.86, 8.98, 0, .1, W2, step=2)
    for x0, x1 in ((12.7, 13.36), (16.86, 17.52)): v.box(PL, x0, x1, 8.95, 10.42, -.55, .1, WH, back=True); [v.box(PL, x0-.03, x1+.03, y, y+.38, -.58, .15, W2, back=True) for y in (9.15, 9.6, 10.04)]; v.box('zinc', x0-.12, x1+.12, 10.42, 10.5, -.65, .26, '#a3acb0', back=True); scallop(v, x0-.12, x1+.12, 10.43, .12, .26, '#b3babd', .2)
    def cap(g, x0, x1, c, ya, yt, back, o=.3, th=.07):                                             # двускатная кровелька фронтона с подзором
        for xa, s in ((x0, -1), (x1, 1)):
            P_ = [g.W([(xa, ya, o)])[0], g.W([(c, yt, o)])[0], g.W([(c, yt, -back)])[0], g.W([(xa, ya, -back)])[0]]; tin(k, P_ if s > 0 else P_[::-1], RF, SF, .62); n_ = 9; [g.prism('zinc', Polygon([(xa+(c-xa)*i/n_, ya+(yt-ya)*i/n_), (xa+(c-xa)*(i+1)/n_, ya+(yt-ya)*(i+1)/n_), (xa+(c-xa)*(i+.5)/n_, ya+(yt-ya)*(i+.5)/n_-.17)]), o-.02, o, '#b3babd') for i in range(n_)]
    cap(v, 13.3, 16.92, c, 10.36, 10.98, 3.2)
    for g, c, a, b, bk in ((f, 8.0, 5.75, 10.25, 3.0), (s_, 8.4, 6.1, 10.7, 3.0), (e_, 15.2, 12.7, 17.7, 3.2)): g.wall(PL, Polygon([(a, 8.9), (b, 8.9), (c, 10.12)]), WH, step=.8); louver(g, c, 9.12, .4, .52); cap(g, a-.25, b+.25, c, 8.98, 10.2, bk); [g.box('trim', a, b, 8.86, 8.96, 0, .1, W2, step=2)]
    # перекрёсток: светофор со знаками на газоне, «40» и «остановка запрещена», переходы
    p = Q(19.4, -2.75, 0)[:2]; h = Frame(k, p, f.t, Z); h.lathe('zinc', [(.09, -.6), (.09, 1.2), (.06, 1.3), (.06, 4.05)], 0, 0, '#7d868a', 10)
    for dr_, y, n_ in ((-f.n, 2.95, 3), (f.t, 2.95, 3), (f.t, 1.95, 2), (-f.n, 1.95, 2)):
        t_ = np.array([-dr_[1], dr_[0]]); e = Frame(k, p+dr_*.14, t_, Z); hh = .15*n_; e.box('metal', -.16, .16, y-hh, y+hh, 0, .2, '#4a4f4c', back=True); [e.face('sign' if i == 0 else 'dark', ellipse(0, y+hh-.15-.3*i, .1, .1, 14), .21, ('#c4302b', '#4a4222', '#1f3a30')[i]) for i in range(n_)]
    e = Frame(k, p, np.array([-f.t[1], f.t[0]]), Z).sub(dz=.1); o_ = Polygon([(-.42, 3.98), (.42, 3.98), (0, 3.25)]); e.face('sign', o_, 0, '#c8352f'); e.face('sign', affinity.scale(o_, .72, .72, origin=(0, 3.72)), .002, '#eceeea'); e.box('sign', -.35, .35, 1.35, 1.6, 0, .01, '#eceeea'); e.text('sign', 'СТОП', 0, 1.41, .13, .014, '#26282a')
    rsign(k, Q(17.3, .75, 0)[:2], f.t, Z, [(1, 2.0, 'переход'), (-1, 2.0, 'переход')]); rsign(k, Q(18.45, .75, 0)[:2], -f.n, Z, [(1, 2.0, 'переход'), (-1, 2.0, 'переход')]); q_ = Q(14.4, 4.3, 0)[:2]; rsign(k, q_, f.t, Z, [(-1, 2.75, 'стоп')]); e = Frame(k, q_, -f.t, Z).sub(dz=.05); [e.face('sign', ellipse(0, 1.95, r_, r_, 24), .001*i, c_) for i, (r_, c_) in enumerate(((.36, '#c8352f'), (.27, '#eceeea')))]; e.text('sign', '40', 0, 1.82, .26, .004, '#1d1d1f')


def b61f(k):
    """Красная 61 (Виноградова 3), торговый центр «Флагман»: розовый двухэтажный дом с рустованными лопатками, белыми наличниками с ушками, фронтонами посреди сторон, железной вальмовой крышей и множеством вывесок; входная ось со стеклянными дверями, пристройка справа, навес над спуском слева.
    Решено по четырём точкам 2025 (46.297250,60.764260; 46.297100,60.764370; 46.296950,60.764470; 46.297400,60.764350 на два азимута) с остатком 1-4 px и спутнику z=21. Дворовые стороны видны только сверху: окна и фронтоны там повторяют уличные."""
    Z = ZB['b61f']; f, Q, S = wall_frame(k, (-352.05, 472.48), 134.8, Z); L, D, HW = 18.5, 24.4, 9.0; PC, PP, RB, WH, CR, BK, ZN, RF, SF = '#e3c3b2', '#d8a298', '#e0c9b4', '#ecebe8', '#ddd6c6', '#64443c', '#868f94', '#b9c4cb', '#c2c4c2'; P = 'paint'
    def dark(g, x0, x1, y0, y1): g.face(P, box(x0, y0, x1, y1), .004, PP); g.box(P, x0, x1, y1, y1+.03, 0, .03, RB); [g.box(P, x-.015, x+.015, y0, y1, 0, .02, RB) for x in (x0, x1)]     # тёмное поле с кромкой
    def pil(g, x0, x1, y0, y1, st=.5):                                                              # рустованная лопатка
        g.box(P, x0+.02, x1-.02, y0, y1, 0, .025, '#c9a893'); n = max(1, int(round((y1-y0)/st))); [g.box(P, x0, x1, y0+(y1-y0)*i/n+.035, y0+(y1-y0)*(i+1)/n, 0, .07, RB) for i in range(n)]
    def ears(g, x0, x1, y1, w=.62, lo=6.68):                                                       # верхний наличник: перемычка и боковые ушки на сухариках
        g.box('trim', x0-.22, x1+.22, y1, y1+.4, 0, .1, WH); [g.box('trim', *sorted((x+s*.0, x+s*.2)), 5.95, y1, 0, .06, WH) for x, s in ((x0, -1), (x1, 1))]
        for x, s in ((x0, -1), (x1, 1)): a_, b_ = sorted((x+s*.04, x+s*w)); g.box('trim', a_, b_, lo, y1+.06, 0, .14, WH); g.box('trim', a_-.05, b_+.05, y1+.06, y1+.13, 0, .18, WH); g.box('trim', a_-.08, b_+.08, lo-.1, lo, 0, .22, WH); [g.box('trim', a_+.03+(b_-a_-.14)*i/3, a_+.11+(b_-a_-.14)*i/3, lo-.2, lo-.1, 0, .16, WH) for i in range(4)]
    def up(g, x0, x1, y0=5.98, y1=7.4, cols=3, cw=None, dk=None): q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, cols, (), frame='#f0f1f0', depth=.16, sill='#cdd1d1', reveal=WH, wallmat=P, dark=dk, colw=cw); ears(g, x0, x1, y1); return q
    def dn(g, x0, x1, y0=2.58, y1=4.22, cols=3, dk=None, fr=True):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, cols, (.24,), frame='#f0f1f0', depth=.16, sill='#cdd1d1', reveal=CR, wallmat=P, dark=dk)
        if fr: o = box(x0-.2, y0-.2, x1+.2, y1+.3); g.bevel('trim', o.difference(q), 0, .06, .015, CR)
        return q
    def pan(g, x0, x1, y0=5.1, y1=5.7): g.bevel('trim', box(x0, y0, x1, y1), 0, .05, .02, CR)
    def corn(g, x0, x1): [g.box('trim', x0-e*(x0 <= 0), x1+e*(x1 >= g_w[0]), y0, y1, 0, e, CR, step=2) for y0, y1, e in ((8.3, 8.42, .06), (8.42, 8.58, .12), (8.58, 8.75, .19), (8.75, 8.95, .27))]
    g_w = [L]
    def base(g, w): g.box('brickp', -.05, w+.05, .0, .86, 0, .05, BK, step=.9); g.box('concrete', -.05, w+.05, -1.2, .05, -.05, .06, '#8f887c', step=2)
    def gable(g, x0, x1, c, win, hz_):                                                             # фронтон: плечи и щипец, лопатки, тёмное поле, карниз
        sh = Polygon([(x0, 8.9), (x1, 8.9), (x1, 11.0), (x1-.8, 11.05), (c+.12, 11.95), (c-.12, 11.95), (x0+.8, 11.05), (x0, 11.0)]); inn = Polygon([(x0+.95, 8.95), (x1-.95, 8.95), (x1-.95, 10.05), (c+.1, 10.85), (c-.1, 10.85), (x0+.95, 10.05)]); g.wall(P, sh, PC, [win], step=.8); g.face(P, inn.difference(win), .006, PP); pil(g, x0, x0+.8, 9.05, 10.45, .47); pil(g, x1-.8, x1, 9.05, 10.45, .47)
        for o, e in ((.0, .22), (.12, .14), (.24, .07)):
            T_ = [(x0-e*.6, 11.0-o), (x0+.82, 11.05-o), (c, 11.98-o), (x1-.82, 11.05-o), (x1+e*.6, 11.0-o)]; g.prism('trim', Polygon(T_+[(x, y-.12) for x, y in T_[::-1]]), 0, e, CR)
        T_ = [(x0-.2, 11.02), (x0+.82, 11.07), (c, 12.0), (x1-.82, 11.07), (x1+.2, 11.02)]; [g.quad('metal', (*a_, .3), (*b_, .3), (*b_, -.35), (*a_, -.35), '#a9b4ba') for a_, b_ in zip(T_, T_[1:])]; g.prism('zinc', Polygon(T_+[(x, y-.05) for x, y in T_[::-1]]), .27, .3, '#a9b4ba')
        l_ = 3.6; Frame(k, (g.o+g.t*x0-g.n*l_)[:2], g.n, Z).wall('metal', Polygon([(0, 8.6), (l_, 8.6), (l_, 10.95), (0, 10.6)]), '#c9cfd2', step=2); Frame(k, (g.o+g.t*x1)[:2], -g.n, Z).wall('metal', Polygon([(0, 8.6), (l_, 8.6), (l_, 10.6), (0, 10.95)]), '#c9cfd2', step=2)
        # кровля фронтона назад до гребня
        W_ = lambda x, y, z: g.W([(x, y, z)])[0]; [tin(k, q_, RF, SF, .7) for q_ in ([W_(c, 11.9, -.3), W_(x0-.25, 10.75, -.3), W_(x0-.25, 10.75, -5.6), W_(c, 11.9, -hz_)][::-1], [W_(c, 11.9, -.3), W_(x1+.25, 10.75, -.3), W_(x1+.25, 10.75, -5.6), W_(c, 11.9, -hz_)])]
    def arched(g):                                                                                 # окно фронтона к Красной: средняя створка с полукругом, наличник с сухариками
        q = unary_union([box(8.45, 8.72, 9.98, 9.38), arch(9.21, 8.72, .62, 1.0, .3, 12)]); g.edges(P, q, -.16, 0, WH, inward=True); g.face('glassl', q, -.12, '#8f9aa0'); i_ = q.buffer(-.06, join_style=2); g.prism('trim', q.difference(i_), -.12, -.05, '#f0f1f0'); [g.box('trim', x-.03, x+.03, 8.72, 9.38, -.12, -.05, '#f0f1f0') for x in (8.92, 9.5)]
        o = Polygon([(8.05, 9.3), (8.05, 10.0), (8.75, 10.05), (9.0, 10.2), (9.42, 10.2), (9.67, 10.05), (10.4, 10.0), (10.4, 9.3), (10.15, 9.3), (10.15, 8.7), (8.28, 8.7), (8.28, 9.3)]); g.bevel('trim', o.difference(q), 0, .1, .02, CR); [g.box('trim', x, x+.06, 9.78, 9.92, .1, .16, WH) for x in np.arange(8.2, 10.3, .14) if not 8.75 < x < 9.65]; [g.prism('trim', affinity.rotate(box(9.18, 9.88, 9.24, 10.04), a_, origin=(9.21, 9.42)), .1, .16, WH) for a_ in range(-60, 61, 15)]; return q
    def wide(g, c=11.73):                                                                          # окно фронтона к Виноградовой: пологая дуга с сухариками
        q = window(g, c, 8.68, 1.84, 1.62, .3, 3, (.28,), frame='#f0f1f0', depth=.16, sill='#cdd1d1', reveal=WH, wallmat=P, dark=5); o = arch(c, 8.66, 2.3, 2.0, .34, 14).union(box(c-1.32, 9.85, c+1.32, 10.42)); g.bevel('trim', o.difference(q), 0, .09, .02, CR); r = arch(c, 8.66, 2.0, 1.86, .32, 14).difference(arch(c, 8.6, 1.9, 1.78, .31, 14)); [g.box('trim', x, x+.07, 10.22+.1*(1-((x-c)/1.1)**2), 10.36+.1*(1-((x-c)/1.1)**2), .09, .15, WH) for x in np.arange(c-1.1, c+1.05, .15)]; g.box('trim', c-1.15, c+1.15, 8.27, 8.42, 0, .1, CR); g.box('trim', c-1.15, c+1.15, 8.5, 8.6, 0, .13, CR); return q
    def fside(g, seen=True):                                                                       # сторона к Красной и её повтор во дворе
        w1 = arched(g); q = [up(g, 2.46, 4.7), up(g, 8.42, 9.98, cols=2, y1=7.32), up(g, 13.98, 16.1), dn(g, 2.45, 4.6), dn(g, 8.42, 9.98, cols=2), dn(g, 13.96, 16.1)]; g.wall(P, box(0, 0, L, HW), PC, q, step=.8)
        for a_, b_, y1 in ((.66, 1.7, 7.0), (5.46, 6.2, 6.98), (7.06, 7.62, 6.88), (10.86, 11.5, 6.9), (12.28, 13.1, 6.93), (16.87, 17.92, 7.0)): dark(g, a_, b_, 2.38, y1)
        for a_, b_ in ((0, .62), (6.24, 7.0), (11.54, 12.22), (17.96, L)): pil(g, a_, b_, 2.62, 6.64)
        pan(g, 2.42, 4.73); pan(g, 8.35, 10.05); pan(g, 13.9, 16.15); corn(g, 0, L); base(g, L); gable(g, 5.95, 12.55, 9.25, w1, 7.0)
    fside(f); b = S(L, -D, 'b'); fside(b)
    def tx(g, s, x, y, h_, col, z, font='sans', w=None): g.text('sign', s, x, y, h_, z, col, font, maxw=w)
    def spread(g, s, x0, x1, y, h_, col, z, font='pt'): n_ = len(s); [g.text('sign', c_, x0+(x1-x0)*(i+.5)/n_, y, h_, z, col, font, maxw=(x1-x0)/n_*.96) for i, c_ in enumerate(s)]
    # ---- вывески к Красной
    g = f.sub(dz=.1); g.box('sign', .15, 18.45, .8, 2.37, 0, .06, '#17131f'); g.face('sign', Polygon([(.15, .8), (2.7, .8), (2.4, 2.37), (.15, 2.37)]), .062, '#3a2358'); g.face('sign', Polygon([(13.0, .8), (18.45, .8), (18.45, 2.37), (14.2, 2.37)]), .062, '#241d3d'); spread(g, 'АВТОЗАПЧАСТИ', 2.72, 16.15, 1.03, 1.08, '#e9eaec', .07)
    for s_, y, x1 in (('Флагман', 1.75, 2.45), ('АВТО', 1.24, 1.75)): tx(g, s_, .55+(x1-.55)/2, y, .46, '#e4e0ee', .066, 'pt', x1-.45); tx(g, s_, .55+(x1-.55)/2, y+.02, .4, '#4b2f9c', .07, 'pt', (x1-.5)*.93)
    g.prism('sign', ellipse(.62, 1.02, .2, .24, 16), .064, .068, '#8f8f99'); g.prism('sign', ellipse(.62, 1.02, .15, .18, 16), .068, .07, '#2a2433')
    [(g.prism('sign', ellipse(x, y, r_, r_, 18), .064, .068, c0), g.prism('sign', ellipse(x, y, r_*.6, r_*.6, 14), .068, .072, c1)) for x, y, r_, c0, c1 in ((17.35, 1.75, .5, '#2e2e34', '#9a9ca4'), (16.75, 1.35, .28, '#b8b9bf', '#7f8188'), (16.35, 1.05, .2, '#c9a63e', '#d9c27a'), (17.0, 1.1, .16, '#c8482f', '#d98b72'))]; g.prism('sign', box(16.55, 1.5, 17.0, 1.62), .072, .076, '#d2452c'); [g.prism('sign', affinity.rotate(box(17.35, 1.0+.11*i, 17.75, 1.07+.11*i), 25), .072, .076, '#cf3a30') for i in range(6)]
    g = f.sub(dz=.14); g.box('sign', 9.1, 16.76, 4.62, 5.9, 0, .05, '#241c2b'); [g.face('sign', box(9.1+.45*i, 4.62, 9.1+.45*(i+1), 5.9), .052, c_) for i, c_ in enumerate(('#4a2560', '#56296e', '#5f2d7a', '#5a2b72', '#4b2660', '#3c224e', '#31203f'))]
    for x, s_ in ((10.2, ('МЕБЕЛЬ', 'по вашим размерам', 'под заказ')), (12.2, ('ФАБРИЧНАЯ', 'МЕБЕЛЬ', '(в наличии)')), (13.95, ('ДИЗАЙН', 'ИНТЕРЬЕРА', 'индивидуальные проекты')), (15.8, ('МЕБЕЛИ', '', '1 этаж'))):
        for s, y, h_, c_ in zip(s_, (5.12, 4.95, 4.76), (.17, .13 if x > 11 else .08, .08), ('#ece8f0', '#ece8f0', '#c79fd6')): tx(g, s, x, y, h_, c_, .058, 'pt', 1.45) if s else None
        g.prism('sign', ellipse(x, 5.56, .22, .13, 12).difference(ellipse(x, 5.56, .18, .09, 12)), .056, .06, '#c79fd6') if x < 15 else [g.prism('sign', Polygon([(x+a_, 5.36), (x+a_+.14, 5.36), (x+a_+.36, 5.74), (x+a_+.24, 5.74)]), .056, .06, '#e6c2ea') for a_ in (-.42, -.08)]
    [g.box('sign', x, x+.012, 4.75, 5.78, .054, .058, '#a37fb8') for x in (11.2, 13.1)]
    g = f.sub(dz=.03); g.box('metal', .3, .55, 1.95, 4.6, .06, .16, '#a3abb0'); f.lathe('metal', [(.05, 0), (.07, .05), (.07, .16), (.02, .2)], .3, .16, '#e4e5e3', 10, y=4.9)
    # стакан «MAKI coffee» у угла
    c = Q(18.3, .0, 0)[:2]; cup = Polygon([(.33, 2.68), (.83, 2.68), (.95, 3.62), (.22, 3.62)])
    for e, m_ in ((Frame(k, c, f.n, Z), 1), (Frame(k, c-f.t*.02, -f.n, Z), -1)): q = cup if m_ > 0 else affinity.scale(cup, -1, 1, origin=(0, 0)); e.prism('sign', q, 0, .08, '#cf4327'); a_, b_ = sorted((.18*m_, 1.0*m_)); e.box('sign', a_, b_, 3.62, 3.78, 0, .1, '#e6e6e4'); [e.text('sign', s_, .58*m_+dx, 3.12, h_, .085, '#efe9e4', 'pt', vertical=False, maxw=.5) for s_, dx, h_ in (('MAKI', 0, .15),)]; e.text('sign', 'coffee', .58*m_, 2.88, .13, .085, '#efe9e4', 'pt', maxw=.42); [e.tube('iron', [(.0, y, .04), (.3*m_, y, .04)], .015, '#4a4c4e', 5) for y in (2.95, 3.4)]
    # ---- Виноградова
    v = S(L, 0, 'r'); g_w[0] = D
    def vside(g, seen):
        w1 = wide(g); H_ = []
        for x0, x1, y0, y1 in ((3.48, 6.57, 5.87, 7.2), (17.27, 20.22, 6.1, 7.52)):                   # спаренные окна верха под общим наличником
            m = (x0+x1)/2; H_ += [window(g, (a_+b_)/2, y0, b_-a_, y1-y0, 0, 2, (), frame='#f0f1f0', depth=.16, sill='#cdd1d1', reveal=WH, wallmat=P) for a_, b_ in ((x0, m-.13), (m+.13, x1))]; ears(g, x0, x1, y1, .66, y1-.7); g.box('trim', m-.13, m+.13, y0, y1, 0, .06, WH)
        H_ += [dn(g, 3.55, 6.55, 2.57, 4.17, 4), dn(g, 17.28, 20.27, 2.76, 4.44, 4)]; mw = window(g, 11.75, 6.02, 1.86, 1.3, 0, 3, (), frame='#f0f1f0', depth=.16, sill='#cdd1d1', reveal=WH, wallmat=P, dark=5); H_.append(mw); g.box('trim', 10.62, 13.12, 7.4, 7.62, 0, .12, WH); g.box('trim', 10.8, 12.7, 5.6, 5.95, 0, .05, WH)
        en = [box(10.16, .45, 13.44, 4.18)] if seen else []; g.wall(P, box(0, 0, D, HW).difference(w1), PC, H_+en, step=.8)
        dark(g, 10.12, 13.52, 4.3 if seen else 1.6, 8.98) if not seen else [g.face(P, o_, .004, PP) for o_ in [box(10.12, 4.3, 13.52, 8.98).difference(unary_union(H_))]]
        for a_, b_, y0, y1 in ((.42, 2.76, 2.4, 6.62), (7.26, 9.3, 2.4, 6.86), (14.5, 16.6, 1.62, 7.02), (21.25, 23.6, 1.62, 7.2)): dark(g, a_, b_, y0, y1)
        for a_, b_ in ((0, .37), (9.44, 10.12), (13.52, 14.24), (23.68, D)): pil(g, a_, b_, 1.62 if a_ > 9 else 2.6, 6.6)
        pan(g, 3.48, 6.58, 5.0, 5.48); pan(g, 17.3, 20.6, 5.28, 5.85); corn(g, 0, 10.1); corn(g, 13.5, D); base(g, D); g.box('trim', 13.5, D, 1.5, 1.6, 0, .07, CR, step=2); gable(g, 9.42, 14.3, 11.86, w1, 5.6)
        return en
    en = vside(v, True)[0]; e_ = S(0, -D, 'l'); w1 = wide(e_, 11.55); tw = window(e_, 11.65, 3.2, 1.9, 2.68, 0, 3, (.25, .5, .75), frame='#f0f1f0', depth=.14, sill='#cdd1d1', reveal=WH, wallmat=P, dark=5); s1 = window(e_, 15.22, 5.4, 1.25, .86, 0, 2, (), frame='#f0f1f0', depth=.12, sill='#cdd1d1', reveal=WH, wallmat=P); s2 = window(e_, 18.13, 5.0, 1.42, .98, 0, 3, (), frame='#f0f1f0', depth=.12, sill='#cdd1d1', reveal=WH, wallmat=P); lq = [window(e_, x, y, 1.4, 1.4, 0, 2, (.24,), frame='#f0f1f0', depth=.14, sill='#cdd1d1', reveal=CR, wallmat=P) for x in (2.4, 6.2) for y in (2.6, 5.8)]
    e_.wall(P, box(0, 0, D, HW).difference(w1), PC, [tw, s1, s2, *lq], step=.8); e_.bevel('trim', box(10.55, 2.98, 12.8, 6.1).difference(tw), 0, .06, .015, CR); [dark(e_, a_, b_, 1.5, y1) for a_, b_, y1 in ((14.25, 14.55, 6.3), (19.5, 23.2, 6.9))]; [pil(e_, a_, b_, 1.5, 6.6) for a_, b_ in ((0, .62), (9.44, 10.12), (13.45, 14.2), (23.5, D))]
    e_.box('trim', 15.85, 19.4, 6.15, 7.02, 0, .1, WH); [e_.box('trim', x, x+.09, 6.02, 6.15, 0, .08, WH) for x in np.arange(15.9, 19.3, .2)]; [e_.box('trim', a_, b_, c0, c1, 0, .06, WH) for a_, b_, c0, c1 in ((16.5, 19.75, 3.85, 4.02), (16.5, 16.66, 2.3, 3.9), (19.6, 19.75, 2.3, 3.9))]; g_w[0] = D; corn(e_, 0, D); base(e_, D); e_.box('trim', 0, D, 1.4, 1.5, 0, .06, CR, step=2); gable(e_, 9.42, 14.3, 11.86, w1, 5.6)
    # входная ось: белые панели, две двери, вывеска
    v.edges(P, en, -.16, 0, WH, inward=True); g = v.sub(dz=-.16); g.face('trim', en, 0, '#e6e8e8'); [g.box('trim', 10.16, 13.44, y-.02, y+.02, 0, .02, '#bfc4c4') for y in (3.58, 2.96)]; g.box('trim', 11.73, 11.77, 2.5, 4.18, 0, .02, '#bfc4c4'); g.box('trim', 10.16, 13.44, 2.44, 2.52, 0, .05, '#f0f1f0')
    for x0, x1, y0 in ((10.24, 10.42, 1.2), (10.62, 11.4, 1.25), (11.6, 12.0, 1.2), (12.1, 12.3, 1.2), (12.5, 13.2, 1.2)): g.box('trim', x0-.05, x1+.05, y0-.05, 2.36, 0, .03, '#f0f1f0'); g.face('glassl', box(x0, y0, x1, 2.31), .034, '#3b4246')
    [g.box('trim', x-.02, x+.02, .5, 2.44, 0, .045, '#c4c9c9') for x in (10.48, 11.52, 12.05, 12.38)]; [g.tube('iron', [(x, 1.3, .05), (x, 1.36, .12), (x, 1.68, .12), (x, 1.74, .05)], .016, '#3a3d3f', 5) for x in (11.32, 12.56)]
    g = v.sub(dz=.12); g.box('sign', 9.46, 14.3, 4.24, 5.58, 0, .1, '#e6e6e6'); tx(g, 'Торговый центр', 11.85, 5.06, .28, '#b06a72', .106, 'pt', 2.7); [g.text('sign', c_, 9.68+4.5*(i+.5)/7, 4.38, .55, z_, '#7e1f22' if z_ < .18 else '#b22a2c', 'serif', maxw=.62) for z_ in (.12, .15, .19) for i, c_ in enumerate('ФЛАГМАН')]
    # щиты слева
    g = v.sub(dz=.1); B = lambda x0, x1, y0, y1, c_, z=.05: g.box('sign', x0, x1, y0, y1, 0, z, c_)
    B(.09, 2.95, .9, 2.34, '#c92a3c'); tx(g, 'МирАнтенн', 1.52, 1.72, .38, '#f2eaea', .056, 'pt', 2.5); [(g.box('sign', .3+.52*i, .68+.52*i, 1.08, 1.46, .05, .056, '#efe6e6'), g.prism('sign', ellipse(.49+.52*i, 1.31, .09, .08, 8), .056, .06, '#c92a3c')) for i in range(5)]
    B(2.97, 5.97, .9, 2.34, '#1a1a24'); g.prism('sign', ellipse(3.85, 2.06, .5, .16, 16).difference(ellipse(3.85, 2.04, .44, .11, 16)), .05, .056, '#6a5ac0'); g.box('sign', 3.0, 5.4, 1.9, 1.93, .05, .055, '#b03058'); g.prism('sign', ellipse(5.25, 1.95, .34, .3, 20).difference(ellipse(5.25, 1.95, .27, .23, 20)), .05, .056, '#d8562f'); tx(g, 'АвтоЗвук', 4.45, 1.46, .36, '#ececf0', .06, 'pt', 2.6); tx(g, 'на Красной', 5.0, 1.12, .18, '#d0454a', .058, 'pt', 1.3); [g.prism('sign', ellipse(x, 1.1, r_, r_, 16).difference(ellipse(x, 1.1, r_*.75, r_*.75, 16)), .05, .056, '#b9bcc4') for x, r_ in ((3.45, .14), (3.85, .19), (4.25, .14))]
    B(5.98, 8.08, 1.24, 2.34, '#6fae3c'); B(8.08, 9.0, 1.24, 2.34, '#d13e8c'); B(5.98, 9.0, .9, 1.24, '#4a3a92'); g.box('sign', 6.2, 7.42, 1.34, 2.2, .05, .06, '#27408c'); tx(g, 'SMART TV', 6.8, 1.72, .12, '#e4e6ee', .064, 'pt', .8); tx(g, 'ТЕЛЕВИЗОРЫ ПО РАЗУМНЫМ ЦЕНАМ', 7.48, 1.02, .12, '#eceaf2', .056, 'pt', 2.75); [(g.box('sign', 7.85, 8.85, y, y+.38, .05, .058, '#eef0ee'), tx(g, s_, 8.35, y+.2, .12, '#2b2f38', .062, 'pt', .85), tx(g, s2, 8.35, y+.06, .08, '#2b2f38', .062, 'pt', .85)) for y, s_, s2 in ((1.86, '2 ГОДА', 'ГАРАНТИЯ'), (1.38, '0 %', 'РАССРОЧКА'))]
    B(.7, 2.58, 5.72, 6.7, '#e6e9ee'); tx(g, 'MAKI YAMA', 1.64, 6.2, .24, '#23262c', .056, 'script', 1.6); tx(g, 'студия суши', 1.7, 5.95, .1, '#23262c', .056, 'script'); B(.6, 2.6, 4.74, 5.68, '#17191d'); [tx(g, s_, 1.6, y, .19, '#4fa9d6', .056, 'pt', 1.35) for s_, y in (('ЛИБЕРТИ', 5.38), ('ВЕЙП', 5.12), ('ТАБАК', 4.86))]
    B(.62, 2.65, 3.65, 4.57, '#cfd3d4', .1); [g.box('sign', a_, b_, 4.4, 4.53, .1, .104, c_) for a_, b_, c_ in ((.66, 1.36, '#4c6470'), (1.36, 1.92, '#c5404a'), (1.92, 2.6, '#4c6470'))]; tx(g, 'всё для', 1.64, 4.43, .07, '#eceeee', .108, 'pt'); tx(g, 'ИНОМАРОК', 1.64, 4.16, .18, '#c5404a', .106, 'pt', 1.6); tx(g, 'ЗДЕСЬ!', 1.64, 4.0, .08, '#3d6f96', .106, 'pt'); g.prism('sign', Polygon([(1.4, 3.86), (1.88, 3.86), (1.64, 3.7)]), .1, .106, '#d25a86'); [g.prism('sign', Polygon([(x, y), (x+.55*s_, y), (x+.4*s_, y-.13), (x+.15*s_, y-.13)]), .1, .106, '#3f7fb0') for x, s_ in ((.72, 1), (2.56, -1)) for y in (4.06, 3.86)]
    B(.65, 2.67, 2.54, 3.47, '#e9ebec', .1); tx(g, 'ТЕЛЕВИЗОРЫ', 1.66, 3.2, .2, '#c02a30', .106, 'pt', 1.85); g.prism('sign', affinity.rotate(box(.8, 2.66, 1.75, 3.1), 3), .1, .106, '#d2356a'); tx(g, 'НИЗКИЕ', 1.28, 2.9, .14, '#f2eef0', .11, 'pt', .8); tx(g, 'ЦЕНЫ', 1.28, 2.71, .14, '#f2eef0', .11, 'pt', .8); g.box('sign', 2.0, 2.55, 2.68, 3.05, .1, .106, '#35566c'); g.box('sign', .1, .4, 2.38, 2.76, 0, .03, '#e6e8ec'); tx(g, '3', .25, 2.47, .22, '#3d4a86', .036)
    B(7.27, 9.3, 2.51, 5.67, '#e4e5e8', .06); g.face('sign', Polygon([(7.27, 4.1), (7.95, 4.1), (7.95, 5.67), (7.27, 5.67)]), .062, '#77778f'); tx(g, 'Кухни', 8.6, 4.72, .3, '#3b3d44', .066, 'pt', .98); [g.box('sign', 8.12, 8.12+w_, y, y+.035, .06, .064, '#8b8d94') for w_, y in ((.95, 4.56), (.7, 4.46), (.8, 5.35), (.8, 5.25), (.6, 5.15))]; tx(g, 'МЕБЕЛЬНАЯ', 7.61, 5.02, .07, '#e6e6ec', .066, 'pt', .55); g.prism('sign', Polygon([(7.45, 5.15), (7.77, 5.15), (7.77, 5.38), (7.61, 5.5), (7.45, 5.38)]).difference(box(7.5, 5.18, 7.72, 5.34)), .062, .066, '#dcdce4'); g.box('sign', 7.5, 7.74, 4.3, 4.54, .062, .066, '#dfe0e4'); g.box('sign', 7.55, 7.69, 4.35, 4.49, .066, .068, '#3b3d44'); g.box('sign', 7.3, 9.27, 2.54, 3.1, .06, .064, '#cfcac2'); g.box('sign', 7.5, 8.4, 3.62, 3.86, .06, .064, '#c98458'); g.box('sign', 7.3, 9.0, 3.1, 3.18, .064, .068, '#a89a8a'); g.prism('sign', ellipse(8.95, 3.6, .24, .24, 20).difference(ellipse(8.95, 3.6, .22, .22, 20)), .062, .066, '#8a8c93'); tx(g, '20%', 8.95, 3.54, .13, '#4a4c53', .066, 'pt'); g.tube('iron', [(7.25, 2.48, .05), (9.32, 2.48, .05), (9.32, 5.7, .05), (7.25, 5.7, .05), (7.25, 2.48, .05)], .015, '#3f4144', 4)
    # правая часть: таблички на трубках
    B(9.54, 10.1, 1.85, 2.62, '#c9ad54', .03); g.box('sign', 9.6, 10.04, 2.32, 2.46, .03, .034, '#2f2a22'); g.box('sign', 9.6, 10.04, 1.95, 2.28, .03, .034, '#ddd8d0'); B(13.62, 14.05, 1.62, 2.46, '#d9dedf', .03); [g.box('sign', 13.7, 13.97, 2.3-.1*i, 2.33-.1*i, .03, .034, '#6a7278') for i in range(6)]
    B(14.53, 16.56, 2.66, 3.63, '#d3dedf', .06); [g.box('sign', a_, b_, 3.32, 3.5, .06, .064, '#b9bf4a') for a_, b_ in ((14.65, 15.15), (15.95, 16.42))]; g.prism('sign', ellipse(15.55, 3.2, .3, .3, 20), .06, .064, '#a6cdc4'); [g.box('sign', x, x+.5, 3.2-.08*i, 3.22-.08*i, .06, .064, '#7d8c94') for x in (14.65, 15.95) for i in range(5)]; tx(g, 'ТЦ «Флагман»', 15.55, 2.78, .08, '#3f5a68', .066, 'pt', .7)
    B(15.28, 15.9, 1.82, 2.2, '#c9483a', .03); g.box('sign', 15.32, 15.86, 1.92, 2.08, .03, .034, '#d8b84a'); tx(g, 'ВНИМАНИЕ!', 15.59, 2.11, .06, '#f2e9e2', .034, 'pt', .52); B(21.47, 23.62, 2.76, 3.76, '#cf7426', .06); tx(g, 'ПАРИКМАХЕРСКАЯ', 22.6, 3.48, .13, '#f0dfc6', .066, 'pt', 1.8); g.box('sign', 22.4, 23.5, 3.08, 3.36, .06, .064, '#c9b13c'); tx(g, 'ЧИК-ЧИК', 21.9, 3.12, .1, '#f0dfc6', .066, 'pt', .7); tx(g, '2-ой этаж, кабинет №7', 22.55, 2.84, .08, '#f0dfc6', .066, 'pt', 1.7)
    for x0, x1, y1 in ((14.45, 16.62, 5.75), (21.5, 23.6, 5.75)): [g.tube('iron', [(x, 2.7, .0), (x, y1, .0)], .02, '#3f3c3a', 5) for x in (x0+.05, x1-.05)]; [g.tube('iron', [(x0, y, .0), (x1, y, .0)], .018, '#3f3c3a', 5) for y in (y1, y1-.95)]
    v.box('concrete', .1, 9.3, -.3, .42, .05, .85, '#aaa59a', step=2); g = v.sub(dz=.6); g.lathe('metal', [(.0, .72), (.17, .72), (.19, 1.32), (.17, 1.32)], 12.0, 0, '#3f3a38', 10); g.tube('iron', [(12.0, .2, 0), (12.0, 1.5, -.1)], .02, '#3f3a38', 5)
    # ---- пристройка вдоль северо-восточной стороны
    xw = 1.65; g = v.sub(dx=D, dz=-.02); dr = box(.42, .6, 1.5, 4.13); g.wall(P, Polygon([(0, 0), (xw, 0), (xw, 6.05), (0, 6.5)]), PP, [dr], step=.8); g.edges(P, dr, -.1, 0, WH, inward=True); g.face('trim', dr, -.1, '#e9ebeb'); [g.box('trim', .42, 1.5, y, y+.06, -.1, -.06, '#c4c9c9') for y in (2.65, 3.4)]; g.face('glassl', box(.72, 1.3, 1.25, 2.5), -.09, '#8b979c'); g.box('trim', .5, .56, .6, 2.65, -.1, -.05, '#c4c9c9'); g.box('concrete', .2, 1.7, -.5, .55, 0, .9, '#a39e94')
    e2 = Frame(k, Q(L, -D-xw, 0)[:2], -f.t, Z); q = [window(e2, x, y, 1.1, 1.3, 0, 2, (.3,), frame='#f0f1f0', depth=.14, wallmat=P) for x in (3.0, 6.4, 9.8, 13.2, 16.2) for y in (1.7, 4.0)]; e2.wall(P, box(0, 0, L, 6.05), PP, q, step=.8); base(e2, L); Frame(k, Q(0, -D-xw, 0)[:2], f.n, Z).wall(P, Polygon([(0, 0), (xw, 0), (xw, 6.5), (0, 6.05)]), PP, step=1); tin(k, [Q(L+.2, -D+.02, 6.55), Q(L+.2, -D-xw-.3, 6.0), Q(-.2, -D-xw-.3, 6.0), Q(-.2, -D+.02, 6.55)], RF, SF, .7); dish(k, Q(L+.12, -D-1.0, 0)[:2], f.t, Z+5.35, .42)
    # ---- навес над спуском со стороны дома 59: кирпичный бортик, синий щит, скат из профлиста; щиток «ЗАПЧАСТИ» на углу
    f.sub(dx=-2.05, dz=-.1).box('brickp', 0, 2.05, -.4, .8, -.12, .0, BK, back=True); both(k, [Q(-2.3, .1, .88), Q(.0, .1, .88), Q(.0, -9.9, 2.97), Q(-2.3, -9.9, 2.97)], '#aeb9bf', 'prof', '#8f8a80'); g = Frame(k, Q(-2.05, -8.9, 0)[:2], f.n, Z); g.box('brickp', 0, 8.9, -.4, .52, -.1, 0, BK, back=True); g.wall('sign', Polygon([(0, .52), (8.9, .52), (8.9, .78), (0, 2.62)]), '#2f6f9f', step=2); [g.text('sign', s_, x, y, h_, .02, c_, 'pt', maxw=w_) for s_, x, y, h_, c_, w_ in (('Флагман', 2.0, 1.55, .5, '#d9b9b4', 2.6), ('АВТО', 2.6, .9, .45, '#d9b9b4', 1.4))]; g.prism('sign', ellipse(4.4, 1.05, .7, .2, 16), 0, .02, '#dfe6ea'); [g.prism('sign', ellipse(x, .9, .13, .13, 12), .02, .026, '#23282d') for x in (4.0, 4.8)]; [g.tube('iron', [(-.95, -.3, -y), (-.95, 2.75, -y)], .03, '#7f8488', 5) for y in (.05, 1.9)]
    for e, m_ in ((Frame(k, Q(.12, 0, 0)[:2], f.n, Z), 1), (Frame(k, Q(.14, 0, 0)[:2], -f.n, Z), -1)): a_, b_ = sorted((.1*m_, .48*m_)); e.box('sign', a_, b_, 2.3, 4.2, 0, .03, '#e4e5e6'); [e.text('sign', c_, .29*m_, 3.95-.225*i, .17, .034, '#b52a33', 'pt') for i, c_ in enumerate('ЗАПЧАСТИ')]
    # ---- крыша
    o, ze, zr = .75, 8.98, 13.0; p_ = (zr-ze)/(L/2+o); z0 = ze+o*p_; T = lambda *q_: tin(k, [Q(*a_) for a_ in q_], RF, SF, .62); xr, y0, y1 = L/2, -L/2, -D+L/2; c4 = [(0, 0, z0), (L, 0, z0), (L, -D, z0), (0, -D, z0)]; A_, B_ = (xr, y0, zr), (xr, y1, zr); T(c4[0], c4[1], A_); T(c4[1], c4[2], B_, A_); T(c4[2], c4[3], B_); T(c4[3], c4[0], A_, B_)
    e4 = [(-o, o, ze), (L+o, o, ze), (L+o, -D-o, ze), (-o, -D-o, ze)]; [ridge(k, Q(*a_), Q(*b_), '#97a5ad', .045) for a_, b_ in ((e4[0], A_), (e4[1], A_), (e4[2], B_), (e4[3], B_), (A_, B_))]
    for a_, b_, g0, g1, m_ in ((0, 1, 5.95, 12.55, lambda x, e_, z: (x, e_, z)), (1, 2, 9.42, 14.3, lambda x, e_, z: (L+e_, -x, z)), (2, 3, 5.95, 12.55, lambda x, e_, z: (L-x, -D-e_, z)), (3, 0, 9.42, 14.3, lambda x, e_, z: (-e_, -D+x, z))):
        w_ = L if a_ % 2 == 0 else D; T(m_(-o, o, ze), m_(g0-.05, o, ze), m_(g0-.05, 0, z0), m_(0, 0, z0)); T(m_(g1+.05, o, ze), m_(w_+o, o, ze), m_(w_, 0, z0), m_(g1+.05, 0, z0))
    for g, w, a_, b_ in ((f, L, 5.95, 12.55), (v, D, 9.42, 14.3), (b, L, 5.95, 12.55), (e_, D, 9.42, 14.3)):
        for x0, x1 in ((-o, a_-.05), (b_+.05, w+o)):
            g.box('zinc', x0, x1, ze-.06, ze+.08, o-.06, o+.08, ZN, step=2); g.box('zinc', x0, x1, ze-.24, ze-.06, o-.04, o-.01, '#7f898e', step=2); scallop(g, x0, x1, ze-.22, .08, o-.02, '#959da1', .12); g.box('soffit', x0, x1, ze-.22, ze-.16, 0, o-.04, '#b3b2ae', step=2); [g.tube('iron', [(x, ze+.42+dy, o-.5) for x in (x0+.3, x1-.1)], .014, '#4f565a', 4) for dy in (0, .12)]; [g.tube('iron', [(x, ze+.18, o-.5), (x, ze+.56, o-.5)], .016, '#4f565a', 4) for x in np.arange(x0+.4, x1-.1, 1.4)]
    for g, x in ((f, -.02), (v, -.02), (v, 9.3), (v, 14.42), (v, D-.1), (b, .1), (e_, .1)): fall(g, x, .35, .14, o, '#aab2b6', .06, ze+.02)
    # перекрёсток: знак (столб рядом ставит общий код), светофор на газоне, знак «остановка запрещена»
    p = Q(20.9, 4.45, 0)[:2]; rsign(k, p, f.t, Z, [(1, 2.75, 'переход')])
    p = Q(23.0, -2.4, 0)[:2]; h = Frame(k, p, f.t, Z); h.lathe('zinc', [(.09, -.6), (.09, 1.2), (.06, 1.3), (.06, 4.2)], 0, 0, '#7d868a', 10)
    for dr_, y, n_ in ((f.t, 2.95, 3), (f.n, 2.95, 3), (f.t, 1.9, 2), (f.n, 1.9, 2)):
        t_ = np.array([-dr_[1], dr_[0]]); e = Frame(k, p+dr_*.14, t_, Z); hh = .15*n_; e.box('metal', -.16, .16, y-hh, y+hh, 0, .2, '#4a4f4c', back=True); [e.face('sign' if i == 0 else 'dark', ellipse(0, y+hh-.15-.3*i, .1, .1, 14), .21, ('#c4302b', '#4a4222', '#1f3a30')[i]) for i in range(n_)]
    e = Frame(k, p, np.array([-f.t[1], f.t[0]]), Z).sub(dz=.1); o_ = Polygon([(-.42, 4.1), (.42, 4.1), (0, 3.4)]); e.face('sign', o_, 0, '#c8352f'); e.face('sign', affinity.scale(o_, .72, .72, origin=(0, 3.85)), .002, '#eceeea'); e.box('sign', -.35, .35, 1.3, 1.58, 0, .01, '#eceeea'); e.text('sign', 'СТОП', 0, 1.37, .13, .014, '#26282a'); rsign(k, p-f.t*.25, f.n, Z, [(1, 2.75, 'переход'), (-1, 2.75, 'переход')]); rsign(k, Q(22.0, -8.0, 0)[:2], -f.n, Z, [(1, 2.75, 'стоп'), (-1, 2.75, 'стоп')])


def b59(k):
    """Красная 59: двухэтажный дом под охристой доской с широкими лопатками, красно-бурые рамы в охристых наличниках, внизу слева пластик в белом кружеве, шиферная вальма с жестяными коньками, слуховые окна на оба ската, кирпичные трубы, тарелки, сзади пристройка под пологой крышей.
    Решено по четырём точкам 2025 (46.296800,60.764560; 46.296650,60.764660; 46.296500,60.764760; 46.296950,60.764470) с остатком 1-3 px и спутнику z=21. Задний торец виден только сверху: окна там условные."""
    Z = ZB['b59']; f, Q, S = wall_frame(k, (-368.99, 488.69), 134.7, Z); L, D1, D, E, W = 10.7, 14.9, 17.2, 5.35, 'boards'; WL, GR, PL, CS, FR, SF = '#7d6136', '#6f675a', '#735a32', '#6e5e3e', '#57302a', '#4c3d2a'
    def pil(g, x0, x1, y0=-.45, y1=E): n = max(2, int(round((x1-x0)/.15))); [g.box('boards', x0+(x1-x0)*i/n+.004, x0+(x1-x0)*(i+1)/n-.004, y0, y1, 0, .09, PL) for i in range(n)]
    def low(g, w): g.box('boards', 0, w, -.5, .02, 0, .035, GR, step=2); g.box('concrete', 0, w, -1.5, -.5, -.05, .0, '#6f6a60', step=2)
    def win(g, x0, x1, y0, y1, dbl=False, cs=CS, dark=None):                                       # фрамуга сверху, две створки с низким переплётом
        x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, 2, (.29, .84), bar=.035, frame=FR, depth=.07, sill=None, reveal=FR, wallmat='trim', dark=5); o = box(x0-.15, y0-.12, x1+.15, y1+.15); g.bevel('trim', o.difference(q), 0, .05, .012, cs); g.box('trim', x0-.19, x1+.19, y0-.2, y0-.12, 0, .1, '#8f8466'); g.box('trim', x0-.02, x1+.02, y0+h*.7, y0+h*.7+.05, .0, .035, '#5a2722')
        if dbl: g.box('trim', x-.06, x+.06, y0, y1, -.05, .02, FR)
        return q
    def plast(g, x0, x1, y0, y1, lc=True):                                                         # белый пластик, вокруг резное кружево
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, 2, (), frame='#eef0ee', depth=.06, sill=None, reveal='#eef0ee', wallmat='trim', dark=5); g.bevel('trim', box(x0-.05, y0-.05, x1+.05, y1+.05).difference(q), 0, .03, .01, '#e9e9e4')
        if lc:
            WT = '#e6e4dd'
            for x in (x0-.15, x1+.15): [g.box('trim', x+e-.01, x+e+.01, y0-.3, y1+.2, 0, .035, WT) for e in (-.065, .065)]; [g.prism('trim', ellipse(x, y, .055, .05, 8).difference(ellipse(x, y, .028, .026, 8)), 0, .035, WT) for y in np.arange(y0-.25, y1+.2, .11)]
            for y, s in ((y1+.15, 1), (y0-.16, -1)): g.box('trim', x0-.2, x1+.2, y-.012, y+.012, 0, .035, WT); [g.prism('trim', ellipse(x, y+s*.07, .05, .065, 8).difference(ellipse(x, y+s*.07, .024, .034, 8)), .0, .035, WT) for x in np.linspace(x0-.14, x1+.14, 9)]
            [g.box('trim', x-.05, x+.05, y0-.42, y0-.2, 0, .04, WT) for x in (x0-.15, x1+.15)]
        else: g.bevel('trim', box(x0-.17, y0-.15, x1+.17, y1+.16).difference(box(x0-.08, y0-.08, x1+.08, y1+.08)), 0, .035, .01, CS)
        return q
    q = [win(f, a, b_, 3.1, 4.66) for a, b_ in ((.86, 1.75), (2.75, 3.58), (4.47, 5.3), (6.95, 7.77), (8.78, 9.6))]+[plast(f, a, b_, .1, 1.55) for a, b_ in ((1.03, 1.84), (2.87, 3.62), (4.85, 5.56))]+[win(f, a, b_, .1, 1.62) for a, b_ in ((6.94, 7.74), (8.72, 9.44))]
    f.wall(W, box(0, 0, L, E+.2), WL, q, step=.7); low(f, L); [pil(f, a, b_) for a, b_ in ((0, .5), (5.98, 6.5), (10.18, L))]; f.box('metal', .12, .3, 3.3, 4.6, .09, .12, '#7a3a34'); f.box('sign', .3, .62, 1.05, 1.55, .09, .11, '#d8d2b4'); f.lathe('metal', [(.0, 0), (.09, .02), (.09, .16), (.0, .2)], 5.0, .12, '#c9c0a4', 10, y=5.05); f.tube('wire', [(3.05, 5.3, .5), (3.0, 4.9, .1), (2.85, 4.0, .06)], .008, '#cfcabc', 4)
    # бок к «Флагману»
    v = S(L, 0, 'r'); q = [win(v, a, b_, 2.98, 4.56) for a, b_ in ((.62, 1.45), (6.65, 7.42), (9.07, 9.8), (10.62, 11.35), (12.25, 12.97))]+[win(v, a, b_, .1, 1.5) for a, b_ in ((.65, 1.48), (2.3, 3.1), (6.62, 7.32))]+[plast(v, a, b_, .02, 1.22, False) for a, b_ in ((9.07, 9.8), (10.62, 11.32), (12.24, 12.92))]+[win(v, 15.0, 15.45, 3.0, 4.05), win(v, 15.0, 15.45, .45, 1.32)]
    v.wall(W, box(0, 0, D, E+.2), WL, q, step=.8); low(v, D); [pil(v, a, b_) for a, b_ in ((0, .5), (5.55, 6.1), (13.98, 14.55))]; v.box('boards', 0, 5.5, 0, 1.0, .0, .012, GR, step=1.2); v.box('boards', 2.2, 3.35, 2.98, 4.78, 0, .03, '#94723a', step=.6); v.box('dark', 2.2, 2.23, 2.98, 4.78, .03, .034, '#4a3a22'); v.tube('metal', [(8.45, 4.95, .3), (8.27, 4.75, .1), (8.27, -.2, .1)], .055, '#7f3b2c', 7); v.box('iron', .42, .5, 4.0, 4.3, .09, .16, '#3c3a36')
    # бок с огородом
    l = S(0, -D, 'l'); q = [win(l, a, b_, 2.88, 4.36) for a, b_ in ((5.93, 6.6), (7.42, 8.28))]+[win(l, 9.72, 11.08, 2.92, 4.36, True, '#76683f'), win(l, 15.48, 16.27, 2.98, 4.5), win(l, 2.56, 3.45, 2.92, 3.95)]+[win(l, a, b_, .0, 1.13) for a, b_ in ((5.95, 6.65), (7.56, 8.32))]+[win(l, 9.8, 11.22, -.0, 1.14, True, '#76683f'), plast(l, 15.62, 16.4, .1, 1.52)]
    l.wall(W, box(0, 0, D, E+.2), WL, q, step=.8); low(l, D); [pil(l, a, b_) for a, b_ in ((4.58, 5.1), (11.25, 11.75), (D-.5, D))]; l.tube('iron', [(11.8, 2.5, .09), (11.8, 2.5, .6), (11.8, 2.05, .09)], .015, '#3c3a36', 4)
    b = S(L, -D, 'b'); q = [win(b, x, x+.8, y0, y0+1.3) for x in (1.2, 4.2, 7.4) for y0 in (.2, 3.0)]; b.wall(W, box(0, 0, L, 4.7), WL, q, step=.8); low(b, L)
    # шиферная вальма, пологая крыша пристройки
    o, ze, zr = .65, 5.62, 8.55; xm = L/2; hw = xm+o; db = -D1-.6; T = lambda *p_, c='#c2beb4': both(k, [Q(*q_) for q_ in p_], c, 'slate', SF); y0, y1 = o-hw+.45, db+hw-.2; c4 = [(-o, o, ze), (L+o, o, ze), (L+o, db, ze), (-o, db, ze)]; A_, B_ = (xm, y0, zr), (xm, y1, zr)
    T(c4[0], c4[1], A_); T(c4[1], c4[2], B_, A_); T(c4[2], c4[3], B_, c='#b3afa6'); T(c4[3], c4[0], A_, B_, c='#b3afa6')
    for a_, b_ in ((c4[0], A_), (c4[1], A_), (c4[2], B_), (c4[3], B_), (A_, B_)): ridge(k, Q(*a_), Q(*b_), '#b9c3c9', .13)
    T((L+o, db+.1, ze), (L+o, -D-.6, 4.75), (-o, -D-.6, 4.75), (-o, db+.1, ze), c='#b3afa6')
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), o-db), (S(-o, db, 'l'), o-db)): g.box('boards', 0, w, ze-.2, ze-.03, -.05, 0, '#6e5732', step=2); g.box('boards', 0, w, E+.05, E+.1, -o, 0, SF, step=3)
    for s in (1, -1):                                                                              # слуховые окна
        g = S(xm+s*3.3, -7.0-s*0, 'r' if s > 0 else 'l'); cx = 7.0 if s > 0 else None; g = Frame(k, Q(xm+s*3.3, -6.95, 0)[:2], -f.n*s, Z); zf = zr-(zr-ze)*3.3/hw; g.wall('boards', Polygon([(-.62, zf-.1), (.62, zf-.1), (.62, 7.72), (0, 8.1), (-.62, 7.72)]), '#6d5a40', step=1); g.face('dark', box(-.42, zf+.08, .42, 7.65), .01, '#2a221b'); [g.box('boards', -.42, .42, y, y+.06, .01, .05, '#7a3a34') for y in np.arange(zf+.12, 7.6, .13)]
        W_ = lambda x, y, z: g.W([(x, y, z)])[0]; [both(k, q_, '#b3afa6', 'slate', '#6a4a3a') for q_ in ([W_(-.95, 7.6, .4), W_(0, 8.2, .4), W_(0, 8.2, -3.0), W_(-.95, 7.6, -2.6)], [W_(0, 8.2, .4), W_(.95, 7.6, .4), W_(.95, 7.6, -2.6), W_(0, 8.2, -3.0)])]; [raw(k, 'boards', [W_(e*.62, zf-.1, 0), W_(e*.62, 7.72, 0), W_(e*.62, 7.72, -2.4), W_(e*.62, zf-.1, -2.4)], (g.t[0]*e, g.t[1]*e, 0), '#6d5a40', [(0, 0), (1, 0), (1, 1), (0, 1)]) for e in (-1, 1)]
    for u, d, z1, w_ in ((3.7, -5.4, 9.3, .36), (2.5, -8.2, 8.75, .34), (6.95, -5.5, 9.45, .4), (6.9, -8.1, 9.2, .36), (4.3, -12.0, 8.9, .33), (6.8, -11.9, 8.75, .33)): g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('brickp', -w_, w_, 6.3, z1, -w_, w_, '#86684e', back=True); g.box('brickp', -w_-.07, w_+.07, z1-.3, z1-.14, -w_-.07, w_+.07, '#937559', back=True); zq = zr-(zr-ze)*abs(u-xm)/hw; g.box('zinc', -w_-.06, w_+.06, zq-.35, zq+.3, -w_-.06, w_+.06, '#a9b4ba', back=True)
    h = Frame(k, Q(4.6, -6.6, 0)[:2], f.t, Z); h.tube('iron', [(0, 8.2, 0), (0, 11.2, 0)], .02, '#4a4a48', 5); [h.tube('iron', [(-.6, 11.1-.18*i, 0), (.6, 11.1-.18*i, .05)], .008, '#4a4a48', 4) for i in range(3)]
    dish(k, Q(10.62, .1, 0)[:2], f.n, Z+4.8, .46); [dish(k, Q(L+.05, -d_, 0)[:2], f.t, Z+4.35, .36) for d_ in (15.9, 17.0)]
    # столб со знаками «дети» и «40», щиток на колу у въезда
    p = Q(11.0, 4.1, 0)[:2]; e = Frame(k, p, f.t*0+np.array([f.t[0], f.t[1]]), Z); n_ = f.t*.8+f.n*.6; n_ = n_/np.hypot(*n_); t_ = np.array([-n_[1], n_[0]]); e = Frame(k, p, t_, Z).sub(dz=.08); e.lathe('zinc', [(.04, -.6), (.04, 2.95)], 0, -.08, '#9aa0a2', 8); e.box('sign', -.42, .42, 2.1, 2.95, 0, .01, '#d8e23a'); o_ = Polygon([(-.37, 2.2), (.37, 2.2), (0, 2.86)]); e.face('sign', o_, .012, '#c8352f'); e.face('sign', affinity.scale(o_, .7, .7, origin=(0, 2.42)), .014, '#eceeea'); [e.face('sign', ellipse(x, 2.38, .05, .1, 8), .016, '#1c1c1e') for x in (-.07, .08)]; [e.face('sign', ellipse(0, 1.68, r_, r_, 24), .012+.002*i, c_) for i, (r_, c_) in enumerate(((.34, '#c8352f'), (.26, '#eceeea')))]; e.text('sign', '40', 0, 1.56, .24, .018, '#1d1d1f')
    h = Frame(k, Q(14.4, -.3, 0)[:2], v.t*-1, Z); h.tube('iron', [(0, -.5, 0), (0, 2.1, 0)], .025, '#7a746c', 6); h.box('boards', -.06, .06, -.4, .45, -.06, .06, '#6a3a30', back=True); h.box('metal', -.36, .36, 1.35, 2.1, .02, .05, '#dfe0dc', back=True)


def b53(k):
    """Красная 53, КДЦ «Русь»: длинный одноэтажный корпус из розового кирпича под железной крышей вокруг высокого зала из светлого кирпича; слуховые окна полукругом, большой рыжий фронтон над главным входом, плоский навес на столбах, крыльцо с двускатным козырьком и вывеска LOFT.
    Решено по трём точкам 2025 (46.295850,60.764990; 46.296150,60.764850; 46.295520,60.765120) с остатком 1-4 px и спутнику z=20. Корпус за деревьями: окна левее главного входа и на торцах поставлены по тому же шагу, дворовая сторона видна только сверху."""
    Z = ZB['b53']; f, Q, S = wall_frame(k, (-405.77, 583.74), 135.53, Z); L, E, B, W1, PK, WF = 53.0, 3.7, 'brickp', '#b98a80', '#a8a296', '#eceeec'; RF, SF = '#c3ced5', '#8f9498'
    def win(g, x0, x1, y0=1.4, y1=3.2): return window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, 2, (), frame=WF, depth=.12, sill='#cdd1d1', reveal=WF, wallmat='trim')
    def low(g, w): g.box('concrete', 0, w, -1.0, .45, 0, .06, PK, step=2); g.box('brick', 0, w, .45, .6, 0, .02, '#9c5a50', step=2)
    # улица
    ws = [(.6, 2.45), (3.95, 5.8), (7.3, 9.28), (19.34, 21.1), (22.4, 24.3), (25.75, 27.6), (29.1, 30.95), (36.05, 38.0), (39.6, 41.5), (43.06, 44.98)]; q = [win(f, *w_) for w_ in ws]
    d1 = box(32.65, .3, 34.25, 2.55); f.edges(B, d1, -.12, 0, W1, inward=True); f.box('trim', 32.65, 34.25, .3, 2.55, -.12, -.08, WF); [f.box('glassl', x, x+.6, 1.2, 2.4, -.08, -.07, '#6f7d84') for x in (32.76, 33.54)]
    d2 = box(13.5, .1, 15.8, 3.1); f.edges(B, d2, -.5, 0, W1, inward=True); f.box('trim', 13.5, 15.8, .1, 3.1, -.5, -.46, WF); [f.box('glassl', x, x+.72, .95, 2.35, -.46, -.45, '#4c5a60') for x in (13.75, 14.83)]; f.box('dark', 13.7, 15.6, 2.55, 2.95, -.46, -.45, '#39424a')
    f.wall(B, box(0, 0, L, E), W1, q+[d1, d2], step=.8); low(f, L)
    f.box('sign', 11.3, 13.05, .2, 2.4, .0, .06, '#c98a3c'); f.box('sign', 11.3, 13.05, 2.4, 3.3, .0, .06, '#b0402f'); [f.prism('sign', ellipse(x, y, a_, b_, 14), .06, .065, c_) for x, y, a_, b_, c_ in ((11.75, 1.0, .3, .22, '#3f6f9a'), (12.5, 1.4, .3, .26, '#e2c04c'), (12.2, .6, .35, .2, '#7a3f6a'), (12.0, 2.0, .3, .2, '#e6dcc0'))]
    f.box('sign', 16.2, 17.9, .2, 3.3, .0, .06, '#8fa6c8'); [f.prism('sign', ellipse(x, y, a_, b_, 14), .06, .065, c_) for x, y, a_, b_, c_ in ((16.7, 2.4, .3, .3, '#e4e8ee'), (17.4, 1.5, .3, .35, '#c8d4e8'), (16.9, .8, .35, .25, '#5f7fae'))]
    f.box('sign', 32.1, 32.45, 2.0, 2.45, 0, .03, '#a43038'); f.box('sign', 51.75, 52.2, 1.95, 2.3, 0, .05, '#d9d4c0'); [f.tube('zinc', [(x, 3.7, .3), (x, 3.45, .08), (x, .2, .08)], .05, '#8d8f8c', 7) for x in (5.0, 31.6)]
    # вывеска LOFT на досках
    [f.box('boards', 46.07, 51.4, .45+.3*i, .45+.3*i+.285, .0, .06, ('#5a4a2c', '#4a3d24', '#63522f')[i % 3], step=1.3) for i in range(10)]; o_ = Polygon([(46.55, 1.95), (47.0, 1.25), (48.7, .95), (50.4, 1.25), (50.85, 1.95), (50.4, 2.7), (48.7, 3.0), (47.0, 2.7)]); f.prism('sign', o_, .06, .1, '#b79a4a'); f.prism('sign', o_.buffer(-.07, join_style=2), .1, .115, '#221f1c')
    f.box('sign', 47.05, 47.95, 1.5, 2.45, .115, .125, '#c9a84c'); f.box('sign', 47.11, 47.89, 1.56, 2.39, .125, .13, '#2b4a48'); [f.box('sign', x, x+.14, 1.6, y1, .13, .135, '#d8a03a') for x, y1 in ((47.2, 1.95), (47.42, 2.25), (47.64, 2.05))]; f.text('sign', 'LOFT', 49.3, 1.95, .5, .13, '#eceae2', 'serif', maxw=2.2); [f.box('sign', x, x+.13, 1.5, 1.64, .115, .13, '#d9d6cc') for x in np.arange(48.35, 50.2, .21)]
    # подвальные люки под окнами
    for x0, x1 in ((19.4, 22.4), (42.95, 45.6)): [f.quad('concrete', (a_, -.3, z_), (b_, -.3, z_), (b_, .5, .05), (a_, .5, .05), PK) for a_, b_, z_ in ((x0+.05, x1-.05, .9),)]; f.quad('zinc', (x0, .1, 1.15), (x1, .1, 1.15), (x1, .62, .04), (x0, .62, .04), '#9aa4aa'); f.box('concrete', x0+.05, x1-.05, -.4, .06, .0, 1.1, PK)
    # крыльцо с козырьком
    f.box('boards', 32.3, 34.6, -.3, .28, 0, 1.3, '#6b5c4a'); [f.box('boards', 32.4, 34.5, -.3, .28-.14*(i+1), 1.3+.3*i, 1.6+.3*i, '#6b5c4a') for i in range(2)]; f.quad('boards', (34.6, .28, .1), (37.1, -.05, .1), (37.1, -.05, 1.1), (34.6, .28, 1.1), '#7a6a55'); f.quad('boards', (34.6, .28, 1.1), (37.1, -.05, 1.1), (37.1, -.3, 1.1), (34.6, -.3, 1.1), '#5f523f')
    C_ = lambda x, y, z: f.W([(x, y, z)])[0]; [both(k, q_, '#7d8488', 'seam', '#6a5a4a') for q_ in ([C_(32.0, 2.95, 1.5), C_(33.45, 3.62, 1.5), C_(33.45, 3.62, 0), C_(32.0, 2.95, 0)], [C_(33.45, 3.62, 1.5), C_(34.9, 2.95, 1.5), C_(34.9, 2.95, 0), C_(33.45, 3.62, 0)])]; f.prism('boards', Polygon([(32.3, 3.0), (34.6, 3.0), (33.45, 3.53)]), 1.4, 1.44, '#d9d6cc'); [f.tube('iron', [(x, 2.3, .03), (x, 2.98, 1.35)], .025, '#4a4a48', 5) for x in (32.3, 34.6)]
    # плоский навес главного входа
    f.box('concrete', 10.9, 17.9, 4.15, 4.55, .6, 7.6, '#c9c9c4', back=True); f.box('metal', 10.85, 17.95, 4.5, 4.95, 7.45, 7.65, '#4d4a47', back=True); [f.box('metal', x, x+.1, 4.5, 4.95, .6, 7.65, '#4d4a47', back=True) for x in (10.85, 17.85)]; [f.lathe('trim', [(.13, -.6), (.13, 4.15)], x, z, '#c3bfb6', 12) for x in (11.4, 17.4) for z in (3.4, 7.1)]; f.box('concrete', 11.0, 17.9, -.4, .1, 0, 3.0, '#a9a59a'); [f.box('concrete', 13.0, 16.4, -.4, .1-.1*(i+1), 3.0+.35*i, 3.35+.35*i, '#a9a59a') for i in range(1)]
    # торцы, двор
    v = S(L, 0, 'r'); D2 = 28.7; q = [win(v, x, x+1.9) for x in (4.2, 7.7, 14.7, 18.2, 21.7, 25.2)]; v.wall(B, box(0, 0, D2, E), W1, q, step=.8); low(v, D2); v.box('trim', 1.0, 2.1, .3, 2.5, 0, .06, '#5a4a40'); v.box('metal', .3, 5.6, 2.95, 3.03, 0, 1.6, '#4a4f52', back=True); [v.tube('iron', [(x, 2.2, .03), (x, 2.95, 1.5)], .025, '#4a4a48', 5) for x in (.5, 5.3)]
    l = S(0, -18.1, 'l'); q = [win(l, x, x+1.9) for x in (2.0, 5.5, 12.5, 15.4)]; l.wall(B, box(0, 0, 18.1, E), W1, q, step=.8); low(l, 18.1)
    o, ze, m1 = .55, 3.85, .236; zf = lambda d: ze+m1*(o-d); R1, zh = 5.2, zf(-18.5); m2 = (zf(-19.7)-ze)/(L+o-36.5); T = lambda *p_: tin(k, [Q(*q_) for q_ in p_], RF, SF, .62)
    zA = zf(-7.2); T((-o, o, ze), (L+o, o, ze), (36.5, -19.9, zf(-19.9)), (R1, -18.6, zf(-18.6)), (R1, -7.2, zA)); T((-o, -18.6, ze), (-o, o, ze), (R1, -7.2, zA), (R1, -18.6, zA)); T((L+o, o, ze), (L+o, -29.2, ze), (36.5, -29.2, zf(-19.7)), (36.5, -19.9, zf(-19.7)))
    g = Frame(k, Q(R1, -18.6, 0)[:2], f.n, Z); g.wall('metal', Polygon([(0, zA), (11.4, zA), (0, zf(-18.6))]), '#b3bcc2', step=1.5)
    g = Frame(k, Q(L, -28.7, 0)[:2], -f.t, Z); q = [win(g, x, x+1.9) for x in (2.0, 5.5)]; g.wall(B, Polygon([(0, 0), (16.6, 0), (16.6, zf(-19.7)-.15), (0, 3.8)]), W1, q, step=.8); low(g, 16.6); g = Frame(k, Q(0, -18.1, 0)[:2], -f.t, Z)
    for h_, w_ in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), 29.7), (S(-o, -18.6, 'l'), 19.1)): h_.box('trim', 0, w_, ze-.17, ze-.02, -.05, .0, '#d9dcdc', step=2.5); h_.box('boards', 0, w_, 3.66, 3.7, -o, 0, '#b9b4a8', step=3)
    ridge(k, Q(L+o, o, ze), Q(36.5, -19.9, zf(-19.9)), '#aeb9c0', .06); ridge(k, Q(-o, o, ze), Q(R1, -7.2, zA), '#aeb9c0', .06)
    # слуховые окна: рыжая доска полукругом, за ней треугольный скат
    for u in (9.9, 18.1, 26.2, 34.1):
        d_ = -9.8; y_ = zf(d_); g = f.sub(dx=u, dz=d_); a_ = Polygon([(-1.05, y_-.1), (1.05, y_-.1), (1.05, y_+.3), (.72, y_+.42)]+[(.62*math.cos(r), y_+.5+.62*math.sin(r)) for r in np.linspace(0, math.pi, 13)]+[(-.72, y_+.42), (-1.05, y_+.3)]); g.prism('boards', a_, -.05, .05, '#b98352'); g.prism('dark', ellipse(0, y_+.52, .3, .3, 18), .05, .055, '#1d1a18'); [T((u, d_, y_+1.1), (u+s*1.05, d_, y_+.32), (u, d_-4.5, y_+1.1)) if s > 0 else T((u, d_, y_+1.1), (u, d_-4.5, y_+1.1), (u-1.05, d_, y_+.32)) for s in (1, -1)]; [raw(k, 'metal', [Q(u+s*1.05, d_, y_-.1), Q(u+s*1.05, d_, y_+.32), Q(u, d_-4.5, y_+1.1)], (*(f.t[:2]*s), 0.), '#b3bcc2', [(0, 0), (0, 1), (1, 1)]) for s in (1, -1)]
    g = f.sub(dx=13.25, dz=-1.5); y_ = zf(-1.5); g.prism('boards', Polygon([(-3.5, y_-.1), (3.5, y_-.1), (3.5, y_+.25), (1.7, y_+1.0), (0, y_+1.75), (-1.7, y_+1.0), (-3.5, y_+.25)]), -.05, .06, '#b57a48'); g.prism('dark', ellipse(0, y_+.75, .4, .4, 18), .06, .065, '#2a201a'); [g.box('boards', x-.02, x+.02, y_-.05, y_+.3, .06, .075, '#8f5c34') for x in np.arange(-3.3, 3.4, .55)]
    T((13.25, -1.5, y_+1.75), (16.75, -1.5, y_+.25), (13.25, -8.6, y_+1.75)); T((13.25, -1.5, y_+1.75), (13.25, -8.6, y_+1.75), (9.75, -1.5, y_+.25))
    # зал
    h = Frame(k, (-392.19, 596.53), np.array([math.sin(math.radians(134.12)), math.cos(math.radians(134.12))]), Z).sub(dx=.35); HL, HD, HT, HC = 36.0, 18.2, 14.35, '#d9d3c4'; U = lambda x, d, y: h.W([(x, y, d)])[0]
    sd = [(h, HL), (Frame(k, U(HL, 0, 0)[:2], -h.n, Z), HD), (Frame(k, U(HL, -HD, 0)[:2], -h.t, Z), HL), (Frame(k, U(0, -HD, 0)[:2], h.n, Z), HD)]
    for i, (g, w) in enumerate(sd):
        y0 = 3.0 if i == 0 else 0.; q = [win(g, x, x+1.8, 1.4, 3.0) for x in ((4, 11, 18, 25, 31) if i == 2 else ())]; g.wall('brickp', box(0, y0, w, HT), HC, q, step=1.2); g.box('zinc', -.12, w+.12, HT-.02, HT+.16, -.3, .12, '#8d9396', step=2.5)
        if i != 0: g.box('concrete', 0, w, -1.0, .45, 0, .06, PK, step=2)
        r = np.random.default_rng(53+i); [g.box('brick', x, x+.75, y, y+.28, 0, .006, '#a9774f') for x, y in zip(r.uniform(1, w-2, 9), r.uniform(9, 13, 9))]; [g.box('concrete', 0, w, y, y+.12, 0, .02, '#c9c1ab', step=3) for y in (HT-.9,)]
    g = sd[2][0]; g.box('trim', 21.5, 23.6, .1, 2.5, 0, .08, '#6d7478'); sd[3][0].box('metal', 7.0, 8.6, .1, 2.4, 0, .06, '#6d7478'); [sd[3][0].tube('iron', [(x, .8, .15), (x, HT+.6, .15)], .03, '#6b6a66', 5) for x in (12.0, 12.6)]; [sd[3][0].box('iron', 12.0, 12.6, y, y+.03, .13, .16, '#6b6a66') for y in np.arange(1.0, HT, .35)]
    tin(k, [U(-.1, .1, HT+.1), U(HL+.1, .1, HT+.1), U(HL+.1, -HD-.1, HT-.3), U(-.1, -HD-.1, HT-.3)], '#cbd5d9', SF, .9)
    B_ = lambda x, d, w, dp, y0, y1, m_, c_: Frame(k, U(x, d, 0)[:2], h.t, Z).box(m_, -w/2, w/2, y0, y1, -dp/2, dp/2, c_, back=True)
    B_(28.2, -9.2, 3.2, 2.6, HT-.3, HT+1.2, 'metal', '#d9dedf'); B_(4.8, -15.6, 1.6, 1.2, HT-.4, HT+1.1, 'brick', '#a3705a'); B_(2.2, -1.9, 1.1, .8, HT-.2, HT+.9, 'metal', '#c9d0d2'); B_(33.4, -7.0, .8, .8, HT-.3, HT+.8, 'metal', '#c9d0d2')
    for x, d, y1 in ((28.5, -4.3, 5.4), (31.6, -2.5, 3.6), (34.0, -1.2, 6.4), (35.4, -9.0, 3.2)):
        g = Frame(k, U(x, d, 0)[:2], h.t, Z); g.tube('zinc', [(0, HT-.2, 0), (0, HT+y1, 0)], .045, '#8a8f90', 6); [g.tube('iron', [(0, HT+y1*.7, 0), (a_, HT, b_)], .008, '#6b6a66', 4) for a_, b_ in ((1.4, 1.1), (-1.4, 1.1), (0, -1.6))]; [g.box('metal', a_-.09, a_+.09, HT+y1-1.5, HT+y1-.2, b_, b_+.1, '#dfe2e2', back=True) for a_, b_ in ((.3, .1), (-.3, .1), (0, -.35))] if y1 > 5 else None
    dish(k, U(31.0, -4.2, 0)[:2], h.n, Z+HT+1.0, .55); B_(31.0, -4.25, .08, .08, HT-.2, HT+1.0, 'iron', '#6b6a66')
    # пристройки за углом зала: навес и белый ящик
    g = Frame(k, Q(37.4, -33.2, 0)[:2], f.t, Z); g.box('prof', 0, 4.1, -.3, 2.9, 0, 3.7, '#b9c2c4', back=True); g.box('metal', -.1, 4.3, 2.9, 3.0, -.2, 3.9, '#c9d0d2', back=True); g.box('metal', 5.2, 10.2, -.2, 2.5, .8, 3.2, '#d5dadb', back=True)
    # щит «КДЦ Русь приглашает» и тёмный стенд у въезда
    g = Frame(k, Q(11.0, 40.2, 0)[:2], -f.n, Z).sub(dy=-.15); W = 4.6
    [g.box('metal', x-.05, x+.05, -.3, 2.6, -.05, .05, '#2f4f7a', back=True) for x in (0, W/3, 2*W/3, W)]; g.box('concrete', -.3, W+.3, -.4, .05, -.6, .7, '#8f8b82', back=True); [g.quad('sign', (a_, .75, .42), (a_+1.4, .75, .42), (a_+1.4, 1.95, .1), (a_, 1.95, .1), '#c9c4bc') for a_ in (.07, 1.6, 3.13)]; [g.quad('sign', (a_+.15+.42*i, .9, .43), (a_+.5+.42*i, .9, .43), (a_+.5+.42*i, 1.8, .15), (a_+.15+.42*i, 1.8, .15), c_) for a_ in (.07, 1.6, 3.13) for i, c_ in enumerate(('#e2dcd0', '#a86a5a', '#d6d2c4'))]
    g.quad('sign', (-.1, 1.95, .5), (W+.1, 1.95, .5), (W+.1, 2.75, .1), (-.1, 2.75, .1), '#c8642e'); t_ = g.sub(dz=.42); t_.text('sign', 'ПРИГЛАШАЕТ', W/2, 2.05, .36, .1, '#f0ece6', 'pt', maxw=4.0); g.sub(dz=.26).text('sign', 'КДЦ РУСЬ', W/2, 2.45, .24, .1, '#2a1c14', 'pt', maxw=2.4); g.quad('metal', (-.1, .3, -.12), (W+.1, .3, -.12), (W+.1, 2.75, .05), (-.1, 2.75, .05), '#3d3f42'); g.quad('metal', (W+.1, .3, -.13), (-.1, .3, -.13), (-.1, 2.75, .04), (W+.1, 2.75, .04), '#3d3f42'); g.box('metal', -.1, W+.1, .3, .7, -.1, .4, '#4a4d50', back=True)
    g = Frame(k, Q(11.0, 29.1, 0)[:2], -f.n, Z); [g.box('metal', x-.04, x+.04, -.3, 2.4, -.04, .04, '#2a2b2e', back=True) for x in (0, 1.5, 3.0, 4.4)]; g.box('metal', -.05, 4.45, .75, 2.75, .04, .1, '#2a2b2e', back=True); g.text('sign', 'СТЕНД', 2.2, 2.38, .28, .11, '#8a8c8e', 'pt', maxw=3.0); g = Frame(k, Q(9.0, 33.5, 0)[:2], f.t, Z); g.box('metal', -.45, .45, -.05, .7, -.3, .3, '#2f8a74', back=True)


def b51(k):
    """Красная 51 (Пушкина 6), центр занятости и ЗАГС: трёхэтажный корпус из светлого кирпича с рыжими простенками, башня в четыре этажа с белым верхом и зелёным стеклоблоком, вдоль улицы одноэтажный пристрой под сайдингом с зубчатым козырьком, крыльцом и пандусом; торец к Пушкина с двумя входами и стеной зелёного стеклоблока.
    Решено по шести кадрам 2025 (46.295000,60.765420; 46.294700,60.765600 на 80 и 35; 46.295400,60.765180; 46.294950,60.766180; 46.294600,60.766000) с остатком 1-4 px и спутнику z=20. Дворовая сторона видна только сверху: окна там по шагу уличной."""
    Z = ZB['b51']; f, Q, S = wall_frame(k, (-477.42, 623.59), 133.6, Z); BR, WL, RB, GF, PL = 'brickp', '#bfb6a5', '#b87253', '#c4c3bb', '#a89a80'; L0, L1, D0, D1, E0, E1 = 30.0, 42.4, 19.3, 18.4, 11.0, 14.4; RF, SF = '#aebfcb', '#d5d7d5'
    FL = ((1.42, 2.9), (4.68, 6.24), (8.0, 9.56)); WF = '#b9b3a6'
    def win(g, x0, x1, y0, y1, new=False, cols=2, dk=None):
        if new: return window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, cols, (), frame='#eceeec', depth=.12, sill='#cdd1d1', reveal='#dedbd0', wallmat='trim', dark=dk)
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, cols, (), frame=WF, depth=.12, sill='#a9a598', reveal='#b3a88f', wallmat='trim', dark=dk); g.box('trim', x0+(x1-x0)*.36, x0+(x1-x0)*.36+.09, y0, y1, -.1, -.03, '#8f7f68'); return q
    def low(g, w): g.box('plasterw', 0, w, -1.6, -.12, 0, .07, PL, step=2)
    def red(g, x0, x1, y0, y1): g.box('brick', x0, x1, y0-.02, y1+.02, 0, .012, RB)
    def ac(g, x, y, hood=False): g.box('metal', x-.42, x+.42, y, y+.58, .08, .42, '#d9d8d0', back=True); g.prism('dark', ellipse(x+.1, y+.29, .22, .22, 16), .42, .425, '#7f8486'); g.quad('metal', (x-.5, y+.66, .55), (x+.5, y+.66, .55), (x+.5, y+1.0, .02), (x-.5, y+1.0, .02), '#8f979b') if hood else None
    def cam(g, x, y): g.lathe('dark', [(.07, 0), (.07, .3)], x, .0, '#4a332a', 8, y=y)
    # сторона к Красной
    T = [(7.04, 8.57), (9.6, 11.35), (12.75, 14.56), (15.5, 17.27), (18.67, 20.54), (21.45, 23.3), (24.6, 26.45), (27.44, 29.25), (30.6, 32.3), (33.35, 35.1), (36.55, 38.24), (39.26, 41.06)]; q = []
    for i, (a, b_) in enumerate(T):
        for j, (y0, y1) in enumerate(FL):
            if j == 0 and i > 3: continue
            q.append(win(f, a, b_, y0, y1, (i, j) in ((1, 2), (6, 2), (2, 0), (3, 0), (11, 2)), dk=(5 if (i+j) % 3 else 0)))
    for i in (1, 3, 5, 7, 9): [red(f, T[i][1], T[i+1][0], *FL[j]) for j in (range(3) if i < 3 else (1, 2))]
    [red(f, T[11][1], L1, *FL[j]) for j in (1, 2)]; q0 = [p for p in q if p.centroid.x < L0]; q1 = [p for p in q if p.centroid.x > L0]
    f.wall(BR, box(6.2, 0-.15, L0, E0+.1), WL, q0, step=1.0); f.wall(BR, box(L0, -.15, L1, 11.0), WL, q1, step=1.0); low(f, 18); f.wall('plasterw', box(0, -.15, 6.2, E0+.1), '#dedcd4', [], step=1.5)
    for a, b_ in ((11.5, 13.0), (15.9, 17.0)): f.box('dark', a, b_, -.9 if a < 12 else -.8, -.42, .07, .075, '#4a3a2c')
    # щит «Работа»
    f.box('sign', .3, 5.4, 1.5, 10.8, 0, .08, '#e9edf0'); f.box('sign', .32, 5.38, 9.6, 10.75, .08, .09, '#2f5fa8'); f.box('sign', 3.6, 5.3, 8.6, 10.4, .09, .1, '#e3d23a'); f.text('sign', 'СТАБИЛЬНАЯ', 2.6, 8.5, .55, .1, '#2d6a9c', 'pt', maxw=4.0); f.text('sign', 'РАБОТА', 2.85, 7.1, 1.15, .1, '#d8702c', 'pt', maxw=4.8); [f.text('sign', s_, 2.3, y, .34, .1, '#2d6a9c', 'pt', maxw=3.0) for s_, y in (('ДЛЯ МУЖЧИН', 6.5), ('И ЖЕНЩИН', 6.0))]; f.prism('sign', ellipse(4.3, 5.9, .45, .5, 16), .08, .1, '#6f8c9a'); f.prism('sign', Polygon([(3.2, 3.2), (5.38, 3.2), (5.2, 5.0), (4.3, 5.6), (3.5, 5.0)]), .08, .095, '#6f8c9a'); [f.box('sign', .7, .7+w, y, y+.13, .08, .09, '#5f86a8') for y, w in ((5.2, 1.9), (4.85, 2.2), (4.5, 1.7), (4.15, 2.1), (3.8, 2.0))]; f.box('sign', .32, 5.38, 1.52, 3.1, .08, .1, '#e8dc3c'); [f.box('sign', .8+.42*i, 1.08+.42*i, y, y+.42, .1, .11, '#23282d') for y in (1.75, 2.45) for i in range(10) if i not in (2, 6)]
    # торец к Пушкина
    l = S(0, -D0, 'l'); cx = [(1.05, 2.85), (4.4, 5.95), (6.75, 8.5), (9.85, 11.6), (12.68, 14.3)]; q = []
    for j, (y0, y1) in enumerate(FL): q += [win(l, a, b_, y0, y1, i == 0 or (j == 1 and i > 1), 3 if i == 0 else 2, dk=0 if i in (1,) else 5) for i, (a, b_) in enumerate(cx) if not (j == 0 and i == 2)]; red(l, cx[0][1], cx[1][0], y0, y1); red(l, cx[2][1], cx[3][0], y0, y1) if j else None
    d_ = box(7.5, .62, 8.45, 2.75); g_ = box(15.5, 2.25, 17.25, 9.35); d2 = box(16.2, -.35, 17.15, 1.75); l.wall(BR, box(0, -.15, 15.4, E0+.1), WL, q+[d_], step=1.0); l.box('trim', 7.5, 8.45, .62, 2.75, -.1, -.05, '#e6e8e6'); l.edges(BR, d_, -.1, 0, WL, inward=True); low(l, 15.4)
    l.wall('plasterw', box(15.4, -1.2, 18.2, E0+.1), '#b9b2a2', [g_, d2], step=1.5); l.box('plasterw', 18.2, 19.3, -1.2, E0+.1, 0, .35, '#d4d2ca', step=2); l.edges('plasterw', g_, -.12, 0, '#b9b2a2', inward=True); l.box('glassl', 15.5, 17.25, 2.25, 9.35, -.12, -.1, '#2f7a52'); [l.box('trim', 15.5+.219*i-.012, 15.5+.219*i+.012, 2.25, 9.35, -.1, -.08, '#1f5a3c') for i in range(1, 8)]; [l.box('trim', 15.5, 17.25, y-.012, y+.012, -.1, -.08, '#1f5a3c') for y in np.arange(2.47, 9.3, .222)]; l.box('concrete', 15.5, 17.25, 5.75, 5.85, -.1, -.04, '#b9b2a2'); l.box('sign', 15.8, 16.0, 7.0, 7.35, -.08, -.05, '#e4e4de')
    l.edges('plasterw', d2, -.15, 0, '#8d8576', inward=True); l.box('metal', 16.2, 17.15, -.35, 1.75, -.15, -.1, '#2f2d2c'); l.box('sign', 16.35, 16.75, .9, 1.4, -.1, -.09, '#e6e6e2'); C_ = lambda x, y, z: l.W([(x, y, z)])[0]; [both(k, q_, '#3a3c3e', 'seam', '#2f2d2c') for q_ in ([C_(15.75, 1.95, 1.0), C_(16.68, 2.7, 1.0), C_(16.68, 2.7, 0), C_(15.75, 1.95, 0)], [C_(16.68, 2.7, 1.0), C_(17.6, 1.95, 1.0), C_(17.6, 1.95, 0), C_(16.68, 2.7, 0)])]; l.box('concrete', 15.6, 17.9, -1.1, -.36, 0, 1.3, '#8f887c')
    l.box('trim', 6.55, 9.75, .55, 3.2, 0, .03, '#e4e3de', step=1.2) if False else [l.box('trim', a, b_, .5, 3.15, 0, .04, '#e4e3de') for a, b_ in ((6.55, 7.5), (8.45, 9.75))]; l.box('trim', 7.5, 8.45, 2.75, 3.15, 0, .04, '#e4e3de'); l.box('sign', 8.8, 9.25, 1.75, 2.25, .04, .06, '#3a4a5a')
    [both(k, q_, '#8f9aa0', 'seam', '#dfe1e0') for q_ in ([C_(6.2, 3.1, 2.3), C_(8.35, 3.95, 2.3), C_(8.35, 3.95, 0), C_(6.2, 3.1, 0)], [C_(8.35, 3.95, 2.3), C_(10.5, 3.1, 2.3), C_(10.5, 3.1, 0), C_(8.35, 3.95, 0)])]; l.prism('trim', Polygon([(6.25, 3.05), (10.45, 3.05), (8.35, 3.88)]), 2.24, 2.28, '#e6e8e8'); [l.tube('zinc', [(x, .5, z), (x, 3.1, z)], .045, '#7d868a', 6) for x in (6.6, 7.7, 9.0, 10.1) for z in (2.1,)]
    l.box('boardp', 6.4, 7.9, -1.0, .52, 0, 2.3, '#77775a', back=True); l.box('boardp', 9.75, 10.3, -1.0, .52, 0, 2.3, '#77775a', back=True); l.box('concrete', 6.5, 10.2, -.9, .52, 0, 1.0, '#5a2f34'); [l.box('concrete', 7.9, 9.75, -.95, .52-.2*(i+1), 1.0+.3*i, 1.3+.3*i, '#5a2f34') for i in range(6)]; [l.tube('zinc', p, .022, '#8f989c', 5) for p in ([(7.95, 1.4, .9), (7.95, .2, 2.9), (7.95, -.7, 2.9)], [(9.7, 1.4, .9), (9.7, .2, 2.9), (9.7, -.7, 2.9)], [(6.55, 1.4, .1), (6.55, 1.4, 2.2), (7.85, 1.4, 2.2)], [(6.55, 1.0, .1), (6.55, 1.0, 2.2), (7.85, 1.0, 2.2)])]
    ac(l, 7.3, 3.75); ac(l, 9.4, 4.85, True); ac(l, 12.45, 3.05, True); l.box('sign', 14.75, 15.3, 1.7, 2.15, 0, .03, '#6f7478'); l.box('sign', 14.75, 15.3, 1.25, 1.65, 0, .03, '#6a2f38'); l.box('sign', 18.6, 18.9, 1.5, 1.85, .35, .37, '#e9ebec'); l.text('sign', '6', 18.75, 1.55, .24, .375, '#2f4fa0', 'pt'); fall(l, .18, -.9, .1, .6, '#aab2b5', .07, E0-.05)
    # двор
    b = S(L1, -D0, 'b'); q = [win(b, x, x+1.8, y0, y1) for x in (13.5, 16.4, 19.6, 22.5, 25.7, 28.6, 31.8, 34.7, 38.0) for y0, y1 in FL[(1 if 4 < x < 17.5 else 0):]]; b.wall(BR, box(L1-L0, -.15, L1, E0+.1), WL, q, step=1.2); low(b, L1); [red(b, x+1.8, x+2.9, y0, y1) for x in (13.5, 19.6, 25.7, 31.8) for y0, y1 in FL[1:]]
    b2 = S(L1, -D1, 'b'); q = [win(b2, x, x+1.8, y0, y1) for x in (1.2, 4.2, 8.6) for y0, y1 in FL[1:]]; b2.wall(BR, box(0, -.15, L1-L0, 11.0), WL, q, step=1.2); S(L0, -D1, 'l').wall('plasterw', box(0, E0, D1, E1), '#d9d8d2', [], step=1.5); Frame(k, Q(L0, -D0, 0)[:2], f.n, Z).wall(BR, box(0, 0, D0-D1, E0), WL, [], step=1.2)
    # бок башни
    v = S(L1, 0, 'r'); vc = [(2.2, 3.9), (6.1, 7.75), (8.75, 10.7), (12.0, 13.95), (14.9, 16.9)]; q = [win(v, a, b_, y0, y1, dk=5) for a, b_ in vc for y0, y1 in FL[1:]]; v.wall(BR, box(0, -.15, D1, 11.0), WL, q, step=1.0); low(v, D1); [red(v, a, b_, y0, y1) for a, b_ in ((3.9, 6.1), (10.7, 12.0), (16.9, D1)) for y0, y1 in FL[1:]]; ac(v, 8.1, 8.5); ac(v, 1.4, 9.4)
    # белый верх башни: рамки и полосы стеклоблока
    for g, w, gl in ((f.sub(dx=L0), L1-L0, ((.85, 5.2), (6.65, 10.9))), (v, D1, ((1.0, 7.4), (9.2, 15.6))), (b2, L1-L0, ((.85, 5.2), (6.65, 10.9)))):
        g.wall('plasterw', box(0, 11.0, w, E1), '#dfded9', [], step=1.2); g.box('trim', 0, w, 11.0, 11.08, 0, .05, '#cfcdc6', step=2); [g.box('plasterw', a, b_, 10.55, 11.0, 0, .02, '#dfded9') for a, b_ in ((0, gl[0][0]), (gl[0][1], gl[1][0]), (gl[1][1], w))]
        for a, b_ in gl: g.box('glassl', a, b_, 10.6, 10.99, 0, .012, '#2f6650'); [g.box('trim', x-.01, x+.01, 10.6, 10.99, .012, .02, '#1f4a38') for x in np.arange(a+.22, b_, .22)]
        n_ = int(round((w-.8)/1.55))
        for i in range(n_): x0, x1 = .4+(w-.8)*i/n_+.14, .4+(w-.8)*(i+1)/n_-.14; o_ = box(x0, 11.45, x1, 13.55); g.prism('trim', o_.difference(o_.buffer(-.035, join_style=2)), 0, .025, '#b9b7ae')
        r = np.random.default_rng(int(w*10)); [g.prism('plasterw', ellipse(x, 13.75-h_/2, w_, h_, 9), 0, .008, '#b9a98c') for x, w_, h_ in zip(r.uniform(1.5, w-1.5, 5), r.uniform(.3, .9, 5), r.uniform(.15, .4, 5))]
    # крыши: вальмы, снегозадержатели и ограждение
    T_ = lambda *p: tin(k, [Q(*q_) for q_ in p], RF, SF, .62); o, h1 = .6, 12.75
    c = [(-o, o, E0+.1), (L0+.3, o, E0+.1), (L0+.3, -D0-o, E0+.1), (-o, -D0-o, E0+.1)]; a_, b_ = (9.6, -D0/2, h1), (L0+.3, -D0/2, h1); T_(c[0], c[1], b_, a_); T_(c[2], c[3], a_, b_); T_(c[3], c[0], a_); [ridge(k, Q(*p), Q(*q_), '#bcc9d1', .07) for p, q_ in ((c[0], a_), (c[3], a_), (a_, b_))]
    u0, u1, o = L0-.5, L1+.6, .6; c = [(u0, o, E1), (u1, o, E1), (u1, -D1-o, E1), (u0, -D1-o, E1)]; um = (u0+u1)/2; a_, b_ = (um, o-6.6, E1+1.55), (um, -D1-o+6.6, E1+1.55); T_(c[0], c[1], a_); T_(c[1], c[2], b_, a_); T_(c[2], c[3], b_); T_(c[3], c[0], a_, b_); [ridge(k, Q(*p), Q(*q_), '#bcc9d1', .07) for p, q_ in ((c[0], a_), (c[1], a_), (c[2], b_), (c[3], b_), (a_, b_))]
    for h_, w_, e_, c_ in ((S(-.6, .6, 'f'), L0+.6, E0+.1, '#dfe3e4'), (S(-.6, -D0-.6, 'l'), D0+1.2, E0+.1, '#dfe3e4'), (S(L0+.3, -D0-.6, 'b'), L0+.9, E0+.1, '#dfe3e4'), (S(u0, .6, 'f'), u1-u0, E1, '#5a3a36'), (S(u1, .6, 'r'), D1+1.2, E1, '#5a3a36'), (S(u1, -D1-.6, 'b'), u1-u0, E1, '#5a3a36'), (S(u0, -D1-.6, 'l'), D1+1.2, E1, '#5a3a36')):
        h_.box('trim', 0, w_, e_-.2, e_+.02, -.06, .0, c_, step=2.5); h_.box('boards', 0, w_, e_-.2, e_-.16, -.6, 0, '#a9a69c' if c_ != '#5a3a36' else '#4a3431', step=3); n_ = int(w_/1.8); [h_.tube('iron', [(w_*i/n_, e_+.1, -.55), (w_*i/n_, e_+.85, -.55)], .013, '#7d8488', 4) for i in range(n_+1)]; [h_.tube('iron', [(.05, e_+y, -.55), (w_-.05, e_+y, -.55)], .012, '#7d8488', 4) for y in (.5, .85)]
    B_ = lambda u, d, w, dp, y0, y1, m_, c_: Frame(k, Q(u, d, 0)[:2], f.t, Z).box(m_, -w/2, w/2, y0, y1, -dp/2, dp/2, c_, back=True)
    B_(13.4, -4.6, 1.7, 1.2, 11.6, 13.1, 'metal', '#c9cdcc'); B_(13.4, -4.6, 1.9, 1.4, 13.1, 13.18, 'metal', '#dfe3e4'); B_(36.7, -2.2, 2.0, 1.4, E1+.3, E1+1.15, 'boards', '#5f3a34'); B_(36.7, -2.2, 2.4, 1.8, E1+1.15, E1+1.25, 'metal', '#8f4a40'); B_(6.5, -9.8, 3.0, 1.6, 12.3, 12.95, 'metal', '#cdd9df')
    for g, x in ((f, 14.75), (f, 29.9), (f, 41.9)): fall(g, x, -.9 if x < 17 else 4.75, .1, .62, '#a9b1b5', .07, E0+.05 if x < 40 else 10.4)
    # ---- пристрой вдоль Красной
    F = Frame(k, Q(17.3, 6.58, 0)[:2], f.t, Z); FL_, FD = 37.2, 31.6; s = Frame(k, F.W([(FL_, 0, 0)])[0][:2], -f.n, Z); CR, RD_, SK, WH = '#dfd2a4', '#8f3238', '#6d747a', '#e9ebea'
    def side(g, w, ws, reds, holes=()):
        q = []
        for a, b_ in ws:
            q.append(window(g, (a+b_)/2, 1.6, b_-a, 1.62, 0, 3, (.33, .66), frame='#e9e9e4', depth=.2, sill='#dfe1e0', reveal='#e6dfc4', wallmat='trim', dark=5, bar=.05)); o_ = box(a-.16, 1.46, b_+.16, 3.3); g.prism('trim', o_.difference(box(a, 1.6, b_, 3.22)), 0, .05, WH)
        cut = unary_union([box(a-.16, 1.46, b_+.16, 3.3) for a, b_ in ws]+list(holes)); g.face('dark', box(0, .1, w, 3.4).difference(cut), -.03, '#3a3a38')
        xs = sorted({0., w, *[x for r_ in reds for x in r_]})
        for a, b_ in zip(xs, xs[1:]):
            c_ = RD_ if any(r0 <= (a+b_)/2 <= r1 for r0, r1 in reds) else CR
            for i in range(16):
                p = box(a, .12+.2*i, b_, .12+.2*i+.193).difference(cut)
                for e in (p.geoms if hasattr(p, 'geoms') else [p]):
                    if not e.is_empty: X0_, Y0_, X1_, Y1_ = e.bounds; g.quad('trim' if c_ == CR else 'metal', (X0_, Y0_, .035), (X1_, Y0_, .035), (X1_, Y1_, .008), (X0_, Y1_, .008), c_)
        [g.box('trim', x-.04, x+.04, .12, 3.3, 0, .05, WH) for x in xs]
        for i in range(5): g.quad('metal', (-.08, -.62+.15*i, .13), (w+.08, -.62+.15*i, .13), (w+.08, -.62+.15*i+.145, .1), (-.08, -.62+.15*i+.145, .1), SK)
        g.box('concrete', 0, w, -1.4, -.55, 0, .1, SK, step=2); g.box('prof', -.35, w+.35, 3.3, 4.5, .0, .35, '#e6e9ea', step=2.5); g.box('metal', -.4, w+.4, 4.5, 4.58, -.1, .4, '#7d858a', step=2.5); g.box('metal', -.35, w+.35, 3.24, 3.3, 0, .36, '#cfd3d4', step=2.5)
    d1, d2 = box(15.8, .15, 17.5, 2.92), box(19.85, .15, 21.4, 2.92)
    side(F, FL_, [(4.89, 6.31), (7.08, 8.46), (10.92, 12.27), (13.06, 14.47), (22.54, 23.9), (24.91, 26.36), (28.84, 30.26), (31.04, 32.36)], [(4.65, 8.75), (10.75, 15.7), (21.6, 26.6), (28.6, 32.55)], (d1, d2))
    side(s, FD, [(3.5, 4.8), (5.9, 7.2), (10.0, 11.4), (12.4, 13.8), (16.7, 18.0), (19.3, 20.6), (23.2, 24.5), (26.1, 27.4)], [(3.1, 7.6), (9.7, 14.4), (16.3, 21.0), (22.9, 27.7)])
    l2 = S(17.3, 0, 'l'); side(Frame(k, Q(17.3, 0, 0)[:2], f.n, Z), 6.58, [], [])
    for d_, sw in ((d1, 1), (d2, 1)): x0, y0, x1, y1 = d_.bounds; F.edges('metal', d_, -.12, .04, WH, inward=True); F.box('metal', x0, x1, y0, y1, -.12, -.06, '#4a4d50'); c_ = (x0+x1)/2; F.box('metal', c_-.012, c_+.012, y0, y1, -.06, -.05, '#2a2c2e'); F.box('dark', c_+.12, c_+.52, .9, 2.4, -.06, -.05, '#1c1d1e'); [F.prism('iron', ellipse(c_+.32, y, .14, .14, 12).difference(ellipse(c_+.32, y, .1, .1, 12)), -.05, -.03, '#9aa0a2') for y in (1.15, 1.5, 1.85, 2.2)]
    F.box('sign', 17.85, 18.4, 2.5, 2.9, .04, .06, '#3a3a3c'); F.box('sign', 18.65, 19.4, 2.35, 2.95, .04, .06, '#2f3034'); F.box('sign', 18.75, 19.25, 1.6, 2.0, .04, .06, '#e3c93a'); F.box('sign', 18.8, 19.2, 1.95, 2.25, .04, .06, '#e6e8e8'); F.box('sign', .45, 1.0, 1.9, 2.25, .04, .06, '#eceeee'); F.text('sign', '51', .72, 1.95, .24, .065, '#2f4058', 'pt'); F.box('sign', .3, 1.2, 1.62, 1.78, .04, .06, '#eceeee'); [cam(F, x, 4.0) for x in (.35, 12.2)]
    p = [F.W([(x, y, z)])[0] for x, y, z in ((24.9, 3.95, .35), (25.6, 3.95, .75), (27.3, 3.3, 1.0), (27.5, 2.9, .3), (27.5, -.4, .3))]; k_ = F; k_.tube('zinc', [(24.9, 3.95, .35), (25.6, 3.95, .75), (27.3, 3.35, .95), (27.5, 2.9, .22), (27.5, -.1, .22)], .07, '#8d979c', 8)
    # крыша пристроя: две плоскости, рулон и подъём к стене
    fl = lambda *p: both(k, [Q(*q_) for q_ in p], '#8f9295', 'bitumen', '#6d6a66'); fl((17.0, 6.9, 4.5), (54.8, 6.9, 4.5), (54.8, .0, 4.62), (17.0, .0, 4.62)); fl((L1, 0, 4.62), (54.8, 0, 4.62), (54.8, -25.3, 4.55), (L1, -25.3, 4.55)); B_(24.0, 2.6, .7, .7, 4.55, 5.2, 'metal', '#9aa2a6'); B_(30.6, 3.4, .5, .5, 4.55, 5.3, 'metal', '#b9bfc1'); B_(49.5, -21.5, .6, .6, 4.5, 5.3, 'metal', '#9aa2a6')
    g = Frame(k, Q(54.5, -25.0, 0)[:2], -f.t, Z); q = [win(g, x, x+1.4, 1.5, 2.9, True) for x in (2.0, 5.2, 8.4)]; g.wall(BR, box(0, -.6, 54.5-L1, 4.5), WL, q, step=1.2); low(g, 54.5-L1); g = Frame(k, Q(L1, -25.0, 0)[:2], f.n, Z); g.wall(BR, box(0, -.6, 25.0-D1, 4.5), WL, [], step=1.2)
    # зубчатый козырёк
    zz = [(14.6, 4.2), (16.1, 5.95), (17.3, 4.2), (18.35, 5.95), (19.65, 4.2), (20.65, 5.95), (22.6, 4.2)]; zz = [(x*1., y) for x, y in zz]; F.prism('trim', Polygon(zz+[(x, y-.36) for x, y in zz[::-1]]), .82, .9, '#d3ab9b'); F.wall('metal', Polygon([(14.9, 4.5)]+[(x, max(y-.05, 4.5)) for x, y in zz]+[(22.3, 4.5)]).buffer(0), '#dfe2e2', [], step=1.5)
    for (x0, y0), (x1, y1) in zip(zz, zz[1:]): tin(k, [F.W([(x0, y0, .92)])[0], F.W([(x1, y1, .92)])[0], F.W([(x1, y1, -2.7)])[0], F.W([(x0, y0, -2.7)])[0]], '#a3adb3', '#c79a8a', .5)
    F.sub(dz=-2.7).wall('metal', Polygon([(14.6, 4.2)]+zz[1:-1]+[(22.6, 4.2)]).buffer(0), '#b9bfc1', [], step=1.5)
    # крыльцо, ступени на две стороны, перила, вазоны, пандус
    F.box('metal', 13.9, 23.1, -.9, .14, .1, 3.25, '#777e84', back=True); [F.box('metal', 13.88, 23.12, y, y+.02, 3.25, 3.26, '#565c61') for y in (-.45, -.28, -.1)]
    for s_, x in ((-1, 13.9), (1, 23.1)): [F.box('concrete', *sorted((x+s_*.32*i, x+s_*.32*(i+1))), -.9, .14-.16*(i+1), .5, 3.25, '#55585c', back=True) for i in range(4)]; [F.tube('zinc', [(x, 1.1, z), (x+s_*1.35, .5, z), (x+s_*1.35, -.6, z)], .025, '#c3c9cc', 6) for z in (.55, 3.2)]
    [F.tube('zinc', [(13.95, y, 3.2), (23.05, y, 3.2)], .022, '#c3c9cc', 6) for y in (.55, .85, 1.12)]; [F.tube('zinc', [(x, .1, 3.2), (x, 1.12, 3.2)], .025, '#c3c9cc', 6) for x in np.linspace(13.95, 23.05, 7)]
    for x in (15.2, 18.4, 21.5): F.lathe('concrete', [(.0, -.55), (.3, -.55), (.34, -.4), (.55, -.05), (.5, -.05), (.0, -.08)], x, 3.85, '#d9d6cc', 16); [F.prism('trim', ellipse(x+dx, .05+dy, .13, .1, 8), 3.72+dz, 3.85+dz, c_) for dx, dy, dz, c_ in ((-.3, .0, 0, '#3f6a34'), (-.1, .06, .1, '#8a2a4a'), (.12, .05, .05, '#4a7a3a'), (.3, .0, .1, '#a03a56'), (0, .12, .0, '#3f6a34'), (.2, .12, 0, '#8a2a4a'), (-.2, .12, .05, '#4a7a3a'))]
    for z0, z1, xa, xb, ya, yb in ((.25, 1.45, 23.4, 33.0, .14, -.28), (1.65, 2.85, 26.0, 33.0, -.55, -.28)):
        F.prism('metal', Polygon([(xa, ya-.12), (xb, yb-.12), (xb, yb), (xa, ya)]), z0, z1, '#8d959a'); F.quad('metal', (xa, ya, z1), (xb, yb, z1), (xb, yb, z0), (xa, ya, z0), '#9aa2a6'); n_ = 6
        for z in (z0, z1): [F.tube('zinc', [(xa, ya+h_, z), (xb, yb+h_, z)], .025, '#d3c27a' if h_ > .6 else '#c3c9cc', 6) for h_ in (.5, .9)]; [F.tube('zinc', [(xa+(xb-xa)*i/n_, -.75, z), (xa+(xb-xa)*i/n_, ya+(yb-ya)*i/n_+.9, z)], .025, '#aab2b5', 6) for i in range(n_+1)]
    F.box('metal', 33.0, 34.6, -.4, -.28, .25, 2.85, '#8d959a', back=True)
    # задний пристрой под синей железной крышей и кирпичная будка у угла
    g = Frame(k, Q(38.2, -22.6, 0)[:2], -f.t, Z); g.wall('metal', box(0, -.6, 12.8, 2.7), '#a9b2b6', [], step=1.5); [Frame(k, Q(u, d, 0)[:2], n_, Z).wall('metal', box(0, -.6, 3.4, 2.9), '#a9b2b6', [], step=1.5) for u, d, n_ in ((38.2, -19.2, -f.n), (25.4, -22.6, f.n))]; T_((25.0, -19.2, 3.7), (38.6, -19.2, 3.7), (38.6, -23.0, 2.75), (25.0, -23.0, 2.75))
    B_(1.6, -20.6, 3.0, 2.4, -1.2, 2.2, 'plasterw', '#a89f8e'); B_(1.6, -20.6, 3.3, 2.7, 2.2, 2.32, 'metal', '#8f9a9f')
    # знаки стоянки у тротуара
    p = Q(18.7, 14.7, 0)[:2]; e = Frame(k, p, f.t*.55-f.n*.83, Z).sub(dy=.05); e = Frame(k, p, np.array([f.t[0]*.35-f.n[0]*.0+f.t[0]*.4, f.t[1]*.75]), Z); e = Frame(k, p, f.t, Z); e.lathe('zinc', [(.035, -.8), (.035, 2.75)], 0, -.06, '#9aa0a2', 8); e.box('sign', -.35, .35, 2.0, 2.75, 0, .01, '#2456ab'); e.text('sign', 'P', 0, 2.12, .5, .012, '#f1f3f5', 'pt'); e.box('sign', -.35, .35, 1.6, 1.95, 0, .01, '#eceeec'); e.prism('sign', ellipse(0, 1.75, .11, .11, 14).difference(ellipse(0, 1.75, .075, .075, 14)), .01, .012, '#1d1d1f'); e.box('sign', -.35, .35, 1.2, 1.55, 0, .01, '#eceeec'); e.text('sign', '3,5 м', 0, 1.29, .18, .012, '#1d1d1f', 'pt')


def b62(k):
    """Красная 62/23, «Снабженец»: двухэтажный дом под тёмно-коричневой доской на углу с Пушкина, белые наличники, баннеры в поясе между этажами, вальма из профлиста, полукруглый фронтон с веерным окном к Красной и щипец к Пушкина, пристройка с витриной и входом под навесом, сарай и железная лестница со двора.
    Решено по четырём точкам 2025 (46.293900,60.766000 на 240; 46.294100,60.765860 на 270; 46.293700,60.765650 на 330; 46.293600,60.766150 на 200) с остатком 1-5 px и спутнику z=21. На снимке сверху пристройка короче: правая глухая часть появилась позже, взята с панорам."""
    Z = ZB['b62']; f, Q, S = wall_frame(k, (-524.86, 614.66), 313.95, Z); L, D, E, W = 14.47, 15.05, 7.0, 'boards'; WL, WL2, CS, FC, RF, SF, WF = '#6d554a', '#72594c', '#e2dfd8', '#d6cdb6', '#66504f', '#8b8076', '#eef0ee'
    def win(g, x0, x1, y0, y1, cols=2, sh=.15):
        a, b_, c, d = x0+sh, x1-sh, y0+sh, y1-sh; q = window(g, (a+b_)/2, c, b_-a, d-c, 0, cols, (.2, .68), frame=WF, depth=.09, sill=None, reveal=WF, wallmat='trim', dark=5, bar=.032); g.bevel('trim', box(x0, y0, x1, y1).difference(q), 0, .055, .012, CS); g.box('trim', x0-.03, x1+.03, y0-.05, y0+.02, 0, .08, CS); return q
    def fan(g, x, y, r): o_ = Polygon([(x+r*math.cos(a), y+r*math.sin(a)) for a in np.linspace(0, math.pi, 21)]); g.face('glassl', o_, .02, '#8fa2b4'); g.prism('trim', o_.buffer(.05, join_style=2).difference(o_.buffer(-.03)), 0, .05, WF); [g.prism('trim', LineString([(x, y), (x+r*math.cos(a), y+r*math.sin(a))]).buffer(.022, cap_style=2), .02, .05, WF) for a in (math.radians(45), math.radians(90), math.radians(135))]; g.prism('trim', Polygon([(x+r*.4*math.cos(a), y+r*.4*math.sin(a)) for a in np.linspace(0, math.pi, 13)]).difference(Polygon([(x+r*.33*math.cos(a), y+r*.33*math.sin(a)) for a in np.linspace(0, math.pi, 13)])), .02, .05, WF)
    def body(g, w, q, col=WL): g.wall(W, box(0, -.1, w, E+.05), col, q, step=.75); g.box('concrete', 0, w, -1.0, .08, -.02, .02, '#5b5552', step=2); g.box('boards', 0, w, .02, .2, 0, .04, '#4a3a34', step=2); [g.box('boards', *sorted((x, x+s*.16)), .1, E, 0, .035, '#493831') for x, s in ((0, 1), (w, -1))]; g.box('trim', 0, w, 6.9, 7.12, 0, .06, FC, step=2); g.box('trim', 0, w, 7.1, 7.16, -.65, 0, '#e0dbd0', step=2)
    def ban(g, x0, x1, y0, y1, col, z=.07): g.box('sign', x0, x1, y0, y1, .03, z, col)
    def fold(g, x0, x1, y0, y1, sd, c='#2f58b4'):                                                    # светлые грани на синем полотнище
        r = np.random.default_rng(sd); [g.face('sign', Polygon([(x, y0+.03), (x+w, y0+.03), (x+w+.35, y1-.03), (x+.35, y1-.03)]).intersection(box(x0, y0, x1, y1)), .0715, c) for x, w in zip(r.uniform(x0, x1-1, 5), r.uniform(.3, .8, 5))]
    def tx(g, s, x0, x1, y, h, z=.09, c='#d9372f'): g.text('sign', s, (x0+x1)/2, y, h, z-.006, '#f6f4f2', 'serif', maxw=(x1-x0)*1.0); g.text('sign', s, (x0+x1)/2, y+.012, h*.9, z, c, 'serif', maxw=(x1-x0)*.94)
    def logo(g, x, y, s=1.): g.prism('sign', ellipse(x, y, .72*s, .3*s, 22), .07, .078, '#f0eeec'); g.prism('sign', ellipse(x, y, .64*s, .25*s, 22), .078, .083, '#c22c2c'); g.prism('sign', ellipse(x+.06*s, y-.01*s, .56*s, .19*s, 22), .083, .088, '#f0eeec'); g.text('sign', 'Снабженец', x+.04*s, y-.08*s, .2*s, .094, '#c22c2c', 'serif', maxw=1.0*s); g.prism('sign', ellipse(x+.5*s, y+.24*s, .1*s, .12*s, 10), .088, .094, '#2f5fae')
    # к Красной
    U = [(1.04, 2.4), (3.15, 4.41), (5.55, 6.73), (7.68, 8.8), (10.06, 11.15), (12.17, 13.27)]; q = [win(f, a, b_, 4.5, 6.04) for a, b_ in U]+[win(f, a, b_, .94, 2.55) for a, b_ in ((1.18, 2.4), (3.1, 4.41), (5.5, 6.69), (7.65, 8.78), (10.07, 11.18), (12.15, 13.28))]
    body(f, L, q); ban(f, .08, 1.95, 3.3, 4.52, '#c4282e'); ban(f, 1.95, 14.4, 3.3, 4.48, '#1f4298'); fold(f, 1.95, 14.4, 3.3, 4.48, 62); f.box('trim', 0, L, 3.1, 3.22, 0, .06, CS, step=2); logo(f, 1.02, 3.92, 1.05)
    [tx(f, *a) for a in (('КРЕПЁЖ', 2.2, 4.52, 3.62, .42), ('САДОВАЯ', 4.82, 7.32, 3.62, .42), ('ТЕХНИКА', 7.48, 9.96, 3.62, .42), ('ИНСТРУМЕНТ', 10.26, 13.92, 3.62, .42))]; [f.prism('sign', ellipse(x, 3.83, .07, .07, 12), .07, .085, '#d9dfe8') for x in (4.67, 10.11)]; f.box('sign', 14.2, 14.38, 1.5, 1.7, .035, .05, '#d9b93a'); f.box('sign', .25, .4, 1.55, 1.85, .035, .05, '#d9b93a')
    # к Пушкина
    p = S(0, -D, 'l'); q = [win(p, a, b_, 4.55, 6.12) for a, b_ in ((1.2, 2.26), (3.42, 4.45), (10.6, 11.65), (12.85, 13.9))]+[win(p, 6.5, 8.62, 4.57, 6.16, 3)]+[win(p, a, b_, .87, 2.5) for a, b_ in ((1.2, 2.32), (3.38, 4.5), (5.92, 7.03), (8.15, 9.22), (10.6, 11.72), (12.85, 13.92))]
    body(p, D, q); ban(p, .15, 9.5, 3.25, 4.5, '#1f4298'); fold(p, .15, 9.5, 3.25, 4.5, 23); ban(p, 9.5, 14.95, 3.28, 4.55, '#c4282e'); p.box('trim', 0, D, 3.08, 3.2, 0, .06, CS, step=2); tx(p, 'САНТЕХНИКА', .35, 4.15, 3.62, .42); tx(p, 'ЭЛЕКТРОТОВАРЫ', 4.38, 9.4, 3.62, .42); p.prism('sign', ellipse(4.26, 3.83, .07, .07, 12), .07, .085, '#d9dfe8')
    p.text('sign', 'ТД СНАБЖЕНЕЦ', 12.2, 3.9, .46, .085, '#f0eeec', 'serif', maxw=5.0); p.text('sign', 'ТОВАРЫ ДЛЯ ДОМА И ДАЧИ', 12.2, 3.45, .24, .085, '#f0eeec', 'serif', maxw=4.4); [p.box('trim', a, b_, 4.6, 6.9, 0, .09, CS) for a, b_ in ((5.22, 5.68), (9.4, 9.98))]; p.box('sign', 14.4, 14.85, 1.6, 1.85, .035, .05, '#d9c63a')
    # со стороны стоянки и со двора
    v = S(L, 0, 'r'); q = [win(v, .97, 2.27, 4.5, 6.04)]; body(v, D, q); v.box('trim', 0, D, 3.74, 3.84, 0, .05, CS, step=2); v.box('trim', 0, 2.6, 3.2, 3.32, 0, .05, CS); g = v; Y0 = lambda x: 3.9+.0*x
    ban(g, 2.7, 14.2, 3.9, 6.6, '#2f68b8'); [g.face('sign', Polygon(P_), .072+.001*i, c_) for i, (P_, c_) in enumerate((([(2.7, 5.6), (3.6, 6.6), (4.4, 6.6), (2.7, 4.6)], '#e9ecee'), ([(2.7, 4.6), (2.7, 5.6), (3.6, 5.4)], '#c4282e'), ([(2.7, 6.0), (3.2, 6.6), (2.7, 6.6)], '#5fa8d0'), ([(8.6, 5.2), (9.8, 6.6), (14.2, 6.6), (14.2, 5.0)], '#e9ecee'), ([(13.2, 3.9), (14.2, 5.0), (14.2, 3.9)], '#c4282e'), ([(8.8, 3.9), (8.8, 4.9), (13.6, 4.9), (13.2, 3.9)], '#3f88c4'), ([(5.0, 6.6), (14.2, 6.6), (14.2, 6.45), (5.6, 6.45)], '#c4282e')))]
    [g.text('sign', s_, 6.3, y, .36, .085, '#eef0f2', 'pt', maxw=4.2) for s_, y in (('КРЕПЁЖ', 6.0), ('ИНСТРУМЕНТ', 5.53), ('САНТЕХНИКА', 5.06), ('ВЕЛОСИПЕДЫ', 4.59), ('ЭЛЕКТРОТОВАРЫ', 4.12))]; [g.text('sign', s_, 11.1, y, .27, .085, '#eef0f2', 'pt', maxw=3.9) for s_, y in (('ХОЗТОВАРЫ', 4.55), ('САДОВАЯ ТЕХНИКА', 4.23), ('ТОВАРЫ ДЛЯ ДАЧИ', 3.95))]; logo(g.sub(dz=.02), 11.8, 5.8, 1.25)
    b = S(L, -D, 'b'); q = [win(b, 11.75, 12.95, 4.5, 6.2), win(b, 7.4, 8.6, 4.5, 6.1), win(b, 5.0, 6.2, 4.5, 6.1), win(b, 11.9, 13.05, .95, 2.5), win(b, 2.2, 3.4, 4.5, 6.1)]; body(b, L, q); [b.box('trim', 0, L, y, y+.12, 0, .06, CS, step=2) for y in (3.1, 4.1)]; b.box('metal', 9.75, 10.65, 3.4, 5.75, .03, .09, '#7e8a92')
    # крыша
    o, ze, zp = .65, 7.3, 10.15; c = [(-o, o, ze), (L+o, o, ze), (L+o, -D-o, ze), (-o, -D-o, ze)]; xm, dm = L/2, -D/2; A_ = (xm, dm, zp); m = (zp-ze)/(L/2+o)
    [both(k, [Q(*a), Q(*b_), Q(*A_)], RF, 'prof', SF) for a, b_ in zip(c, c[1:]+c[:1])]; [ridge(k, Q(*a), Q(*A_), '#7d6666' if i in (0, 1) else '#cfc8c6', .09) for i, a in enumerate(c)]; B_ = lambda u, d, w, dp, y0, y1, m_, c_: Frame(k, Q(u, d, 0)[:2], f.t, Z).box(m_, -w/2, w/2, y0, y1, -dp/2, dp/2, c_, back=True); B_(xm+.4, dm-.9, .35, .35, 9.6, 10.35, 'metal', '#4a3c3c')
    for h_, w_ in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): h_.box('trim', 0, w_, ze-.17, ze-.02, -.05, 0, FC, step=2.5); n_ = int(w_/.9); [h_.box('iron', w_*(i+.5)/n_-.015, w_*(i+.5)/n_+.015, ze+.12, ze+.32, -.5, -.47, '#3a3030', back=True) for i in range(n_)]; h_.tube('iron', [(.4, ze+.3, -.48), (w_-.4, ze+.3, -.48)], .014, '#3a3030', 4)
    # фронтон к Красной: плечи и полукруг
    g = f.sub(dx=7.13, dz=-.55); yb = ze+m*(o+.55); cv = [(-1.5, 8.2), (-.95, 8.2)]+[(.95*math.cos(a), 8.2+.5*math.sin(a)) for a in np.linspace(math.pi, 0, 15)][1:-1]+[(.95, 8.2), (1.5, 8.2)]; g.wall(W, Polygon([(-1.5, yb-.4), (1.5, yb-.4)]+cv[::-1]), WL, [], step=.75); fan(g, 0, 7.78, .66); g.prism('metal', Polygon(cv+[(x, y+.07) for x, y in cv[::-1]]), -.3, .2, '#4f3d3c')
    for a, b_ in zip(cv, cv[1:]): dl = lambda y: max(.3, (y-yb)/m); both(k, [g.W([(a[0], a[1]+.03, .2)])[0], g.W([(b_[0], b_[1]+.03, .2)])[0], g.W([(b_[0], b_[1]+.03, -dl(b_[1])-.1)])[0], g.W([(a[0], a[1]+.03, -dl(a[1])-.1)])[0]], RF, 'metal', SF)
    for s in (-1, 1): Frame(k, (g.W([(s*1.5, 0, 0)])[0])[:2], g.n if s < 0 else -g.n, Z).wall(W, Polygon([(0, yb), (0, 8.2), ((8.2-yb)/m, 8.2)]) if s > 0 else Polygon([(0, yb), (0, 8.2), (-(8.2-yb)/m, 8.2)]), WL, [], step=1)
    # щипец к Пушкина
    g = p.sub(dx=7.3, dz=-.65); yb = ze+m*(o+.65); yt, ye, hw = 9.45, 8.2, 1.55; g.wall(W, Polygon([(-hw, yb-.4), (hw, yb-.4), (hw, ye), (0, yt-.05), (-hw, ye)]), WL2, [], step=.75); fan(g, 0, 7.75, .72)
    for s in (-1, 1): sl = (yt-ye)/hw; a = [(s*(hw+.4), ye-.4*sl), (0, yt)]; pt = [g.W([(a[0][0], a[0][1], .35)])[0], g.W([(0, yt, .35)])[0], g.W([(0, yt, -(yt-yb)/m)])[0], g.W([(a[0][0], a[0][1], -(a[0][1]-yb)/m)])[0]]; both(k, pt, RF, 'prof', '#4a3a34'); g.prism('boards', Polygon([(a[0][0], a[0][1]-.14), (a[0][0], a[0][1]), (0, yt), (0, yt-.16)]), .27, .33, '#3f302b'); Frame(k, (g.W([(s*hw, 0, 0)])[0])[:2], g.n if s < 0 else -g.n, Z).wall(W, Polygon([(0, yb), (0, ye), (-s*-(ye-yb)/m if s > 0 else -(ye-yb)/m, ye)]), WL2, [], step=1)
    fall(p, .08, .1, .1, .62, '#3f312d', .055, 7.2); fall(f, 14.4, .1, .1, .62, '#3f312d', .055, 7.2)
    # пристройка: вход, витрина, глухая часть с вывеской
    R0, R1, F0 = L, 24.3, -2.45; rf = lambda u: 3.72-(u-L)*.105; g = S(R0, F0, 'f'); w = R1-R0; d_ = box(.35, .15, 1.0, 2.05); w1, w2 = box(1.2, .75, 2.2, 3.05), box(2.45, .95, 4.75, 3.05)
    g.wall(W, Polygon([(0, -.1), (w, -.1), (w, rf(R1)-.05), (0, rf(R0)-.05)]), WL, [box(.05, .1, 2.3, 3.2), w2], step=.75); g.box('trim', .05, 2.3, .1, 3.2, -.12, -.1, '#cfd3d3'); g.box('glassl', .12, .95, .3, 2.0, -.1, -.09, '#4b555b'); g.box('dark', 1.05, 1.8, .2, 2.0, -.1, -.09, '#23282b'); g.box('glassl', .12, 2.22, 2.15, 3.1, -.1, -.09, '#5d696f'); [g.box('trim', x, x+.07, .1, 3.2, -.1, -.03, WF) for x in (.05, .95, 1.85, 2.23)]; [g.box('trim', .05, 2.3, y, y+.07, -.1, -.03, WF) for y in (2.05, 3.13)]
    g.edges(W, w2, -.1, 0, WF, inward=True); g.box('glassl', 2.45, 4.75, .95, 3.05, -.1, -.08, '#59656b'); g.prism('trim', w2.buffer(.07, join_style=2).difference(w2.buffer(-.05, join_style=2)), -.08, .04, WF); [g.box('trim', x-.03, x+.03, .95, 3.05, -.08, -.02, WF) for x in (3.2, 3.98)]; g.box('boards', 4.85, 5.0, 0, 3.15, 0, .05, '#43332d')
    h = Frame(k, g.W([(0, 0, .02)])[0][:2], g.t, Z); h.box('sign', 6.35, 9.15, 1.95, 2.65, .0, .06, '#1f4298'); h.box('sign', 6.35, 7.35, 1.95, 2.65, .06, .07, '#eceae6'); logo(h, 6.86, 2.3, .62); tx(h, 'Снабженец', 7.45, 9.05, 2.28, .27, .085); h.text('sign', 'специализированный магазин', 8.25, 2.06, .12, .08, '#e8ecf2', 'pt', maxw=1.55); h.box('sign', -.0, .3, 1.35, 1.75, .0, .03, '#b03038')
    g.box('concrete', 0, w, -.8, .05, 0, .05, '#5b5552', step=2); s_ = S(R1, F0, 'r'); s_.wall(W, box(0, -.1, 11.1, rf(R1)-.05), WL, [], step=.75); s_.box('boards', 1.6, 2.7, .1, 2.15, 0, .04, '#66503f'); s_.box('concrete', 0, 11.1, -.8, .05, 0, .05, '#5b5552', step=2); b2 = S(R1, F0-11.1, 'b'); b2.wall(W, Polygon([(0, -.1), (R1-20.7, -.1), (R1-20.7, rf(20.7)-.05), (0, rf(R1)-.05)]), WL, [], step=.75); S(20.7, F0-11.1, 'r').wall(W, box(0, -.1, 5.0, rf(20.7)-.05), WL, [], step=.75); S(20.7, -18.5, 'b').wall(W, Polygon([(0, -.1), (5.6, -.1), (5.6, 3.0), (0, 2.95)]), WL, [], step=.75)
    y = lambda u: rf(u); both(k, [Q(L, F0+.55, y(L)), Q(R1+.45, F0+.55, y(R1+.45)), Q(R1+.45, F0-11.4, y(R1+.45)), Q(L, F0-11.4, y(L))], RF, 'prof', SF); both(k, [Q(L, F0-11.4, y(L)), Q(21.1, F0-11.4, y(21.1)), Q(21.1, -18.8, y(21.1)), Q(15.0, -18.8, y(15.0))], RF, 'prof', SF); g.quad('boards', (0, rf(R0)-.16, .55), (w+.45, rf(R1+.45)-.16, .55), (w+.45, rf(R1+.45), .55), (0, rf(R0), .55), '#3f302b')
    # навес входа
    both(k, [Q(L+.0, F0+2.35, 2.35), Q(L+2.3, F0+2.35, 2.35), Q(L+2.3, F0, 3.2), Q(L+.0, F0, 3.2)], '#6a4a46', 'prof', '#4a3a34'); f.sub(dx=L, dz=F0+2.3).tube('trim', [(2.15, -.1, 0), (2.15, 2.36, 0)], .05, '#dcdad4', 8); B_(L+1.25, F0+1.0, 2.6, 2.0, -.5, .1, 'concrete', '#a39c90'); B_(L+1.4, F0+1.35, 3.1, 2.7, -.6, -.06, 'concrete', '#a39c90')
    # сарай вдоль двора, площадка и лестница
    b.sub(dx=0, dz=3.3).wall(W, box(0, -.1, 9.4, 2.6), WL2, [], step=.75); S(5.05, -D-3.3, 'r').wall(W, Polygon([(0, -.1), (3.3, -.1), (3.3, 3.3), (0, 2.55)]), '#6a5238', [], step=.75) if False else Frame(k, Q(5.05, -D-3.3, 0)[:2], f.n, Z).wall(W, Polygon([(0, -.1), (3.3, -.1), (3.3, 3.3), (0, 2.55)]), '#6a5238', [], step=.75); both(k, [Q(L+.5, -D-3.6, 2.6), Q(4.8, -D-3.6, 2.6), Q(4.8, -D, 3.35), Q(L+.5, -D, 3.35)], RF, 'prof', SF)
    h = b; h.box('iron', 9.4, 11.0, 3.28, 3.36, 0, 1.2, '#4a3d38', back=True); [h.tube('iron', [(x, -.2, 1.15), (x, 4.4, 1.15)], .03, '#3a302c', 5) for x in (9.45, 10.95)]; [h.tube('iron', [(9.45, y, 1.15), (10.95, y, 1.15)], .02, '#3a302c', 5) for y in (3.85, 4.35)]; [h.tube('iron', [(10.95, 3.3, z), (13.6, 0, z)], .035, '#3a302c', 5) for z in (.35, 1.15)]; [h.box('iron', 10.95+.24*i, 11.2+.24*i, 3.3-.3*(i+1), 3.33-.3*(i+1), .35, 1.15, '#4a3d38', back=True) for i in range(11)]; h.tube('iron', [(10.95, 4.35, 1.15), (13.6, 1.0, 1.15), (13.6, 0, 1.15)], .02, '#3a302c', 5)
    # забор двора к Пушкина
    g = Frame(k, Q(.35, -D-7.6, 0)[:2], f.n, Z).sub(dy=-.1); g.wall('boards', box(0, 0, 7.6, 2.1), '#4d3c32', [], step=.6); Frame(k, Q(.35, -D, 0)[:2], -f.n, Z).sub(dy=-.1).wall('boards', box(0, 0, 7.6, 2.1), '#4d3c32', [], step=.6); g.box('metal', 0, 7.6, 2.1, 2.16, -.06, .06, '#3f312b', step=2); [g.box('metal', x-.05, x+.05, 0, 2.35, -.05, .06, '#3f3a38', back=True) for x in (0, 3.6, 7.5)]
    # знак перехода и главной дороги на углу
    rsign(k, Q(3.34, 2.73, 0)[:2], np.array([f.n[0]*.55-f.t[0]*.84, f.n[1]*.55-f.t[1]*.84]), Z-.05, [(1, 2.75, 'переход'), (1, 3.75, 'главная')])


def b60(k):
    """Красная 60: старый двухэтажный дом под серо-голубой доской с широкими лопатками внизу, охристые наличники, красно-бурые и белые рамы, шиферная вальма с жестяными рёбрами, шесть кирпичных труб в цинковых фартуках, сзади узкая часть, справа двухэтажные сени под пологой крышей.
    Решено по двум точкам 2025 (46.293600,60.766150 на 275; 46.293200,60.766300 на 180) с остатком 0-4 px и спутнику z=21. Со двора дом виден только сверху, левый бок частью в кустах: окна там по шагу."""
    Z = ZB['b60']; f, Q, S = wall_frame(k, (-551.0, 640.4), 314.2, Z); L, D, E, W = 10.05, 18.8, 5.5, 'boards'; BL, GR, UP, PL, CS, FR = '#8b9089', '#978c7c', '#6f7d7c', '#808680', '#8a7a55', '#74402f'
    def pil(g, x0, x1, y1, z=.12): n = max(2, int(round((x1-x0)/.16))); [g.box('boards', x0+(x1-x0)*i/n+.004, x0+(x1-x0)*(i+1)/n-.004, -.4, y1, 0, z, PL) for i in range(n)]; g.box('boards', x0-.03, x1+.03, y1, y1+.05, 0, z+.05, '#5f6664')
    def low(g, w): g.box('boards', 0, w, -.35, .1, 0, .03, '#6f6d66', step=2); g.box('concrete', 0, w, -1.4, -.35, -.05, .0, '#6f6a60', step=2)
    def win(g, x0, x1, y0, y1, wh=False, cols=2):
        a, b_, c, d = x0+.12, x1-.12, y0+.12, y1-.12; q = window(g, (a+b_)/2, c, b_-a, d-c, 0, cols, () if wh else (.3,), frame='#eceeec' if wh else FR, depth=.07, sill=None, reveal='#eceeec' if wh else FR, wallmat='trim', dark=None if wh else 5, bar=.05); g.bevel('trim', box(x0, y0, x1, y1).difference(q), 0, .045, .012, '#e4e4df' if wh == 2 else CS); g.box('trim', x0-.03, x1+.03, y0-.06, y0, 0, .08, CS); return q
    def body(g, w, q, col, e=(1, 1)): g.wall(W, box(0, -.2, w, 5.05), col, q, step=.75); g.wall(W, box(0, 5.05, w, E+.1), UP, [], step=.75); low(g, w); [g.box('boards', *sorted((x, x+s*.14)), 0, E, 0, .035, PL) for x, s, t_ in ((0, 1, e[0]), (w, -1, e[1])) if t_]
    # улица
    q = [win(f, .82, 1.78, 3.5, 4.93), win(f, 2.68, 3.78, 3.48, 4.95), win(f, 4.33, 5.3, 3.48, 4.98), win(f, 6.08, 7.05, 3.48, 4.93, 1), win(f, 7.66, 8.55, 3.5, 4.9, 1), win(f, .92, 1.98, .72, 2.05, 1), win(f, 2.52, 3.58, .73, 2.05, 1), win(f, 4.12, 5.14, .7, 2.04), win(f, 5.86, 6.95, .66, 2.05), win(f, 7.56, 8.52, .68, 2.05)]
    body(f, L, q, BL); pil(f, .0, .36, 3.0); pil(f, 5.18, 5.8, 3.12); pil(f, 9.0, L, 3.1)
    # к стоянке «Снабженца»
    l = S(0, -D, 'l'); q = [win(l, 2.3, 3.5, 3.5, 5.0), win(l, 4.15, 5.25, 3.48, 5.05), win(l, 6.15, 8.15, 3.42, 5.05, 0, 3), win(l, 9.6, 11.75, 3.4, 5.05, 0, 3), win(l, 13.64, 14.73, 3.46, 5.0, 1), win(l, 16.63, 17.7, 3.57, 5.1), win(l, 16.81, 17.83, .7, 2.04, 2), win(l, 9.5, 11.62, .8, 2.09, 2, 2), win(l, 13.5, 14.5, .75, 2.1, 2), win(l, 6.2, 7.9, .7, 2.05, 0, 3), win(l, 2.4, 3.5, .7, 2.05), win(l, 4.2, 5.2, .7, 2.05)]
    body(l, D, q, GR); g = l; o_ = box(9.6, 3.4, 11.75, 5.05); g.bevel('trim', o_.difference(box(9.72, 3.52, 11.63, 4.93)), .02, .06, .01, '#e0dfd8'); pil(l, 12.4, 13.0, 2.96); pil(l, 18.02, D, 3.85); l.box('sign', 17.95, 18.7, 3.42, 3.92, .12, .15, '#c4303a'); l.text('sign', 'АвтоЛига', 18.32, 3.55, .15, .16, '#f0eeec', 'pt', maxw=.62); l.prism('sign', ellipse(18.32, 3.8, .08, .06, 10), .15, .16, '#2a2224'); l.tube('wire', [(17.2, 5.2, .06), (17.8, 5.15, .1), (18.1, 5.2, .3)], .008, '#d9d9d4', 4)
    dish(k, Q(-.05, -.75, 0)[:2], l.n, Z+5.15, .36)
    # к дому 56 и двор
    r = S(L, 0, 'r'); q = [win(r, .32, 1.16, 3.48, 4.76), win(r, 2.4, 3.3, 3.5, 4.8), win(r, 12.0, 13.0, 3.5, 4.95), win(r, 15.0, 16.0, 3.5, 4.95), win(r, 12.0, 13.0, .7, 2.05), win(r, 15.0, 16.0, .7, 2.05)]; dr = box(3.85, -.1, 5.6, 2.2); body(r, D, q+[dr], BL); r.edges(W, dr, -.5, 0, '#4f4a42', inward=True); r.box('dark', 3.85, 5.6, -.1, 2.2, -.5, -.45, '#1f1a18'); r.box('boards', 2.12, 3.22, .38, 2.1, 0, .03, '#6b5338', step=.5); pil(r, 0, .32, 3.4); [r.box('boards', x, x+.1, .3, 2.0, 0, .04, '#b9b4aa') for x in (.95, 1.45)]
    b = S(L, -D, 'b'); body(b, L, [], BL)
    # узкая часть сзади
    U0, U1, D2 = 4.9, 10.5, 22.95; rm = (U0+U1)/2; w = D2-D
    for g, w_, q_ in ((S(U0, -D2, 'l'), w, [(1.4, 2.4, 3.3, 4.7)]), (S(U1, -D, 'r'), w, [(1.5, 2.5, 3.3, 4.7)])): g.wall(W, box(0, -.2, w_, 5.3), GR, [win(g, *q_[0])], step=.75); low(g, w_)
    g = S(U1, -D2, 'b'); g.wall(W, Polygon([(0, -.2), (U1-U0, -.2), (U1-U0, 5.4), ((U1-U0)/2, 7.2), (0, 5.4)]), GR, [win(g, 1.0, 2.0, 3.4, 4.8), win(g, 3.4, 4.4, 3.4, 4.8), win(g, 1.0, 2.0, .7, 2.0)], step=.75); low(g, U1-U0); S(L, -D, 'b').sub(dx=-(U1-L)).box('boards', 0, U1-L, -.2, 5.4, -.05, 0, GR)
    # крыши
    o, ze, zr = .6, 5.55, 8.95; xm = L/2; m = (zr-ze)/(xm+o); T = lambda *p_, c='#aeaaa2': both(k, [Q(*q_) for q_ in p_], c, 'slate', '#5b4c36'); A_, B_ = (xm, o-xm-o, zr), (xm, -D-o+xm+o, zr); c4 = [(-o, o, ze), (L+o, o, ze), (L+o, -D-o, ze), (-o, -D-o, ze)]
    T(c4[0], c4[1], A_, c='#8f8b84'); T(c4[1], c4[2], B_, A_, c='#8a8680'); T(c4[2], c4[3], B_); T(c4[3], c4[0], A_, B_); [ridge(k, Q(*a), Q(*b_), '#b3bdc2', .13) for a, b_ in ((c4[0], A_), (c4[1], A_), (c4[2], B_), (c4[3], B_), (A_, B_))]
    z2 = 7.35; e0, e1 = U0-.6, U1+.6; T((e0, -13, 5.32), (rm, -13, z2), (rm, -D2-.6, z2), (e0, -D2-.6, 5.32)); T((rm, -13, z2), (e1, -13, 5.32), (e1, -D2-.6, 5.32), (rm, -D2-.6, z2), c='#8a8680'); ridge(k, Q(rm, -13, z2), Q(rm, -D2-.6, z2), '#b3bdc2', .11)
    for h_, w_ in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): h_.box('boards', 0, w_, ze-.17, ze-.03, -.05, 0, '#6e6238', step=2); h_.box('boards', 0, w_, E+.0, E+.04, -o, 0, '#6a5c38', step=3)
    # трубы: цинковый фартук, кирпич, карниз
    for u, d, z1, h_, c_ in ((3.5, -4.6, 10.0, .34, '#8c5a44'), (4.1, -7.2, 9.75, .3, '#97897a'), (3.6, -15.2, 9.45, .34, '#93735a'), (7.1, -4.6, 9.7, .3, '#8c5a44'), (8.1, -10.4, 9.0, .3, '#93735a'), (7.4, -16.2, 9.1, .3, '#93735a')):
        g = Frame(k, Q(u, d, 0)[:2], f.t, Z); zq = zr-m*abs(u-xm); g.box('brickp', -h_, h_, zq-.4, z1-.18, -h_, h_, c_, back=True); g.box('brickp', -h_-.07, h_+.07, z1-.3, z1-.18, -h_-.07, h_+.07, c_, back=True); g.box('brickp', -h_-.02, h_+.02, z1-.18, z1, -h_-.02, h_+.02, c_, back=True)
        zt = min(zq+.85, z1-.75); a = [(-h_-.16, zq-.35), (h_+.16, zq-.35), (h_+.04, zt), (-h_-.04, zt)]; [Frame(k, Q(u, d, 0)[:2], t_, Z).quad('zinc', *[(x, y, h_+.16-(y-zq+.35)/(zt-zq+.35)*.12) for x, y in a], '#b9c3c8') for t_ in (f.t, f.n, -f.t, -f.n)]
    h = Frame(k, Q(3.5, -4.35, 0)[:2], f.t, Z); h.tube('iron', [(0, 9.4, .32), (0, 11.0, .32)], .02, '#4a4a48', 5); [h.tube('iron', [(-.6, 10.25+.2*i, .32), (.35, 10.15+.2*i, .4)], .009, '#4a4a48', 4) for i in range(3)]
    # слуховое окно к улице
    g = f.sub(dx=5.0, dz=-1.0); yb = ze+m*(o+1.0); g.wall(W, box(-.75, yb-.2, .75, yb+.85), '#5b5348', [], step=.75); g.box('dark', -.55, .55, yb+.1, yb+.7, 0, .01, '#1f1a18'); C_ = lambda x, y, z: g.W([(x, y, z)])[0]; both(k, [C_(-.95, yb+.85, .35), C_(.95, yb+.85, .35), C_(.95, yb+1.0, -1.7), C_(-.95, yb+1.0, -1.7)], '#8f8b84', 'slate', '#5b4c36'); [Frame(k, C_(s*.75, 0, 0)[:2], g.n if s < 0 else -g.n, Z).wall(W, Polygon([(0, yb), (0, yb+.85), (s*.85/m, yb+.85)]) if s > 0 else Polygon([(0, yb), (0, yb+.85), (-.85/m, yb+.85)]), '#5b5348', [], step=1) for s in (-1, 1)]
    # сени справа
    X1, F0, F1 = 15.2, -5.85, -9.4; zz = lambda u: 5.5-(u-L)*.155; g = S(L, F0, 'f'); g.wall(W, Polygon([(0, -.2), (X1-L, -.2), (X1-L, zz(X1)), (0, zz(L))]), BL, [], step=.75); low(g, X1-L); g.box('boards', .1, 1.05, -.1, 1.95, 0, .05, '#6a3a30'); g.box('metal', 0, 1.7, 2.12, 2.18, 0, .8, '#8a9296', back=True); g.box('boards', X1-L-.14, X1-L, 0, zz(X1), 0, .035, PL)
    v = S(X1, F0, 'r'); w = F0-F1; v.wall(W, box(0, -.2, w, zz(X1)), GR, [win(v, .46, 1.9, 2.85, 4.42)], step=.75); low(v, w); [v.box('boards', *sorted((x, x+s*.14)), 0, zz(X1), 0, .035, PL) for x, s in ((0, 1), (w, -1))]; g = S(X1, F1, 'b'); g.wall(W, Polygon([(0, -.2), (X1-L, -.2), (X1-L, zz(L)), (0, zz(X1))]), GR, [], step=.75); low(g, X1-L)
    both(k, [Q(L-.1, F0+.6, zz(L)+.12), Q(X1+.6, F0+.6, zz(X1+.6)+.12), Q(X1+.6, F1-.5, zz(X1+.6)+.12), Q(L-.1, F1-.5, zz(L)+.12)], '#a9babf', 'prof', '#5b4c36'); S(L, F0+.6, 'f').quad('boards', (0, zz(L)-.04, 0), (X1+.6-L, zz(X1+.6)-.04, 0), (X1+.6-L, zz(X1+.6)+.12, 0), (0, zz(L)+.12, 0), '#6a5a3c'); S(X1+.6, F0+.6, 'r').box('boards', 0, F0-F1+1.1, zz(X1+.6)-.04, zz(X1+.6)+.12, -.04, 0, '#6a5a3c')
    B_ = lambda u, d, w, dp, y0, y1, m_, c_: Frame(k, Q(u, d, 0)[:2], f.t, Z).box(m_, -w/2, w/2, y0, y1, -dp/2, dp/2, c_, back=True); [B_(u, d, 1.5, .9, -.15, -.02, 'boards', '#6f675a') for u, d in ((10.9, .9), (11.9, 1.3))]


def b56(k):
    """Красная 56: новый двухэтажный дом 2020-х: белый оштукатуренный низ, верх под рыжей доской с глубокими окнами в деревянных откосах, белое крыло и задний торец, широкие подшитые доской свесы, серая фальцевая вальма с жестяными коробами вентиляции и полукруглым окном, жёлтая газовая труба по фасаду, недостроенный кирпичный тамбур во входящем углу.
    Решено по трём точкам 2025 (46.293200,60.766300 на 275; 46.292900,60.766400 на 190; 46.292600,60.766550 на 170) с остатком 0-5 px и спутнику z=21, где дом ещё строится. Двор виден только на снимке стройки: окна там по шагу."""
    Z = ZB['b56']; f, Q, S = wall_frame(k, (-573.68, 661.32), 313.0, Z); L, D, U2, DN, DW, E = 15.0, 22.0, 21.87, 9.45, 19.6, 6.95; P, WH, WD, PV, MT = 'plasterw', '#eceeee', '#c98d4c', '#f0f2f2', '#c3cdd2'; BL = 3.78
    def win(g, x0, x1, y0, y1, wood, wide=None):
        w = x1-x0; wide = w > 1.3 if wide is None else wide; dp = .3 if wood else .2; q = box(x0, y0, x1, y1); g.edges('boards' if wood else P, q, -dp, .012 if wood else 0, '#a56c35' if wood else WH, inward=True); g.box('glassl', x0, x1, y0, y1, -dp-.02, -dp, '#54636c'); g.prism('trim', q.difference(q.buffer(-.075, join_style=2)), -dp, -dp+.06, PV); yt = y1-.36; g.box('trim', x0, x1, yt, yt+.06, -dp, -dp+.05, PV); [g.box('trim', x0+w*i-.035, x0+w*i+.035, y0, yt if not wide else y1, -dp, -dp+.05, PV) for i in ((.33, .66) if wide else (.5,))]; g.box('zinc', x0-.04, x1+.04, y0-.04, y0, -dp, .06, '#e4e7e8'); return q
    def body(g, w, lo, up, wood=((0, 1e9),), y0=-.75):
        ql = [win(g, a, b_, 1.75, 3.2, False) for a, b_ in lo]; sp = [(max(a, 0), min(b_, w)) for a, b_ in wood]; isw = lambda x: any(a <= x <= b_ for a, b_ in sp); qu = [win(g, a, b_, 4.65, 6.05, isw(a)) for a, b_ in up]
        g.wall(P, box(0, .1, w, BL), WH, ql, step=1.2); xs = sorted({0., w, *[x for a in sp for x in a]})
        for a, b_ in zip(xs, xs[1:]): m_ = isw((a+b_)/2); g.wall('boards' if m_ else P, box(a, BL, b_, E+.1), WD if m_ else WH, [q for q in qu if a <= q.centroid.x <= b_], step=1.0)
        [g.box('trim', a, b_, BL-.05, BL, 0, .05, '#a56c35', step=2) for a, b_ in sp]; g.box('concrete', 0, w, y0-.4, .1, -.05, .0, '#a39a8c', step=1.5)
    cu = [(1.0, 1.72), (2.95, 3.65), (4.95, 5.6), (6.95, 7.62), (8.85, 9.55), (10.95, 11.65), (13.0, 13.7)]
    body(f, L, [(a+.12, b_+.12) for a, b_ in cu], cu); l = S(0, -D, 'l'); lo = [(3.35, 4.45), (6.55, 7.65), (9.7, 11.65), (13.6, 14.6), (16.95, 18.0)]; body(l, D, lo, [(3.4, 4.45), (6.6, 7.65), (10.0, 11.7), (13.75, 14.7), (17.15, 18.05)], ((5.0, D),))
    r = S(L, 0, 'r'); body(r, DN, [(1.6, 2.35), (5.3, 6.2)], [(1.6, 2.3), (5.2, 5.9), (8.35, 9.05)]); g = S(L, -DN, 'f'); body(g, U2-L, [], [], ())
    v = S(U2, -DN, 'r'); body(v, DW-DN, [(1.6, 2.6), (4.6, 5.6), (7.6, 8.6)], [(1.6, 2.6), (4.6, 5.6), (7.6, 8.6)], ()); b = S(U2, -DW, 'b'); body(b, U2-9.2, [(1.4, 2.4), (4.6, 5.6), (7.8, 8.8), (10.8, 11.7)], [(1.4, 2.4), (4.6, 5.6), (7.8, 8.8), (10.8, 11.7)], ()); S(9.2, -DW, 'r').wall(P, box(0, -.75, D-DW, E+.1), WH, [], step=1.2); b = S(9.2, -D, 'b'); body(b, 9.2, [(1.4, 2.4), (4.2, 5.2), (6.8, 7.8)], [(1.4, 2.4), (4.2, 5.2), (6.8, 7.8)], ())
    # газ: жёлтая труба по поясу
    [g_.tube('zinc', [(a, BL-.12, .12), (b_, BL-.12, .12)], .03, '#c9a53a', 6) for g_, a, b_ in ((f, 0, L), (l, 0, D), (r, 0, 8.9))]; f.tube('zinc', [(8.6, 5.9, .06), (8.6, BL-.12, .06)], .015, '#c9a53a', 5); r.tube('zinc', [(8.4, BL-.12, .12), (8.4, 2.6, .12), (8.9, 2.6, .12)], .025, '#c9a53a', 6)
    # крыша: главная вальма и крыло с ендовой
    o, ze, m = .9, 7.05, .34; xm = L/2; zr = ze+m*(xm+o); T = lambda *p_: tin(k, [Q(*q_) for q_ in p_], MT, '#c08a50', .55); h2 = (DW-DN)/2+o; dm = -(DN+DW)/2; zw = ze+m*h2; uw = L/2+(zr-zw)/m; A_, B_ = (xm, -xm, zr), (xm, -D+xm, zr)
    uv_ = xm+(zr-zw)/m                                                                              # где конёк крыла упирается в скат
    T((-o, o, ze), (L+o, o, ze), A_); T((-o, -D-o, ze), (-o, o, ze), A_, B_); T((L+o, o, ze), (L+o, -DN+o, ze), (uv_, dm, zw), (L+o-.01, -DW-o, ze), (L+o, -D-o, ze), B_, A_) if False else [T(*q_) for q_ in (((L+o, o, ze), (L+o, -DN+o, ze), A_), ((L+o, -DN+o, ze), (uv_, dm, zw), B_, A_), ((uv_, dm, zw), (L+o, -DW-o, ze), B_), ((L+o, -DW-o, ze), (L+o, -D-o, ze), B_))]; T((L+o, -D-o, ze), (-o, -D-o, ze), B_)
    ue = U2+o; C_ = (ue-h2, dm, zw); T((L+o, -DN+o, ze), (ue, -DN+o, ze), C_, (uv_, dm, zw)); T((ue, -DN+o, ze), (ue, -DW-o, ze), C_); T((ue, -DW-o, ze), (L+o, -DW-o, ze), (uv_, dm, zw), C_)
    [ridge(k, Q(*a), Q(*b_), '#b2bdc3', .06) for a, b_ in (((-o, o, ze), A_), ((L+o, o, ze), A_), ((-o, -D-o, ze), B_), ((L+o, -D-o, ze), B_), (A_, B_), ((uv_, dm, zw), C_), ((ue, -DN+o, ze), C_), ((ue, -DW-o, ze), C_))]
    ed = [(-o, o), (L+o, o), (L+o, -DN+o), (ue, -DN+o), (ue, -DW-o), (L+o, -DW-o), (L+o, -D-o), (-o, -D-o)]; pl = Polygon(ed); inn = pl.buffer(-o, join_style=2)
    for (u0, d0), (u1, d1) in zip(ed, ed[1:]+ed[:1]): w = math.hypot(u1-u0, d1-d0); t_ = (f.t[:2]*(u1-u0)+f.n[:2]*(d1-d0))/w; g = Frame(k, Q(u0, d0, 0)[:2], t_, Z); g.box('boards', 0, w, ze-.17, ze-.03, -.04, 0, '#b67a3e', step=2); g.tube('zinc', [(0, ze-.02, .07), (w, ze-.02, .07)], .065, '#c9d1d5', 7)
    k_ = lambda p: [Q(p[0], p[1], ze-.16)]; tri = [(-o, o), (L+o, o), (L+o, -DN+o), (ue, -DN+o), (ue, -DW-o), (L+o, -DW-o), (L+o, -D-o), (-o, -D-o)]
    for a0, a1, b0, b1 in ((-o, L+o, 0, o), (-o, L+o, -D-o, -D), (-o, 0, -D, 0), (L, L+o, -DN, 0), (L+o, ue, -DN, -DN+o), (U2, ue, -DW-o, -DN), (9.2, U2, -DW-o, -DW)): both(k, [Q(a0, b0, ze-.16), Q(a1, b0, ze-.16), Q(a1, b1, ze-.16), Q(a0, b1, ze-.16)], '#c48b4d', 'boards', '#c48b4d')
    # снегозадержатели
    [g_.tube('zinc', [(.6, ze+m*.5+.12, -.5), (w_-.6, ze+m*.5+.12, -.5)], .02, '#9aa5ab', 5) for g_, w_ in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, -DN+o, 'f'), U2-L))]
    # короба вентиляции с двускатными крышками, полукруглое окно на скате
    for u, d, wu, wd, y0, y1 in ((9.4, -4.2, 1.35, 2.6, 7.6, 10.5), (2.3, -16.4, 1.2, 4.4, 7.3, 9.45), (16.0, -12.7, 1.3, 1.5, 8.0, 9.75)):
        g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('zinc', -wu/2, wu/2, y0, y1-.3, -wd/2, wd/2, '#bfcbd0', back=True); [g.box('zinc', -wu/2-.01, wu/2+.01, y0, y1-.3, z-.015, z+.015, '#97a4aa', back=True) for z in np.arange(-wd/2+.5, wd/2, .55)]; [g.box('zinc', s*wu/2-.03, s*wu/2+.03, y1-.3, y1-.12, z-.03, z+.03, '#97a4aa', back=True) for s in (-1, 1) for z in np.linspace(-wd/2+.05, wd/2-.05, 3)]; C2 = lambda x, y, z: g.W([(x, y, z)])[0]
        [both(k, [C2(s*(wu/2+.16), y1-.14, wd/2+.14), C2(0, y1+.12, wd/2+.14), C2(0, y1+.12, -wd/2-.14), C2(s*(wu/2+.16), y1-.14, -wd/2-.14)], '#aab8be', 'seam', '#7f8b91') for s in (-1, 1)]; [g.tube('zinc', [(x, y1-.1, z), (x, y1+.4, z)], .05, '#c9d1d5', 7) for x in (-.25, .25) for z in (wd/2-.35,)]
    g = Frame(k, Q(2.4, -10.4, 0)[:2], f.n, Z); yb = ze+m*(2.4+o); rr = 1.0; ar = [(rr*math.cos(a), yb+rr*math.sin(a)*.95) for a in np.linspace(0, math.pi, 17)]; g.prism('trim', Polygon(ar).difference(Polygon([(x*.86, yb+(y-yb)*.86) for x, y in ar])), -.02, .06, '#dfe4e6'); g.face('glassl', Polygon([(x*.86, yb+(y-yb)*.86) for x, y in ar]), .0, '#5d6d76'); g.box('trim', -.03, .03, yb, yb+.8, 0, .04, '#dfe4e6')
    for (x0, y0), (x1, y1) in zip(ar, ar[1:]): both(k, [g.W([(x0, y0, .1)])[0], g.W([(x1, y1, .1)])[0], g.W([(x1, y1, -(y1-yb)/m-.05)])[0], g.W([(x0, y0, -(y0-yb)/m-.05)])[0]], MT, 'zinc', '#8d989e')
    # водостоки
    for g_, x in ((l, 21.75), (l, 12.2), (l, 7.95), (l, -.05), (f, 15.0-.12), (g if False else S(L, -DN, 'f'), U2-L-.1), (v, 10.0)): fall(g_, x, -.5, .1, .92, '#c3ccd0', .06, ze-.05)
    # кирпичный тамбур без крыши, козлы, доски и плёнка
    g = Frame(k, Q(15.0, -7.55, 0)[:2], f.t, Z); w1 = box(.75, 1.2, 1.75, 2.2); g.wall('brickp', box(0, -.7, 2.45, 2.6), '#a87a68', [w1], step=.7); g.edges('brickp', w1, -.25, 0, '#a87a68', inward=True); h = Frame(k, Q(17.45, -7.55, 0)[:2], -f.n, Z); d_ = box(.55, -.5, 1.45, 2.2); h.wall('brickp', box(0, -.7, 1.9, 2.6), '#a87a68', [d_], step=.7); h.edges('brickp', d_, -.25, 0, '#a87a68', inward=True)
    g.sub(dz=-.25).box('brickp', 0, 2.45, 2.55, 2.6, 0, .25, '#b09080', back=True); h.sub(dz=-.25).box('brickp', 0, 1.9, 2.55, 2.6, 0, .25, '#b09080', back=True); Frame(k, Q(17.2, -9.45, 0)[:2], f.n, Z).wall('brickp', box(0, -.7, 1.9, 2.6), '#a87a68', [Polygon([(.45, -.5), (1.35, -.5), (1.35, 2.2), (.45, 2.2)])], step=.7); Frame(k, Q(17.45, -7.8, 0)[:2], -f.t, Z).wall('brickp', box(0, -.7, 2.45, 2.6), '#a87a68', [box(.7, 1.2, 1.7, 2.2)], step=.7)
    g = S(L, -DN, 'f'); [g.tube('boards', [(x0, 2.0, .5), (x1, 3.9, .35)], .06, '#9a7a56', 4) for x0, x1 in ((1.35, 1.6), (2.65, 2.45))]; g.box('boards', 1.3, 2.7, 3.9, 4.02, .25, .45, '#9a7a56', back=True); g.box('dark', 2.8, 4.0, -.75, -.25, .4, 1.3, '#23262a', back=True); [g.box('boards', x, x+.16, -.75, y1, .1, .16, '#8f7454') for x, y1 in ((3.6, 1.2), (3.85, 1.0), (6.1, .4))]; g.box('boards', 4.6, 6.6, -.75, -.6, .3, 1.5, '#b79a70', back=True); g.box('metal', 6.9, 8.0, -.8, -.45, .9, 1.7, '#2f8f86', back=True)
    # подпорки забора к улице
    for u in np.arange(-1.0, 16.5, 2.6): g = Frame(k, Q(u, 2.45, 0)[:2], f.n, Z); g.tube('boards', [(0, 1.5, 0), (1.35, -.15, 0)], .045, '#6a5f54', 4); g.box('boards', -.06, .02, -.2, 1.9, -.06, .06, '#4a423a', back=True)
    [S(-2.0, 2.75, 'f').box('boards', 2.0*i, 2.0*i+1.96, -.14, -.07, .0, 1.05, '#7d7365') for i in range(9)]


def b41(k):
    """Красная 41 (Пушкина 25), общежитие педколледжа: три этажа светлого силикатного кирпича, 8 шагов по 6,3 м между пилястрами, трёхъярусная лоджия на два шага со стороны Красной, торцы выше карниза, на торце к Пушкина два баннера.
    Решено по шести кадрам 2025 (46.293150,60.766340 на 70; 46.293750,60.766070 на 40; 46.293500,60.766180 на 80; 46.294000,60.765920 на 0; 46.294100,60.765860 на 20; 46.294500,60.766150 на 300) с остатком 0-6 px и спутнику z=20. Северо-западный торец виден сбоку: полоса окон там по образцу второго торца."""
    Z = ZB['b41']; f, Q, S = wall_frame(k, (-539.39, 676.26), 135.3, Z); L, D, E, W = 50.4, 16.0, 10.0, 'brickp'; WL, LN, BD, PLT = '#afa69a', '#9d9078', '#a69a88', '#e3e5e2'; FL = ((1.82, 3.2), (4.6, 5.99), (7.38, 8.8)); r0 = np.random.default_rng(41)
    def win(g, x0, x1, y0, y1, c=2, lint=True, dk=None):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, c, (), frame='#eceeec', depth=.13, sill='#e8eae8', reveal='#a99d8b', wallmat='trim', dark=dk if dk is not None else (5 if r0.random() < .6 else 0)); w = (x1-x0)/c; j = 1 if c == 3 else int(r0.random() < .5)
        g.box('trim', x0+w*j, x0+w*(j+1), y0+(y1-y0)*.5-.03, y0+(y1-y0)*.5+.03, -.1, -.05, '#eceeec'); g.box('concrete', x0-.24, x1+.24, y1, y1+.17, 0, .012, LN) if lint else None; return q
    def rust(g, a, b_, ops):                                                                           # выпущенные ряды кирпича первого этажа между окнами
        xs = [a]+[v for o_ in sorted(ops) for v in o_]+[b_]
        for x0, x1 in zip(xs[::2], xs[1::2]): [g.box(W, x0, x1, y, y+.07, 0, .035, WL, step=2) for y in np.arange(1.45, 3.3, .23)] if x1-x0 > .1 else None
    def pil(g, x, w=.46, y0=-.6, y1=E): g.box(W, x-w/2, x+w/2, y0, y1, 0, .13, WL, step=1.2)
    def vents(g, a, b_, y=9.7, s=1.45, w=.26): [g.box('dark', x-w/2, x+w/2, y, y+.17, .001, .006, '#2c2723') for x in np.arange(a+.95, b_-.3, s)]
    # к Красной
    A3, A2, B1, B2, C1, C2, D1, D2 = (1.06, 3.0), (4.5, 5.78), (7.4, 8.64), (10.2, 11.45), (13.6, 14.9), (16.95, 18.2), (19.92, 21.2), (22.64, 24.6); lf = [(A3, 3), (A2, 2), (B1, 2), (B2, 2), (C1, 2), (C2, 2), (D1, 2), (D2, 3)]; rt = [((38.7, 40.5), 3), ((42.03, 43.26), 2), ((44.85, 46.12), 2), ((47.6, 49.45), 3)]; a, b_ = 26.0, 37.0
    for w0, w1, ws in ((0, a, lf), (b_, L, rt)):
        q = [win(f, *x, *y, c, j > 0) for x, c in ws for j, y in enumerate(FL)]; f.wall(W, box(w0, -.6, w1, E+.05), WL, q, step=1.0); rust(f, w0, w1, [x for x, _ in ws]); vents(f, w0, w1)
    [pil(f, x) for x in (6.3, 12.6, 18.9, 44.1)]; [f.box(W, x-.25, x+.25, -.6, E, 0, .05, WL, step=1.2) for x in (25.75, 37.25)]
    h = S(0, -1.3, 'f'); ye = ((1.66, 3.59), (4.69, 6.41), (7.46, E)); fw = [((26.95, 28.7), 7.4, 8.5, 3), ((29.8, 31.0), 7.4, 8.5, 2), ((26.95, 28.7), 4.6, 5.8, 3), ((29.8, 31.0), 4.6, 5.8, 2), ((26.85, 28.1), 1.88, 3.12, 2), ((29.1, 30.4), 1.88, 3.12, 2), ((31.95, 33.5), 7.4, 9.0, 2), ((34.05, 35.15), 7.4, 8.6, 2), ((31.95, 33.6), 4.6, 5.95, 2), ((34.2, 35.35), 4.6, 5.85, 2)]
    q = [win(h, *x, y0, y1, c, False, 5) for x, y0, y1, c in fw]; dr = [box(31.75, .72, 33.4, 3.1), box(34.2, .72, 35.45, 3.0)]; h.wall(W, box(a, .3, b_, E+.05), '#a99c8a', q+dr, step=1.0); vents(h, a, b_, 9.62, 1.5, .24)
    for d_, c_ in zip(dr, ('#3a3a3c', '#8f9698')): x0, y0, x1, y1 = d_.bounds; h.edges(W, d_, -.12, 0, '#a99c8a', inward=True); h.box('metal', x0, x1, y0, y1, -.12, -.07, c_); [h.box('iron', x-.012, x+.012, y0, y1, -.06, -.04, '#1f2022') for x in np.arange(x0+.1, x1, .14)] if c_ == '#3a3a3c' else None
    for x, n_, c_ in ((a, f.t, WL), (31.15, -f.t, WL), (31.55, f.t, '#e6e6e2'), (b_, -f.t, WL)):
        g = Frame(k, Q(x, 0 if n_ is not f.t else -1.3, 0)[:2], f.n if n_ is f.t else -f.n, Z); g.wall(W if c_ == WL else 'plasterw', box(0, .3, 1.3, 7.0 if c_ != WL else E), c_, [], step=1.0); g.wall(W, box(0, 7.0, 1.3, E), WL, [], step=1.0) if c_ != WL else None
    f.box(W, 31.15, 31.55, -.3, E, -.05, .0, WL, step=1.2)
    for y0, y1 in ((3.59, 4.69), (6.41, 7.46)):                                                          # плиты и кирпичные ограждения лоджий
        f.box(W, a, b_, y0+.26, y1, -.13, -.02, WL, step=1.2, back=True); f.box('concrete', a, b_, y0, y0+.26, -1.3, .0, '#a8a296', step=2, back=True); f.box('concrete', a, b_, y1, y1+.05, -.16, .02, '#8f8878', step=2, back=True); [f.box(W, x, x+.12, y0+.2, y0+.27, -.02, .03, WL) for x in np.arange(a+.05, b_-.1, .25)]
    f.box(W, a, 31.2, -.6, 1.66, -.13, -.02, WL, step=1.2, back=True); f.box('concrete', 30.2, 31.6, .2, .95, -.02, .02, '#cfccc2'); f.box('concrete', a, b_, .55, .72, -1.3, -.02, '#8f8a80', step=2, back=True)
    [f.tube('iron', [(x, 1.66, -.08), (x, 3.59, -.08)], .011, '#3f4346', 4) for x in np.arange(a+.12, 31.15, .17)]; [f.tube('iron', [(a, y, -.08), (31.15, y, -.08)], .014, '#3f4346', 4) for y in (1.95, 2.6, 3.3)]; f.box('metal', 28.5, 28.58, 1.66, 3.59, -.1, -.05, '#8b9094')
    f.box('concrete', 31.4, 37.2, -.9, .72, 0, 1.5, '#6a3230', back=True); [f.box('concrete', 31.4, 37.2, -.9, .72-.16*(i+1), 1.5+.32*i, 1.82+.32*i, '#6a3230', back=True) for i in range(3)]; [f.tube('zinc', [(x, .72, 1.45), (x, 1.6, 1.45)], .02, '#8a9094', 5) for x in (31.5, 32.8, 35.8, 37.1)]; [f.tube('zinc', [(x0, 1.6, 1.45), (x1, 1.6, 1.45)], .02, '#8a9094', 5) for x0, x1 in ((31.5, 32.8), (35.8, 37.1))]
    [fall(f, x, .0, .13, .55, '#8f979c', .07, E) for x in (25.55, 37.3)]
    # двор
    b = S(L, -D, 'b'); wr = [((.62, 2.45), 3), ((3.97, 5.27), 2), ((6.9, 8.06), 2), ((9.8, 11.35), 3), ((13.15, 14.65), 3), ((22.2, 23.85), 3), ((25.8, 27.3), 3), ((28.95, 30.1), 2), ((32.2, 33.45), 2), ((35.1, 36.2), 2), ((38.35, 39.5), 2), ((40.4, 41.85), 3), ((44.6, 45.8), 2)]
    q = [win(b, *x, *y, c, j > 0) for x, c in wr for j, y in enumerate(FL)]+[win(b, 19.6, 20.5, *y, 1) for y in FL[1:]]+[win(b, x, x+1.2, y, y+1.0, 2, False) for x in (16.5, 46.8) for y in (6.88, 5.38, 3.88)]+[win(b, x, x+1.1, 2.68, 3.4, 2, False) for x in (16.45, 46.85)]
    dr = [box(16.4, .35, 17.35, 2.2), box(19.2, .35, 20.1, 2.15), box(46.9, .35, 47.8, 2.2)]; b.wall(W, box(0, -.6, L, E+.05), WL, q+dr, step=1.2); rust(b, 0, L, [x for x, _ in wr]+[(16.35, 17.75), (19.2, 20.1), (46.75, 48.05)]); vents(b, 0, L); [pil(b, 6.3*i) for i in range(1, 8)]
    for d_ in dr: x0, y0, x1, y1 = d_.bounds; b.edges(W, d_, -.12, 0, WL, inward=True); b.box('metal', x0, x1, y0, y1, -.12, -.07, '#93a0a8'); b.box('concrete', x0-.2, x1+.2, -.6, .33, 0, .9, '#8f8a80', back=True)
    fall(b, 5.9, .1, .1, .55, '#8f979c', .07, 3.2); fall(b, 25.0, 3.5, .1, .55, '#7f878c', .08, E); fall(b, 38.0, .1, .1, .55, '#7f878c', .08, E)
    # торцы: стена выше карниза, полоса окон между пилястрами
    r, l = S(L, 0, 'r'), S(0, -D, 'l')
    for g, m in ((r, False), (l, True)):
        X = (lambda x: D-x) if m else (lambda x: x); q = [win(g, *sorted((X(7.75), X(8.6))), *y, 1, False) for y in FL]; g.wall(W, box(0, -.8, D, 11.1), WL, q, step=1.0); [pil(g, X(x), .4, -.8, 11.1) for x in (7.5, 8.88)]; [g.box('dark', x-.07, x+.07, 10.15, 10.3, .001, .006, '#2c2723') for x in np.arange(.9, D-.4, 1.12)]; [g.box('concrete', min(X(7.7), X(8.68)), max(X(7.7), X(8.68)), y[1], y[1]+.15, 0, .012, LN) for y in FL]
        g.box('metal', -.32, D+.32, 11.1, 11.2, -.6, .25, '#5d5650', step=2.5, back=True); Frame(k, g.W([(D, 0, -.4)])[0][:2], -g.t, Z).wall(W, box(0, 9.8, D, 11.1), WL, [], step=1.5); [Frame(k, g.W([(x, 0, z)])[0][:2], n_, Z).wall(W, box(0, 9.8, .4, 11.1), WL, []) for x, z, n_ in ((D, 0, -g.n), (0, -.4, g.n))]
    r.box('sign', .43, 5.34, 6.25, 9.35, 0, .05, '#c3d9e6'); r.box('sign', .43, 5.34, 6.25, 7.0, .05, .056, '#1f3170'); r.box('sign', 2.7, 5.25, 7.35, 8.75, .05, .056, '#d3b98c'); r.box('sign', 2.7, 5.25, 7.0, 7.35, .05, .056, '#6d7276'); [r.box('sign', 2.8+.3*i, 3.0+.3*i, 7.55+.42*j, 7.8+.42*j, .056, .06, '#5f6a76') for i in range(8) for j in range(3)]
    for x, c_, y1 in ((.85, '#2b2d38', 8.25), (1.35, '#e8eaec', 8.35), (1.9, '#2f3542', 8.45), (2.4, '#23252d', 8.2)): r.box('sign', x-.2, x+.2, 7.0, y1-.3, .056, .064, c_); r.prism('sign', ellipse(x, y1-.15, .12, .16, 14), .056, .066, '#d9b49a'); r.prism('sign', ellipse(x, y1-.06, .13, .1, 12), .055, .063, '#4a3728')
    r.prism('sign', ellipse(.85, 8.95, .24, .24, 20), .05, .06, '#2f3f6a'); r.prism('sign', ellipse(4.95, 8.98, .22, .22, 20), .05, .06, '#8fb6d0'); [r.text('sign', s_, 2.85, y, .22, .062, '#27386f', 'pt', maxw=3.4) for s_, y in (('ВЕЛИКОУСТЮГСКИЙ ГУМАНИТАРНО-', 9.02), ('ПЕДАГОГИЧЕСКИЙ КОЛЛЕДЖ', 8.76))]; [r.text('sign', s_, 2.9, y, .24, .06, '#f0f2f4', 'pt', maxw=4.6) for s_, y in (('СИЛА - В ЗНАНИЯХ, УСПЕХ - В ПРАКТИКЕ,', 6.68), ('БУДУЩЕЕ - ЗА ТОБОЙ!', 6.35))]
    r.box('sign', 9.4, 15.3, 7.55, 9.15, 0, .05, '#dfe8ee'); [r.face('sign', Polygon(p), .051+.001*i, c_) for i, (p, c_) in enumerate((([(10.6, 8.2), (12.4, 8.55), (15.3, 9.05), (15.3, 8.3), (12.5, 8.2)], '#5f9fd0'), ([(12.6, 9.15), (13.6, 8.6), (15.3, 8.75), (15.3, 9.15)], '#9cc3de'), ([(11.6, 7.55), (12.6, 7.95), (15.3, 8.25), (15.3, 7.55)], '#c9545a'), ([(11.9, 7.75), (12.8, 7.95), (13.4, 7.75), (12.6, 7.65)], '#eef1f3')))]
    r.prism('sign', Polygon([(9.6, 7.9), (10.6, 7.9), (10.5, 8.35), (10.3, 8.5), (9.95, 8.5), (9.7, 8.3)]), .055, .062, '#4c5346'); r.prism('sign', ellipse(10.15, 8.72, .3, .34, 18), .056, .066, '#3f463b'); r.prism('sign', ellipse(10.15, 8.64, .2, .08, 14), .066, .07, '#b08d78'); r.text('sign', 'ЦЕНТР', 11.85, 8.55, .26, .062, '#c8323a', 'pt'); r.text('sign', '«СВОИХ НЕ БРОСАЕМ»', 12.6, 8.18, .32, .064, '#c8323a', 'pt', maxw=3.5); r.text('sign', '#МЫВМЕСТЕ', 14.0, 7.68, .2, .064, '#f3f4f5', 'pt', maxw=1.1); r.box('sign', 14.65, 15.1, 7.7, 8.25, .056, .062, '#e3e0e2'); r.box('sign', 9.45, 11.5, 7.6, 7.95, .056, .061, '#eceef2')
    r.box('sign', 15.2, 15.62, 2.35, 2.75, 0, .03, '#eceef0'); r.text('sign', '25', 15.41, 2.42, .27, .034, '#2f4f8f', 'pt'); r.box('sign', 15.1, 15.65, 2.12, 2.28, 0, .03, '#dfe5ea'); r.box('trim', 15.82, 15.95, 3.55, 3.68, 0, .3, '#e4e6e6'); r.box('trim', 6.9, 7.02, 3.85, 4.0, 0, .2, '#d9dbdb'); r.tube('dark', [(.3, 3.5, .03), (7.0, 3.62, .03), (8.2, 3.5, .15), (15.8, 3.5, .03)], .012, '#cfcac0', 4)
    # спуск в подвал под шиферным козырьком
    tin(k, [r.W([p])[0] for p in ((8.6, 1.95, 1.7), (11.4, 2.05, 1.7), (11.4, 2.15, 0), (8.6, 2.05, 0))], '#6d5f55', '#4f463f', .3); tin(k, [r.W([p])[0] for p in ((6.9, 1.2, 1.7), (8.6, 1.95, 1.7), (8.6, 2.05, 0), (6.9, 1.3, 0))], '#7a5a50', '#4f463f', .3); r.box(W, 8.7, 9.1, -.6, 1.95, .05, 1.6, WL, back=True); r.box(W, 11.1, 11.4, -.6, 2.0, .05, 1.6, WL, back=True); r.box('dark', 9.1, 11.1, -.5, 1.95, .1, .2, '#2b2724', back=True); [r.box('boards', x, x+.09, -.4, 1.2+(x-6.9)*.42, 1.6, 1.65, '#2f7a66', back=True) for x in np.arange(6.95, 8.6, .16)]
    # плита карниза, кровля на два ската, вентблоки и трубы
    for g, w in ((f, L), (b, L)): g.box('concrete', 0, w, E, 10.17, -.3, .52, '#8d877c', step=2.5, back=True); g.box('metal', 0, w, 10.1, 10.2, .5, .58, '#9aa3a7', step=2.5, back=True)
    ye_, yr = 10.2, 10.72; sl = (yr-ye_)/(D/2+.55); H = lambda d: yr-abs(d+D/2)*sl
    for e in (.55, -D-.55): both(k, [Q(.2, e, ye_), Q(L-.2, e, ye_), Q(L-.2, -D/2, yr), Q(.2, -D/2, yr)][::(1 if e > 0 else -1)], '#5d5e62', 'bitumen', '#77726a')
    B_ = lambda u, d, w, dp, y0, y1, m_, c_: Frame(k, Q(u, d, 0)[:2], f.t, Z).box(m_, -w/2, w/2, y0, y1, -dp/2, dp/2, c_, back=True)
    for u, d in ((2.7, -11.8), (37.5, -12.9), (37.2, -5.4)): B_(u, d, .5, 1.9, H(d)-.05, H(d)+.7, W, WL); B_(u, d, .8, 2.3, H(d)+.7, H(d)+.78, 'concrete', '#cfd3d4')
    B_(32.4, -10.2, 1.5, 2.3, H(-10)-.05, H(-10)+.75, W, '#8f8779'); B_(32.4, -10.2, 1.7, 2.5, H(-10)+.75, H(-10)+.83, 'bitumen', '#4b4c50')
    for u, d in ((4.8, -6.3), (11.5, -8.8), (17.7, -6.7), (24.8, -6.1), (43.1, -9.1), (43.0, -6.6), (24.2, -10.2)): Frame(k, Q(u, d, 0)[:2], f.t, Z).lathe('zinc', [(.07, H(d)-.05), (.07, H(d)+.7), (.16, H(d)+.72), (.02, H(d)+.9)], 0, 0, '#c4c9cb', 10)
    g = Frame(k, Q(18.4, -10.6, 0)[:2], f.t, Z); g.tube('iron', [(0, H(-10.6), 0), (0, H(-10.6)+2.6, 0)], .025, '#6f7578', 5); [g.tube('iron', [(-w, H(-10.6)+y, 0), (w, H(-10.6)+y, 0)], .012, '#6f7578', 4) for w, y in ((.7, 2.5), (.5, 2.2))]
    g = Frame(k, Q(51.4, -21.6, 0)[:2], -f.n, Z); g.box('metal', -.12, .12, -.6, 1.05, -.12, .12, '#2b2c2f', back=True); [g.box('sign', .5*i, .5*(i+1), .84, .95, -.03, .03, '#c8343a' if i % 2 else '#eceeee', back=True) for i in range(8)]


def b52(k):
    """Красная 52: дом из белого силикатного кирпича под крутой вишнёвой металлочерепицей, щипцом к улице, с крыльцом под продолжением ската, навесом для машины, баней во дворе и забором с кирпичными столбами и белым кружевом.
    Решено по четырём кадрам 2025 (46.292350,60.766690 на 230; 46.292600,60.766580 на 260; 46.292250,60.766730 на 170; 46.292700,60.766530 на 265) с остатком 0-4 px и спутнику z=20. Левая половина щипца закрыта сиренью, окно там по зеркалу; двор и баня только со спутника."""
    Z = ZB['b52']; f, Q, S = wall_frame(k, (-609.04, 689.67), 315.1, Z); L, D, W = 9.3, 8.8, 'brickp'; f, Q, S = wall_frame(k, tuple(Q(.6, 0, 0)[:2]), 315.1, Z); WL, RF, SF, BB, LN = '#bdb6aa', '#742233', '#8d908c', '#5f1826', '#a39a88'
    def win(g, x0, x1, y0, y1, c=2, dk=5):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, c, (), frame='#eceeec', depth=.13, sill='#6f7478', reveal='#b0a898', wallmat='trim', dark=dk); g.box('concrete', x0-.28, x1+.28, y1, y1+.17, 0, .012, LN); return q
    ap, sl = (4.51, 9.01), 1.031; top = lambda x: ap[1]-abs(x-ap[0])*sl-.12
    pg = Polygon([(0, -.7), (L, -.7), (L, top(L)), ap[:1]+(top(ap[0]),), (0, top(0))])
    for g, ws in ((f, [win(f, 6.42, 7.65, 1.5, 2.83, 2, 0), win(f, 1.85, 3.1, 1.5, 2.83), win(f, 4.3, 5.43, 4.4, 5.65)]), ):
        s_ = box(4.35, 7.08, 5.09, 7.82); g.wall(W, pg, WL, ws+[s_], step=1.0); g.edges(W, s_, -.14, 0, WL, inward=True); g.box('dark', 4.72, 5.09, 7.08, 7.82, -.14, -.1, '#23262a'); [g.box('boards', 4.35, 4.72, 7.1+.09*i, 7.16+.09*i, -.12, -.05, '#8b8a84') for i in range(8)]; g.box('metal', 4.28, 5.16, 7.02, 7.08, 0, .06, '#4c4f52'); g.box('concrete', 4.1, 5.3, 7.82, 7.95, 0, .012, LN)
        g.box(W, 0, L, 3.62, 3.7, 0, .05, '#b8a88e', step=1.5); [g.box(W, x, x+.13, 3.52, 3.62, 0, .05, WL) for x in np.arange(.05, L-.1, .26)]
    b = S(L, -D, 'b'); q = [win(b, x, x+1.2, y0, y0+1.3) for x, y0 in ((1.6, 1.5), (6.2, 1.5), (4.0, 4.4))]; b.wall(W, Polygon([(0, -.7), (L, -.7), (L, top(0)), (L-ap[0], top(ap[0])), (0, top(L))]), WL, q, step=1.2); l = S(0, -D, 'l'); l.wall(W, box(0, -.7, D, 4.35), WL, [win(l, 2.2, 3.4, 1.5, 2.8), win(l, 5.6, 6.8, 1.5, 2.8)], step=1.2)
    # крыльцо под продолжением ската, за ним комната
    r = S(L, 0, 'r'); r.wall(W, box(0, -.7, 1.9, 4.0), WL, [], step=1.0); h = S(L, -1.9, 'f'); q = [win(h, .28, .72, .95, 2.68, 1, 1), win(h, 1.95, 2.36, 1.55, 2.68, 1, 1)]; d_ = box(1.02, .5, 1.86, 2.68); h.wall(W, box(0, -.7, 2.52, 3.3), WL, q+[d_], step=1.0); h.edges(W, d_, -.1, 0, WL, inward=True); h.box('metal', 1.02, 1.86, .5, 2.68, -.1, -.04, '#27304a'); h.box('metal', 1.12, 1.18, 1.5, 1.66, -.04, .03, '#c9ccce')
    v = Frame(k, Q(L+2.52, -1.9, 0)[:2], -f.n, Z); v.wall(W, box(0, -.7, D-1.9, 3.2), WL, [win(v, 1.2, 2.4, 1.5, 2.8), win(v, 4.2, 5.4, 1.5, 2.8)], step=1.0); Frame(k, Q(L+2.52, -D, 0)[:2], -f.t, Z).wall(W, box(0, -.7, 2.52, 3.6), WL, [], step=1.2)
    f.box('concrete', L, 12.3, -.7, .45, -1.9, .25, '#9a958b', back=True); f.box('metal', 12.0, 12.09, .45, 3.05, -.05, .04, '#2a2b2d', back=True); f.box('metal', L, 12.1, 3.0, 3.1, -.05, .04, '#2f3032', back=True); f.wall('prof', Polygon([(L, 3.08), (12.3, 3.08), (9.6, 3.62), (L, 3.95)]), '#c9cccb', [], step=.8)
    [f.tube('iron', [(12.05, .5+y, -.05), (12.05, .5+y, -1.8)], .015, '#2a2b2d', 4) for y in (.1, .85)]; [f.tube('iron', [(12.05, .55, z), (12.05, 1.35, z)], .011, '#2a2b2d', 4) for z in np.arange(-1.7, 0, .16)]; [f.tube('iron', [(x, .55, 0), (x, 1.3, 0)], .011, '#2a2b2d', 4) for x in np.arange(11.0, 12.0, .16)]; f.tube('iron', [(11.0, 1.3, 0), (12.05, 1.3, 0)], .015, '#2a2b2d', 4)
    # крыша: два крутых ската, правый с переломом над крыльцом
    P = lambda x, y, d: Q(x, d, y); d0, d1 = .6, -D-.65; el, bn, en = (-.6, 3.74), (9.6, 3.72), (12.4, 3.18)
    for a_, b_ in ((el, ap), (ap, bn), (bn, en)): both(k, [P(*a_, d0), P(*b_, d0), P(*b_, d1), P(*a_, d1)], RF, 'prof', SF); [f.prism('metal', Polygon([(a_[0], a_[1]-.17), (a_[0], a_[1]+.04), (b_[0], b_[1]+.04), (b_[0], b_[1]-.17)]), z0, z0+.05, BB) for z0 in (d0-.03, d1-.02)]
    ridge(k, P(*ap, d0), P(*ap, d1), BB, .1); L_ = math.hypot(ap[0]+.6, ap[1]-3.74); n_ = int(L_/.35)
    for i in range(1, n_):                                                                               # ступени металлочерепицы
        w_ = i/n_; k.tube('metal', [np.array(P(ap[0]-(ap[0]+.6)*w_, ap[1]-(ap[1]-3.74)*w_+.02, d_)) for d_ in (d0, d1)], .012, '#5d1826', 4) if hasattr(k, 'tube') else f.tube('metal', [(ap[0]-(ap[0]+.6)*w_, ap[1]-(ap[1]-3.74)*w_+.015, d0), (ap[0]-(ap[0]+.6)*w_, ap[1]-(ap[1]-3.74)*w_+.015, d1)], .013, '#5d1826', 4)
        f.tube('metal', [(ap[0]+(9.6-ap[0])*w_, ap[1]-(ap[1]-3.72)*w_+.015, d0), (ap[0]+(9.6-ap[0])*w_, ap[1]-(ap[1]-3.72)*w_+.015, d1)], .013, '#5d1826', 4)
    # пристройка-навес слева
    both(k, [Q(.0, .1, 3.5), Q(.0, -8.1, 3.5), Q(-7.7, -8.1, 2.25), Q(-7.7, .1, 2.25)], RF, 'prof', SF); f.box('metal', -7.7, 0, 2.2, 2.34, .08, .12, BB) if False else f.prism('metal', Polygon([(-7.7, 2.1), (-7.7, 2.29), (0, 3.54), (0, 3.35)]), .08, .13, BB); f.wall('boards', Polygon([(-7.5, 2.0), (0, 2.0), (0, 3.4), (-7.5, 2.2)]).difference(box(-7.1, 0, -.3, 2.3)), '#6d5a48', [], step=1.0)
    f.box(W, -7.55, -7.15, -.7, 2.2, -.4, 0, WL, back=True); f.box(W, -.4, 0, -.7, 3.3, -.4, 0, WL, back=True); g = Frame(k, Q(-7.5, -8.0, 0)[:2], f.n, Z); g.wall(W, box(0, -.7, 7.7, 2.25), WL, [], step=1.2); g = Frame(k, Q(0, -8.0, 0)[:2], -f.t, Z); g.wall(W, Polygon([(0, -.7), (7.5, -.7), (7.5, 2.25), (0, 3.45)]), WL, [], step=1.2); f.sub(dz=-7.8).wall('boards', box(-7.5, -.7, 0, 3.0), '#4e4238', [], step=1.5); dish(k, Q(-7.3, .15, 0)[:2], f.n, Z+2.7, .42)
    # полукруглый навес у ворот
    xa, xb, za, zb, y0, y1 = -3.1, -.05, 5.45+.6, .2, 2.33, 3.38; xm = (xa+xb)/2; cv = [(xm+(xb-xm+.05)*math.cos(a), y0+(y1-y0)*math.sin(a)) for a in np.linspace(math.pi, 0, 13)]
    for a_, b_ in zip(cv, cv[1:]): both(k, [P(*a_, za), P(*b_, za), P(*b_, zb), P(*a_, zb)], '#6a3a3c', 'prof', '#7d6a60')
    f.prism('metal', Polygon(cv+[(cv[-1][0], y0-.14), (cv[0][0], y0-.14)]), za-.06, za-.02, '#9c2f2c'); [f.box('metal', x-.04, x+.04, -.7, y0, z-.04, z+.04, '#8c9094', back=True) for x in (xa+.05, xb-.05) for z in (za-.15, (za+zb)/2, zb+.1)]; [f.box('metal', xa, xb, y0-.14, y0-.04, z-.03, z+.03, '#8c9094', back=True) for z in (za-.1, zb+.1)]
    # баня во дворе
    g = Frame(k, Q(-2.6, -8.7, 0)[:2], -f.t, Z) if False else Frame(k, Q(-8.9, -8.6, 0)[:2], f.t, Z); w, dp = 6.4, 10.2; gb = Polygon([(0, -.7), (w, -.7), (w, 2.3), (w/2, 3.45), (0, 2.3)]); g.wall('boards', gb, '#c59a5c', [win(g, 3.8, 5.0, .9, 2.0)], step=.8); g2 = Frame(k, g.W([(w, 0, -dp)])[0][:2], -g.t, Z); g2.wall('boards', gb, '#c59a5c', [], step=1.0)
    for x, n1, m_ in ((0, g.n, 0), (w, -g.n, 1)): e = Frame(k, g.W([(x, 0, -dp if m_ == 0 else 0)])[0][:2], n1, Z); e.wall('boards', box(0, -.7, dp, 2.3), '#c59a5c', [win(e, 2.4, 3.6, .9, 2.0), win(e, 6.4, 7.6, .9, 2.0)], step=1.0)
    for s_, c_ in ((-1, RF), (1, '#a9707c')): xe = w/2+s_*(w/2+.45); both(k, [g.W([(w/2, 3.6, .5)])[0], g.W([(xe, 2.2, .5)])[0], g.W([(xe, 2.2, -dp-.4)])[0], g.W([(w/2, 3.6, -dp-.4)])[0]], c_, 'prof', '#c59a5c')
    g.lathe('zinc', [(.09, 3.2), (.09, 4.4), (.17, 4.42), (.03, 4.6)], w*.62, -4.0, '#b9bdc0', 10)
    # забор: кирпичные столбы с колпаками, вишнёвый профлист, белое кружево
    p0, p1 = np.array(Q(-5.58, 6.49, 0)[:2]), np.array(Q(15.35, 4.19, 0)[:2]); t_ = (p1-p0)/np.hypot(*(p1-p0)); z = Frame(k, p0, t_, Z); PS = [.25, 2.56, 5.45, 7.55, 9.89, 12.45, 15.11, 16.82, 21.04]; PT = lambda s: 1.95-.4*s/21.04
    for s in PS:
        y = PT(s); z.box(W, s-.21, s+.21, -1.0, y, -.21, .21, '#cfc9bd', back=True, step=.8); c = [(s-.27, -.27), (s+.27, -.27), (s+.27, .27), (s-.27, .27)]
        for (x0, w0), (x1, w1) in zip(c, c[1:]+c[:1]): both(k, [z.W([(x0, y, w0)])[0], z.W([(x1, y, w1)])[0], z.W([(s, y+.3, 0)])[0]], '#7d3a45', 'metal', '#6d2a35')
        z.box('trim', s-.28, s+.28, y-.06, y+.01, -.28, .28, '#e3e5e3', back=True)
    def panel(a, b_, base=True):
        ya, yb = PT(a)-.03, PT(b_)-.03; y_ = .33 if base else .0; z.prism('prof', Polygon([(a, y_-.05), (b_, y_-.05), (b_, yb), (a, ya)]), -.03, .03, '#5a1a24')
        if base: z.box(W, a, b_, -1.0, .24, -.12, .12, '#c6c0b4', back=True, step=.8)
        for yy, hh in ((0, .1),)+(((-1.35, .08),) if base else ()):
            z.prism('trim', Polygon([(a, ya+yy-.05), (b_, yb+yy-.05), (b_, yb+yy+.04), (a, ya+yy+.04)]), .03, .045, '#e6e8e6'); n1 = int((b_-a)/.14); [z.prism('trim', Polygon([(a+(b_-a)*i/n1, ya+(yb-ya)*i/n1+yy-.05), (a+(b_-a)*(i+1)/n1, ya+(yb-ya)*(i+1)/n1+yy-.05), (a+(b_-a)*(i+.5)/n1, ya+(yb-ya)*(i+.5)/n1+yy-.11)]), .03, .042, '#e6e8e6') for i in range(n1)]
    [panel(a+.21, b_-.21, i not in (1, 6)) for i, (a, b_) in enumerate(zip(PS, PS[1:]))]; z.text('dark', '52', 15.11, 1.28, .26, .215, '#2b2a28', 'pt'); z.box('metal', 16.7, 16.94, .95, 1.4, .21, .33, '#2a2c2f'); z.prism('metal', ellipse(16.82, 1.4, .12, .1, 12), .21, .33, '#2a2c2f')
    e = Frame(k, z.W([(.25, 0, 0)])[0][:2], -f.n, Z); e.box('prof', .2, 6.6, -.2, 1.7, -.03, .03, '#6a1c2a', back=True); [e.box('metal', x-.05, x+.05, -.8, 1.75, -.05, .05, '#4a1a22', back=True) for x in (3.4, 6.6)]


def b50(k):
    """Красная 50: новый каркасный домик под светлой доской и оцинковкой, щипцом к улице, три окна, решётка на чердаке, тёмная дверь сбоку. На карте OSM здесь старый контур, номер -18.
    Решено по двум кадрам 2025 (46.292600,60.766580 на 260; 46.292150,60.766780 на 190) с остатком 0-3 px; на спутнике ещё не построен, задняя стена условная."""
    Z = ZB['b50']; f, Q, S = wall_frame(k, (-626.39, 705.89), 313.9, Z); L, D, W = 6.23, 5.88, 'boards'; WL, TR, RF = '#dcb27c', '#b98a55', '#b9c4cb'
    def win(g, x0, x1, y0, y1):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, 2, (), frame='#e9ebea', depth=.06, sill='#d5d8d8', reveal='#e9ebea', wallmat='trim', dark=5); [g.box('trim', *sorted((x, x+s*.07)), y0-.03, y1+.1, 0, .03, TR) for x, s in ((x0, -1), (x1, 1))]; return q
    E, R = 2.42, 4.4; gb = Polygon([(0, -.9), (L, -.9), (L, E), (L/2, R-.05), (0, E)]); a_ = box(L/2-.24, 2.95, L/2+.24, 3.72)
    q = [win(f, a, b_, .46, 1.65) for a, b_ in ((.58, 1.71), (2.49, 3.59), (4.37, 5.51))]; f.wall(W, gb, WL, q, step=.7); f.box('metal', L/2-.24, L/2+.24, 2.95, 3.72, 0, .04, '#8f9497'); [f.box('metal', L/2-.22, L/2+.22, 2.98+.09*i, 3.01+.09*i, .04, .055, '#c3c8ca') for i in range(8)]; f.box('trim', L/2-.05, L/2+.05, 1.75, 2.95, 0, .025, TR)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); d_ = box(4.05, -.38, 4.95, 1.62); r.wall(W, box(0, -.9, D, E), WL, [d_], step=.7); r.edges('trim', d_, -.06, 0, TR, inward=True); r.box('metal', 4.05, 4.95, -.38, 1.62, -.06, -.02, '#33271f'); r.box('trim', 2.75, 2.85, -.6, E, 0, .025, TR); l.wall(W, box(0, -.9, D, E), WL, [], step=.7); b.wall(W, gb, WL, [win(b, 2.5, 3.6, .46, 1.65)], step=.7); r.box('concrete', 3.95, 5.05, -.9, -.42, 0, .8, '#a7a298', back=True)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): [g.box('trim', *sorted((x, x+s*.1)), -.6, E, 0, .03, TR) for x, s in ((0, 1), (w, -1))]; g.box('concrete', 0, w, -1.2, -.6, -.02, .02, '#8d8a82', step=2)
    o = .45; sl = (4.47-2.15)/(L/2+o); P = lambda x, d: Q(x, d, 4.47-abs(x-L/2)*sl)
    for x in (-o, L+o): both(k, [P(x, o), P(L/2, o), P(L/2, -D-o), P(x, -D-o)], RF, 'prof', '#b08a5a')
    for z0 in (o-.02, -D-o-.02): [f.prism('metal', Polygon([(x, 4.47-abs(x-L/2)*sl-.12), (x, 4.47-abs(x-L/2)*sl+.03), (L/2, 4.5), (L/2, 4.35)]), z0, z0+.04, '#5d676c') for x in (-o, L+o)]
    ridge(k, P(L/2, o), P(L/2, -D-o), '#c5cfd4', .07); [g.box('boards', -.3+.75*i, -.22+.75*i, 2.2, 2.32, 0, o-.05, TR, back=True) for g in (r, l) for i in range(9)]


def owin(g, b, cs, fc, cw=.14, cols=2, top=.3, low=None, bd=None, head=None, dark=5, sill=True, vb=None):
    """Окно старого деревянного дома по наружному краю наличника b=(x0, x1, y0, y1): фрамуга, створки, низкая перекладина low, доска-сандрик head, bd: цвет досок, если забито; vb: лишние стойки."""
    x0, x1, y0, y1 = b; a, c, d, e = x0+cw, x1-cw, y0+cw*.8, y1-cw; w, h = c-a, e-d
    if bd:
        q = box(a, d, c, e); g.edges('trim', q, -.07, 0, cs, inward=True); n = max(4, int(round(h/.14))); [g.box('boards', a, c, d+h*i/n+.004, d+h*(i+1)/n-.004, -.07, -.03, bd) for i in range(n)]
    else:
        q = window(g, (a+c)/2, d, w, h, 0, cols, (top,) if top else (), frame=fc, depth=.08, sill=None, reveal=fc, wallmat='trim', dark=dark, bar=.05)
        if low: g.box('trim', a, c, d+h*low-.015, d+h*low+.015, -.08, -.03, fc)
        for v in vb or (): g.box('trim', a+w*v-.012, a+w*v+.012, e-h*(top or 1), e, -.08, -.03, fc)
    g.bevel('trim', box(x0, y0, x1, y1).difference(q), 0, .045, .012, cs)
    if head: g.box('trim', x0-.08, x1+.08, y1, y1+.09, 0, .11, head)
    if sill: g.box('trim', x0-.03, x1+.03, y0-.05, y0, 0, .08, cs)
    return q


def weather(g, w, y0, y1, seed, cols, holes=(), n=60, h=.145, z=.006):
    """Старая доска: отдельные тёсины другого тона поверх стены, мимо проёмов holes (многоугольники)."""
    r = np.random.default_rng(seed); H_ = shapely.union_all([q.buffer(.16, join_style=2) for q in holes]) if holes else Polygon()
    for i in range(n):
        y = y0+h*int(r.uniform(0, (y1-y0)/h)); l = r.uniform(3., 9.); x = r.uniform(-l*.6, w-l*.4); l += min(x, 0); x = max(x, 0.); b = box(x, y+.008, min(w, x+l), y+h-.008).difference(H_)
        for q in polys(b):
            if q.area > .02: g.face('boards', q, z, cols[int(r.integers(len(cols)))])


def logends(g, w, y0, y1, col, r=.11, both_=(1, 1)):
    """Выпуски сруба по углам стены: торцы брёвен столбиком."""
    n = int((y1-y0)/.27)
    for x, on in ((0, both_[0]), (w, both_[1])):
        if on: [g.box('logs', x-.13, x+.13, y0+(y1-y0)*i/n+.012, y0+(y1-y0)*(i+1)/n-.012, 0, .15 if i % 2 else .09, col) for i in range(n)]


def hip(k, Q, x0, x1, d0, d1, z, m, col, under='#4a4034', mat='slate', rc='#8f9294', cols=None):
    """Вальмовая крыша по краям свеса: x0..x1 вдоль улицы, d0 к улице, d1 во двор, z низ свеса, m уклон. Возвращает конёк (две точки u, d, z)."""
    w, dp = x1-x0, d0-d1; r = min(w, dp)/2; zr = z+m*r; A, B = ((x0+r, d0-r, zr), (x1-r, d0-r, zr)) if w > dp else ((x0+r, d0-r, zr), (x0+r, d1+r, zr)); c = [(x0, d0, z), (x1, d0, z), (x1, d1, z), (x0, d1, z)]; cc = cols or [col]*4
    F = [(c[0], c[1], B, A), (c[1], c[2], B), (c[2], c[3], A, B), (c[3], c[0], A)] if w > dp else [(c[0], c[1], A), (c[1], c[2], B, A), (c[2], c[3], B), (c[3], c[0], A, B)]
    for P, c_ in zip(F, cc): both(k, [Q(*p) for p in P], c_, mat, under)
    for a, b in ((c[0], A), (c[1], B if w > dp else A), (c[2], B), (c[3], A if w > dp else B), (A, B)): ridge(k, Q(*a), Q(*b), rc, .07)
    return A, B


def chim(k, Q, u, d, w, z0, z1, col='#8a6a52', skirt=None, cap=False, dp=None):
    """Кирпичная труба с оголовком: u, d центр, z0 чуть ниже ската."""
    p, t = Q(u, d, 0), Q(u+1, d, 0)-Q(u, d, 0); g = Frame(k, p[:2], t[:2], p[2]); h, e = w/2, (dp or w)/2; g.box('brickp', -h, h, z0, z1, -e, e, col, back=True); [g.box('brickp', -h-s, h+s, a, b, -e-s, e+s, col, back=True) for s, a, b in ((.05, z1-.36, z1-.28), (.08, z1-.16, z1-.04))]
    if skirt: g.box('zinc', -h-.05, h+.05, z0, z0+.75, -e-.05, e+.05, skirt, back=True)
    if cap: g.box('metal', -h*.6, h*.6, z1, z1+.22, -e*.6, e*.6, '#3a3836', back=True)


def gdorm(k, g, x0, x1, y0, ye, ya, back, wall, roof_, trim_, hole=None, fin=0, mat='boards'):
    """Чердачный домик-щипец на раме g (плоскость его лица): x0..x1, низ y0, край ската ye, конёк ya, уходит назад на back."""
    xm = (x0+x1)/2; P = Polygon([(x0, y0), (x1, y0), (x1, ye), (xm, ya), (x0, ye)]); h_ = Polygon(hole) if hole else None; g.wall(mat, P, wall, [h_] if h_ else [], step=.8)
    if h_: g.edges('trim', h_, -.3, .02, trim_, inward=True); g.face('dark', h_, -.3, '#14110f'); g.bevel('trim', h_.buffer(.12, join_style=2).difference(h_), 0, .05, .012, trim_)
    for s, xe in ((-1, x0), (1, x1)):
        e = xe+s*.22; ze = ye-(ya-ye)/(xm-x0)*.22; V = lambda x, y, z: g.W([(x, y, z)])[0]; both(k, [V(e, ze+.04, .22), V(xm, ya+.04, .22), V(xm, ya+.04, -back), V(e, ze+.04, -back)], roof_, 'slate', '#4a4034'); g.prism('trim', Polygon([(e, ze-.14), (e, ze+.03), (xm, ya+.03), (xm, ya-.14)]), .17, .22, trim_)
        t = g.n if s < 0 else -g.n; w_ = Frame(k, g.W([(xe, 0, -back if s < 0 else 0)])[0][:2], t, g.base); w_.wall(mat, box(0, y0, back, ye), wall, [], step=1)
    if fin: g.lathe('trim', [(.05, 0), (.06, .12), (.16, .16), (.05, .22), (.12, .3), (.04, .36), (.03, fin*.7), (.005, fin)], xm, .1, trim_, 8, y=ya)


def b48(k):
    """Красная 48: брошенный двухэтажный сруб с тёсаным мезонинчиком и шпилем над уличным карнизом, дощатым цоколем и двухэтажными дощатыми сенями справа, отступившими от улицы. Окна частью без рам, частью забиты.
    Решено по двум точкам 2020-12 (46.291965,60.766838 на 245 и 212; следующая к северо-западу на 205) с остатком 0-4 px и спутнику z=21; состояние окон, забор и дуб по 46.291650,60.767000 и 46.292150,60.766780 (2025-08). Задняя стена, двор и второй чердачный домик видны только сверху, окна там по шагу."""
    Z = ZB['b48']; f, Q, S = wall_frame(k, (-637.02, 723.92), 314.34, Z); L, D, E = 10.6, 18.4, 6.62; W, WS, GR, WH, RD = '#5f574b', '#6e5640', '#8c8678', '#c9c7bf', '#8b5a30'
    def plinth(g, w, x0=0): g.box('boardsv', x0, w, -1.5, -.06, -.02, .1, '#6d6a62', step=1.5); g.box('boards', x0-.05, w+.05, -.06, .02, 0, .16, '#8d897f', step=2)
    O4 = dict(cols=4, top=.36, low=.2)
    q = [owin(f, (.84, 1.9, 3.58, 5.6), GR, '#8d8a80', top=.34, low=.2, vb=(.25, .75)), owin(f, (2.5, 3.58, 3.56, 5.6), GR, '#8d8a80', top=.34, vb=(.33,), low=.2, dark=0), owin(f, (4.42, 6.16, 3.56, 5.62), GR, '#8d8a80', **O4), owin(f, (7.03, 8.13, 3.55, 5.59), WH, WH, bd='#7a5b40'), owin(f, (8.64, 9.74, 3.57, 5.59), WH, WH, bd='#8a6440'),
         owin(f, (.78, 1.86, .09, 1.82), WH, WH), owin(f, (2.48, 3.57, .11, 1.81), WH, WH), owin(f, (4.41, 6.17, .07, 1.79), WH, WH, bd='#c39a68', head='#a9a498'), owin(f, (7.01, 8.13, .07, 1.79), WH, WH, head='#a9a498', dark=2), owin(f, (8.64, 9.72, .06, 1.79), WH, WH, head='#a9a498', top=.5, vb=(.25, .75), dark=2)]
    f.wall('logs', box(0, 0, L, E), W, q, step=.7); logends(f, L, 0, 6.3, W); f.box('logs', 4.05, 4.23, 0, 6.2, 0, .12, W); plinth(f, L+.1, -.1); f.box('sign', 9.78, 10.33, 1.56, 1.98, .02, .05, '#e4e6e6'); f.text('sign', '48', 10.05, 1.64, .27, .055, '#2b3560'); f.prism('sign', ellipse(10.42, .8, .09, .09, 10), .16, .18, '#c9c6bc')
    # длинный бок к пустырю, x от заднего угла
    l = S(0, -D, 'l'); q = [owin(l, (15.75, 17.58, 3.64, 5.73), '#a08e70', '#8d7f66', **O4), owin(l, (13.43, 14.6, 3.64, 5.72), '#a08e70', '#8d7f66', low=.2), owin(l, (15.71, 17.55, .13, 1.98), '#8f8674', '#8f8674', bd='#7a4a32', head='#a9a498'), owin(l, (13.44, 14.55, .17, 1.97), WH, WH)]
    for i, x in enumerate((9.25, 7.2, 5.1, 3.2, 1.2)): q += [owin(l, (x, x+1.17, 3.75, 5.75), WH, WH, bd='#b98a4e' if i in (1, 3, 4) else None), owin(l, (x, x+1.17, -.05, 1.95), WH, WH, bd='#b98a4e' if i == 2 else None)]
    l.wall('logs', box(0, 0, D, E), WS, q, step=.7); logends(l, D, 0, 6.3, WS); l.box('logs', 11.6, 11.8, 0, 6.2, 0, .12, WS); plinth(l, D)
    # правый бок и зад
    r = S(L, 0, 'r'); q = [owin(r, (x, x+1.1, y, y+1.9), GR, GR) for x in (9.6, 12.4, 15.4) for y in (.05, 3.7)]; r.wall('logs', box(0, 0, D, E), W, q, step=.75); logends(r, D, 0, 6.3, W); plinth(r, D); b = S(L, -D, 'b'); q = [owin(b, (x, x+1.1, 3.7, 5.6), GR, GR) for x in (1.2, 4.6, 8.0)]; b.wall('logs', box(0, 0, L, E), W, q, step=.75); logends(b, L, 0, 6.3, W); plinth(b, L)
    # крыша
    o, ze, m = .65, 6.72, .57; hip(k, Q, -o, L+o, o, -D-o, ze, m, '#8b8984', '#3f362c', cols=('#8f8d88', '#7f7e7a', '#8b8984', '#8f8d88'))
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): g.box('boards', 0, w, ze-.2, ze-.02, -.06, 0, '#4a4136', step=2)
    for g, w in ((f, L), (l, D), (r, D), (b, L)): g.quad('boards', (0, 6.2, .02), (w, 6.2, .02), (w+o, ze-.06, o-.03), (-o, ze-.06, o-.03), '#463b30')
    g = f.sub(dz=-.1); gdorm(k, g, 3.5, 6.75, 6.95, 7.85, 8.5, 2.6, '#544a3e', '#8b8984', '#4a4238', hole=[(4.32, 7.46), (5.93, 7.46), (5.12, 7.98)], fin=1.1)
    g = S(L, -12.0, 'r').sub(dz=-.1); gdorm(k, g, -1.6, 1.6, 6.95, 7.75, 8.45, 2.6, '#544a3e', '#85837e', '#4a4238', hole=[(-.7, 7.4), (.7, 7.4), (0, 7.9)])
    for u, d, w, z1, h_ in ((7.1, -3.6, .62, 10.4, .75), (4.9, -9.2, .8, 12.1, .8), (3.9, -15.4, .55, 11.2, .55), (7.6, -13.4, .55, 10.9, .55), (2.9, -11.1, .5, 10.4, .5)): chim(k, Q, u, d, w, 6.8+m*(5.9-abs(u-5.3))-.4 if d > -13 else 8.0, z1, '#75665a', dp=h_)
    h = Frame(k, Q(4.6, -6.5, 0)[:2], f.t, Z); [h.tube('iron', [(x, 9.4, 0), (x, y, 0)], .025, '#3b3a38', 5) for x, y in ((0, 12.4), (1.0, 12.2), (-1.4, 12.6))]; [h.tube('iron', [(-.5, 11.8+.22*i, 0), (.5, 11.8+.22*i, .1)], .01, '#3b3a38', 4) for i in range(3)]; dish(k, Q(1.4, -9.5, 0)[:2], l.n, Z+9.0, .35)
    # сени справа: два этажа, тёс
    X1, F0, F1, E2, WB = 14.5, -1.7, -8.0, 5.9, '#5a564d'; w = X1-L; g = S(L, F0, 'f'); d_ = box(2.14, -.95, 3.3, 1.2); q = [owin(g, (.68, 1.4, 3.2, 5.05), '#575248', '#6a665c', top=.33, low=.2), owin(g, (2.95, 3.7, 3.2, 5.08), '#575248', '#6a665c', top=.33, low=.2)]; g.wall('boards', box(0, -1.0, w, E2), WB, q+[d_], step=.75); g.edges('trim', d_, -.1, .03, '#a9a69c', inward=True); [g.box('boards', 2.14, 3.3, -.95+.18*i, -.95+.18*i+.17, -.1, -.05, '#a5602c') for i in range(12)]; g.box('sign', 3.62, 3.8, .52, .78, .02, .04, '#c9a01c')
    h = S(X1, F0, 'r'); w2 = F0-F1; h.wall('boards', box(0, -1.0, w2, E2), WB, [owin(h, (x, x+.95, 3.2, 5.05), '#575248', '#6a665c') for x in (1.0, 4.2)], step=.75); g = S(X1, F1, 'b'); g.wall('boards', box(0, -1.0, w, E2), WB, [], step=.75); [S(X1, F0, a).box('boards', *c_, -1.0, E2, 0, .03, '#4c483f') for a, c_ in (('r', (0, .16)),)]
    h.box('boardsv', 4.5, 5.9, -1.0, 1.35, 0, 1.0, '#9a5c34', back=True); both(k, [Q(X1, F0-4.3, 1.75), Q(X1, F0-6.1, 1.75), Q(X1+1.25, F0-6.1, 1.38), Q(X1+1.25, F0-4.3, 1.38)], '#8b8984', 'slate', '#5a4a3a')
    o2, zw, mw = .65, 5.95, .48; d0, d1, xe = F0+o2, F1-o2, X1+o2; r_ = (d0-d1)/2; zr = zw+mw*r_; dm = (d0+d1)/2; ui = 8.6; C = '#8b8984'; T = lambda *P: both(k, [Q(*p) for p in P], C, 'slate', '#3f362c')
    T((ui, d0, zw), (xe, d0, zw), (xe-r_, dm, zr), (ui, dm, zr)); T((xe, d0, zw), (xe, d1, zw), (xe-r_, dm, zr)); T((xe, d1, zw), (ui, d1, zw), (ui, dm, zr), (xe-r_, dm, zr)); [ridge(k, Q(*a), Q(*c_), '#8f9294', .06) for a, c_ in (((xe, d0, zw), (xe-r_, dm, zr)), ((xe, d1, zw), (xe-r_, dm, zr)), ((xe-r_, dm, zr), (ui, dm, zr)))]
    for g, a, w in ((S(L, d0, 'f'), .0, xe-L), (S(xe, d0, 'r'), 0, d0-d1), (S(xe, d1, 'b'), 0, xe-L)): g.box('boards', a, w, zw-.18, zw-.02, -.05, 0, '#4a4136', step=2)
    # навес над задним входом
    g = S(9.6, -D, 'b'); g.box('boards', 0, 4.8, -1.0, 1.9, 0, 2.2, '#5f5a50', back=True); both(k, [Q(9.8, -D, 3.0), Q(4.6, -D, 3.0), Q(4.6, -D-2.6, 2.1), Q(9.8, -D-2.6, 2.1)], '#6e5a4c', 'slate', '#4a4034')


def b35(k):
    """Красная 35: длинный одноэтажный обшитый дом, охристая доска с посеревшим низом, серые лопатки, высокий выкружной карниз в облезлой голубой краске, семь окон в серых и бурых наличниках, пологая шиферная вальма.
    Решено по двум точкам 2020-12 (46.291965,60.766838 на 48 и 318; следующая к северо-западу) с остатком 0-4 px и спутнику z=21, сверено с 46.291900,60.766890 (2025-08). Задняя стена и левый бок не видны: окна там по шагу."""
    Z = ZB['b35']; f, Q, S = wall_frame(k, (-632.19, 748.88), 134.69, Z); L, D, E = 14.2, 11.6, 3.12; OC, GY, PL = '#7a5a34', '#6f6a5d', '#6d665a'
    def skin(g, w, q, col=OC): g.wall('boards', box(0, .55, w, E), col, q, step=.7); g.wall('boards', box(0, -.7, w, .55), GY, q, step=.7); weather(g, w, .55, E-.1, int(w*10), ('#815f37', '#735430', '#746046', '#866338', '#6c4f30'), q, int(w*5)); weather(g, w, -.3, .55, int(w*7), ('#756f62', '#68635a', '#6e604a'), q, int(w*2))
    def pil(g, x0, x1):                                                                                  # лопатка из косых дощечек
        n = 22
        for i in range(n): y0, y1 = -.35+3.4*i/n, -.35+3.4*(i+1)/n-.012; g.prism('boards', Polygon([(x0, y0), (x1, y0+.05), (x1, y1+.05), (x0, y1)]), 0, .07, PL)
    GW, BR = '#a7a59d', '#5b5046'
    q = [owin(f, b, GW, '#c7c6be', cols=2, top=.3, low=.2) for b in ((.9, 1.88, .74, 2.53), (2.66, 3.68, .69, 2.5))]+[owin(f, b, GW, '#e9ebea', cols=1, top=.32, cw=.12, dark=0) for b in ((4.49, 5.57, .64, 2.48), (6.37, 7.43, .62, 2.48))]+[owin(f, (8.25, 9.31, .63, 2.49), BR, '#7a3f2c', top=.33, low=.2, dark=2)]+[owin(f, b, BR, '#dcdcd6', cols=1, top=.32) for b in ((10.13, 11.21, .67, 2.51), (12.05, 13.16, .73, 2.57))]
    skin(f, L, q); [pil(f, a, b) for a, b in ((0, .53), (3.91, 4.24), (13.68, L))]; f.box('sign', .04, .44, 2.06, 2.46, .07, .1, '#e6e8e8'); f.text('sign', '35', .24, 2.15, .24, .105, '#2b3560')
    r = S(L, 0, 'r'); q = [owin(r, (3.95, 5.02, .99, 2.76), BR, '#e4e5e1', top=.3), owin(r, (6.25, 7.35, 1.07, 2.85), BR, '#e4e5e1', top=.3), owin(r, (8.6, 9.65, 1.15, 2.88), GW, '#e4e5e1', top=.3, low=.3)]; skin(r, D, q); [pil(r, a, b) for a, b in ((0, .5), (5.42, 5.75), (D-.4, D))]; r.box('boards', 3.5, 3.72, -.2, 2.5, 0, .06, '#6a675f'); r.prism('sign', ellipse(1.72, 2.03, .09, .13, 12), 0, .08, '#cfd0ca')
    b = S(L, -D, 'b'); skin(b, L, [owin(b, (x, x+1.05, .7, 2.5), BR, '#c7c6be') for x in (1.6, 5.2, 10.6)]); pil(b, 0, .4); pil(b, L-.4, L); l = S(0, -D, 'l'); skin(l, D, [owin(l, (x, x+1.05, .7, 2.5), BR, '#c7c6be') for x in (2.2, 5.4, 8.6)]); pil(l, 0, .4); pil(l, D-.45, D)
    # карниз: зубчики, выкружка, свес
    o, ze = .72, 3.82; cv = [(.05, 3.12), (.1, 3.35), (.24, 3.56), (.45, 3.7), (o-.05, 3.76)]
    for g, w, c in ((f, L, ('#918f82', '#87908a', '#7f8f8e', '#6b7f82')), (r, D, ('#8a8c84', '#5f8088', '#557a86', '#4c6b76')), (b, L, ('#918f82',)*4), (l, D, ('#8a8c84', '#6b858a', '#617f87', '#566f78'))):
        for (z0, y0), (z1, y1), c_ in zip(cv, cv[1:], c): g.quad('boards', (-z0, y0, z0), (w+z0, y0, z0), (w+z1, y1, z1), (-z1, y1, z1), c_)
        g.box('boards', -.06, w+.06, 3.04, 3.13, 0, .09, '#7d786c', step=2); n = int(w/.22); [g.box('boards', w*i/n, w*i/n+.1, 2.96, 3.04, 0, .06, '#7d786c') for i in range(n)]
    A_, B_ = hip(k, Q, -o, L+o, o, -D-o, ze, .39, '#8f8c84', '#4a4034', cols=('#969287', '#8f8c84', '#7f7d78', '#8a8880'), rc='#7a4a3c')
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): g.box('boards', 0, w, ze-.1, ze-.01, -.05, 0, '#4a4034', step=2)
    chim(k, Q, 3.6, -4.4, .5, 5.2, 7.4, '#8b7b66', skirt='#5f4038', dp=.5); chim(k, Q, 10.3, -4.4, .6, 5.2, 7.05, '#7d6248', skirt='#9c3a2c', dp=.55, cap=True); chim(k, Q, 8.6, -6.6, .5, 5.8, 7.4, '#7d6248', cap=True); chim(k, Q, 2.9, -9.6, .5, 4.4, 6.6, '#7d6248')
    h = Frame(k, Q(9.4, -5.9, 0)[:2], f.t, Z)
    for x, y, a in ((0, 9.2, .9), (-3.5, 8.0, .55), (.9, 7.9, .5)): h.tube('iron', [(x, 5.9, 0), (x, y, 0)], .022, '#3b3a38', 5); [h.tube('iron', [(x-a, y-.05-.25*i, 0), (x+a, y-.1-.25*i, .1)], .01, '#3b3a38', 4) for i in range(2)]
    g = S(L+o-.3, .62, 'f'); g.tube('zinc', [(0, 3.8, 0), (0, 3.45, 0), (.1, 3.3, .25)], .07, '#6a4a40', 8)
    # крыша к северо-востоку: лежачее окно без стекла, задняя пристройка под шифером
    both(k, [Q(6.3, -8.9, 5.35), Q(7.2, -8.9, 5.35), Q(7.2, -11.6, 4.3), Q(6.3, -11.6, 4.3)], '#6a4c40', 'metal', '#4a4034'); X0, X1, Y1 = .5, 6.4, -15.6; g = S(X0, Y1, 'l'); g.wall('boards', Polygon([(0, -.7), (-D-Y1, -.7), (-D-Y1, 3.2), (0, 2.4)]), GY, [], step=.8); g = S(X1, -D, 'r'); g.wall('boards', Polygon([(0, -.7), (-D-Y1, -.7), (-D-Y1, 2.4), (0, 3.2)]), GY, [], step=.8); g = S(X1, Y1, 'b'); g.wall('boards', box(0, -.7, X1-X0, 2.4), GY, [box(2.2, -.6, 3.1, 1.4)], step=.8); g.face('boardsv', box(2.2, -.6, 3.1, 1.4), -.06, '#5f4c3a'); both(k, [Q(X0-.3, -D+.3, 3.4), Q(X1+.3, -D+.3, 3.4), Q(X1+.3, Y1-.4, 2.42), Q(X0-.3, Y1-.4, 2.42)], '#85837c', 'slate', '#4a4034')


def b37(k):
    """Красная 37: дом в глубине участка, бордовая доска, жёлтый щипец с бурым окошком, белёный цоколь, белые наличники, голубая железная крыша; справа низкая прирубка под пологим скатом, сзади двухэтажная часть в светлом сайдинге.
    Решено по двум точкам 2020-12 (46.291965,60.766838 на 48; следующая к юго-востоку на 3 и 61) с остатком 0-1 px и спутнику z=21. Летом закрыт берёзами, со двора виден только сверху: окна сзади по шагу."""
    Z = ZB['b37']; f, Q, S = wall_frame(k, (-602.86, 739.5), 135.67, Z); L, D, W = 7.95, 14.3, 'boards'; RD, YL, WH, SD, RF, RS = '#6e2f24', '#a8932c', '#dedcd4', '#cdc4ba', '#93a8b6', '#6b5a4c'
    wn = lambda g, b, c=1, **a: owin(g, b, WH, '#e6e6e0', cols=c, cw=.15, **{'top': .36, **a}); m = .69; rz = lambda u: 7.0-abs(u-3.9)*m if u < 3.9 else 7.0-(u-3.9)*(2.8/4.6)
    def low(g, w, x0=0): g.box('plaster', x0, w, -.9, .68, -.1, .05, '#b9b4a6', step=2); g.box('boards', x0, w, .66, .76, 0, .07, '#4c2119', step=2)
    q = [wn(f, (1.2, 2.38, 1.6, 3.34), low=.35), wn(f, (3.43, 4.59, 1.65, 3.39)), wn(f, (5.55, 6.69, 1.64, 3.4), low=.35), wn(f, (8.78, 9.98, 1.67, 3.12), 3, top=None)]
    f.wall(W, box(0, .7, 11.14, 3.95), RD, q[:4], step=.7) if False else f.wall(W, Polygon([(0, .7), (11.14, .7), (11.14, 3.7), (8.4, 4.1), (L, 4.1), (0, 4.1)]), RD, q, step=.7); low(f, 11.14); f.box('boards', 7.93, 8.0, .7, 4.0, 0, .02, '#54231a')
    g_ = owin(f, (3.35, 4.43, 4.72, 5.87), '#5a3022', '#5a3022', top=None, cols=2); f.wall(W, Polygon([(-.05, 4.1), (L+.3, 4.1), (3.9, 6.9)]).buffer(0), YL, [g_], step=.6); f.quad('boards', (-.45, 3.88, .36), (8.4, 3.98, .36), (8.2, 4.24, .02), (-.05, 4.24, .02), '#5b3a30'); f.box('boards', -.45, 8.4, 3.82, 3.94, .3, .37, '#54231a'); f.quad('boards', (8.4, 3.82, .3), (-.45, 3.82, .3), (-.45, 3.86, 0), (8.4, 3.86, 0), '#4a2a20')
    f.box('sign', 7.6, 7.78, 1.93, 2.18, 0, .03, '#e8e8e4'); dish(k, Q(2.6, .05, 0)[:2], f.n, Z+3.43, .29)
    l = S(0, -D, 'l'); q = [wn(l, (D-8.1, D-6.95, 1.94, 3.33), 1)]; l.wall(W, box(D-10, .7, D, 4.15), RD, q, step=.75); q = [wn(l, (D-13.1, D-11.7, 2.15, 3.6), 2)]; l.wall('siding', box(0, .7, D-10, 4.15), SD, q, step=1); low(l, D)
    r = S(L, 0, 'r'); r.wall(W, box(8.6, .7, D, 4.15), RD, [wn(r, (11.0, 12.1, 1.9, 3.4), 2)], step=.75); low(r, D, 8.6)
    # крыша дома
    P = lambda u, d, z=None: Q(u, d, rz(u) if z is None else z); d0, d1 = .5, -14.9; tin(k, [P(-.5, d0), P(3.9, d0), P(3.9, d1), P(-.5, d1)], RF, RS, .6); tin(k, [P(3.9, d0), P(8.5, d0), P(8.5, d1), P(3.9, d1)], '#8ea3b2', RS, .6); ridge(k, P(3.9, d0), P(3.9, d1), '#a9bac5', .07)
    for a, b in ((-.5, 3.9), (8.5, 3.9)): f.prism('trim', Polygon([(a, rz(a)-.17), (a, rz(a)+.03), (b, rz(b)+.03), (b, rz(b)-.17)]), d0-.04, d0+.02, '#c9cbc8')
    # прирубка справа: скат от стены дома
    lz = lambda u: 4.22-(u-8.4)*.145; T = lambda *p: tin(k, [Q(u, d, lz(u)) for u, d in p], '#7d95a8', RS, .6); T((8.0, .4), (11.6, .4), (11.6, -3.0), (8.0, -3.0)); T((8.0, -3.0), (13.0, -3.0), (13.0, -7.6), (8.0, -7.6)); T((8.0, -7.6), (10.8, -7.6), (10.8, -9.2), (8.0, -9.2))
    h = lambda g, w, za, zb, q=(), x0=0: (g.wall(W, Polygon([(x0, .7), (w, .7), (w, zb), (x0, za)]), RD, list(q), step=.75), low(g, w, x0)); h(S(11.14, 0, 'r'), 3.25, lz(11.14), lz(11.14)); g = S(11.14, -3.25, 'f'); h(g, 1.4, lz(11.14), lz(12.54), [wn(g, (.3, 1.28, 2.15, 3.35), 2, top=.5)]); g = S(12.54, -3.25, 'r'); h(g, 4.0, lz(12.54), lz(12.54), [wn(g, (1.4, 2.5, 1.9, 3.2), 2)]); h(S(12.54, -7.25, 'b'), 2.2, lz(12.54), lz(10.34)); g = S(10.34, -7.25, 'r'); d_ = box(.3, .7, 1.2, 2.7); h(g, 1.45, lz(10.34), lz(10.34), [d_]); g.face('boardsv', d_, -.05, '#4d3428'); h(S(10.34, -8.7, 'b'), 2.4, lz(10.34), lz(7.94)); g.box('concrete', .1, 1.4, -.8, .6, 0, 1.0, '#9a968c')
    # двухэтажная часть сзади, щипцы на бока
    U0, U1, A0, A1, ze, zr = -.65, 7.65, -14.45, -20.6, 7.05, 9.4; w, dm = A0-A1, (A0+A1)/2; gb = Polygon([(0, .7), (w, .7), (w, ze), (w/2, zr-.1), (0, ze)])
    f2 = S(U0, A0, 'f'); f2.wall('siding', box(0, 3.4, U1-U0, ze), SD, [], step=1); l2 = S(U0, A1, 'l'); q = [wn(l2, (x-A1, x-A1+1.2, y, y+1.4), 2) for x, y in ((-20.0, 2.45), (-20.0, 5.6), (-17.0, 2.45), (-17.0, 5.6))]; l2.wall('siding', gb, SD, q, step=1); low(l2, w); r2 = S(U1, A0, 'r'); r2.wall('siding', gb, SD, [wn(r2, (x, x+1.35, y, y+1.4), 2) for x in (1.3, 4.3) for y in (2.2, 5.4)], step=1); low(r2, w); b2 = S(U1, A1, 'b'); b2.wall('siding', box(0, .7, U1-U0, ze), SD, [wn(b2, (x, x+1.35, y, y+1.4), 2) for x in (1.2, 5.2) for y in (2.2, 5.4)], step=1); low(b2, U1-U0)
    x0, x1, o = U0-.4, U1+.4, .45; s_ = (zr-ze)/(w/2); e = ze-s_*o
    for d_ in (A0+o, A1-o): tin(k, [Q(x0, d_, e), Q(x1, d_, e), Q(x1, dm, zr), Q(x0, dm, zr)], RF, RS, .6)
    ridge(k, Q(x0, dm, zr), Q(x1, dm, zr), '#a9bac5', .07)
    for g, xx in ((l2, .4), (r2, .4)): [g.prism('trim', Polygon([(a, e-.15), (a, e+.03), (w/2, zr+.03), (w/2, zr-.15)]), xx-.04, xx+.02, '#c9cbc8') for a in (-o, w+o)]
    for u, d, z1 in ((4.2, -5.2, 8.0), (4.6, -11.6, 8.1)): chim(k, Q, u, d, .5, 6.2, z1, '#8b7464')


def b33(k):
    """Красная 33 (угол Кирова): длинный одноэтажный тёмный сруб, одиннадцать окон на Красную, все в разных рамах, шиферная вальма с цинковым коньком, трубы в цинковых фартуках, лежачее чердачное окно на торце.
    Решено по 46.291200,60.767220 на 15 и 70 (2025-08) и двум кадрам 2020-12 с точки в двух шагах к северо-западу от 46.291965,60.766838, остаток 0-2 px, спутник z=21. Стена к Кирова видна краем за берёзами, двор только сверху: окна там по шагу."""
    Z = ZB['b33']; f, Q, S = wall_frame(k, (-669.52, 783.47), 134.41, Z); L, D, E = 25.0, 9.9, 3.62; W, GR, WH, OR = '#5d5447', '#8f897b', '#d9d8d1', '#8a5a30'
    def wall(g, w, q):
        g.wall('logs', box(0, -.6, w, 3.2), W, q, step=.7); g.wall('boardsv', box(0, 3.2, w, E), '#4a4238', [], step=1); logends(g, w, -.35, 3.15, W); g.box('concrete', 0, w, -1.3, -.55, -.05, .03, '#6d685e', step=2)
    q = [owin(f, (1.11, 2.17, .54, 2.51), WH, WH, top=.33), owin(f, (3.18, 4.2, .52, 2.49), WH, WH, top=.33), owin(f, (5.0, 6.07, .52, 2.58), GR, GR, top=.33, low=.3, vb=(.5,)), owin(f, (7.05, 8.1, .48, 2.55), GR, GR, top=.33, low=.3, vb=(.5,)), owin(f, (9.12, 10.15, .5, 2.57), WH, WH, top=.33), owin(f, (11.07, 12.16, .5, 2.57), WH, WH, top=.33, head='#8f897b', cols=2),
         owin(f, (13.1, 14.18, .52, 2.55), WH, WH, cols=1, top=.32, dark=0), owin(f, (15.17, 16.26, .52, 2.6), WH, WH, cols=1, top=.32, dark=0), owin(f, (17.33, 18.37, .55, 2.61), GR, WH, top=.32), owin(f, (19.31, 20.45, .58, 2.65), GR, WH, top=.32), owin(f, (21.42, 23.59, .55, 2.58), WH, WH, cols=4, top=None, cw=.1)]
    wall(f, L, q); [f.box('logs', x-.13, x+.13, -.35, 3.15, 0, .13, W) for x in (4.6, 12.5, 20.87)]; f.box('sign', .29, .64, 1.76, 2.15, .16, .18, '#e4e6e6'); f.text('sign', '33', .465, 1.85, .22, .185, '#2b3560'); f.box('sign', .36, 1.0, 1.44, 1.62, .1, .12, '#b8a66a')
    r = S(L, 0, 'r'); q = [owin(r, (.61, 1.61, .65, 2.73), OR, OR, bd='#5c4a38'), owin(r, (5.11, 6.27, .75, 2.85), OR, OR, bd='#5c4a38'), owin(r, (6.99, 8.17, .9, 2.78), WH, WH, cols=1, top=.3, low=.33)]; wall(r, D, q); r.box('logs', 4.7, 4.95, -.35, 3.15, 0, .13, W); r.tube('zinc', [(6.8, .3, .08), (6.8, 2.9, .08)], .03, '#8d9091', 6)
    l = S(0, -D, 'l'); wall(l, D, [owin(l, (x, x+1.05, .54, 2.51), WH, WH, top=.33) for x in (1.4, 4.4, 7.6)]); b = S(L, -D, 'b'); wall(b, L, [owin(b, (x, x+1.05, .54, 2.51), GR, GR, top=.33) for x in (1.2, 8.4, 9.9, 15.8, 17.6)])
    # крыша
    o, ze, m = .55, 3.76, .485; hip(k, Q, -o, L+o, o, -D-o, ze, m, '#7d7a72', '#3d352b', rc='#aab4b9', cols=('#837d73', '#8b8a85', '#6f6c66', '#7d7a72'))
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): g.box('boards', 0, w, ze-.12, ze-.02, -.05, 0, '#3d352b', step=2)
    for u, d, w, z1 in ((6.3, -7.0, .5, 7.2), (16.9, -4.2, .55, 7.45), (17.75, -4.2, .6, 7.8), (18.0, -7.2, .5, 7.1), (21.6, -5.3, .6, 6.95)): chim(k, Q, u, d, w, 5.0 if z1 < 7.3 else 5.7, z1, '#77695a', skirt='#a7b4bb')
    f_ = Frame(k, Q(9.1, -4.6, 0)[:2], f.t, Z); f_.tube('zinc', [(0, 6.1, 0), (0, 7.1, 0)], .1, '#4a4c4d', 8); h = Frame(k, Q(12.2, -4.95, 0)[:2], f.t, Z); [h.tube('iron', [(x, 6.3, 0), (x, y, 0)], .022, '#3b3a38', 5) for x, y in ((0, 8.0), (3.2, 8.4))]
    # лежачее окно на торцевом скате и слуховое к двору
    g = S(L-.75, 0, 'r'); V = lambda x, y, z: g.W([(x, y, z)])[0]; g.box('dark', 4.3, 5.6, 4.3, 4.85, -.6, -.55, '#15110e'); g.bevel('trim', box(4.2, 4.2, 5.7, 4.95).difference(box(4.32, 4.32, 5.58, 4.83)), -.1, 0, .012, '#7a5638'); both(k, [V(4.1, 4.98, .15), V(5.8, 4.98, .15), V(5.8, 5.2, -1.9), V(4.1, 5.2, -1.9)], '#9aa7ad', 'metal', '#3d352b')
    for x, n1 in ((4.2, -1), (5.7, 1)): P_ = [V(x, 4.2, 0), V(x, 4.96, 0), V(x, 5.2, -1.9)]; [k.add('zinc', np.array(p_), [np.append(g.t*s, 0)]*3, [(0, 0), (1, 0), (1, 1)], [[0, 1, 2]], hexc('#97a5ac')) for p_, s in ((P_, 1), (P_[::-1], -1))]
    g = S(17.75, -9.6, 'b').sub(dz=-.1); gdorm(k, g, 0, 1.3, 3.9, 4.75, 5.3, 2.4, '#544a3e', '#7d7a72', '#5d5447', hole=[(.4, 4.3), (.9, 4.3), (.9, 4.75), (.4, 4.75)])
    # три крыльца со двора
    for u0, u1, dd in ((1.2, 5.6, 2.7), (10.3, 13.3, 2.4), (17.1, 21.0, 3.4)):
        g = S(u1, -D-dd, 'b'); w = u1-u0; d_ = box(w*.5-.45, -.5, w*.5+.45, 1.5); g.wall('boards', Polygon([(0, -1.2), (w, -1.2), (w, 2.5), (w/2, 3.6), (0, 2.5)]), '#6a6253', [d_], step=.8); g.face('boardsv', d_, -.05, '#5a4636')
        for x, a in ((u0, 'l'), (u1, 'r')): h = S(x, -D-dd if a == 'l' else -D, a); h.wall('boards', box(0, -1.2, dd, 2.5), '#6a6253', [], step=1)
        for xe in (u0-.35, u1+.35): both(k, [Q(xe, -D-dd-.35, 2.3), Q((u0+u1)/2, -D-dd-.35, 3.75), Q((u0+u1)/2, -D+1.2, 3.75), Q(xe, -D+.35, 2.3)], '#77746c', 'slate', '#3d352b')
        ridge(k, Q((u0+u1)/2, -D-dd-.35, 3.75), Q((u0+u1)/2, -D+.6, 3.75), '#aab4b9', .06)


def b46(k):
    """Красная 46 (Кирова 26): двухэтажный восьмиквартирный дом под серо-зелёной доской, охристые наличники, часть окон пластиковые с заложенным остатком проёма, шиферная вальма, чердачный домик к Красной, семь труб.
    Решено по 46.291200,60.767220 на 225, 46.291000,60.767300 на 190 и 46.290650,60.767170 на 130 (2025-08) с остатком 0-5 px и спутнику z=21; левый бок по 46.291965,60.766838 (2020-12), задняя стена только сверху, окна там по шагу."""
    Z = ZB['b46']; f, Q, S = wall_frame(k, (-674.66, 759.29), 314.98, Z); L, D, E = 12.6, 21.3, 5.25; W, BL, OC, WH, WD = 'boards', '#8b8b80', '#a07f4c', '#d9dad5', '#6d4433'
    def wall(g, w, q, sd): g.wall(W, box(0, -.35, w, E+.05), BL, q, step=.7); weather(g, w, .0, E-.1, sd, ('#959589', '#807f75', '#8d8a7c'), q, int(w*4)); g.box('boards', 0, w, -.35, -.05, 0, .03, '#5f6863', step=2); g.box('concrete', 0, w, -1.3, -.35, -.05, .0, '#6f6b62', step=2); [g.box('boards', *sorted((x, x+s*.12)), -.3, E, 0, .035, '#7f8a85') for x, s in ((0, 1), (w, -1))]
    two = lambda g, b, cs=OC: owin(g, b, cs, cs, cols=4, top=.36, cw=.13); one = lambda g, b, cs=OC: owin(g, b, cs, cs, cols=2, top=.36, cw=.13)
    def plast(g, b, win, cols=2, cs=None):                                                                                                              # пластик в старом проёме, остаток забит доской
        x0, x1, y0, y1 = b; a, c, d, e = win; g.bevel('trim', box(x0, y0, x1, y1).difference(box(x0+.1, y0+.1, x1-.1, y1-.1)), 0, .04, .012, cs or WD); r = box(x0+.1, y0+.1, x1-.1, y1-.1).difference(box(a, d, c, e)); n = max(2, int((y1-y0)/.14))
        for i in range(n): [g.prism('boards', p, -.02, .02, '#6e5642' if i % 3 else '#5f4a3a') for p in polys(r.intersection(box(x0, y0+(y1-y0)*i/n+.004, x1, y0+(y1-y0)*(i+1)/n-.004)))]
        w_ = window(g, (a+c)/2, d, c-a, e-d, 0, cols, (), frame='#eceeec', depth=.07, sill='#d9dcdc', reveal='#eceeec', wallmat='trim'); return w_
    q = [two(f, (1.02, 3.3, 3.29, 4.95)), one(f, (4.36, 5.56, 3.24, 4.92)), one(f, (6.68, 7.89, 3.2, 4.92)), two(f, (9.01, 11.34, 3.16, 4.89)), plast(f, (.95, 3.27, .57, 2.24), (1.11, 2.73, .81, 2.17), cs='#7d6238'), one(f, (4.33, 5.54, .53, 2.2)), plast(f, (8.99, 11.28, .36, 2.12), (9.05, 10.9, .7, 2.05), cs='#6d5a48')]; bd = box(6.63, .44, 7.82, 2.22); f.face('dark', bd, .005, '#4b2c20'); [f.box('boards', 6.63, 7.82, .44+.127*i+.004, .44+.127*(i+1)-.004, 0, .025, '#6f5140' if i % 3 else '#5d463a') for i in range(14)]; wall(f, L, q, 461)
    f.box('metal', 11.86, 12.24, 1.32, 1.7, 0, .16, '#cbc9b8'); f.box('sign', 11.82, 12.33, 1.16, 1.28, 0, .03, '#e9ecee'); f.text('sign', 'ул. Красная', 12.07, 1.19, .06, .035, '#2b3560', 'pt', maxw=.44)
    r = S(L, 0, 'r'); q = [one(r, (1.16, 2.42, 3.06, 4.72)), two(r, (3.46, 5.68, 3.11, 4.79)), two(r, (6.95, 9.31, 3.2, 4.89), '#b7b9b0'), two(r, (10.6, 13.09, 3.21, 4.82)), two(r, (14.15, 16.5, 3.22, 4.86)), one(r, (17.75, 18.95, 3.2, 4.86)), plast(r, (1.33, 2.35, .3, 1.92), (1.4, 2.3, .55, 1.88), cs='#7f8a85'), plast(r, (3.51, 5.66, .37, 1.99), (3.84, 5.34, .62, 1.95)), plast(r, (7.05, 9.31, .44, 2.11), (7.2, 9.18, .55, 2.02), 3, OC), plast(r, (10.9, 13.2, .42, 2.14), (11.05, 13.05, .54, 2.04), 2, OC), two(r, (13.95, 16.4, .4, 2.07)), one(r, (17.65, 18.9, .41, 2.07))]; wall(r, D, q, 462)
    r.box('sign', .45, .8, 1.3, 1.68, 0, .03, '#e4e6e6'); r.text('sign', '26', .625, 1.38, .22, .035, '#2b3560'); r.box('metal', .3, .7, .46, 1.2, 0, .25, '#d6d8d4'); r.box('metal', .2, .5, 3.6, 3.85, 0, .12, '#b7bab6'); r.tube('wire', [(1.0, 4.0, .05), (.95, 1.0, .06), (.8, .55, .1), (.6, .5, .12)], .035, '#26282a', 6)
    l = S(0, -D, 'l'); q = [two(l, (2.2, 4.4, 3.2, 4.88)), one(l, (6.97, 8.18, 3.2, 4.88)), one(l, (10.8, 12.0, 3.2, 4.88)), one(l, (14.52, 15.8, 3.2, 4.88)), two(l, (17.8, 20.1, 3.2, 4.88)), two(l, (2.2, 4.4, .4, 2.1)), one(l, (8.0, 9.2, .4, 2.1)), one(l, (14.52, 15.8, .4, 2.1)), two(l, (17.8, 20.1, .4, 2.1))]; d_ = box(10.9, -.2, 12.1, 1.75); wall(l, D, q+[d_], 463); l.edges('trim', d_, -.1, .03, OC, inward=True); l.face('boardsv', d_, -.08, '#4f3b2c')
    V = lambda x, y, z: l.W([(x, y, z)])[0]; [both(k, [V(xe, 2.05, 1.9), V(11.5, 2.75, 1.9), V(11.5, 2.75, 0), V(xe, 2.05, 0)], '#77746c', 'slate', '#5d5447') for xe in (10.2, 12.8)]; [l.box('boards', x-.05, x+.05, -.5, 2.1, 1.65, 1.75, '#6a6253', back=True) for x in (10.35, 12.65)]; l.box('concrete', 10.4, 12.6, -.6, -.2, 0, 1.7, '#8d897f', back=True)
    b = S(L, -D, 'b'); wall(b, L, [two(b, (x, x+2.2, y, y+1.68)) for x in (1.1, 9.2) for y in (.4, 3.2)]+[one(b, (x, x+1.2, y, y+1.68)) for x in (4.4, 6.9) for y in (.4, 3.2)], 464)
    # крыша, чердачный домик, трубы
    o, ze, m = .65, 5.32, .525; hip(k, Q, -o, L+o, o, -D-o, ze, m, '#77746e', '#5b4c36', rc='#b3bdc2', cols=('#74716a', '#6d6b66', '#85827b', '#7c7972'))
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(-o, -D-o, 'l'), D+2*o), (S(L+o, o, 'r'), D+2*o), (S(L+o, -D-o, 'b'), L+2*o)): g.box('boards', 0, w, ze-.2, ze-.02, -.05, 0, '#7d6440', step=2); g.box('boards', 0, w, ze-.22, ze-.17, -o, 0, '#8a7c62', step=3)
    g = f.sub(dz=-1.1); gdorm(k, g, 4.3, 5.88, 6.0, 7.22, 7.9, 3.2, '#4f443a', '#74716a', '#4a3a2e', hole=[(4.52, 6.35), (5.66, 6.35), (5.66, 7.0), (4.52, 7.0)]); [g.box('boards', a, a+.36, 6.4+.1*i, 6.46+.1*i, -.05, .0, '#7a7266') for a in (4.53, 5.29) for i in range(6)]
    for u, d, w, z1 in ((6.9, -4.0, .5, 9.2), (3.4, -4.7, .55, 9.1), (6.5, -10.4, .55, 10.1), (6.6, -14.8, .55, 10.1), (2.6, -8.5, .5, 8.7), (2.56, -13.6, .5, 8.7), (3.1, -17.1, .5, 8.7), (6.1, -18.4, .5, 9.0)): chim(k, Q, u, d, w, ze+m*(min(u, L-u, -d+.0)+o)-.35 if -d < 6 else ze+m*(min(u, L-u, D+d)+o)-.35, z1, '#6b5a4c', skirt='#a7b4bb' if u > 5 and d < -9 else None)


def pediment(g, x0, x1, yb, ys, ya, col='#8f8f86', wl='#a9b59f', m=.3):
    """Лепной сандрик магазина: полки по краям, домик посередине, свисающие боковины до yb."""
    xm, w = (x0+x1)/2, x1-x0; a, c = xm-w*.27, xm+w*.27; line = [(x0, ys), (a, ys), (xm, ya), (c, ys), (x1, ys)]; g.prism('plaster', shapely.LineString(line).buffer(.055, cap_style=2, join_style=2), 0, .13, col); g.prism('plaster', shapely.LineString([(x, y-.1) for x, y in line]).buffer(.045, cap_style=2, join_style=2), 0, .08, wl)
    for x, s in ((x0, 1), (x1, -1)): g.box('plaster', *sorted((x+s*.05, x+s*(.05+m))), yb, ys-.05, 0, .045, wl); g.box('plaster', *sorted((x+s*.03, x+s*(.07+m))), yb-.04, yb, 0, .06, col)


def b44(k):
    """Красная 44, магазин «Домовой»: бледно-зелёная штукатурка, глухой аттик с фронтоном, сандрики домиком над проёмами, щиты «Сад-огород», «Сантехника», «Стройматериалы», «Озон», козырёк на кованых кронштейнах, односкатная железная крыша к двору; справа навес из профлиста и низкий зелёный корпус за ним.
    Решено по 46.290600,60.767480 на 225 и 46.291000,60.767300 на 235 (2025-08) с остатком 0-5 px и спутнику z=21. Задняя стена и двор видны только сверху. Мелкий текст на щитах передан строками, лица и картинки не рисовал."""
    Z = ZB['b44']; f, Q, S = wall_frame(k, (-699.44, 781.55), 312.03, Z); L, D, W = 24.14, 13.3, 'plaster'; GR, LT, TQ, WH, RD = '#b4baa0', '#c0c5ae', '#86b8a6', '#eceeec', '#b23a44'
    pr = lambda x: 6.3+max(0, .7*(1-abs(x-10.85)/2.0)); top = Polygon([(0, -1.2), (L, -1.2), (L, pr(L)), (12.85, 6.3), (10.85, 7.0), (8.85, 6.3), (0, 6.35)])
    def pw(g, b, cols=2, rows=()): x0, x1, y0, y1 = b; return window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, cols, rows, frame=WH, depth=.16, sill='#8d9091', reveal=LT, wallmat='plaster')
    def door(g, x0, x1, y0, y1, sp=.33):                                                                                                               # белая пластиковая дверь: узкая створка и широкая
        d_ = box(x0, y0, x1, y1); g.edges('plaster', d_, -.14, 0, LT, inward=True); g.face('trim', d_, -.12, WH); xs = x0+(x1-x0)*sp
        for a, c in ((x0+.07, xs-.05), (xs+.08, x1-.09)): g.box('glassl', a, c, y0+.95, y1-.1, -.12, -.1, '#3c4547'); g.box('trim', a, c, y0+.78, y0+.88, -.11, -.09, '#d2d5d3'); g.box('glassl', a, c, y0+.5, y0+.78, -.12, -.1, '#4a5355')
        g.box('trim', xs-.02, xs+.02, y0, y1, -.11, -.08, '#c4c8c6'); g.box('metal', xs+.03, xs+.06, y0+.85, y0+1.15, -.1, -.03, '#e8eaea'); return d_
    wn = pw(f, (17.8, 19.78, .24, 1.62)); d1, d2, d3 = door(f, 1.52, 2.78, -.05, 2.04), door(f, 21.43, 22.63, -.4, 1.66, .3), box(11.7, -.35, 13.08, 2.05)
    f.wall(W, top, GR, [wn, d1, d2, d3], step=.9); f.box('concrete', 0, L, -1.2, -.12, 0, .025, '#8f8e86', step=2)
    for y0, y1, z in ((3.72, 3.84, .06), (3.84, 3.98, .11), (3.98, 4.12, .17), (4.12, 4.17, .2)): f.box(W, -.05, L+.05, y0, y1, 0, z, '#9da692', step=4)
    for dy, th, z in ((-.62, .07, .05), (-.44, .1, .1), (-.26, .1, .16), (-.12, .08, .2)): f.prism(W, shapely.LineString([(-.05, 6.35+dy), (8.85, 6.3+dy), (10.85, 7.0+dy), (12.85, 6.3+dy), (L+.05, 6.3+dy)]).buffer(th, cap_style=2, join_style=2), 0, z, '#9da692')
    f.prism('metal', shapely.LineString([(-.08, 6.37), (8.85, 6.32), (10.85, 7.02), (12.85, 6.32), (L+.08, 6.32)]).buffer(.06, cap_style=2, join_style=2), -.35, .26, '#aab4bb')
    fr = box(14.2, 4.5, 23.55, 5.5); f.prism(W, fr.buffer(.04, join_style=2).difference(fr), 0, .03, '#98a18d')
    # проёмы со щитами
    f.prism('trim', box(17.75, 1.62, 19.83, 2.1), 0, .06, '#8f9496'); [f.box('metal', 17.77, 19.81, 1.64+.075*i, 1.70+.075*i, .06, .075, '#a2a7a8') for i in range(6)]
    [pediment(f, *p) for p in ((.9, 3.24, 1.85, 2.72, 3.22), (5.05, 8.05, 1.62, 2.75, 3.22), (8.3, 11.2, 1.62, 2.75, 3.22), (13.5, 16.55, 1.55, 2.62, 3.1), (17.45, 20.12, 1.5, 2.45, 2.9), (21.05, 23.05, 1.45, 2.4, 2.85))]
    def board(x0, x1, hd, hc, tc, px0, px1, y0, pc, lines, lc):
        f.box(W, x0-.05, x1+.05, y0-.32, 2.68, 0, .02, TQ); f.box('sign', x0, x1, 2.18, 2.63, .02, .1, hc); f.text('sign', hd, (x0+x1)/2, 2.27, .25, .105, tc, 'pt', maxw=(x1-x0)*.92); f.box('sign', px0, px1, y0, 2.18, .02, .04, pc); f.box('zinc', px0-.1, px1+.08, y0-.07, y0, 0, .14, '#8d9091')
        for i, s_ in enumerate(lines): f.text('sign', s_, px0+.12, 2.18-(i+1)*(2.05-y0)/len(lines), .1, .045, lc, 'pt', align='l', maxw=px1-px0-.25)
    board(5.42, 7.74, 'САД · ОГОРОД', '#cfa9a6', RD, 5.72, 7.36, .52, '#a7a39c', ['· СЕМЕНА', '· ГРУНТ', '· УДОБРЕНИЯ', '· ПЛЁНКА, УКРЫВНОЙ', '· ШЛАНГИ, НАСОСЫ', '· САДОВЫЙ ИНВЕНТАРЬ', '· ИНСТРУМЕНТ'], RD); board(8.55, 10.92, 'САНТЕХНИКА', '#2c355c', '#c4505c', 8.85, 10.6, .52, '#8f9aa6', ['· СМЕСИТЕЛИ', '· САНФАЯНС', '· ТРУБЫ, ФИТИНГИ', '· ППР, ПВХ, ПНД', '· ФИЛЬТРЫ ДЛЯ ВОДЫ', '· НАСОСНЫЕ СТАНЦИИ'], RD); board(13.8, 16.26, 'СТРОЙМАТЕРИАЛЫ', '#d8bcb8', RD, 14.15, 15.92, .42, '#b7a383', ['· СУХИЕ СМЕСИ', '· КРАСКИ, ЛАКИ, ОБОИ', '· ДВП, ДСП', '· УТЕПЛИТЕЛИ', '· РУБЕРОИД', '· КРЕПЁЖ, САМОРЕЗЫ', '· ИНСТРУМЕНТ', '· ЭЛЕКТРИКА'], RD)
    # главный вход с козырьком
    f.box(W, 11.45, 13.35, 2.05, 2.35, 0, .02, TQ); [f.box(W, *a, -.35, 2.05, 0, .02, TQ) for a in ((11.45, 11.7), (13.08, 13.35))]; f.edges(W, d3, -.5, 0, LT, inward=True); f.face('dark', d3, -.5, '#16181a')
    for x, s in ((11.7, 1), (13.08, -1)): h = Frame(k, f.W([(x, 0, 0)])[0][:2], f.t*.35*s+f.n*.94 if s > 0 else -(f.t*.35*s+f.n*.94), Z); a = (0, .62) if s > 0 else (-.62, 0); h.box('trim', *a, -.33, 2.0, -.03, .03, WH, back=True); [h.box('glassl', a[0]+.1, a[1]-.1, y, y+hh, -.035, .035, '#4a5355', back=True) for y, hh in ((.6, 1.3), (.1, .4))]
    P = lambda x, y, z: f.W([(x, y, z)])[0]; c0, c1, cm = 10.15, 13.6, 11.85
    for xe in (c0, c1): both(k, [P(xe, 2.72, 1.35), P(cm, 3.12, 1.35), P(cm, 3.42, .02), P(xe, 3.02, .02)], '#6f7678', 'metal', '#4a4d4e')
    for x in (10.65, 13.2): f.tube('iron', [(x, 1.25, .04), (x, 2.9, .04)], .022, '#1f2021', 5); f.tube('iron', [(x, 1.3, .04), (x, 1.9, .28), (x, 2.4, .7), (x, 2.8, 1.3)], .02, '#1f2021', 5); f.tube('iron', [(x, 2.8, .04), (x, 2.8, 1.35)], .02, '#1f2021', 5); [f.tube('iron', [(x, y+r*math.sin(a), z+r*math.cos(a)) for a in np.linspace(0, 5.2, 12)], .012, '#1f2021', 4) for y, z, r in ((2.45, .28, .2), (1.35, .14, .1), (2.62, .75, .12))]
    f.box('concrete', 10.7, 13.7, -1.2, -.42, 0, 1.5, '#8f8c84', back=True); f.box('concrete', 1.2, 3.9, -1.2, -.14, 0, 1.1, '#8f8c84', back=True); f.box('concrete', 21.2, 23.0, -1.2, -.48, 0, .9, '#8f8c84', back=True); [f.lathe('paint', [(.27, 0), (.3, .1), (.3, .82), (.25, .9), (.02, .9)], x, .5, '#1f3f8a', 14, y=-.5) for x in (13.95, 14.6)]
    # вывески на аттике
    f.box('sign', 1.27, 3.88, 4.72, 5.36, .02, .2, '#dcd6d6'); f.box('sign', 1.4, 3.8, 4.77, 4.85, .2, .21, '#2c3f86'); f.text('sign', 'ПАРИКМАХЕРСКАЯ', 2.25, 5.02, .15, .21, '#3a4b8c', 'narrow', maxw=1.35); f.text('sign', 'Дуэт', 3.4, 4.92, .32, .215, '#a8324a', 'script', maxw=.75)
    f.box('sign', 4.5, 7.3, 4.6, 5.28, .02, .16, '#241c1c'); [f.box('sign', 8.3, 13.45, y, y+.36, .04, .1, '#2350a4') for y in (4.42, 5.0)]; [f.box('metal', x-.03, x+.03, 4.3, 5.45, .02, .05, '#c9ccce') for x in (8.45, 13.3)]; f.box('sign', 9.35, 12.3, 4.5, 5.18, .1, .28, '#c9ab2c'); f.text('sign', 'ОМОВОЙ', 11.12, 4.66, .4, .285, '#2a2522', 'pt', maxw=2.15)
    tr_ = Polygon([(9.32, 4.52), (10.02, 4.52), (9.67, 5.36)]); f.prism('sign', tr_, .28, .36, '#c4322c'); f.prism('sign', Polygon([(9.5, 4.62), (9.84, 4.62), (9.67, 5.04)]), .36, .37, '#e9e6e2')
    [f.text('sign', c_, 1.5+.39*i, 2.2, .36, .1, '#e9ecf2', 'pt', depth=.1) for i, c_ in enumerate('OZON')]; f.box('sign', 1.3, 3.0, 2.14, 2.2, .02, .1, '#3258b8'); h = Frame(k, Q(.42, .06, 0)[:2], f.n, Z); h.box('sign', 0, .62, 2.05, 2.62, -.07, .07, '#7a2f9e', back=True); [Frame(k, Q(.42+s*.075, .06 if s > 0 else .68, 0)[:2], f.n*s, Z).text('sign', 'OZON', .31, 2.24, .17, .003, '#eceaf4', 'pt', maxw=.5) for s in (1, -1)]
    f.box('sign', 3.12, 3.46, 1.25, 1.62, 0, .04, '#2b4fae'); f.text('sign', 'OZON', 3.29, 1.38, .1, .045, '#e9ecf2', 'pt', maxw=.28); f.box('sign', 4.63, 5.0, 2.3, 2.62, 0, .03, '#4a78a8'); f.text('sign', '44', 4.81, 2.37, .19, .035, '#dfe6ee')
    # бок к Кирова, верх по скату
    l = S(0, -D, 'l'); q = [pw(l, (7.98, 9.0, 3.6, 4.82)), pw(l, (10.78, 11.8, 3.6, 5.06)), pw(l, (9.4, 10.64, .5, 2.28))]; l.wall(W, Polygon([(0, -1.2), (D, -1.2), (D, 6.33), (0, 3.95)]), LT, q, step=.9); l.box('concrete', 0, D, -1.2, -.2, 0, .03, '#9a8f74', step=2); [pediment(l, *p, wl='#b9c0ad') for p in ((7.6, 9.4, 4.35, 5.2, 5.6), (10.4, 12.2, 4.6, 5.45, 5.85), (2.7, 4.4, 1.7, 2.7, 3.1), (9.0, 11.05, 1.6, 2.65, 3.1))]
    ni = box(2.98, .34, 4.14, 2.35); l.prism(W, ni.buffer(.05, join_style=2).difference(ni), 0, .03, '#98a18d'); l.box('sign', 5.13, 8.66, 1.5, 3.12, .02, .05, '#c7cdd2'); l.box('sign', 5.13, 7.1, 2.62, 3.12, .05, .055, '#c9a92c'); l.text('sign', 'СТРОИТЕЛЬНЫЙ ДВОР', 6.1, 2.78, .17, .06, '#26241f', 'pt', maxw=1.8); [l.box('sign', 5.35+.45*i, 5.66+.45*i, 1.72, 2.45, .05, .055, c_) for i, c_ in enumerate(('#3f4448', '#8e9499', '#caa83a', '#6b7076', '#caa83a', '#8e9499', '#3f4448'))]
    l.box('sign', 11.88, 13.12, 1.78, 3.85, .02, .05, '#5d8a4e'); l.box('sign', 12.0, 13.0, 2.1, 3.1, .05, .055, '#c9b59a'); l.text('sign', 'ESTELLE', 12.5, 3.3, .22, .06, '#e8ecd8', 'pt', maxw=1.05); l.box('concrete', D-.02, D+.2, 3.7, 4.17, -.1, .12, '#9da692', back=True)
    # правый бок над навесом, зад
    r = S(L, 0, 'r'); q = [pw(r, (3.6, 4.6, 3.55, 4.75))]; r.wall(W, Polygon([(0, -1.2), (D, -1.2), (D, 3.95), (0, 6.28)]), GR, q, step=.9); b = S(L, -D, 'b'); b.wall(W, box(0, -1.2, L, 3.95), GR, [pw(b, (x, x+1.2, .9, 2.3)) for x in (10.5, 14.5, 18.5)], step=1)
    b2 = S(L+.0, -14.4, 'b'); b2.wall(W, box(0, -1.2, 8.0, 3.8), GR, [], step=1); S(L-8.0, -14.4, 'l').wall(W, box(0, -1.2, 1.1, 3.85), GR, [], step=1)
    C = '#a5b2bc'; tin(k, [Q(-.15, -.3, 6.28), Q(L+.15, -.3, 6.28), Q(L+.15, -13.75, 3.98), Q(-.15, -13.75, 3.98)], C, '#8a9296', .62); tin(k, [Q(16.0, -13.7, 3.99), Q(L+.15, -13.7, 3.99), Q(L+.15, -14.75, 3.81), Q(16.0, -14.75, 3.81)], C, '#8a9296', .62); chim(k, Q, 7.1, -12.0, .6, 4.0, 5.6, '#8d8a80', skirt='#a7b4bb')
    # навес из профлиста и зелёный корпус за ним
    M_ = '#878d93'; g = S(L, -.4, 'f'); w = 6.5; dd, wd = box(.45, -.65, 1.8, 1.6), box(.75, 1.7, 1.5, 2.22); g.wall('prof', Polygon([(0, -1.2), (w, -1.2), (w, 2.35), (0, 2.95)]), M_, [dd, wd], step=.8); g.face('metal', dd, -.03, '#6d747c'); g.prism('trim', wd.buffer(.07, join_style=2).difference(wd), -.02, .03, '#dfe2e0'); g.face('glassl', wd, -.05, '#1d2224'); h = S(L+w, -.4, 'r'); h.wall('prof', box(0, -1.2, 5.6, 2.35), M_, [], step=.8)
    both(k, [Q(L, -.1, 3.0), Q(L+w+.25, -.1, 2.38), Q(L+w+.25, -6.1, 2.38), Q(L, -6.1, 3.0)], '#9fb0bd', 'prof', '#7a8086'); f.box('concrete', L-.2, L+w+2.0, -1.2, -.42, -.4, 1.4, '#9a968c', back=True)
    X0, X1, Y0, Y1 = L, 30.4, -6.1, -14.5; g = S(X0, Y0, 'f'); g.wall(W, box(0, -1.2, X1-X0, 4.05), LT, [], step=1); g.box('metal', -.05, X1-X0+.08, 4.05, 4.15, -.3, .08, '#aab4bb', back=True); g.box(W, 0, X1-X0, 3.0, 3.1, 0, .06, '#9da692', step=3); h = S(X1, Y0, 'r'); h.wall(W, Polygon([(0, -1.2), (Y0-Y1, -1.2), (Y0-Y1, 3.3), (0, 4.4)]), LT, [], step=1); h.prism('metal', Polygon([(-.05, 4.4), (Y0-Y1+.05, 3.3), (Y0-Y1+.05, 3.4), (-.05, 4.5)]), -.3, .08, '#aab4bb'); g = S(X1, Y1, 'b'); g.wall(W, box(0, -1.2, X1-X0, 3.2), GR, [pw(g, (1.2, 2.6, .9, 2.2)), pw(g, (3.8, 5.2, .9, 2.2))], step=1); tin(k, [Q(X0, Y0-.25, 3.95), Q(X1-.25, Y0-.25, 3.95), Q(X1-.25, Y1-.3, 3.15), Q(X0, Y1-.3, 3.15)], '#c3cacf', '#8a9296', .7)


def b42(k):
    """Красная 42, склад за «Домовым»: серый профлист, пологий скат к огородам, большие ворота, дверь и лежачее окно в сторону бетонного двора. На карте OSM его нет, номер -500.
    Решено по 46.290600,60.767480 на 225 (2025-08) и спутнику z=21, проверено с 46.290250,60.767640. Дальний торец и зад видны только сверху."""
    Z = ZB['b44']; _, Q0, _ = wall_frame(Kit(), (-699.44, 781.55), 312.03, Z); f, Q, S = wall_frame(k, tuple(Q0(32.45, -6.95, 0)[:2]), 312.03, Z); L, D, M_ = 18.0, 8.3, '#8b979f'
    gt, dr, wn = box(4.75, -.45, 7.85, 2.0), box(2.85, -.4, 3.65, 1.5), box(1.75, 2.58, 3.35, 3.0); f.wall('prof', box(0, -1.2, L, 4.75), M_, [gt, dr, wn], step=1); [f.face('metal', p, -.02, '#707a86') for p in (gt, dr)]; f.box('metal', 6.28, 6.32, -.45, 2.0, -.02, 0, '#5b646e'); f.prism('trim', wn.buffer(.07, join_style=2).difference(wn), -.02, .03, '#dfe2e0'); f.face('glassl', wn, -.06, '#2a2b2c'); f.box('trim', 2.52, 2.58, 2.58, 3.0, -.05, .02, '#dfe2e0'); f.box('sign', 6.1, 6.55, 3.05, 3.15, 0, .3, '#d2d5d3')
    l = S(0, -D, 'l'); r = S(L, 0, 'r'); l.wall('prof', Polygon([(0, -1.2), (D, -1.2), (D, 4.75), (0, 4.25)]), '#97a4ab', [], step=1); r.wall('prof', Polygon([(0, -1.2), (D, -1.2), (D, 4.25), (0, 4.75)]), M_, [], step=1); S(L, -D, 'b').wall('prof', box(0, -1.2, L, 4.25), M_, [], step=1)
    both(k, [Q(-.3, .25, 4.83), Q(L+.3, .25, 4.83), Q(L+.3, -D-.3, 4.3), Q(-.3, -D-.3, 4.3)], '#c3cacf', 'prof', '#8a9296'); f.box('metal', -.3, L+.3, 4.7, 4.82, .2, .24, '#7d868d')


def b40(k):
    """Красная 40: низкий сруб, левая половина фасада и бок к складу под рыжей доской, четырёхскатная ржавая железная крыша с мезонинчиком к улице (окно с полукруглым верхом) и чердачным домиком к огороду, красная дощатая пристройка с голубой дверью справа, дощатый сарай сзади.
    Решено по трём соседним точкам 2020-12 (46.289674,60.767906 на 205 и две следующие к юго-востоку) с остатком 0-2 px и спутнику z=21; крыша, забор и цвет по 46.289639,60.767900 (2025-08). Задняя стена, сарай сзади и окна огородного бока за пристройкой видны только сверху."""
    Z = ZB['b40']; f, Q, S = wall_frame(k, (-745.72, 827.55), 317.06, Z); L, D, E = 8.4, 15.0, 2.62; LG, OR, WH, FR, OLD = '#665b4d', '#7b5540', '#d3d2cb', '#dcdcd6', '#57493c'
    def log(g, w, x0, q, sd, ends=(1, 1)): g.wall('logs', box(x0, -.12, w, E), LG, q, step=.7); g.box('boards', x0, w, -1.2, -.12, -.04, .03, '#5f594f', step=2)
    win = lambda g, b: owin(g, b, WH, FR, cols=2, top=.32, cw=.12)
    q = [win(f, (4.5, 5.58, .2, 1.76)), win(f, (6.37, 7.39, .15, 1.67))]; log(f, L, 3.72, q, 401); f.box('logs', L-.13, L+.13, 0, E, 0, .1, LG)
    f.wall('boards', box(0, .3, 3.72, E), OR, [], step=.7); weather(f, 3.72, .3, E, 402, ('#83604a', '#6f4c3a', '#7f5b45'), n=26); f.box('boards', -.02, 3.72, -.16, .3, -.02, .02, '#7a6f60', step=2); f.box('boards', -.02, 3.72, -1.2, -.16, -.03, .01, '#625b51', step=2); f.box('trim', 3.64, 3.76, .1, E, 0, .05, '#6f5342'); f.box('trim', -.03, .07, -.1, E, 0, .04, '#6b5040')
    f.box('sign', 7.61, 8.01, 1.57, 1.98, 0, .13, '#e6e9ec'); f.text('sign', '40', 7.81, 1.66, .24, .135, '#2b3560')
    # бок к складу: доска, четыре окна
    l = S(0, -D, 'l'); q = [win(l, b) for b in ((12.33, 13.84, .4, 1.98), (6.47, 7.95, .42, 2.05), (1.75, 3.25, .45, 2.1))]; l.wall('boards', box(0, .2, D, E), '#8b6648', q, step=.7); weather(l, D, .2, E, 403, ('#97714e', '#7d5a42', '#87684c'), q, n=60); l.box('boards', 0, D, -1.2, .2, -.03, .03, '#6b6256', step=2); l.box('metal', .55, .8, 1.35, 1.75, 0, .14, '#8d918f')
    # огородный бок: сруб, пристройка, зад
    r = S(L, 0, 'r'); q = [win(r, (.72, 1.61, .12, 1.66)), win(r, (7.6, 8.5, .15, 1.66)), win(r, (10.4, 11.3, .15, 1.66))]; log(r, D, 0, q, 404); [r.box('logs', x-.13, x+.13, 0, E, 0, .1, LG) for x in (.0, 2.1, 6.4, 12.7)]
    b = S(L, -D, 'b'); b.wall('boards', Polygon([(0, -1.2), (L, -1.2), (L, E), (L/2, 5.45), (0, E)]), OLD, [], step=1)
    P = lambda u, v, z: Q(L+v, -u, z); RR = '#5f4238'; u0, u1, v1, h = 2.4, 5.8, 2.36, 1.92
    g = Frame(k, P(u0, 0, 0)[:2], f.t, Z); wd = box(.6, 1.3, .88, 1.64); g.wall('boards', box(0, -.1, v1, h), RR, [wd], step=.6); g.edges('trim', wd, -.06, .02, '#4a3a30', inward=True); g.face('glassl', wd, -.06, '#25282a'); g.box('boards', 0, v1, -1.2, -.1, -.03, .02, '#5a4a40', step=2)
    g = Frame(k, P(u0, v1, 0)[:2], r.t, Z); w = u1-u0; wd, dr = box(.24, 1.34, .4, 1.66), box(2.3, -.15, 3.2, 1.68); g.wall('boards', box(0, -.1, w, h), '#74493a', [wd, dr], step=.6); g.edges('trim', wd, -.06, .02, '#b9b4a6', inward=True); g.face('glassl', wd, -.06, '#2d3032'); g.edges('trim', dr, -.06, .03, '#8d9a9c', inward=True); g.face('boardsv', dr, -.05, '#94a9b0'); g.box('boards', 0, w, -1.2, -.1, -.03, .02, '#5a4a40', step=2)
    Frame(k, P(u1, v1, 0)[:2], -f.t, Z).wall('boards', box(0, -1.2, v1, h), RR, [], step=1)
    o = .32; a, c, e_, i = P(u0-o, 0, 1.9), P(u1+o, 0, 1.9), P(u1+o, v1+o, 1.82), P(u0-o, v1+o, 1.82); t0, t1 = P(3.7, 0, 2.52), P(4.9, 0, 2.52); [both(k, p, c_, 'metal', '#4a3a30') for p, c_ in (([i, a, t0], '#6e4a38'), ([e_, i, t0, t1], '#6a4c3c'), ([c, e_, t1], '#5f463a'))]
    # сарай сзади и низкая дощатая клеть
    x0, x1, d0, d1 = -.5, 4.7, -D, -19.3; xm = 1.7; SH = '#625a4e'; n_ = wall_frame(k, tuple(Q(x0, d1, 0)[:2]), 317.06-90, Z)[0]; n_ = Frame(k, Q(x0, d1, 0)[:2], l.t, Z); wd = box(.9, .9, 1.9, 2.2)
    n_.wall('boards', box(0, -1.2, d0-d1, 2.55), '#74583f', [wd], step=.8); n_.edges('trim', wd, -.07, .03, WH, inward=True); n_.prism('trim', wd.buffer(.11, join_style=2).difference(wd), 0, .04, WH); n_.face('glassl', wd, -.07, '#3c4648'); n_.box('trim', 1.38, 1.44, .9, 2.2, -.07, -.02, FR)
    gb = Polygon([(0, -1.2), (x1-x0, -1.2), (x1-x0, 2.3), (xm-x0, 3.75), (0, 2.55)]); Frame(k, Q(x0, d0, 0)[:2], f.t, Z).wall('boards', gb, SH, [], step=1); z_ = Polygon([(x1-x0-x, y) for x, y in gb.exterior.coords[:-1]]); Frame(k, Q(x1, d1, 0)[:2], -f.t, Z).wall('boards', z_, SH, [], step=1); Frame(k, Q(x1, d0, 0)[:2], r.t, Z).wall('boards', box(0, -1.2, d0-d1, 2.3), SH, [], step=1)
    both(k, [Q(x0-.35, d0-.02, 2.42), Q(xm, d0-.02, 3.82), Q(xm, d1-.3, 3.82), Q(x0-.35, d1-.3, 2.42)], '#c9cdcc', 'slate', '#4a4034'); both(k, [Q(xm, d0-.02, 3.82), Q(x1+.35, d0-.02, 2.2), Q(x1+.35, d1-.3, 2.2), Q(xm, d1-.3, 3.82)], '#56544f', 'slate', '#4a4034'); ridge(k, Q(xm, d0, 3.84), Q(xm, d1-.3, 3.84), '#8a8a86', .06)
    # крыша
    o, ze, zr = .6, 2.66, 5.62; hp = L/2+o; C0, C1, A, B = Q(-o, o, ze), Q(L+o, o, ze), Q(L/2, o-hp, zr), Q(L/2, -D-.2, zr); m = (zr-ze)/hp; U = '#3f342b'; tin(k, [C0, A, B, Q(-o, -D-.2, ze)], '#5f4538', U, .62); tin(k, [C1, Q(L+o, -12.75, ze), Q(L/2, -12.75, zr), A], '#4d3d33', U, .62); tin(k, [C0, C1, A], '#55443a', U, .62)
    v = L+o; tin(k, [Q(v, -12.7, ze+.05), Q(v, -15.1, ze+.05), Q(L/2+.1, -15.1, zr+.02), Q(L/2+.1, -12.7, zr+.02)], '#a9bcc8', '#5a5c5c', .55); [ridge(k, a_, b_, '#5a453c', .05) for a_, b_ in ((C0, A), (C1, A), (A, B))]
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+.7), (S(-o, -D-.1, 'l'), D+.7)): g.box('boards', 0, w, ze-.2, ze-.02, -.05, 0, '#4a4036', step=2)
    for g, w in ((f, L), (l, D), (r, D)): g.quad('boards', (0, E-.02, .02), (w, E-.02, .02), (w+(o if g is not r else 0), ze-.08, o-.03), (-o if g is not l else 0, ze-.08, o-.03), '#463c32')
    # мезонинчик
    a, c, zt, za = 3.2, 5.34, 4.36, 5.4; zb = 2.9; xm = (a+c)/2; e0, e1 = 2.7, 5.84; bk = 4.0; W_ = '#5e5040'; pal = shapely.union_all([box(3.86, 3.32, 4.7, 3.93), ellipse(4.28, 3.93, .17, .24, 14)]); f.wall('boards', box(a, zb, c, zt), W_, [pal], step=.6); f.edges('trim', pal, -.12, .02, '#6a5643', inward=True); f.face('dark', pal, -.12, '#1c1f20'); f.prism('trim', pal.buffer(.085, join_style=1).difference(pal), 0, .05, '#6d5945')
    [f.box('trim', *t_, -.1, -.04, '#8a7a62') for t_ in ((4.1, 4.14, 3.32, 3.93), (4.42, 4.46, 3.32, 3.93), (3.86, 4.7, 3.91, 3.95), (3.86, 4.1, 3.5, 3.53), (4.46, 4.7, 3.5, 3.53))]; [f.face('glassl', box(*t_), -.09, '#59676c') for t_ in ((3.88, 3.53, 4.1, 3.9), (4.46, 3.53, 4.68, 3.9))]
    for g, x in ((Frame(k, Q(a, -bk, 0)[:2], l.t, Z), 0), (Frame(k, Q(c, 0, 0)[:2], r.t, Z), 0)): g.wall('boards', box(0, zb-.1, bk, zt), W_, [], step=.8)
    f.box('boards', e0, e1, zt-.06, zt+.02, -bk, .58, '#54473a', step=1); f.box('trim', e0, e1, zt-.02, zt+.12, .54, .6, '#504539'); f.wall('boards', Polygon([(e0+.2, zt), (e1-.2, zt), (xm, za-.1)]), '#544839', [], step=.8)
    for s, xe in ((-1, e0), (1, e1)):
        V = lambda x, y, z: f.W([(x, y, z)])[0]; tin(k, [V(xe, zt+.06, .62), V(xm, za, .62), V(xm, za, -bk-.2), V(xe, zt+.06, -bk+.4)], '#5f4a40' if s < 0 else '#54463d', U, .62); f.prism('trim', Polygon([(xe, zt-.06), (xe, zt+.08), (xm, za+.02), (xm, za-.14)]), .56, .62, '#55483c')
    f.quad('metal', (a-.05, 3.12, .03), (c+.05, 3.12, .03), (c+.25, ze+.06, .6), (a-.25, ze+.06, .6), '#4f4036')
    # домик к огороду, трубы, антенна
    g = r.sub(dz=0.); gdorm(k, g, 4.35, 5.31, 2.9, 3.66, 4.22, 2.6, '#54483b', '#5f463a', '#5a4a3c', hole=[(4.63, 3.02), (5.04, 3.02), (5.04, 3.56), (4.63, 3.56)]); [g.box('trim', *t_, -.12, -.06, '#8a7f6c') for t_ in ((4.82, 4.85, 3.02, 3.56), (4.63, 5.04, 3.27, 3.3))]
    zs = lambda u: ze+m*(min(u, L-u)+o)
    for u, d, w, z1, c_ in ((2.95, -4.35, .5, 5.95, '#8f8470'), (2.6, -10.2, .5, 6.0, '#61503f'), (4.5, -4.6, .55, 6.13, '#57483f'), (5.7, -8.5, .5, 5.72, '#6e5444')): chim(k, Q, u, d, w, zs(u)-.3, z1, c_)
    P_ = lambda u, d, z: Q(u, d, z); [f.tube('metal', [(2.95+x*.24, 5.95+y, -4.35) for x, y in ((-1, 0), (-1, .12), (-.6, .26), (0, .3), (.6, .26), (1, .12), (1, 0))], .02, '#2c2a28', 5)]
    f.tube('metal', [(4.0, 5.3, -4.0), (4.0, 9.4, -4.0)], .035, '#2e2d2c', 6); f.tube('metal', [(3.4, 9.05, -4.0), (4.6, 9.15, -4.0)], .015, '#3a3a3a', 4); [f.tube('wire', [(4.0, 8.6, -4.0), p_], .006, '#3a3a3a', 3) for p_ in ((1.0, 3.7, -4.0), (7.4, 3.6, -5.0), (4.2, 5.6, -11.0))]


def b38(k):
    """Красная 38: дом, обшитый к 2025 году серым сайдингом, с бурой крышей из профлиста, глубоким щипцом над козырьком, стальной трубой котла и длинной пристройкой справа, затянутой синей плёнкой по щитам ОСП. До перестройки был голубым.
    Решено по 46.289284,60.768086 на 180 и 228 (2025-08) с остатком 0-1 px и спутнику z=21 (снят ещё до новой крыши, контур тот же). Левый бок за берёзами и зад не видны, окна там по шагу."""
    Z = ZB['b38']; f, Q, S = wall_frame(k, (-763.12, 844.89), 312.0, Z); L, D, E, G0 = 7.22, 14.4, 2.42, -2.2; SD, BR, RF, WH = '#a19f9d', '#3a2826', '#4a3e3a', '#e6e8e8'
    def side(g, w, q, p=None): g.wall('siding', p if p is not None else box(0, -.62, w, E), SD, q, step=.9); g.box('metal', 0, w, G0, -.62, -.03, .03, '#38262a')
    def win(g, b, cols=1):
        x0, x1, y0, y1 = b; q = box(x0+.09, y0+.07, x1-.09, y1-.08); window(g, (x0+x1)/2, y0+.07, x1-x0-.18, y1-y0-.15, 0, cols, (), frame=WH, depth=.16, sill=None, reveal=BR, wallmat='trim'); g.prism('trim', box(*[x0, y0, x1, y1]).difference(q), 0, .03, BR); return q
    trim = lambda g, x, a=-.62, b=E: g.box('trim', x-.06, x+.06, a, b, 0, .025, BR)
    side(f, L, [win(f, (1.36, 2.37, .09, 1.51)), win(f, (4.77, 5.79, .05, 1.47))]); [trim(f, x) for x in (.05, L-.05)]; f.box('trim', 3.0, 3.03, -.62, E, 0, .012, '#8b8987'); f.box('sign', 6.86, 7.06, 1.33, 1.49, 0, .03, '#e8eaea'); f.text('sign', '38', 6.96, 1.36, .1, .035, '#2f3338')
    r = S(L, 0, 'r'); side(r, D, [win(r, (1.38, 2.32, -.02, 1.39), 2)]); [trim(r, x) for x in (.05, .56)]; r.tube('metal', [(.48, -1.0, .05), (.48, 1.66, .05), (3.95, 1.72, .05)], .02, '#c9a62c', 6)
    l = S(0, -D, 'l'); side(l, D, [win(l, (x, x+1.0, .05, 1.47)) for x in (2.2, 6.6, 11.0)]); [trim(l, x) for x in (.05, D-.05)]; b = S(L, -D, 'b'); zr = 5.32; side(b, L, [win(b, (1.6, 2.6, .05, 1.47))], Polygon([(0, -.62), (L, -.62), (L, E), (L/2, zr-.12), (0, E)]))
    # щипец в глубине, козырёк, крыша
    o, m = .46, .695; ze = zr-m*(L/2+o); g = S(0, -.42, 'f'); q = box(3.1, 3.4, 4.12, 4.28); g.wall('siding', Polygon([(-.0, 2.3), (L, 2.3), (L, ze+m*o-.06), (L/2, zr-.12), (0, ze+m*o-.06)]), '#a8a6a4', [q], step=.8); g.edges('trim', q, -.08, .03, WH, inward=True); g.face('glassl', q, -.08, '#4d565a'); g.prism('trim', q.buffer(.09, join_style=2).difference(q), 0, .045, WH); [g.box('trim', x-.015, x+.015, 3.4, 4.28, -.05, .0, WH) for x in (3.35, 3.61, 3.87)]; g.box('trim', 3.1, 4.12, 3.92, 3.96, -.05, .0, WH)
    both(k, [Q(-o, .42, ze-.02), Q(L+o, .42, ze-.02), Q(L+o-.3, -.42, ze+.46), Q(-o+.3, -.42, ze+.46)], RF, 'prof', '#4a3c3a'); f.box('trim', -o, L+o, ze-.16, ze+.0, .38, .43, BR); f.quad('trim', (0, E-.02, .02), (L, E-.02, .02), (L+o, ze-.14, .4), (-o, ze-.14, .4), '#4a3a38')
    for a, c in ((-o, 0), (L+o, 0)): both(k, [Q(a, .42, ze), Q(L/2, .42, zr), Q(L/2, -D-.4, zr), Q(a, -D-.4, ze)], RF, 'prof', '#3a2e2c')
    ridge(k, Q(L/2, .43, zr+.02), Q(L/2, -D-.4, zr+.02), '#564a46', .07)
    for d in (.42, -D-.36):
        g = S(0, d, 'f'); g.prism('trim', Polygon([(-o, ze-.16), (L/2, zr-.16), (L+o, ze-.16), (L+o, ze+.02), (L/2, zr+.03), (-o, ze+.02)]), 0, .04, BR)
    for g, w in ((S(L+o, .4, 'r'), D+.8), (S(-o, -D-.4, 'l'), D+.8)): g.box('trim', 0, w, ze-.14, ze+.01, -.03, .01, BR); g.box('trim', 0, w, ze-.15, ze-.12, -o, 0, '#4a3a38')
    r.tube('metal', [(4.4, ze+m*.55+.12, -.1), (D-.2, ze+m*.55+.12, -.1)], .022, '#2c2224', 5); [r.box('metal', x-.03, x+.03, ze+m*.5, ze+m*.55+.14, -.14, -.02, '#2c2224', back=True) for x in np.arange(4.5, D-.2, .85)]
    # пристройка: торец к улице, стена под навесом, плёнка и щиты
    P = lambda u, v, z: Q(L+v, -u, z); u0, u1, vw, vo = 4.2, 14.4, 3.1, 4.3; ta, tb = 2.2, 1.3; zv = lambda v: ta+(tb-ta)*(v-.4)/(vo-.4)
    g = Frame(k, P(u0, 0, 0)[:2], f.t, Z); g.wall('siding', Polygon([(0, -.62), (vw, -.62), (vw, zv(vw)-.08), (0, zv(0)-.08)]), SD, [], step=.8); g.box('metal', 0, vw, G0, -.62, -.03, .03, '#38262a'); [trim(g, x, b=zv(x)-.1) for x in (.05, vw-.05)]; g.prism('trim', Polygon([(.2, zv(.2)-.2), (vo+.15, zv(vo+.15)-.2), (vo+.15, zv(vo+.15)), (.2, zv(.2))]), .16, .2, '#7a5134')
    g.box('zinc', 1.78, 2.2, .66, 3.1, .02, .42, '#a9b3b8'); g.box('zinc', 1.7, 2.28, 3.1, 3.16, -.06, .5, '#b4bdc1'); [g.box('zinc', x-.02, x+.02, 3.1, 3.32, z, z+.03, '#8f989d') for x in (1.82, 2.16) for z in (.05, .37)]; g.prism('zinc', Polygon([(1.62, 3.3), (2.36, 3.3), (1.99, 3.55)]), -.04, .48, '#bcc4c8'); g.box('metal', 2.24, 2.72, .7, 1.36, .02, .3, '#8d9ba4'); g.tube('metal', [(1.0, .25, .02), (1.0, .3, .2), (1.0, .02, .2)], .05, '#c8ccd0', 6)
    g = Frame(k, P(u0, vw, 0)[:2], r.t, Z); w = u1-u0; side(g, w, [win(g, (.7, 1.6, .0, 1.2)), win(g, (4.4, 5.4, .0, 1.2))], box(0, -.62, w, zv(vw)-.08)); g.box('concrete', 0, w, G0, -1.0, 0, vo-vw, '#8b8880')
    g = Frame(k, P(u0, vo, 0)[:2], r.t, Z); g.box('plaster', 0, w, -1.5, .1, -.03, 0, '#a07c4a', step=1.2, back=True); g.box('cloth', 0, w, .1, tb-.06, -.015, 0, '#2b3170', step=1.2, back=True); [g.box('boards', x-.05, x+.05, -1.5, tb-.02, -.1, -.03, '#a8794a', back=True) for x in np.linspace(.05, w-.05, 6)]; g.box('boards', 0, w, .06, .14, -.02, .02, '#a8794a')
    g = Frame(k, P(u1, vo, 0)[:2], -f.t, Z); g.wall('siding', Polygon([(0, G0), (vo, G0), (vo, zv(0)-.08), (0, tb-.08)]), SD, [], step=1)
    both(k, [P(u0-.2, .35, zv(.35)+.02), P(u1+.3, .35, zv(.35)+.02), P(u1+.3, vo+.2, zv(vo+.2)+.02), P(u0-.2, vo+.2, zv(vo+.2)+.02)], '#4f433f', 'prof', '#4a3c3a'); g = Frame(k, P(u0-.2, vo-.1, 0)[:2], r.t, Z); g.tube('metal', [(.3, zv(vo-.1)+.13, 0), (w, zv(vo-.1)+.13, 0)], .02, '#2c2224', 5); [g.box('metal', x-.03, x+.03, zv(vo-.1)+.0, zv(vo-.1)+.14, -.05, .03, '#2c2224', back=True) for x in np.arange(.4, w, .85)]
    # низкий бирюзовый гаражик у забора
    x0, x1, d0, d1, T_ = 15.2, 18.35, .4, -3.7, '#3f9088'; [g.wall('metal', box(0, G0, w, .33), T_, [], step=1) for g, w in ((S(x0, d0, 'f'), x1-x0), (S(x1, d0, 'r'), d0-d1), (S(x0, d1, 'l'), d0-d1), (S(x1, d1, 'b'), x1-x0))]; g = S(x0, d0, 'f'); [g.box('metal', x-.03, x+.03, -1.1, .33, 0, .02, '#5d5a4c') for x in (.03, 1.02, 2.05, 3.12)]; dm = (d0+d1)/2; [both(k, p_, '#5c5048', 'metal', '#3a3430') for p_ in ([Q(x0-.08, d0+.1, .35), Q(x1+.08, d0+.1, .35), Q(x1+.08, dm, .72), Q(x0-.08, dm, .72)], [Q(x0-.08, dm, .72), Q(x1+.08, dm, .72), Q(x1+.08, d1-.1, .35), Q(x0-.08, d1-.1, .35)])]; [Frame(k, Q(x, d0 if s > 0 else d1, 0)[:2], r.t*s, Z).prism('metal', Polygon([(0, .3), (d0-d1, .3), ((d0-d1)/2, .7)]), -.02, 0, T_) for x, s in ((x1, 1), (x0, -1))]


def b36(k):
    """Красная 36: тёмный сруб с тремя окнами в белых наличниках (среднее пластиковое), синий дощатый щипец над железным отливом, шиферная двускатная крыша, большая табличка «36»; справа низкая светлая пристройка под ржавой кровлей, сзади дощатая клеть.
    Решено по 46.289284,60.768086 на 228 и 180 (2025-08) с остатком 0-1 px и спутнику z=21. Бока и зад видны только сверху, окна там по шагу."""
    Z = ZB['b36']; f, Q, S = wall_frame(k, (-778.10, 858.97), 311.6, Z); L, D, E, G0 = 8.57, 15.3, 2.12, -2.2; LG, WH, BL, BD = '#6a5b4e', '#cfcfca', '#35566b', '#2b4556'
    win = lambda g, b, **kw: owin(g, b, WH, '#dcdcd6', cols=2, top=.3, cw=.12, **kw)
    def log(g, w, q): g.wall('logs', box(0, -1.0, w, E), LG, q, step=.7); g.box('boards', 0, w, G0, -1.0, -.04, .02, '#4c443c', step=2); logends(g, w, -1.0, E, '#5c4f44', both_=(1, 1))
    wd = owin(f, (3.78, 4.86, -.38, 1.42), WH, '#eceeee', cols=1, top=.2, cw=.1); q = [win(f, (1.27, 2.41, -.36, 1.43), low=.17), wd, win(f, (6.29, 7.37, -.39, 1.42))]; log(f, L, q); [f.box('boards', a, c, -.52, -.42, 0, .03, '#5d564e') for a, c in ((1.27, 2.41), (3.78, 4.86), (6.29, 7.37))]
    f.box('sign', 7.63, 8.18, .87, 1.32, .02, .05, '#6e675c'); f.text('sign', '36', 7.905, .95, .28, .055, '#c4c1b4', 'pt', maxw=.46)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); log(r, D, [win(r, (x, x+1.1, -.38, 1.42)) for x in (10.2, 12.6)]); log(l, D, [win(l, (x, x+1.1, -.38, 1.42)) for x in (3.4, 7.6, 11.8)]); zr = 5.55; o, of, m = .75, .55, (5.55-2.5)/(L/2+.75); ze = 2.5
    b.wall('boards', Polygon([(0, G0), (L, G0), (L, E), (L/2, zr-.1), (0, E)]), '#5e554a', [], step=1)
    # щипец, отлив с синей доской, крыша
    q = box(4.1, 3.38, 4.65, 4.28); f.wall('boards', Polygon([(-.0, E), (L, E), (L, ze+m*o-.03), (L/2, zr-.05), (0, ze+m*o-.03)]), BL, [q], step=.6); weather(f, L, 2.8, 4.2, 361, ('#3a5e74', '#304f62', '#476a7c'), [q, box(-9, 0, L+9, 9).difference(Polygon([(0, 0), (L, 0), (L, ze+m*o-.1), (L/2, zr-.12), (0, ze+m*o-.1)]).buffer(-.12))], n=30); f.edges('trim', q, -.06, .03, '#b9b7ae', inward=True); f.face('glassl', q, -.06, '#4a4f50'); f.prism('trim', q.buffer(.06, join_style=2).difference(q), 0, .04, '#b9b7ae'); f.box('trim', 4.35, 4.4, 3.38, 3.95, -.05, .0, '#b9b7ae'); f.box('trim', 4.1, 4.65, 3.93, 3.98, -.05, .0, '#b9b7ae')
    [f.box('trim', 4.86, 4.94, y, y+.14, 0, .1, '#c9ccc9') for y in (3.42, 3.76)]; f.box('trim', -o, L+o, 2.25, 2.42, of-.06, of-.01, '#7f97a3', step=2); f.quad('trim', (0, 2.05, .02), (L, 2.05, .02), (L+o, 2.26, of-.05), (-o, 2.26, of-.05), BD); tin(k, [Q(-o+.1, of, 2.41), Q(L+o-.1, of, 2.41), Q(L+o-.35, .0, 2.76), Q(-o+.35, .0, 2.76)], '#6a5a4e', '#4a4038', .6)
    for a, c_ in ((-o, '#8f8d86'), (L+o, '#6f6d68')): both(k, [Q(a, of, ze), Q(L/2, of, zr), Q(L/2, -D-.4, zr), Q(a, -D-.4, ze)], c_, 'slate', '#3a4a54')
    ridge(k, Q(L/2, of, zr+.02), Q(L/2, -D-.4, zr+.02), '#7d6a5c', .07); g = S(0, of-.04, 'f'); g.prism('trim', Polygon([(-o, ze-.2), (L/2, zr-.2), (L+o, ze-.2), (L+o, ze-.0), (L/2, zr+.0), (-o, ze-.0)]), 0, .045, '#4d6b7c')
    for g, w in ((S(L+o, of, 'r'), D+.9), (S(-o, -D-.4, 'l'), D+.9)): g.box('boards', 0, w, ze-.2, ze-.02, -.05, 0, '#5a5f60', step=2); g.box('boards', 0, w, ze-.22, ze-.17, -o, 0, '#4c4a44', step=2)
    chim(k, Q, 3.5, -4.3, .55, ze+m*(3.5+o)-.3, 6.3, '#86705f'); both(k, [Q(-.6, -7.0, ze+m*.15+.03), Q(-.6, -8.6, ze+m*.15+.03), Q(1.4, -8.6, ze+m*2.15+.03), Q(1.4, -7.0, ze+m*2.15+.03)], '#a9b0b2', 'metal', '#555555')
    # низкая пристройка справа и клеть сзади
    P = lambda u, v, z: Q(L+v, -u, z); u0, u1, v1 = 2.3, 8.7, 2.3; g = Frame(k, P(u0, .0, 0)[:2], f.t, Z); g.wall('siding', Polygon([(0, G0), (v1, G0), (v1, 1.45), (0, 1.95)]), '#b7bcae', [], step=.8); g.box('sign', 1.7, 1.9, .3, .85, 0, .03, '#d8b92a'); g = Frame(k, P(u0, v1, 0)[:2], r.t, Z); w = u1-u0; dr = box(1.2, -1.1, 2.1, .85); g.wall('boards', box(0, G0, w, 1.45), '#8e8a7a', [dr], step=.8); g.edges('trim', dr, -.06, .03, '#6a6458', inward=True); g.face('boardsv', dr, -.05, '#6d5b49'); Frame(k, P(u1, v1, 0)[:2], -f.t, Z).wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.95), (0, 1.45)]), '#8e8a7a', [], step=1)
    tin(k, [P(u0-.25, .0, 2.03), P(u1+.25, .0, 2.03), P(u1+.25, v1+.3, 1.45), P(u0-.25, v1+.3, 1.45)], '#7d4a34', '#4a3a30', .6)
    x0, x1, d0, d1 = .6, L-.4, -D, -D-2.1; CL = '#6a6053'; Frame(k, Q(x0, d1, 0)[:2], l.t, Z).wall('boards', Polygon([(0, G0), (d0-d1, G0), (d0-d1, 1.9), (0, 1.3)]), CL, [], step=1); Frame(k, Q(x1, d1, 0)[:2], -f.t, Z).wall('boards', box(0, G0, x1-x0, 1.3), CL, [], step=1); Frame(k, Q(x1, d0, 0)[:2], r.t, Z).wall('boards', Polygon([(0, G0), (d0-d1, G0), (d0-d1, 1.3), (0, 1.9)]), CL, [], step=1); tin(k, [Q(x0-.25, d0, 1.98), Q(x1+.25, d0, 1.98), Q(x1+.25, d1-.25, 1.33), Q(x0-.25, d1-.25, 1.33)], '#7a4c38', '#4a3a30', .6)
    # спиленные тополя во дворе: три голых ствола, видны с улицы
    for u, d, z1, r0, dx in ((16.3, -6.5, 3.95, .55, 0), (10.3, -6.7, 3.6, .36, .1), (.1, -15.4, 11.6, .4, 1.6)): f.tube('boardsv', [(u, -2.0, d), (u+dx*.3, z1*.3, d), (u+dx, z1, d)], r0, '#6f665a', 10)
    f.tube('boardsv', [(1.6, 11.2, -15.4), (1.3, 12.1, -15.3)], .2, '#6f665a', 8); f.tube('boardsv', [(1.7, 11.2, -15.4), (2.2, 12.2, -15.5)], .22, '#6f665a', 8)


def b32(k):
    """Красная 32: низкий тёмный сруб под шиферной крышей с вальмой к улице, оцинкованные рёбра, кирпичная труба на вальме, три окна с белым пластиком в старых наличниках; справа бирюзовая дощатая пристройка, сзади низкий прируб.
    Решено по 46.288895,60.768263 на 235 и 180 (2025-08) с остатком 0-4 px и спутнику z=21. Бока и зад видны только сверху, окна там по шагу."""
    Z = ZB['b32']; f, Q, S = wall_frame(k, (-796.30, 875.79), 311.74, Z); L, D, E, G0 = 8.71, 15.2, 2.0, -2.9; LG, WH = '#6f6254', '#e8eaea'
    def win(g, o_, i_, cs, bd=None):                                                                                                                  # старый наличник o_, в нём белый пластик i_
        q = box(i_[0]+.05, i_[2]+.05, i_[1]-.05, i_[3]-.05); window(g, (i_[0]+i_[1])/2, i_[2]+.05, i_[1]-i_[0]-.1, i_[3]-i_[2]-.1, 0, 1, (), frame=WH, depth=.07, sill='#d9dcdc', reveal=WH, wallmat='trim'); g.prism('trim', box(o_[0], o_[2], o_[1], o_[3]).difference(q), 0, .035, cs); g.prism('trim', box(i_[0], i_[2], i_[1], i_[3]).difference(q), .035, .05, WH); g.box('trim', o_[0]-.03, o_[1]+.03, o_[3], o_[3]+.05, 0, .07, cs)
        if bd: g.box('boards', o_[0]+.1, o_[1]-.1, o_[2]+.08, i_[2]-.03, .035, .05, bd)
        return q
    std = lambda g, x: win(g, (x, x+1.2, -.5, 1.1), (x+.12, x+1.08, -.4, .98), '#8d8472')
    def log(g, w, q): g.wall('logs', box(0, -1.35, w, E), LG, q, step=.7); g.box('boards', 0, w, G0, -1.35, -.04, .03, '#57503f', step=2); logends(g, w, -1.35, E, '#5f5347')
    q = [win(f, (1.24, 2.41, -.82, 1.1), (1.35, 2.28, -.35, .98), '#a49c88', '#5f4838'), win(f, (3.7, 4.93, -.47, 1.13), (3.84, 4.81, -.41, 1.0), '#85704f'), win(f, (6.25, 7.46, -.54, 1.09), (6.38, 7.37, -.46, .95), '#85704f')]; log(f, L, q); f.box('logs', 5.52, 5.68, -1.6, E, 0, .1, '#443a31')
    f.box('sign', 7.78, 8.23, .44, .92, .02, .05, '#dfe3e6'); f.box('sign', 7.81, 8.2, .47, .89, .05, .055, '#eef0f1'); f.text('sign', '32', 8.0, .55, .25, .06, '#2b3560', maxw=.34); f.box('sign', 8.45, 8.6, .0, .2, 0, .13, '#d8c02a')
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); log(r, D, [std(r, x) for x in (1.6, 10.2, 12.6)]); log(l, D, [std(l, x) for x in (2.6, 6.8, 11.2)]); o, m = .55, .665; ze = 2.14; hp = L/2+o; zr = ze+m*hp
    b.wall('boards', Polygon([(0, G0), (L, G0), (L, E), (L/2, zr-.1), (0, E)]), '#5e554a', [], step=1)
    C0, C1, A, B = Q(-o, o, ze), Q(L+o, o, ze), Q(L/2, o-hp, zr), Q(L/2, -D-.5, zr); U = '#4a4034'
    both(k, [C0, C1, A], '#918e86', 'slate', U); both(k, [Q(-o, -D-.5, ze), C0, A, B], '#a5a39b', 'slate', U); both(k, [C1, Q(L+o, -D-.5, ze), B, A], '#6f6d67', 'slate', U); [ridge(k, a_, b_, '#b4c0c6', .1) for a_, b_ in ((C0, A), (C1, A), (A, B))]
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+1), (S(-o, -D-.5, 'l'), D+1)): g.box('boards', 0, w, ze-.16, ze-.02, -.05, -.01, '#5d5446', step=2)
    for g, w, a, c in ((f, L, o, o), (l, D, 0, o), (r, D, o, 0)): g.quad('boards', (0, 1.44, .02), (w, 1.44, .02), (w+c, ze-.12, o-.06), (-a, ze-.12, o-.06), '#665b49')
    chim(k, Q, 4.1, -4.1, .6, zr-.7, 6.7, '#80695a', skirt='#a9b6bd'); [k_.tube('zinc', [(u, zr-1.2, d), (u, z1, d)], .09, '#aab4b9', 8) for k_, u, d, z1 in ((f, 5.6, -8.8, 5.9), (f, 4.7, -8.9, 6.0))]; chim(k, Q, 5.7, -11.4, .45, ze+m*(L-5.7+o)-.3, 5.6, '#b9b2a4', skirt='#a9b6bd')
    both(k, [Q(4.6, -8.0, zr-m*.25+.03), Q(4.6, -9.7, zr-m*.25+.03), Q(6.9, -9.7, zr-m*2.55+.03), Q(6.9, -8.0, zr-m*2.55+.03)], '#a9b9c4', 'metal', '#555555')
    # бирюзовая пристройка и прируб сзади
    P = lambda u, v, z: Q(L+v, -u, z); u0, u1, v1, TQ = 4.6, 8.8, 2.65, '#4b9a9c'; dr = box(.95, -1.0, 1.8, .85); g = Frame(k, P(u0, 0, 0)[:2], f.t, Z); g.wall('boards', Polygon([(0, -1.2), (v1, -1.2), (v1, 1.15), (0, 1.75)]), TQ, [dr], step=.7); g.edges('trim', dr, -.05, .03, '#3f8486', inward=True); g.face('boardsv', dr, -.04, '#418f92'); g.box('dark', 1.0, 1.75, .62, .8, -.04, -.03, '#1d2324'); g.box('boards', 0, v1, G0, -1.2, -.03, .02, '#57503f')
    g = Frame(k, P(u0, v1, 0)[:2], r.t, Z); g.wall('boards', box(0, G0, u1-u0, 1.15), TQ, [], step=.8); Frame(k, P(u1, v1, 0)[:2], -f.t, Z).wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.75), (0, 1.15)]), TQ, [], step=1); tin(k, [P(u0-.3, .0, 1.86), P(u1+.25, .0, 1.86), P(u1+.25, v1+.4, 1.16), P(u0-.3, v1+.4, 1.16)], '#a3bcc6', '#5a5c5c', .6)
    x0, x1, d0, d1 = .5, L-.7, -D, -D-1.9; CL = '#6a6053'; Frame(k, Q(x0, d1, 0)[:2], l.t, Z).wall('boards', Polygon([(0, G0), (d0-d1, G0), (d0-d1, 1.5), (0, .9)]), CL, [], step=1); Frame(k, Q(x1, d1, 0)[:2], -f.t, Z).wall('boards', box(0, G0, x1-x0, .9), CL, [], step=1); Frame(k, Q(x1, d0, 0)[:2], r.t, Z).wall('boards', Polygon([(0, G0), (d0-d1, G0), (d0-d1, .9), (0, 1.5)]), CL, [], step=1); both(k, [Q(x0-.25, d0, 1.6), Q(x1+.25, d0, 1.6), Q(x1+.25, d1-.25, .95), Q(x0-.25, d1-.25, .95)], '#8d8b84', 'slate', '#4a4034')


def b28(k):
    """Красная 28: старый сруб с дощатым щипцом, широким чердачным окном в резной раме и резными причелинами; отлив и скат к соседям из профлиста, скат к огороду под бурым шифером, четыре окна на боку, сени-сарай с дверью, рыжая дощатая пристройка с другой стороны. Перед домом железная остановка со знаком.
    Решено по 46.288510,60.768439 на 212 и 235 и 46.288895,60.768263 на 235 (2025-08) с остатком 0-5 px и спутнику z=21. Зад виден только сверху."""
    Z = ZB['b28']; f, Q, S = wall_frame(k, (-819.52, 891.48), 312.0, Z); L, D, E, G0 = 8.6, 16.8, 2.2, -2.7; LG, WH, OLD = '#6c5f51', '#b9b9b0', '#5f564b'
    win = lambda g, b, **kw: owin(g, b, WH, '#c4c4bb', cols=2, top=.32, cw=.12, **kw)
    def log(g, w, q): g.wall('logs', box(0, -1.05, w, E), LG, q, step=.7); g.box('boards', 0, w, G0, -1.05, -.04, .05, '#6b6355', step=2); logends(g, w, -1.05, E, '#463c33')
    wd = owin(f, (.8, 2.1, -.45, 1.36), '#cfd0c9', '#e6e8e6', cols=1, top=0, cw=.12, head='#cfd0c9'); q = [wd, win(f, (3.72, 4.92, -.45, 1.31), head='#a5a498'), win(f, (6.08, 7.23, -.47, 1.31), head='#a5a498')]; log(f, L, q); [f.box('logs', 3.02, 3.26, -1.05+.27*i, -1.05+.27*(i+1)-.02, 0, .16 if i % 2 else .1, '#463c33') for i in range(12)]
    f.prism('sign', shapely.Polygon([(7.55, 1.02), (7.6, .96), (7.92, .96), (7.97, 1.02), (7.97, 1.32), (7.92, 1.38), (7.6, 1.38), (7.55, 1.32)]), .02, .05, '#e3e6e4'); f.text('sign', '28', 7.76, 1.05, .24, .055, '#6f96a8', maxw=.34)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); q = [owin(r, (1.1, 2.15, .25, 1.18), WH, '#c4c4bb', cols=1, top=0)]+[win(r, (x, x+1.15, -.6, 1.12)) for x in (3.3, 5.05, 7.0)]; log(r, D, q); [r.box('boards', 1.1+.15*i, 1.24+.15*i, -.62, .2, 0, .04, '#6f5f4e') for i in range(7)]; r.quad('boards', (.1, -.72, .03), (9.2, -.72, .03), (9.2, -1.5, .7), (.1, -1.5, .7), '#575045')
    jw = win(l, (D-1.68, D-.6, -.45, 1.22), head='#cfd0c9'); log(l, D, [jw, win(l, (1.8, 2.95, -.45, 1.2))]); o, of, ze, zr = .7, .6, 2.12, 5.75; m = (zr-ze)/(L/2+o); log(b, L, [win(b, (3.6, 4.8, -.45, 1.2))]); b.wall('boards', Polygon([(0, E), (L, E), (L, ze+m*o-.03), (L/2, zr-.05), (0, ze+m*o-.03)]), OLD, [], step=1)
    # щипец, чердачное окно, отлив, причелины
    gw = shapely.union_all([box(3.33, 3.4, 3.62, 4.36), box(3.84, 3.4, 4.8, 4.36)]); f.wall('boards', Polygon([(0, E), (L, E), (L, ze+m*o-.03), (L/2, zr-.05), (0, ze+m*o-.03)]), OLD, [gw], step=.6); weather(f, L, 3.0, 4.4, 281, ('#695f53', '#554c42', '#726757'), [box(3.2, 3.2, 4.95, 4.5), box(-9, 0, L+9, 9).difference(Polygon([(0, 0), (L, 0), (L, ze+m*o-.1), (L/2, zr-.12), (0, ze+m*o-.1)]).buffer(-.12))], n=26)
    f.edges('trim', gw, -.1, .02, '#7e5a3c', inward=True); f.face('glassl', gw, -.1, '#2b3a44'); [f.box('trim', *t_, -.09, -.02, '#8d6440') for t_ in ((3.33, 3.62, 3.7, 3.74), (3.33, 3.62, 4.02, 4.06), (3.84, 4.8, 3.86, 3.92), (3.84, 3.9, 3.4, 4.36), (4.74, 4.8, 3.4, 4.36))]; f.prism('trim', box(3.2, 3.27, 4.95, 4.47).difference(gw.buffer(.03, join_style=2)), 0, .05, '#4e453b'); f.prism('trim', shapely.union_all([box(3.15, 4.42, 5.0, 4.5)]+[ellipse(x, 4.5, .26, .13, 12) for x in (3.45, 4.08, 4.7)]), .03, .09, '#4e453b')
    tin(k, [Q(-o+.1, of, 2.42), Q(4.62, of, 2.42), Q(4.62, 0, 2.95), Q(-.0, 0, 2.95)], '#8f9799', '#4a4038', .24); tin(k, [Q(4.62, of, 2.42), Q(L+o-.1, of, 2.42), Q(L, 0, 2.95), Q(4.62, 0, 2.95)], '#6f4738', '#4a4038', .6); f.box('boards', -o, L+o, 2.26, 2.4, of-.07, of-.02, '#665c4f', step=2); f.quad('boards', (0, E-.02, .02), (L, E-.02, .02), (L+o, 2.28, of-.07), (-o, 2.28, of-.07), '#3d352d')
    A, B = Q(L/2, of, zr), Q(L/2, -D-.5, zr); C = lambda u, d: Q(u, d, ze); both(k, [C(L+o, of), A, B, C(L+o, -D-.5)], '#5c4c3b', 'slate', '#3d352d'); M_ = lambda d, s: Q(-o if s else L/2, d, ze if s else zr); both(k, [M_(of, 1), M_(-10.6, 1), M_(-10.6, 0), M_(of, 0)], '#a3aeb3', 'prof', '#4a4038'); both(k, [M_(-10.6, 1), M_(-D-.5, 1), M_(-D-.5, 0), M_(-10.6, 0)], '#665247', 'slate', '#3d352d'); ridge(k, A, B, '#6b4f40', .07)
    g = S(0, of, 'f'); sc = [ellipse(x, zr-.17-m*abs(x-L/2), .11, .09, 10) for x in np.arange(-o+.1, L+o, .21)]; g.prism('trim', shapely.union_all([Polygon([(-o, ze-.18), (L/2, zr-.18), (L+o, ze-.18), (L+o, ze), (L/2, zr), (-o, ze)])]+sc), 0, .04, '#544a3f')
    for g, w in ((S(L+o, of, 'r'), D+1.1), (S(-o, -D-.5, 'l'), D+1.1)): g.box('boards', 0, w, ze-.18, ze-.02, -.05, -.01, '#5d5448', step=2); g.box('boards', 0, w, ze-.2, ze-.16, -o, 0, '#403830', step=2)
    chim(k, Q, 3.75, -3.9, .6, zr-m*.55-.3, 6.35, '#7a695a', skirt='#c3ccd0'); chim(k, Q, 5.15, -7.4, .6, zr-m*.85-.3, 6.3, '#7a695a'); chim(k, Q, 5.35, -13.9, .5, zr-m*1.05-.3, 5.95, '#7a695a'); f.tube('metal', [(4.5, zr-.2, -5.2), (4.5, 8.4, -5.2)], .025, '#4a4a48', 5); f.tube('metal', [(5.6, 5.4, -13.8), (6.6, 7.9, -14.0)], .02, '#4a4a48', 5); f.tube('metal', [(5.9, 7.3, -13.9), (6.8, 6.9, -13.9)], .012, '#4a4a48', 4)
    # сарай-сени у огорода, рыжая пристройка к соседям
    P = lambda u, v, z: Q(L+v, -u, z); u0, u1, v1 = 9.3, 14.2, 3.0; dr = box(1.25, -1.75, 2.0, -.05); g = Frame(k, P(u0, 0, 0)[:2], f.t, Z); g.wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.05), (0, 1.95)]), '#686054', [dr], step=.7); g.face('boardsv', dr, -.03, '#7a7266'); g.edges('trim', dr, -.03, .02, '#5a5247', inward=True); g.box('boards', .75, 1.1, -.75, -.3, 0, .1, '#8a8376'); g = Frame(k, P(u0, v1, 0)[:2], r.t, Z); g.wall('boards', box(0, G0, u1-u0, 1.05), '#686054', [], step=.8); Frame(k, P(u1, v1, 0)[:2], -f.t, Z).wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.95), (0, 1.05)]), '#686054', [], step=1); both(k, [P(u0-.35, .1, 2.05), P(u1+.3, .1, 2.05), P(u1+.3, v1+.35, 1.05), P(u0-.35, v1+.35, 1.05)], '#77756e', 'slate', '#4a4038')
    P = lambda u, v, z: Q(-v, -u, z); u0, u1, v1, RD = 2.4, 10.2, 2.9, '#6d4635'; wd = box(v1-2.2, .3, v1-.9, 1.0); g = Frame(k, P(u0, v1, 0)[:2], f.t, Z); g.wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.95), (0, 1.18)]), RD, [wd], step=.7); g.edges('trim', wd, -.06, .03, WH, inward=True); g.face('glassl', wd, -.06, '#4a575c'); g.prism('trim', wd.buffer(.08, join_style=2).difference(wd), 0, .04, WH); [g.box('trim', x-.03, x+.03, .3, 1.0, -.05, .0, WH) for x in (v1-1.77, v1-1.33)]
    g = Frame(k, P(u1, v1, 0)[:2], l.t, Z); w = u1-u0; dr = box(.9, -1.5, 1.8, .7); g.wall('boards', box(0, G0, w, 1.18), RD, [dr], step=.8); g.face('boardsv', dr, -.04, '#8a6238'); [g.box('trim', w-.05, w+.03, -1+.32*i, -1+.32*i+.16, 0, .03, '#d6d8d4') for i in range(7)]; Frame(k, P(u1, 0, 0)[:2], -f.t, Z).wall('boards', Polygon([(0, G0), (v1, G0), (v1, 1.18), (0, 1.95)]), RD, [], step=1); both(k, [P(u0-.25, .1, 2.04), P(u1+.25, .1, 2.04), P(u1+.25, v1+.35, 1.22), P(u0-.25, v1+.35, 1.22)], '#97a3a9', 'prof', '#4a4038'); g.tube('metal', [(-.1, 1.12, .38), (w+.2, 1.16, .38)], .045, '#b7bdbf', 6)
    # остановка у тротуара: железный навес с аркой, скамья, урна, знак
    y0, d0, d1, u0, u1 = -.5, 8.95, 10.35, 3.4, 7.1; IR, BG = '#6b675e', '#a59a86'; g = S(u0, d0, 'f'); w = u1-u0
    for x in (0, w):
        for z in (0, d1-d0): g.tube('metal', [(x, y0, z), (x, 1.95, z)], .035, IR, 6)
    g.box('metal', 0, w, y0+.35, 1.6, -.02, .02, BG, back=True, step=.9); g.box('boards', .2, w-.2, y0+.42, y0+.47, .12, .5, '#7c7466', back=True); Frame(k, Q(u0, d0, 0)[:2], -r.t, Z).box('metal', 0, d1-d0, y0+.35, 1.6, -.02, .02, BG, back=True); [g.tube('metal', [(0, y0+.02, z), (w, y0+.02, z)], .03, IR, 5) for z in (0, d1-d0)]
    pts = [(d0-.35+(d1-d0+.7)*i/8, 1.75+.5*math.sin(math.pi*i/8)) for i in range(9)]; [both(k, [Q(u0-.4, a[0], a[1]), Q(u1+.4, a[0], a[1]), Q(u1+.4, c[0], c[1]), Q(u0-.4, c[0], c[1])], '#5d7fae' if i % 2 else '#c9ced2', 'metal', '#8f9496') for i, (a, c) in enumerate(zip(pts, pts[1:]))]
    g.box('concrete', -.3, w+.3, y0-.4, y0+.01, -.1, 1.7, '#8f8b80', back=True); g.box('metal', w-.75, w-.35, y0+.1, y0+.65, .95, 1.3, '#a7adae', back=True); h = Frame(k, Q(7.1, 10.7, 0)[:2], r.t, Z); h.tube('metal', [(0, y0-.3, 0), (0, 3.2, 0)], .03, '#8d9294', 6)
    for s in (1, -1): h = Frame(k, Q(7.1, 10.7, 0)[:2]+r.t*0, r.t*s, Z); h.box('sign', -.3, .3, 2.25, 3.25, .03, .05, '#2458a8'); h.box('sign', -.2, .2, 2.6, 3.12, .05, .055, '#e8ebee'); h.box('sign', -.13, .13, 2.74, 2.98, .055, .06, '#1d1f22')


def b26(k):
    """Красная 26 на углу с Неводчикова: старый сруб с тремя окнами в голубых наличниках, забитыми понизу досками, дощатый щипец над провалившимся отливом, бурая железная крыша с вальмой сзади, поперечный прируб с щипцом к соседям и перед ним дощатый сарай под замшелой кровлей.
    Решено по 46.287972,60.768683 на 262 и 46.287700,60.768800 на 180 (2025-08) с остатком 0-1 px; ширина взята по спутнику z=21. Зад закрыт берёзой."""
    Z = ZB['b26']; f, Q, S = wall_frame(k, (-854.19, 927.42), 313.3, Z); L, D, E, G0 = 6.6, 11.4, 2.2, -2.0; LG, BL, OLD = '#71665a', '#8799a5', '#5f574c'
    def log(g, w, q): g.wall('logs', box(0, -.9, w, E), LG, q, step=.7); g.box('boards', 0, w, G0, -.9, -.05, .02, '#5b5348', step=2); logends(g, w, -.9, E, '#5f554a')
    def win(g, b, n=0):
        q = owin(g, b, BL, '#7f8a8e', cols=2, top=.36, cw=.1); [g.box('boards', b[0]+.06, b[1]-.06, b[2]+.12+.19*i, b[2]+.25+.19*i, .02, .05, ('#5d6a62', '#6f6a5c', '#556058', '#74705f')[i % 4]) for i in range(n)]; return q
    q = [win(f, (1.11, 2.12, .1, 1.78), 3), win(f, (2.89, 3.88, .08, 1.74), 4), win(f, (4.61, 5.58, .04, 1.7), 3)]; log(f, L, q)
    f.box('sign', 4.52, 5.6, .5, 1.08, .06, .08, '#d9dcde'); f.box('sign', 4.52, 5.6, .95, 1.08, .08, .085, '#2c4f9c'); f.box('sign', 4.52, 5.6, .5, .62, .08, .085, '#2c4f9c'); [f.box('sign', 4.6+.33*i, 4.86+.33*i, .7, .87, .08, .085, c_) for i, c_ in enumerate(('#7fa4c4', '#b8605a', '#c47a70'))]
    f.box('sign', 3.92, 4.58, 1.4, 1.6, .0, .1, '#cfccb4'); f.box('sign', 5.7, 6.1, 1.26, 1.6, 0, .11, '#5e5546'); f.text('sign', '26', 5.9, 1.33, .2, .115, '#c9b67a', maxw=.32); f.box('sign', 6.16, 6.3, .95, 1.14, 0, .15, '#d8a21c')
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); q = [win(r, z_) for z_ in ((.68, 1.48, -.05, 1.3), (2.4, 3.15, -.02, 1.32), (7.1, 7.9, .02, 1.32), (8.95, 9.75, .02, 1.32))]; log(r, D, q); r.box('logs', 5.58, 5.84, -.9, E, 0, .13, '#5f554a'); r.box('sign', .28, .56, 1.33, 1.75, .0, .13, '#dfe1de'); r.text('sign', '26', .42, 1.44, .2, .135, '#2b3560', maxw=.24)
    log(l, D, [win(l, (1.4, 2.3, .0, 1.4))]); log(b, L, [win(b, (2.6, 3.6, .0, 1.4))]); o, of, ze, zr = .55, .82, 2.42, 4.82; m = (zr-ze)/(L/2+o); U = '#3d342d'
    # щипец, чердачное окно, проваленный отлив, крыша с вальмой сзади
    gw = box(3.14, 3.33, 3.85, 4.02); f.wall('boards', Polygon([(0, E), (L, E), (L, ze+m*o-.03), (L/2, zr-.05), (0, ze+m*o-.03)]), OLD, [gw], step=.6); f.edges('trim', gw, -.08, .03, '#5d4a38', inward=True); f.face('glassl', gw, -.08, '#59646a'); f.prism('trim', gw.buffer(.09, join_style=2).difference(gw), 0, .04, '#76552f'); f.box('trim', 3.14, 3.85, 3.72, 3.76, -.06, .0, '#7d5a34')
    r0 = np.random.default_rng(26); x = -.3
    while x < L+.2:
        w = r0.uniform(.22, .36); dz = -.12 if r0.random() < .16 else r0.uniform(-.02, .015); x1 = min(x+w, L+.3); both(k, [Q(x, of-.05, 2.5+dz), Q(x1-.03, of-.05, 2.5+dz), Q(min(max(x1-.03, 0), L), 0, 2.98), Q(min(max(x, 0), L), 0, 2.98)], ('#4f4941', '#5a534a', '#46413a')[int(r0.integers(3))], 'boards', '#38322c'); x += w
    f.box('boards', -o, L+o, 2.26, 2.44, of-.1, of-.03, '#726a5e', step=2); f.quad('boards', (0, E-.02, .02), (L, E-.02, .02), (L+o, 2.28, of-.1), (-o, 2.28, of-.1), '#433b33')
    A, B = Q(L/2, of, zr), Q(L/2, -8.4, zr); C = lambda u, d: Q(u, d, ze); db = -D-.55; tin(k, [C(-o, of), A, B, C(-o, db)], '#6a4a3e', U, .6); tin(k, [C(L+o, of), C(L+o, db), B, A], '#4f4038', U, .6); tin(k, [C(L+o, db), C(-o, db), B], '#6a4d42', U, .6); [ridge(k, a_, b_, '#5a453c', .05) for a_, b_ in ((A, B), (B, C(-o, db)), (B, C(L+o, db)))]
    g = S(0, of, 'f'); g.prism('trim', Polygon([(-o, ze-.18), (L/2, zr-.18), (L+o, ze-.18), (L+o, ze), (L/2, zr), (-o, ze)]), 0, .04, '#665b50')
    for g, w in ((S(L+o, of, 'r'), D+of+.55), (S(-o, db, 'l'), D+of+.55), (S(L+o, db, 'b'), L+2*o)): g.box('boards', 0, w, ze-.2, ze-.02, -.05, -.01, '#6d6458', step=2); g.box('boards', 0, w, ze-.22, ze-.18, -o, 0, '#433b33', step=2)
    for d, z1 in ((-3.9, 5.5), (-6.7, 5.4)): chim(k, Q, 2.95, d, .5, zr-m*.4-.3, z1, '#8a7a5e' if d > -5 else '#5f5148', skirt='#5a4038')
    f.tube('metal', [(3.4, zr-.1, -2.7), (3.4, 7.3, -2.7)], .025, '#3c3a38', 5); f.tube('metal', [(2.7, 7.1, -2.7), (4.1, 7.25, -2.7)], .012, '#3c3a38', 4); f.tube('metal', [(5.2, 3.5, -4.4), (5.0, 6.1, -4.5)], .02, '#3c3a38', 4)
    # поперечный прируб с щипцом к юго-востоку
    d0, d1, w1 = -1.15, -6.45, 1.75; dm = (d0+d1)/2; zw, za = 2.28, 4.12; g = Frame(k, Q(-w1, d1, 0)[:2], l.t, Z); wd_ = d0-d1; g.wall('logs', box(0, G0, wd_, 2.1), LG, [win(g, (2.1, 3.1, .1, 1.5))], step=.8); mw = (za-zw)/(wd_/2+.5); g.wall('boards', Polygon([(0, 2.1), (wd_, 2.1), (wd_, zw+mw*.5-.03), (wd_/2, za-.05), (0, zw+mw*.5-.03)]), '#655c50', [], step=.7)
    Frame(k, Q(-w1, d0, 0)[:2], f.t, Z).wall('logs', box(0, G0, w1, 2.15), LG, [], step=.8); Frame(k, Q(0, d1, 0)[:2], -f.t, Z).wall('logs', box(0, G0, w1, 2.15), LG, [], step=.8); g.quad('boards', (.0, 2.72, .02), (wd_, 2.72, .02), (wd_+.35, 2.36, .52), (-.35, 2.36, .52), '#7a7264')
    ue, ui = -w1-.58, (za-ze)/m-o; both(k, [Q(ue, d0+.5, zw), Q(ue, dm, za), Q(ui, dm, za), Q((zw-ze)/m-o+.1, d0+.5, zw)], '#4b4039', 'metal', U); both(k, [Q(ue, dm, za), Q(ue, d1-.5, zw), Q((zw-ze)/m-o+.1, d1-.5, zw), Q(ui, dm, za)], '#6a4a3e', 'metal', U); h = Frame(k, Q(ue, d1-.5, 0)[:2], l.t, Z); wh = wd_+1; h.prism('trim', Polygon([(0, zw-.16), (wh/2, za-.16), (wh, zw-.16), (wh, zw), (wh/2, za), (0, zw)]), -.04, .0, '#5a3f34'); S(ue, d0+.5, 'f').box('boards', 0, -ue, zw-.18, zw-.02, -.05, 0, '#6d6458')
    # сарай перед прирубом: рыжие доски, замшелая кровля
    x0, d0, d1 = -3.5, .1, -2.9; dm = -1.6; RB = '#664733'; g = Frame(k, Q(x0, d0, 0)[:2], f.t, Z); g.wall('boardsv', box(0, G0, -x0, 1.45), RB, [], step=.6); g.box('boardsv', .1, .75, -.7, .1, 0, .02, '#6b655c'); h = Frame(k, Q(x0, d1, 0)[:2], l.t, Z); h.wall('boardsv', Polygon([(0, G0), (d0-d1, G0), (d0-d1, 1.45), (dm-d1, 1.98), (0, 1.5)]), '#54402f', [], step=.7); g.box('boards', -.2, -x0, 1.36, 1.5, .2, .25, '#6b6458')
    both(k, [Q(x0-.25, d0+.25, 1.5), Q(.0, d0+.25, 1.56), Q(.0, dm, 2.08), Q(x0-.25, dm, 2.05)], '#6a6238', 'slate', '#3d342d'); both(k, [Q(x0-.25, dm, 2.05), Q(-w1+.1, dm, 2.08), Q(-w1+.1, d1-.2, 1.55), Q(x0-.25, d1-.2, 1.5)], '#5c5a4c', 'slate', '#3d342d'); x2 = x0+1.2
    h = Frame(k, Q(x0, d1-1.6, 0)[:2], l.t, Z); h.wall('boardsv', box(0, G0, 1.6, 1.35), '#54402f', [box(.5, -.6, .75, .9)], step=.7); h.box('dark', .5, .75, -.6, .9, -.05, -.04, '#141210'); Frame(k, Q(x2, d1-1.6, 0)[:2], -f.t, Z).wall('boardsv', box(0, G0, x2-x0, 1.35), '#54402f', [], step=1); both(k, [Q(x0-.2, d1+.05, 1.62), Q(x2+.1, d1+.05, 1.62), Q(x2+.1, d1-1.8, 1.36), Q(x0-.2, d1-1.8, 1.36)], '#625d44', 'slate', '#3d342d')


def b31(k):
    """Красная 31, главный корпус ликёро-водочного завода: двухэтажный кирпичный корпус под шифером с профлистовым щипцом, четырёхъярусная башня с кирпичной трубой на карнизе, высокий задний корпус, крыло с железной мансардой и слуховыми окнами, пристройка с двумя пыльными окнами, слева розовая проходная с баннером.
    Решено по 46.289674,60.767906 на 80, 46.290055,60.767731 на 5 и 90, 46.290440,60.767556 на 20 и 62, 46.290825,60.767381 на 355 (2025-08), остаток 1-3 px, растянуто до спутника z=21 и контура карты (в 1.09). Зад и двор видны только сверху, окна там по шагу."""
    Z = ZB['b31']; f, Q, S = wall_frame(k, (-736.07, 849.47), 132.35, Z); L, D, G0, E = 34.8, 20.4, -1.0, 10.75; BR, BD, BL, SN, WH, U = '#734a3d', '#663f34', '#7f5445', '#958d7b', '#dfe1dd', '#4b3a36'; W = 'brickp'; SL, SL2 = '#b9c3c8', '#9fb0ba'; ZN = '#9aa3a6'
    arc = lambda x0, x1, y0, y1, r=.16: shapely.union_all([box(x0, y0, x1, y1-r), ellipse((x0+x1)/2, y1-r, (x1-x0)/2, r, 16)])
    def win(g, b, cols=(.5,), rows=(.33, .66), a=False, fc=WH, key=True, gl='#55606a', cw=.05):                                                        # окно в кирпичном откосе, перемычка веером, каменный замок
        x0, x1, y0, y1 = b; q = arc(x0, x1, y0, y1) if a else box(x0, y0, x1, y1); h = q.buffer(-.07, join_style=2); w, H = x1-x0, y1-y0; g.edges(W, q, -.2, 0, SN, inward=True); g.prism('trim', q.difference(h), -.18, -.12, fc); g.face('glassl', h, -.17, gl)
        for c in cols: g.prism('trim', box(x0+w*c-cw/2, y0, x0+w*c+cw/2, y1).intersection(h), -.17, -.12, fc)
        for r in rows: g.box('trim', x0+.05, x1-.05, y0+H*r-cw/2, y0+H*r+cw/2, -.17, -.12, fc)
        if key: m = (x0+x1)/2; g.prism(W, Polygon([(x0-.05, y1), (x1+.05, y1), (x1+.3, y1+.62), (x0-.3, y1+.62)]).difference(q), 0, .02, BL); g.prism('concrete', Polygon([(m-.11, y1-.02), (m+.11, y1-.02), (m+.15, y1+.66), (m-.15, y1+.66)]), .02, .09, SN)
        return q
    def base(g, x, y0, y1, w=.95):                                                                                                               # подвальное окно с решёткой в каменной раме
        q = arc(x-w/2, x+w/2, y0, y1, .08); g.edges('concrete', q, -.3, .05, SN, inward=True); g.prism('concrete', box(x-w/2-.22, y0-.35, x+w/2+.22, y1+.24).difference(q), 0, .07, SN); g.face('dark', q, -.3, '#22262a'); [g.box('metal', x-w/2+w*i/9-.008, x-w/2+w*i/9+.008, y0, y1, -.06, -.045, '#2c2b2a') for i in range(1, 9)]; return q
    def frame(g, x0, x1, y0, y1, c=BD): g.prism(W, box(x0, y0, x1, y1).difference(box(x0+.07, y0+.07, x1-.07, y1-.07)), 0, .035, c); g.box('concrete', x0-.03, x1+.03, y0-.07, y0+.02, 0, .06, SN)                                  # филёнка с каменным подоконничком
    def belt(g, x0, x1, y0, y1, z=.05, c=SN, cut=()):
        for q in [box(x0, y0, x1, y1).difference(shapely.union_all([box(a, y0-1, b, y1+1) for a, b in cut])) if cut else box(x0, y0, x1, y1)]:
            for e in (q.geoms if hasattr(q, 'geoms') else [q]):
                if not e.is_empty: a, _, b, _ = e.bounds; g.box('concrete', a, b, y0, y1, 0, z, c, step=2)
    def teeth(g, x0, x1, y, h=.16, d=.09, st=.22, c=BL): [g.box(W, x, x+st*.5, y, y+h, 0, d, c) for x in np.arange(x0+.05, x1-st*.4, st)]
    def mid(g, x0, x1, y): g.box(W, x0, x1, y-.09, y, 0, .12, BR, step=2); teeth(g, x0, x1, y, .19, .14, .2, '#b09d8c'); g.box(W, x0, x1, y+.19, y+.32, 0, .16, BL, step=2); g.box(W, x0, x1, y+.32, y+.5, 0, .21, BR, step=2); g.quad('concrete', (x0, y+.5, .23), (x1, y+.5, .23), (x1, y+.68, 0), (x0, y+.68, 0), '#5c4640')               # междуэтажный карниз с сухарями
    def crown(g, x0, x1, y, n=.5): teeth(g, x0, x1, y, .13, .13, .3); teeth(g, x0+.15, x1, y+.13, .1, .16, .3); g.box(W, x0, x1, y+.24, y+.42, 0, .15, BL, step=2); g.box(W, x0, x1, y+.42, y+.56, 0, .22, BR, step=2); g.box('concrete', x0, x1, y+.56, y+.66, 0, .28, '#b3a98f', step=2)          # венчающий карниз
    def pil(g, x0, x1, y0=G0, y1=E-.2, z=.09): g.box(W, x0, x1, y0, y1, 0, z, BR, step=1)
    # уличная стена: узкие окна слева, широкие справа, подвал
    up = [(2.02, 2.88), (4.1, 4.95), (6.23, 7.07), (8.34, 9.22), (10.49, 11.38), (12.43, 13.32), (14.5, 15.42), (16.65, 17.55)]; upw = [(21.2, 22.62), (23.42, 24.74), (25.4, 26.74), (27.56, 28.87), (29.74, 31.0), (31.8, 33.05)]
    lo = [(1.98, 2.94), (3.95, 4.87), (6.14, 7.08), (8.4, 9.34), (10.5, 11.41), (12.6, 13.53), (14.67, 15.63), (16.76, 17.71)]; low = [(21.2, 22.5), (23.3, 24.6), (25.36, 26.62), (27.46, 28.72), (29.5, 30.74), (31.66, 32.84)]
    H = [win(f, (*x, 7.12, 9.0)) for x in up]+[win(f, (*x, 7.12, 9.18), (.52,), (.38, .68), True, cw=.07) for x in upw]+[win(f, (*x, 2.12, 4.05)) for x in lo]+[win(f, (*x, 2.12, 4.18), (.5,), (.36, .7), True, cw=.07) for x in low]
    bx = [2.03, 4.05, 6.2, 8.25, 10.3, 12.4, 14.55, 16.7, 21.4, 23.65, 25.8, 28.05, 30.25, 32.55]; H += [base(f, x, .12, .66, .95 if i < 8 else 1.1) for i, x in enumerate(bx)]
    f.wall(W, box(0, G0, L, E), BR, H, step=.8); PL = [(0, .42), (18.25, 19.45), (34.35, L)]; [pil(f, *p) for p in PL]; sp = [(a-.32, b+.32) for a, b in up+upw]; sl = [(a-.32, b+.32) for a, b in lo+low]
    belt(f, 0, L, .82, .98, .11, SN, [(x-.75, x+.75) for x in bx]); belt(f, 0, L, 1.86, 2.08, .13); belt(f, 0, L, 3.9, 4.06, .05, SN, [(a-.0, b+.0) for a, b in lo+low]); belt(f, 0, L, 6.92, 7.1, .1); belt(f, 0, L, 8.86, 9.03, .05, SN, up+upw); mid(f, 0, L, 5.25); crown(f, 0, L, 9.72)
    f.box('concrete', 0, L, .02-1.1, .06, 0, .1, '#6f655a', step=2)
    for (a, b), (c, d) in zip(lo+low, (lo+low)[1:]):
        if c-b < 2.0: m = (b+c)/2; frame(f, m-.2, m+.2, 2.45, 3.62)
    for (a, b), (c, d) in zip(up+upw, (up+upw)[1:]):
        if c-b < 2.0: m = (b+c)/2; frame(f, m-.2, m+.2, 7.42, 8.55)
    [frame(f, x-.22, x+.22, y, y+1.15) for x in (.95, 17.98, 18.85, 20.2) for y in (2.45, 7.42)]
    for a, b in lo+low+up+upw:
        y = 1.86 if (a, b) in lo+low else 6.92; [f.box(W, x, x+.22, y-.22, y, 0, .09, BR) for x in (a, b-.22)]
    for x in np.arange(3.45, L, 2.1): f.prism(W, Polygon([(x-.25, 5.1), (x+.25, 5.1), (x+.25, 4.75), (x+.1, 4.75), (x+.1, 4.95), (x-.1, 4.95), (x-.1, 4.75), (x-.25, 4.75)]), 0, .04, BL)
    # кондиционеры с трассами, короб вывески, номер, табличка
    def ac(x0, x1, y0, y1, dn=None):
        f.box('sign', x0, x1, y0, y1, .12, .46, '#d5d4ca'); m = x0+(x1-x0)*.42; r = min(.3, (y1-y0)*.42); f.prism('metal', ellipse(m, (y0+y1)/2, r, r, 20), .46, .47, '#8c8d88'); f.prism('metal', ellipse(m, (y0+y1)/2, r*.3, r*.3, 12), .47, .48, '#c2c1b8'); [f.box('metal', x, x+.03, y0-.12, y0, 0, .45, '#6f6d68') for x in (x0+.1, x1-.13)]
        if dn: f.tube('trim', [(dn, y0+.1, .06), (dn, .35, .1), (dn+.35, -.05, .3)], .03, '#d9d6cc', 6)
    ac(.45, 1.45, 4.25, 4.9, 1.0); ac(4.35, 5.25, 6.38, 6.95); ac(5.35, 6.1, 6.38, 6.9); ac(9.3, 10.25, 6.32, 6.88); ac(10.6, 11.4, 4.3, 4.85, 11.35); ac(12.35, 13.35, 4.28, 4.88, 13.4); ac(19.15, 20.2, 4.45, 5.15, 20.9); ac(26.72, 27.7, 6.28, 7.6); ac(26.8, 27.7, 4.4, 5.15, 26.95); ac(31.15, 32.1, 4.45, 5.02, 31.25); f.box('metalred', 24.68, 25.12, 4.5, 6.3, .1, .42, '#6b3340'); f.tube('trim', [(24.9, 4.5, .1), (24.9, .3, .1), (25.2, 0, .3)], .03, '#d9d6cc', 6)
    f.prism('sign', ellipse(.45, 3.62, .24, .22, 20), .1, .13, '#e6e8e6'); f.text('sign', '31', .45, 3.54, .2, .135, '#23304a', maxw=.3); f.box('sign', .55, 1.4, 2.95, 3.42, .04, .07, '#5f8f6e'); [f.box('sign', .75, 1.2, y, y+.03, .07, .073, '#dfe6d2') for y in (3.05, 3.12, 3.19, 3.26)]; f.lathe('metal', [(.02, 0), (.16, .05), (.17, .25), (.05, .32)], 13.9, .35, '#4d443f', 10, y=9.45)
    # левый щипец: кирпич до карниза, выше профлист под кирпич
    l = S(0, -D, 'l'); zr, dr = 15.45, -10.2; xr = D+dr; HL = [win(l, b, key=True) for b in ((18.35, 19.1, 7.12, 9.0), (16.15, 16.9, 7.12, 9.0))]+[win(l, b, key=False) for b in ((12.4, 13.7, 7.0, 8.15), (8.4, 9.2, 7.12, 9.0), (6.2, 6.9, 7.12, 9.0), (3.4, 4.1, 7.12, 9.0))]
    l.wall(W, box(0, G0, D, E), BR, HL, step=.9); [pil(l, *p) for p in ((D-.42, D), (11.0, 11.5), (0, .45))]; belt(l, 0, D, .82, .98, .1); belt(l, 0, D, 1.86, 2.08, .12); belt(l, 0, D, 6.92, 7.1, .1); belt(l, 11.5, D, 8.86, 9.03, .05, SN, [(18.35, 19.1), (16.15, 16.9)]); mid(l, 0, D, 5.25); crown(l, 0, D, 9.72); frame(l, D-1.05, D-.62, 7.42, 8.55); frame(l, 17.4, 17.85, 7.42, 8.55)
    gw = [box(x, y, x+w, y+.8) for x, y, w in ((14.9, 11.6, .9), (7.6, 12.6, .7), (6.1, 12.0, .7), (2.0, 11.0, .6))]; l.wall('prof', Polygon([(-.0, E), (D, E), (D+.35, E+.05), (xr, zr-.2), (-.35, E+.05)]), '#7f4a3f', gw, z=.1, step=1); [(l.face('dark', q, .02, '#3a2f2c'), l.prism('trim', q.buffer(.05, join_style=2).difference(q), .1, .13, '#8f6a5c'), [l.box('trim', q.bounds[0], q.bounds[2], y, y+.03, .05, .11, '#8f6a5c') for y in np.arange(q.bounds[1]+.1, q.bounds[3], .13)]) for q in gw]; l.box('metal', -.4, D+.4, E-.08, E+.12, .05, .42, '#54474a', step=2)
    # шиферная крыша: щипец слева, над задним корпусом выше свес и вальма
    o, er, ur, dfr, x1 = .5, 13.0, 51.25, -5.3, L+8.7; a = (zr-E-.05)/(o-dr); R0, R1 = Q(-o, dr, zr), Q(46.2, dr, zr); zf = zr-a*(dfr+o-dr); P = lambda c, m, *p: both(k, [Q(*q) for q in p], c, 'slate', '#6f6a66')
    P(SL, 0, (-o, o, E+.05), (L+.05, o, E+.05), (L+.05, dr, zr), (-o, dr, zr)); P(SL2, 0, (36, -D-o, E+.05), (-o, -D-o, E+.05), (-o, dr, zr), (36, dr, zr)); P(SL, 0, (x1-.05, dfr+o, zf), (ur+o, dfr+o, zf), (46.2, dr, zr), (x1-.05, dr, zr)); P(SL2, 0, (ur+o, -D-o, zf), (36, -D-o, zf), (36, dr, zr), (46.2, dr, zr)); P('#c3ccd0', 0, (ur+o, dfr+o, zf), (ur+o, -D-o, zf), (46.2, dr, zr), (46.2, dr, zr)); ridge(k, R0, R1, '#a9b3b8', .08); [ridge(k, Q(ur+o, d, zf), R1, '#a9b3b8', .07) for d in (dfr+o, -D-o)]
    f.box('metal', -o, L, E-.2, E+.03, o-.05, o+.02, U, step=2); f.quad('boards', (-o, E-.18, .2), (-o, E-.18, o), (L, E-.18, o), (L, E-.18, .2), '#4d3d38')
    for s, d in ((1, o), (-1, -D-o)): both(k, [Q(-o, d, E+.05), Q(-o, dr, zr), Q(-o, dr, zr-.28), Q(-o, d, E-.22)], '#54474a', 'metal', '#54474a')
    for u, d in ((14.4, -6.5), (26.5, -4.5), (30.5, -8.2)): z = zr-a*(d-dr); g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.lathe('zinc', [(.12, z-.3), (.12, z+.7), (.2, z+.72), (.02, z+.95)], 0, 0, '#c6cbcc', 10)
    f.quad('zinc', (32.9, E+.55, -.9), (L, E+.55, -.9), (L, E+2.0, -.9), (32.9, E+.75, -.9), '#d3d8da'); f.quad('zinc', (L, E+.55, -.92), (32.9, E+.55, -.92), (32.9, E+.75, -.92), (L, E+2.0, -.92), '#d3d8da')
    b = S(L, -D, 'b'); q = [win(b, (x, x+1.0, y, y+1.9), key=False) for x in np.arange(2, L-2, 3.6) for y in (2.1, 7.1)]; b.wall(W, box(0, G0, L, E), BR, q, step=1.2)
    # башня
    X, dT, TW, TD, TE = L, 1.7, 8.7, 13.3, 15.95; g = S(X, dT, 'f'); r, tl, tb = S(X+TW, dT, 'r'), S(X, dT-TD, 'l'), S(X+TW, dT-TD, 'b'); c3 = (1.85, 4.12, 6.42)
    H = [win(g, (c-.62, c+.62, 2.1, 5.7), (.5,), (.17, .33, .5, .66, .83), True) for c in c3]+[win(g, (c-.42, c+.42, 8.85, 10.42), (.33, .66), (.33, .75), False, '#b7b3a4') for c in c3]+[win(g, (c+s*.55-.22, c+s*.55+.22, 12.85, 14.05), (), (.7,), key=False) for c in c3 for s in (-1, 1)]+[base(g, c, .1, .6, .9) for c in c3]
    g.wall(W, box(0, G0, TW, TE), BR, H, step=.8); [g.box('concrete', c-.6, c+.6, 8.62, 8.84, 0, .12, SN) for c in c3]
    HR = [win(r, (1.4, 2.25, 8.85, 10.42), (.5,), (.33, .75))]; r.wall(W, box(0, G0, TD, TE), BR, HR, step=.9); tl.wall(W, box(0, 5, TD, TE), BR, [], step=.9); l2 = S(X, 0, 'l'); l2.wall(W, box(0, G0, dT, E), BR, [], step=.6); tb.wall(W, box(0, 9, TW, TE), BR, [], step=1)
    TL = [(g, 0, TW, [(c-.62, c+.62) for c in c3], [(c-.42, c+.42) for c in c3], c3), (r, 0, 1.55, [], [(1.4, 2.25)], ()), (l2, 0, dT, [], [], ())]
    for g_, a0, a1, c1, c2, bs in TL:
        belt(g_, a0, a1, .72, .92, .12, SN, [(c-.67, c+.67) for c in bs]); belt(g_, a0, a1, 1.82, 2.05, .13); belt(g_, a0, a1, 3.92, 4.1, .05, SN, c1); teeth(g_, a0, a1, 5.25, .19, .1, .2, '#b09d8c') if g_ is not g else None; g_.box('concrete', a0, a1, -1.1, .06, 0, .1, '#6f655a', step=2)
    for g_, w in ((g, TW), (r, TD), (tl, TD), (tb, TW)):
        e = g_ is tl; belt(g_, 0, w, 10.36, 10.62, .06, SN, [(c-.42, c+.42) for c in c3] if g_ is g else [(1.4, 2.25)] if g_ is r else []) if g_ in (g, r) else None
        for y in (7.2, 12.1): g_.box(W, 0, w, y-.35, y-.2, 0, .08, BL, step=2); g_.box(W, 0, w, y-.2, y, 0, .16, BR, step=2); g_.quad('concrete', (0, y, .22), (w, y, .22), (w, y+.2, 0), (0, y+.2, 0), '#b9b2a2' if y > 7.2 else '#a59d8f'); g_.box('concrete', 0, w, y-.04, y, .1, .22, '#b9b2a2', step=2)
        teeth(g_, 0, w, 14.75, .14, .08, .3); teeth(g_, .15, w, 14.89, .1, .11, .3); g_.box(W, 0, w, 15.0, 15.2, 0, .15, BL, step=2); g_.box(W, 0, w, 15.2, 15.4, 0, .24, BR, step=2); g_.box('concrete', 0, w, 15.4, 15.5, 0, .33, '#c2b9a4', step=2); g_.box(W, 0, w, 15.5, TE, 0, .22, BD, step=2)
        [pil(g_, *p, 0 if g_ in (g, r) else 7, 7, .06) for p in ((0, .5), (w-.5, w))]; [pil(g_, *p, 12.3, 15.0, .07) for p in ((0, .55), (w-.55, w))]
        n = 3 if w < 10 else 4; [pil(g_, w*i/n-.2, w*i/n+.2, 12.3, 15.0, .08) for i in range(1, n)]; [[g_.box(W, w*i/n-.22, w*i/n+.22, y, y+.14, 0, .14, BL) for y in (14.0, 14.3, 14.6)] for i in range(1, n)]
        if g_ is not g: [frame(g_, w*i/n+.5, w*(i+1)/n-.5, 12.75, 14.5) for i in range(n)]
    for i in range(3): g.prism(W, Polygon([(c3[i]-.7, 6.55), (c3[i]+.7, 6.55), (c3[i]+.7, 6.35), (c3[i]+.2, 6.35), (c3[i], 6.2), (c3[i]-.2, 6.35), (c3[i]-.7, 6.35)]), 0, .05, BL)
    ot, zt = .4, 17.55; um = X+TW/2; T0, T1 = Q(um, dT-1.1, zt), Q(um, dT-TD+1.1, zt); cT = [Q(X-ot, dT+ot, TE+.02), Q(X+TW+ot, dT+ot, TE+.02), Q(X+TW+ot, dT-TD-ot, TE+.02), Q(X-ot, dT-TD-ot, TE+.02)]; tin(k, [cT[0], cT[1], T0], '#c3cacd', '#5f676b', .6); tin(k, [cT[1], cT[2], T1, T0], '#c0c8cb', '#5f676b', .6); tin(k, [cT[2], cT[3], T1], '#a9b3b7', '#5f676b', .6); tin(k, [cT[3], cT[0], T0, T1], '#9ba7ad', '#5f676b', .6); [ridge(k, p, q, '#aab4b8', .05) for p, q in ((T0, T1), (cT[0], T0), (cT[1], T0))]
    for g_, w in ((S(X-ot, dT+ot, 'f'), TW+2*ot), (S(X+TW+ot, dT+ot, 'r'), TD+2*ot), (S(X-ot, dT-TD-ot, 'l'), TD+2*ot)): g_.box('metal', 0, w, TE-.1, TE+.05, -.05, .02, '#5b5350', step=2); g_.box('boards', 0, w, TE-.1, TE-.06, -.5, 0, '#5d5049', step=2)
    p = Frame(k, Q(um, dT-.25, 0)[:2], f.t, Z); p.box(W, -.85, .85, TE-.1, 16.9, -.35, .35, BR, back=True); p.box(W, -.95, .95, 16.5, 16.65, -.43, .43, BL, back=True); p.box(W, -.55, .55, 16.9, 17.75, -.32, .32, BR, back=True); p.box(W, -.68, .68, 17.35, 17.5, -.42, .42, BL, back=True); p.box('zinc', -.7, .7, 17.75, 17.82, -.44, .44, '#aeb5b6', back=True); [p.box(W, s*.75-.14, s*.75+.14, 16.9, 17.3, -.28, .28, BL, back=True) for s in (-1, 1)]
    g_ = Frame(k, Q(um+2.2, dT-6.2, 0)[:2], f.t, Z); g_.box('zinc', -.2, .2, 16.4, 18.1, -.2, .2, '#b4babb', back=True); g_.box('zinc', -.28, .28, 18.2, 18.27, -.28, .28, '#8f979b', back=True); [g_.box('metal', x-.02, x+.02, 18.05, 18.22, -.18, .18, '#4a4e50', back=True) for x in (-.17, .17)]; [f.tube('metal', [(X+6.6, z, dT-9), (X+6.6, z+.01, dT-7.9)], .012, '#4a4a4c', 4) for z in (18.3, 18.6, 18.9)]; f.tube('metal', [(X+6.6, 16.6, dT-8.4), (X+6.6, 19.0, dT-8.4)], .02, '#4a4a4c', 5)
    # задний корпус: стена над мансардой и правая с четырьмя высокими окнами
    zE = zf-.12; g = S(x1, dfr, 'f'); w = ur-x1; qs = [win(g, (x, x+.95, 8.6, 10.9), (.5,), (.25, .5, .75)) for x in (1.2, 3.35)]+[win(g, (w-2.35, w-1.55, 8.6, 10.9), (.5,), (.25, .5, .75))]; g.wall(W, box(0, 4, w, zE), BR, qs, step=.9); r = S(ur, dfr, 'r'); wr = D+dfr; xs = (2.4, 5.1, 7.85, 10.5); q = [win(r, (x, x+1.12, 7.2, 10.9), (.33, .66), (.2, .4, .6, .8)) for x in xs]; r.wall(W, box(0, G0, wr, zE), BR, q, step=.9); b = S(ur, -D, 'b'); b.wall(W, box(0, G0, ur-L, zE), BR, [win(b, (x, x+1.1, 7.2, 10.8), key=False) for x in (3, 7, 11)], step=1.2); S(36, -D, 'l').wall(W, box(0, E-1, 10, zE+.2), BR, [], step=2)
    for g_, w_, c_ in ((g, w, [(1.2, 2.15), (3.35, 4.3), (w-2.35, w-1.55)]), (r, wr, [(x, x+1.12) for x in xs]), (b, ur-L, [])):
        belt(g_, 0, w_, 10.72, 10.92, .06, SN, c_); belt(g_, 0, w_, 6.9, 7.12, .1); crown(g_, 0, w_, zE-.8); [pil(g_, *p, 6, zE-.5, .08) for p in ((0, .5), (w_-.5, w_))]
    [pil(r, x-.72, x-.42, 7.1, 12.2, .07) for x in xs[1:]]; r.box(W, 0, wr, 5.2, 5.4, 0, .1, BL, step=2)
    for g_, w_ in ((S(x1, dfr+o, 'f'), ur+o-x1), (S(ur+o, dfr+o, 'r'), D+dfr+2*o)): g_.box('metal', 0, w_, zf-.24, zf+.02, -.05, .03, U, step=2); g_.box('boards', 0, w_, zf-.24, zf-.2, -.48, 0, '#4d3d38', step=2)
    r.tube('metal', [(.6, 8.0, .02), (1.0, 8.45, .5)], .015, '#2f2d2c', 4)
    # крыло с мансардой
    dW, MW, e0 = .2, 7.5, 5.9; g = S(x1, dW, 'f'); lw = [(2.04, 2.96, 2.1, 3.98), (4.02, 5.0, 2.1, 3.98)]; H = [win(g, b_, (.33, .66), (.2, .42, .68), True, '#cfcbb9', gl='#7b8486', cw=.045) for b_ in lw]+[base(g, x, .12, .66, .9) for x in (2.4, 4.6)]; g.wall(W, box(0, G0, MW, e0), BR, H, step=.7); [pil(g, *p, G0, 5.6, .07) for p in ((6.55, MW),)]
    belt(g, 0, MW, .94, 1.1, .1, SN, [(1.73, 3.07), (3.93, 5.27)]); belt(g, 0, MW, 1.86, 2.08, .13); belt(g, 0, MW, 3.94, 4.12, .05, SN, [b_[:2] for b_ in lw]); mid(g, 0, MW, 5.2); [frame(g, x, x+.42, 2.45, 3.62) for x in (1.1, 3.28, 5.7, 6.85)]; g.tube('metal', [(.85, 5.1, .08), (.85, G0, .08)], .05, '#2d2b2d', 8); g.box('concrete', 0, MW, -1.1, .1, 0, .09, '#6f655a', step=2)
    zt, dt = 9.15, -1.9; V = lambda u, d, z: Q(x1+u, d, z); T_ = '#98a4a9'; tin(k, [V(0, dW+.25, e0), V(MW+.1, dW+.25, e0), V(6.0, dt, zt), V(0, dt, zt)], T_, '#5f676b', .9); tin(k, [V(MW+.1, dW+.25, e0), V(MW+.1, dfr, e0), V(6.0, dfr, zt), V(6.0, dt, zt)], '#a6b0b4', '#5f676b', .9); both(k, [V(0, dt, zt), V(6.0, dt, zt), V(6.0, dfr, zt+.15), V(0, dfr, zt+.15)], '#9aa5aa', 'metal', '#5f676b'); ridge(k, V(MW+.1, dW+.25, e0), V(6.0, dt, zt), '#87939a', .05); g.box('metal', 0, MW+.1, e0-.05, e0+.02, .2, .28, '#6d7478', step=2)
    def lucarne(h, x, y0, bk):                                                                                                                     # жестяное слуховое окно с кровелькой-щипцом
        a0, a1, y1 = x-.46, x+.46, y0+1.3; q = box(a0, y0, a1, y1); h.wall('zinc', box(a0-.2, y0-.3, a1+.2, y1+.1), '#8d989d', [q], step=1); win(h, (a0, a1, y0, y1), (.5,), (.68,), key=False, cw=.07); h.prism('trim', q.buffer(.05, join_style=2).difference(q), 0, .04, WH); h.prism('boards', Polygon([(a0-.2, y1+.05), (a1+.2, y1+.05), (a1+.2, y1+.18), (x, y1+.75), (a0-.2, y1+.18)]), -.02, .02, '#8a7d6c'); [h.box('zinc', *c_, y0-.6, y1+.15, -bk, 0, '#828d92', back=True) for c_ in ((a0-.22, a0-.18), (a1+.18, a1+.22))]
        for s in (-1, 1): p_ = [h.W([v])[0] for v in ((x+s*.95, y1+.02, .28), (x, y1+.85, .28), (x, y1+.85, -bk-.3), (x+s*.95, y1+.02, -bk-.3))]; both(k, p_, '#87939a', 'zinc', '#6d7478'); h.prism('zinc', Polygon([(x+s*.95, y1-.1), (x, y1+.72), (x, y1+.86), (x+s*.95, y1+.04)]), .25, .3, '#6f7a80')
    [lucarne(S(x1, -.35, 'f'), x, 6.72, 1.7) for x in (2.05, 4.3)]; lucarne(S(x1+MW-.45, 0, 'r'), 3.0, 6.72, 1.3)
    # пристройка с двумя пыльными окнами, козырёк из профлиста
    AN = 12.75; xw = [(7.98, 8.92), (9.72, 10.66)]; H = [win(g, (*x, 2.5, 4.15), (.33, .66), (.3, .66), True, '#8d8b84', key=False, gl='#a7a793', cw=.05) for x in xw]; g.wall(W, box(MW, G0, AN, 5.6), BL, H, step=.7); [g.box('concrete', a-.1, b_+.1, 2.25, 2.48, 0, .1, SN) for a, b_ in xw]; [pil(g, *p, G0, 5.3, .06) for p in ((AN-.75, AN),)]; [frame(g, x, x+.42, 2.6, 3.6) for x in (7.6, 9.1, 10.85, 11.5)]; g.box(W, MW, AN, 5.1, 5.25, 0, .06, BL, step=2); teeth(g, MW, AN, 5.25, .14, .1, .2)
    for a, b_ in xw: g.prism(W, Polygon([(a-.05, 4.12), (b_+.05, 4.12), (b_+.25, 4.6), (a-.25, 4.6)]).difference(arc(a, b_, 2.5, 4.15)), 0, .03, BR); g.box(W, a-.15, b_+.15, 1.95, 2.05, 0, .06, BR); [g.box(W, x, x+.18, 1.75, 1.95, 0, .06, BR) for x in (a-.1, b_-.08)]
    r = S(x1+AN, dW, 'r'); wA = dW-dfr+.6; q = [box(1.9, 2.55, 3.0, 3.0), box(4.0, 2.55, 4.9, 3.0)]; r.wall(W, box(0, G0, wA, 5.9), '#8f6351', q, step=.7); [(r.edges(W, x, -.2, 0, BD, inward=True), r.face('dark', x, -.2, '#22262a')) for x in q]; r.box('concrete', 1.6, 5.1, 3.0, 3.15, 0, .04, SN); r.box('zinc', 0, wA, 5.45, 5.95, .01, .05, '#a9b1b4', step=2); r.tube('metal', [(1.1, 2.2, .12), (1.1, 3.9, .12), (3.9, 3.9, .12), (3.9, 4.3, .12)], .05, '#a5584c', 7); r.tube('zinc', [(4.1, 4.2, .2), (4.1, 7.2, .2)], .1, '#d9dcdc', 10)
    both(k, [V(MW-.1, dW+.55, 5.95), V(AN+.4, dW+.55, 5.95), V(AN+.4, -5.9, 6.35), V(MW-.1, -5.9, 6.35)], '#b7c0c3', 'prof', '#7d868a'); h = S(x1+MW-.1, dW+.55, 'f'); h.box('prof', 0, AN-MW+.5, 5.68, 6.0, -.04, .02, '#a4adb1', step=2); h.box('boards', 0, AN-MW+.5, 5.6, 5.68, -.55, -.02, '#7a756c', step=2); S(x1+AN+.4, dW+.55, 'r').box('metal', 0, 6.4, 5.9, 6.05, -.04, .02, '#6b4a42', step=2)
    # розовая проходная слева: баннер, окно, дверь с козырьком, жестяной верх, вазоны
    PW = 5.6; g = S(-PW, .05, 'f'); PK = '#c4aaa0'; wq, dq = box(.2, .82, 1.95, 2.8), box(3.3, .15, 4.3, 2.2); g.wall('plaster', box(0, G0, PW, 4.45), PK, [wq, dq], step=.6); g.edges('trim', wq, -.12, 0, WH, inward=True); hq = wq.buffer(-.06, join_style=2); g.face('glassl', hq, -.1, '#7d7f7b'); g.prism('trim', wq.difference(hq), -.1, -.03, WH); [g.box('trim', x-.035, x+.035, .85, 2.78, -.1, -.03, WH) for x in (.72, 1.42)]; g.box('trim', .22, 1.93, 2.2, 2.27, -.1, -.03, WH); g.box('trim', .22, 1.93, 1.5, 1.55, -.1, -.03, WH); g.box('trim', .15, 2.0, .74, .82, 0, .1, WH)
    g.edges('metal', dq, -.1, 0, '#4a3a36', inward=True); g.face('metal', dq, -.08, '#4f3d3a'); g.box('metal', 3.42, 3.46, 1.1, 1.25, -.08, -.03, '#b9b3a8'); both(k, [g.W([v])[0] for v in ((3.05, 2.62, .02), (4.75, 2.62, .02), (4.75, 2.4, .75), (3.05, 2.4, .75))], '#8f8a72', 'prof', '#6b6757'); [g.tube('iron', [(x, 1.85, .03), (x, 2.45, .65)], .015, '#3a3634', 5) for x in (3.15, 4.65)]
    g.box('zinc', 0, PW, 4.45, 5.25, 0, .06, '#c3cbcf', step=.7); [g.prism('zinc', Polygon([(x, 4.5), (x+.25, 4.5), (x+.12, 5.2), (x-.1, 5.2)]), .06, .075, c_) for x, c_ in zip(np.arange(.3, PW-.3, .55), ('#dde3e6', '#aab4b9')*6)]; g.box('metal', -.1, PW, 5.25, 5.36, -.1, .4, '#4b4644', step=2)
    g.box('sign', .3, 4.55, 3.05, 4.32, .02, .05, '#3f8fc6'); g.box('sign', 1.6, 4.55, 3.05, 4.32, .05, .052, '#9a9fc6'); g.box('sign', 1.6, 4.55, 3.05, 3.38, .052, .054, '#c9d3e4'); g.prism('sign', ellipse(.95, 3.78, .42, .42, 28), .052, .056, '#23357f'); g.prism('sign', shapely.union_all([ellipse(.95, 3.66, .17, .15, 16), Polygon([(.79, 3.7), (1.11, 3.7), (.98, 4.08)])]), .056, .06, '#d9b93a'); g.text('sign', '1901', .95, 3.12, .22, .056, '#f1f3f5', maxw=.8); g.text('sign', 'АО «ВЕЛИКОУСТЮГСКИЙ', 2.98, 3.92, .24, .056, '#2a2350', maxw=2.65); g.text('sign', 'ЛИКЕРО-ВОДОЧНЫЙ ЗАВОД»', 2.98, 3.58, .22, .056, '#2a2350', maxw=2.65); g.text('sign', 'Вековые традиции работы на результат!', 3.05, 3.16, .14, .056, '#2a2350', maxw=2.8); r_ = np.random.default_rng(5); [g.prism('sign', ellipse(a_, b_, .06, .06, 9), .054, .058, c_) for a_, b_, c_ in zip(r_.uniform(4.4, 4.52, 10), r_.uniform(3.4, 4.2, 10), ('#b4283a', '#c8404a')*8)]
    g.box('sign', 2.12, 3.02, 1.42, 1.95, .02, .04, '#d8c6a0'); [g.box('sign', 2.16+.21*i, 2.34+.21*i, 1.46, 1.8, .04, .045, ('#c3d3d6', '#a9c98a', '#c3d3d6', '#c9d6da')[i]) for i in range(4)]; g.box(W, -.35, 2.45, G0, .42, .1, .55, '#96584a', back=True); r_ = np.random.default_rng(9); [g.lathe('cloth', [(.01, -.05), (.05, -.02), (.045, .03), (.01, .05)], x, z_, c_, 6, y=y) for x, z_, y, c_ in zip(r_.uniform(-.25, 2.35, 260), r_.uniform(.15, .5, 260), r_.uniform(.45, .8, 260), ('#4f7a34', '#5f8a3c', '#a5382a', '#c2602c', '#577f38', '#c79a2c', '#4a7030')*38)]
    sl_ = S(-PW, -13.2, 'l'); sl_.wall('plaster', box(0, G0, 13.25, 5.0), PK, [], step=1); S(0, -13.2, 'b').wall(W, box(0, G0, PW, 6.0), BR, [], step=1); both(k, [Q(-PW-.3, .5, 5.36), Q(.05, .5, 5.3), Q(.05, -13.4, 6.6), Q(-PW-.3, -13.4, 6.6)], '#8fb0c4', 'prof', '#6b6f70'); f.quad('zinc', (-1.6, 5.4, .1), (0, 5.4, .1), (0, 5.95, .1), (-1.6, 5.42, .1), '#cfd8dc'); h = S(-PW-1.15, -.25, 'f'); h.box('prof', 0, 1.15, G0, 3.55, -.05, .02, '#8f9aa1', back=True); g.tube('zinc', [(-.5, 4.55, .1), (.3, 4.3, .15), (.35, 3.55, .15)], .06, '#c3c9cb', 8)
    # кирпичная тумба наискось у въезда, урна
    p0, p1 = Q(1.3, 2.8, 0)[:2], Q(3.0, 4.15, 0)[:2]; w = float(np.hypot(*(p1-p0))); g = Frame(k, p0, (p1-p0)/w, Z); g.box(W, 0, w, G0, .95, -.45, 0, '#85584a', back=True); g.box('concrete', -.05, w+.05, .95, 1.02, -.5, .05, '#a79b88', back=True); f.box('metal', -2.75, -2.35, .25, .75, .55, .85, '#6d8494', back=True); [f.box('metal', x, x+.03, G0, .3, .6, .8, '#4a4a4c', back=True) for x in (-2.75, -2.38)]
    # кирпичная ограда до углового корпуса и сарай под бурой кровлей с красной дверью
    f.box(W, 56.25, 62.9, G0, 2.5, -.45, -.2, BR, step=1, back=True); f.box(W, 56.25, 62.9, 1.5, 1.62, -.2, -.14, BL, step=2); f.box('zinc', 56.2, 62.9, 2.5, 2.6, -.55, -.08, '#aeb5b6', back=True, step=2); g = S(62.9, -.45, 'f'); q = arc(1.6, 2.6, .1, 2.1, .1); g.wall(W, Polygon([(0, G0), (3.35, G0), (3.35, 3.2), (0, 2.5)]), BR, [q], step=.7); g.edges(W, q, -.15, 0, BD, inward=True); g.face('metal', q, -.12, '#6b3732'); [g.box(W, x, x+.35, G0, 2.5, 0, .1, BR) for x in (0, 1.0, 2.9)]; S(62.9, -8.35, 'l').wall(W, box(0, G0, 7.9, 2.5), BR, [], step=1); both(k, [Q(62.55, -.1, 2.52), Q(66.25, -.1, 3.3), Q(66.25, -8.35, 3.3), Q(62.55, -8.35, 2.52)], '#6e4a42', 'metal', '#4b3a36')


def b31u(k):
    """Угол Красной и Кирова: старый кирпичный угловой корпус завода (щипец с полукруглым окном, красная дверь, ворота с жалюзи) и длинный двухэтажный склад вдоль Кирова с глухими нишами, белёными сухарями, широким свесом на деревянных кронштейнах, в торце низкая пристройка под бурым железом.
    Решено по 46.291000,60.767480 на 315 и 5 (2025-08) с остатком 0-5 px, контур карты и спутник; фасад к Красной по 46.290440,60.767556 на 62 и 46.290825,60.767381 на 355, торец по 46.291650,60.767900 на 350. Стена во двор видна только сверху."""
    Z = ZB['b31u']; f, Q, S = wall_frame(k, (-688.96, 802.73), 132.35, Z); G0, W = -1.4, 'brickp'; BR, BD, BL, SN, WD = '#7a4c3d', '#6a4135', '#875744', '#928a78', '#5b4a36'; L, D, E = 6.0, 11.2, 4.1; DK, RD = '#5d4643', '#6a3632'
    arc = lambda x0, x1, y0, y1, r=.12: shapely.union_all([box(x0, y0, x1, y1-r), ellipse((x0+x1)/2, y1-r, (x1-x0)/2, r, 14)])
    def niche(g, q, d=.12, c=BR, key=True, mat=W):
        x0, y0, x1, y1 = q.bounds; g.edges(W, q, -d, 0, BD, inward=True); g.face(mat, q, -d, c); m = (x0+x1)/2
        if key: g.prism('concrete', Polygon([(m-.09, y1), (m+.09, y1), (m+.13, y1+.5), (m-.13, y1+.5)]), 0, .05, SN); g.prism(W, Polygon([(x0, y1), (m-.1, y1), (m-.13, y1+.45), (x0-.28, y1+.45)]), 0, .015, BL); g.prism(W, Polygon([(m+.1, y1), (x1, y1), (x1+.28, y1+.45), (m+.13, y1+.45)]), 0, .015, BL)
        return q
    def teeth(g, x0, x1, y, h=.16, d=.1, st=.26, c=BL): [g.box(W, x, x+st*.5, y, y+h, 0, d, c) for x in np.arange(x0+.05, x1-st*.4, st)]
    def cornice(g, x0, x1): teeth(g, x0, x1, 3.62, .18, .12, .22, '#a99685'); g.box(W, x0, x1, 3.8, 3.92, 0, .15, BL, step=2); g.box(W, x0, x1, 3.92, 4.1, 0, .22, BR, step=2); [g.box(W, x, x+.38, 3.32+.1*(i % 2), 3.42+.1*(i % 2), 0, .06, BL) for i, x in enumerate(np.arange(x0+.1, x1-.4, .4))]
    # угловой корпус: фасад к Красной с ризалитом и щипцом
    r0, r1 = 1.9, 4.0; m = (r0+r1)/2; door, wq = box(m-.72, .15, m+.72, 2.1), arc(m-.38, m+.38, 2.46, 2.8, .1); half = shapely.union_all([ellipse(m, 4.12, .44, .4, 22).intersection(box(0, 4.12, 9, 9))]); P = Polygon([(r0, G0), (r1, G0), (r1, 4.72), (m, 5.45), (r0, 4.72)])
    f.wall(W, box(0, G0, r0, E), BR, [], step=.6); f.wall(W, box(r1, G0, L, E), BR, [], step=.6); g = S(r0, .13, 'f'); mv = lambda q: affinity.translate(q, -r0, 0); g.wall(W, mv(P), BR, [mv(q) for q in (door, wq, half)], step=.5)
    for s, x in (('l', r0), ('r', r1)): S(x, 0 if s == 'l' else .13, s).wall(W, box(0, G0, .13, 4.72), BR, [], step=1)
    for q, d, c, mt in ((mv(door), .12, RD, 'metal'), (mv(wq), .25, '#221d1b', 'dark'), (mv(half), .3, '#2a2422', 'dark')): g.edges(W, q, -d, 0, BD, inward=True); g.face(mt, q, -d, c)
    g.prism(W, mv(half).buffer(.2).difference(mv(half)).intersection(box(0, 4.12, 9, 9)), 0, .05, BL); g.text('sign', '10-кл', m-r0, 1.55, .15, -.115, '#c2a53a', maxw=.6); g.text('sign', '01-Кат', m-r0, 1.05, .15, -.115, '#c2a53a', maxw=.6); g.box('concrete', m-r0-.95, m-r0+.95, 2.1, 2.24, 0, .03, SN); [g.prism(W, Polygon([(m-r0+s*1.05, 4.62), (m-r0, 5.35), (m-r0, 5.22), (m-r0+s*1.05, 4.48)]), 0, .1, BL) for s in (-1, 1)]; [g.box(W, x, x+.16, 4.5+.62*(1-abs(x+.08-m+r0)/1.05), 4.64+.62*(1-abs(x+.08-m+r0)/1.05), 0, .08, BL) for x in np.arange(.05, 2.0, .28)]
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b')
    nq = [box(2.42, .95, 3.12, 2.72), arc(3.94, 4.75, 1.02, 2.86), arc(7.28, 8.1, 1.0, 2.82), arc(9.02, 9.84, .95, 2.8)]; gate = box(4.99, .15, 6.61, 3.1); r.wall(W, box(0, G0, D, E), BR, nq+[gate], step=.7); [niche(r, q, .14, BD if i == 3 else BR) for i, q in enumerate(nq)]; r.edges(W, gate, -.12, 0, BD, inward=True); r.face('metal', gate, -.1, DK); r.box('metal', 5.78, 5.82, .15, 2.4, -.1, -.07, '#463431'); [r.box('metal', 5.02, 6.58, y, y+.05, -.1, -.05, '#4d3a37') for y in np.r_[np.arange(2.45, 3.08, .09), np.arange(.2, .6, .1)]]
    [r.box('concrete', a-.12, b_+.12, y-.14, y, 0, .1, SN) for a, b_, y in ((3.94, 4.75, 1.02), (7.28, 8.1, 1.0), (9.02, 9.84, .95))]; [r.box(W, x, x+.28, .6, 3.3, 0, .05, BR) for x in (3.45, 4.8, 6.75, 8.35, 8.6, 10.1)]
    for g, w in ((f, L), (r, D), (l, D)):
        for x0, x1 in (((0, r0), (r1, L)) if g is f else ((0, w),)): cornice(g, x0, x1); [g.box(W, x0, x1, y, y+.07, 0, .04, BD, step=1) for y in (2.2, 2.62)] if g is not r else [g.box(W, a, b_, y, y+.07, 0, .04, BD) for y in (2.2, 2.62) for a, b_ in ((0, 2.2), (10.2, D))]
        [g.box(W, *p, G0, 3.6, 0, .07, BR, step=1) for p in ((0, .45), (w-.45, w))]; g.box(W, 0, w, G0, .5, 0, .06, BD, step=1) if g is l else None
    lq = [box(D-3.9, .1, D-2.7, 2.1), box(D-2.1, 1.0, D-1.4, 2.35)]; l.wall(W, box(0, G0, D, E), BR, lq, step=.8); niche(l, lq[0], .1, RD, False, 'metal'); niche(l, lq[1], .1)
    r.box('sign', 1.2, 1.62, 2.5, 2.92, .02, .04, '#e3e5e3'); r.text('sign', '31', 1.41, 2.6, .24, .045, '#2b2b2f', maxw=.34); r.box('sign', 1.2, 1.62, 2.36, 2.47, .02, .04, '#dfe1df')
    o, ze, zr = .32, 4.12, 5.5; TN = '#9aa3a7'; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D, ze), Q(-o, -D, ze)]; R0, R1 = Q(L/2, -2.9, zr), Q(L/2, -D, zr); tin(k, [c[0], c[1], R0], '#a3acb0', '#5f676b', .6); tin(k, [c[1], c[2], R1, R0], TN, '#5f676b', .6); tin(k, [c[3], c[0], R0, R1], '#a9b2b5', '#5f676b', .6); [ridge(k, p, q, '#8b9498', .05) for p, q in ((R0, R1), (c[0], R0), (c[1], R0))]
    for g, w in ((S(-o, o, 'f'), L+2*o), (S(L+o, o, 'r'), D+o), (S(-o, -D, 'l'), D+o)): g.box('zinc', 0, w, ze-.07, ze+.03, -.04, .02, '#6f777b', step=2); g.box('boards', 0, w, ze-.05, ze-.02, -o, 0, '#6f6a62', step=2)
    for s in (-1, 1): p = [Q(m+s*1.25, .42, 4.72), Q(m, .42, 5.6), Q(m, -2.9, 5.6), Q(m+s*1.25, -2.9, 4.72)]; both(k, p, '#a3acb0', 'metal', '#5f676b'); S(m, .42, 'f').prism('zinc', Polygon([(s*1.25, 4.58), (0, 5.46), (0, 5.62), (s*1.25, 4.74)]), 0, .03, '#7f898d'); w_ = S(m+s*1.05, .1 if s > 0 else -2.6, 'r' if s > 0 else 'l'); w_.wall(W, box(0, 4.0, 2.7, 4.7), BR, [], step=1)
    # длинный склад: x считается от угла Красной вдоль Кирова
    X0, X1, u0, u1, H = D, 69.8, -4.9, 6.1, 7.35; um, zt = (u0+u1)/2, 9.1; R, LL, FF, BB = S(u1, 0, 'r'), S(u0, -X1, 'l'), S(u0, -X0, 'f'), S(u1, -X1, 'b'); ch = 18.75; pt = 2.33
    B1 = [20.65+2.2*i for i in range(8)]; B2 = [42.0+2.25*i for i in range(8)]; B3 = [61.6+2.2*i for i in range(4)]; C = B1+B2+B3; PIL = [(ch, 19.55), (37.6, 40.7), (59.0, 60.3), (69.3, X1)]
    lo, up = [box(c_-.48, 1.0, c_+.48, 2.27) for c_ in C], [box(c_-.48, 5.3, c_+.48, 6.48) for c_ in C]; wn = [box(13.07, 5.2, 13.95, 6.5), box(15.9, 5.2, 16.8, 6.5)]
    R.wall(W, box(X0, G0, ch, H), '#835443', wn, step=.8); R.wall(W, box(ch, G0, X1, H), BR, lo+up, step=1); [niche(R, q, .1) for q in lo+up]; [R.box('concrete', c_-.5, c_+.5, 5.14, 5.3, 0, .06, SN) for c_ in C]
    def pw(g, q, bars=True): x0, y0, x1, y1 = q.bounds; g.edges(W, q, -.14, 0, BD, inward=True); h = q.buffer(-.06, join_style=2); g.prism('trim', q.difference(h), -.13, -.07, '#dcdedb'); g.face('glassl', h, -.12, '#5c676d'); g.box('trim', x0+(x1-x0)*.45, x0+(x1-x0)*.45+.05, y0+.05, y1-.05, -.12, -.07, '#dcdedb'); g.box('concrete', x0-.2, x1+.2, y1+.03, y1+.22, 0, .05, '#cfcac0'); g.box('zinc', x0-.05, x1+.05, y0-.05, y0, 0, .08, '#8f9799'); [g.tube('metal', [(x0+(x1-x0)*i/9, y0+.02, .03), (x0+(x1-x0)*i/9, y1-.02, .03)], .008, '#3a3634', 4) for i in range(10)] if bars else None
    [pw(R, q) for q in wn]; [R.box('concrete', a, b_, 2.26, 2.42, 0, .02, '#c4beb2') for a, b_ in ((12.95, 14.2), (15.8, 17.05))]; R.box('concrete', X0, ch, 4.3, 4.5, 0, .05, SN, step=2); R.box(W, X0, ch, 4.05, 4.2, 0, .1, BL, step=2); [R.box(W, x, x+.3, 3.62+.13*(i % 2), 3.76+.13*(i % 2), 0, .07, BL) for i, x in enumerate(np.arange(X0+.1, ch-.3, .32))]
    for a, b_ in zip(PIL, PIL[1:]):
        x0, x1 = a[1], b_[0]; cs = [c_ for c_ in C if x0 < c_ < x1]; [R.box('concrete', x, x+.13, 3.62, 3.76, 0, .1, '#cdc4b4') for x in np.arange(x0+.1, x1-.1, .37)]; [R.box('concrete', x-.05, x+.18, 3.74, 3.82, 0, .12, '#cdc4b4') for x in np.arange(x0+.1, x1-.1, .37)]; R.box('concrete', x0, x1, .8, 1.0, 0, .07, SN, step=2)
        e_ = [x0]+[v for c_ in cs for v in (c_-.48, c_+.48)]+[x1]; [R.box('concrete', e_[i], e_[i+1], 2.05, 2.26, 0, .05, SN) for i in range(0, len(e_), 2)]
        for c_ in cs: R.box(W, c_-.85, c_+.65, 3.28, 3.34, 0, .05, BD); R.box(W, c_+.65, c_+1.2, 3.04, 3.1, 0, .05, BD); [R.box(W, c_+s*.78-.09, c_+s*.78+.09, 4.45, 6.95, 0, .09, BR) for s in (-1, 1)]
    [R.box(W, *p, G0, 3.95, 0, .1, BR, step=1) for p in PIL]; R.box(W, ch, X1, 3.84, 3.98, 0, .12, BL, step=2); R.box(W, ch, X1, 3.98, 4.16, 0, .2, BR, step=2); R.quad('concrete', (ch, 4.18, .3), (X1, 4.18, .3), (X1, 4.42, 0), (ch, 4.42, 0), '#6a6560'); R.box('concrete', ch, X1, 4.13, 4.19, .1, .3, '#5b5753', step=2)
    R.box(W, X0, X1, G0, .55, 0, .04, BD, step=2); [R.tube('metal', [(x, 7.2, .14), (x, .4, .14)], .05, '#6a5a50', 6) for x in (39.2, 59.7)]
    for x in [ch+.55]+[c_+1.1 for c_ in C[:-1]]:                                                                                                    # кронштейны широкого свеса
        g = Frame(k, Q(u1, -x, 0)[:2], f.t, Z); g.box('boards', .02, .16, 6.55, 7.35, -.07, .07, WD, back=True); g.box('boards', .0, 1.15, 7.22, 7.36, -.07, .07, WD, back=True); g.tube('boards', [(.14, 6.75, 0), (.42, 6.95, 0), (.6, 7.25, 0)], .055, WD, 6)
    # торец к Красной со щипцом, дворовая стена, торец с годом
    w = u1-u0; ww = box(5.75, 5.35, 6.7, 6.6); GB = Polygon([(0, G0), (w, G0), (w, H), (w/2, zt-.12), (0, H)]); FF.wall(W, GB, '#835443', [ww], step=.8); pw(FF, ww, False); FF.box('concrete', 0, w, 4.3, 4.5, 0, .04, SN, step=2); FF.box(W, 0, w, 4.05, 4.2, 0, .08, BL, step=2)
    yq = [box(x, 5.4, x+.7, 6.6) for x in (X1-X0-2.0, X1-X0-3.8, X1-X0-5.6)]; LL.wall(W, box(0, G0, X1-X0, H), BR, yq, step=1.5); [pw(LL, q, False) for q in yq]; [LL.box(W, x, x+.6, G0, H, 0, .1, BR, step=2) for x in np.arange(2, 50, 4.6)]; LL.box(W, 0, X1-X0, 4.0, 4.2, 0, .1, BL, step=2); BB.wall(W, GB, BR, [], step=1); BB.box(W, 0, w, 6.6, 6.75, 0, .1, BL, step=2); teeth(BB, 0, w, 6.4, .2, .08, .4); BB.text(W, '1982', w/2, 7.6, .6, .03, BD, maxw=1.6)
    s_ = (zt-H)/(w/2); oR, oL, xa, xb = 1.15, .45, X0-.3, X1+.3; q = lambda u, x: Q(u, -x, zt-abs(u-um)*s_+.1); both(k, [q(u1+oR, xb), q(u1+oR, xa), q(um, xa), q(um, xb)], '#7d5442', 'metalrust', '#6b5740'); both(k, [q(u0-oL, xa), q(u0-oL, xb), q(um, xb), q(um, xa)], '#6f6b68', 'metal', '#6b5740'); ridge(k, q(um, xa), q(um, xb), '#6b5f58', .07); R.box('boards', xa, xb, H-.42+.05, H-.26+.05, oR-.03, oR+.02, '#4b3f35', step=2)
    for x in (21.8, 40.8, 60.0): [both(k, [q(a, x-.16)+[0, 0, .22], q(a, x+.16)+[0, 0, .22], q(um, x+.16)+[0, 0, .22], q(um, x-.16)+[0, 0, .22]] if a > um else [q(um, x-.16)+[0, 0, .22], q(um, x+.16)+[0, 0, .22], q(a, x+.16)+[0, 0, .22], q(a, x-.16)+[0, 0, .22]], '#b9b6ae', 'concrete', '#8f8b82', .22) for a in (u0-.2, u1+.4)]
    for i, x in enumerate((16.5, 27.5, 34.5, 47.0, 54.5, 65.5)):
        for s, c_ in ((-1, '#c4c1ba'), (1, '#7d5442')): u = um+s*2.9; z = zt-2.9*s_; g = Frame(k, Q(u, -x-(1.2 if s > 0 else 0), 0)[:2], f.t, Z); g.box('metal', -.55, .55, z-.35, z+.42, -.3, .3, c_, back=True)
    # низкая пристройка в торце: бурое железо, две заложенные ниши, вентиляционный короб
    X2, v0, h2 = 76.2, -3.6, 3.75; R.wall(W, box(X1, G0, X2, h2), BR, [box(71.5, .75, 72.55, 1.95), box(73.75, .75, 74.55, 1.95)], step=.7); [(niche(R, q, .05, '#a58a78', False), R.box('concrete', q.bounds[0]-.2, q.bounds[2]+.25, 1.95, 2.03, 0, .03, SN)) for q in (box(71.5, .75, 72.55, 1.95), box(73.75, .75, 74.55, 1.95))]; [R.box(W, x, x+.3, 3.22+.12*(i % 2), 3.34+.12*(i % 2), 0, .07, BL) for i, x in enumerate(np.arange(X1+.1, X2-.8, .32))]; R.box(W, X1, X2, 3.45, 3.72, 0, .12, BR, step=2); R.box(W, X2-.7, X2, G0, 3.45, 0, .08, BR); R.box('zinc', 71.55, 72.0, 1.4, 3.0, .1, .45, '#c2c6c7'); R.box('zinc', 71.4, 72.3, 3.05, 3.2, .0, .55, '#7d6a60'); b2, l2 = S(u1, -X2, 'b'), S(v0, -X2, 'l'); b2.wall(W, box(0, G0, u1-v0, h2), BR, [], step=.8); l2.wall(W, box(0, G0, X2-X1, h2), BR, [], step=.8); [g.box(W, 0, w_, 3.45, 3.72, 0, .12, BR, step=2) for g, w_ in ((b2, u1-v0), (l2, X2-X1))]
    a = [Q(u1+.25, -X1, h2), Q(u1+.25, -X2-.25, h2), Q(v0-.25, -X2-.25, h2), Q(v0-.25, -X1, h2)]; uc = (u1+v0)/2; T0, T1 = Q(uc, -X1, 5.6), Q(uc, -X2+3.0, 5.6); tin(k, [a[1], a[0], T0, T1], '#5e3e33', '#3f2e28', 1.2); tin(k, [a[2], a[1], T1], '#573a30', '#3f2e28', 1.2); tin(k, [a[3], a[2], T1, T0], '#5e3e33', '#3f2e28', 1.2)


def b31a(k):
    """Красная 31А, старый кирпичный корпус ликёро-водочного завода с магазином и рестораном: два этажа, лопатки и филёнки, зубчатые карнизы с жестяным кружевом, кирпичные слуховые окна со щипцами по карнизу, большой щипец с флюгером у правого угла, два входа, вывески, буквы «Бар», «Ресторан», «Магазин» над крышей.
    Решено по 46.289284,60.768086 на 48, 92 и 4 и 46.289674,60.767906 на 15 (2025-08) с остатком 0-2 px, посажено по спутнику z=21 и контуру карты. Левая треть за берёзой: два окна наверху и филёнки внизу по шагу; двор виден только сверху."""
    Z = ZB['b31a']; f, Q, S = wall_frame(k, (-774.03, 885.11), 134.75, Z); L, D, G0, E = 40.4, 12.8, -.9, 8.8; BR, BD, BL, ZN, WH, U = '#744c3f', '#684337', '#81574a', '#9aa1a4', '#dfe1dd', '#5f676b'; W = 'brickp'
    arch = lambda x0, x1, y0, y1, r=.13: shapely.union_all([box(x0, y0, x1, y1-r), ellipse((x0+x1)/2, y1-r, (x1-x0)/2, r, 16)])
    def win(g, b, rows, grid=False, fc=WH, cols=2):                                                                                            # окно под пологой аркой, переплёт rows долями снизу, grid решётка с завитками
        x0, x1, y0, y1 = b; q = arch(x0, x1, y0, y1); h = q.buffer(-.07, join_style=2); g.edges(W, q, -.16, 0, BR, inward=True); g.prism('trim', q.difference(h), -.15, -.09, fc); g.face('glassl', h, -.14, '#55616a'); w, H = x1-x0, y1-y0
        for i in range(1, cols): g.prism('trim', box(x0+w*i/cols-.035, y0, x0+w*i/cols+.035, y1).intersection(h), -.14, -.1, fc)
        for r in rows: g.box('trim', x0+.05, x1-.05, y0+H*r-.03, y0+H*r+.03, -.14, -.1, fc)
        g.prism(W, arch(x0-.02, x1+.02, y1-.2, y1+.24, .16).difference(box(x0-.1, y0, x1+.1, y1-.13)).difference(q), 0, .025, BL); g.box('zinc', x0-.05, x1+.05, y0-.05, y0, -.02, .08, '#b9bcba') if not grid else None
        if grid:
            for i in range(5): x = x0+.06+(w-.12)*i/4; g.tube('metal', [(x+(.06*math.sin(j*1.6) if 0 < i < 4 else 0), y0+.02+(H-.1)*j/8, .05) for j in range(9)], .008, '#2f2d2c', 4)
            [g.box('metal', x0, x1, y0+H*r, y0+H*r+.015, .045, .06, '#2f2d2c') for r in (.02, .35, .66, .9)]
        return q
    def tooth(g, x0, x1, y, h=.2, d=.13, st=.24, c=BL): [g.box(W, x, x+st*.55, y, y+h, 0, d, c) for x in np.arange(x0, x1-st*.5, st)]
    def frill(g, x0, x1, y, z): g.box('zinc', x0, x1, y, y+.1, z-.02, z+.015, ZN, step=3); [g.prism('zinc', Polygon([(x, y+.01), (x+.14, y+.01), (x+.07, y-.09)]), z-.01, z+.01, ZN) for x in np.arange(x0, x1-.1, .14)]
    up = [(2.17, 3.19, 5.05, 7.15), (4.5, 5.52, 5.05, 7.15), (8.8, 9.83, 5.12, 7.25), (11.12, 12.15, 5.12, 7.25), (15.04, 16.14, 5.18, 7.33), (17.3, 18.32, 5.19, 7.37), (21.45, 22.48, 5.24, 7.38), (23.63, 24.55, 5.3, 7.38), (28.06, 29.14, 5.38, 7.55), (31.95, 33.0, 5.38, 7.55)]
    lo = [(17.34, 18.32, .8, 2.83), (21.44, 22.44, .85, 2.88), (23.62, 24.54, .88, 2.9), (28.14, 29.2, 1.15, 3.12), (32.09, 33.07, 1.2, 3.1), (36.95, 37.92, 1.12, 3.06)]
    pil = [(0, .55), (6.45, 7.3), (13.05, 13.9), (19.6, 20.4), (25.65, 26.75), (30.55, 31.3), (34.75, 35.4), (39.45, L)]; dr1 = box(15.02, .3, 16.36, 2.5)
    H2 = [win(f, b, (.33, .64) if 13 < b[0] < 25 else (.25, .5, .75), False, WH if 13 < b[0] < 25 else '#cfccc0', 2 if 13 < b[0] < 25 else 3) for b in up]; H1 = [win(f, b, (.25, .5, .74), True, '#d5d2c6') for b in lo]
    nb = box(11.11, .1, 12.51, 2.62); f.wall(W, box(0, G0, L, E), BR, H2+H1+[nb], step=.8); f.edges(W, nb, -.1, 0, BR, inward=True); f.face(W, nb, -.1, BD); f.box('concrete', 10.95, 12.65, 2.62, 2.76, 0, .03, '#a49e92')
    # лопатки, рамы филёнок, карнизы с сухарями и жестью
    for x0, x1 in pil: z = .2 if 25 < x0 < 26 else .1; f.box(W, x0, x1, G0, 3.45, 0, z, BR, step=1); f.box(W, x0, x1, 4.12, 8.2, 0, z, BR, step=1)
    f.box(W, 0, L, 3.32, 3.48, 0, .07, BR, step=1); f.box(W, 0, L, 7.82, 8.0, 0, .07, BR, step=1); f.box(W, 0, L, 3.48, 3.6, 0, .1, BL, step=1); f.box(W, 0, L, 8.0, 8.12, 0, .1, BL, step=1); tooth(f, 0, L, 3.6); tooth(f, 0, L, 8.12, .24); f.box(W, 0, L, 3.82, 3.95, 0, .18, BL, step=1); f.box(W, 0, L, 8.36, 8.58, 0, .2, BL, step=1); f.box(W, 0, L, G0, .35, 0, .06, BD, step=1)
    f.quad('zinc', (0, 3.98, .27), (35.4, 3.98, .27), (35.4, 4.12, .0), (0, 4.12, 0), '#8f979b'); frill(f, 0, 35.4, 3.88, .27); f.quad('zinc', (38.6, 3.98, .27), (L+.2, 3.98, .27), (L+.2, 4.12, 0), (38.6, 4.12, 0), '#8f979b'); frill(f, 38.6, L+.2, 3.88, .27)
    # угловая секция: малый щипчик с полукруглой нишей, ступенчатые филёнки
    f.prism(W, Polygon([(36.15, 5.35), (36.5, 5.35), (37.4, 6.05), (38.3, 5.35), (38.65, 5.35), (38.65, 5.15), (38.2, 5.15), (37.4, 5.78), (36.6, 5.15), (36.15, 5.15)]), 0, .24, BL); f.prism(W, Polygon([(36.6, 4.3), (38.2, 4.3), (38.2, 5.15), (37.4, 5.78), (36.6, 5.15)]).difference(shapely.union_all([box(37.0, 4.45, 37.8, 4.75), ellipse(37.4, 4.75, .4, .38, 16)])), 0, .14, BR); f.face('dark', ellipse(37.4, 4.72, .3, .26, 14).intersection(box(36, 4.72, 39, 6)), .012, '#3a2a25'); tooth(f, 36.75, 38.1, 4.3, .14, .2, .2)
    for x0, x1 in ((35.4, 36.7), (38.15, 39.45)): f.box(W, x0, x1, 2.35, 2.75, 0, .09, BR, step=1); f.box(W, x0, x0+.18, G0, 3.4, 0, .06, BR); f.box(W, x1-.18, x1, G0, 3.4, 0, .06, BR); [f.box(W, x0+.3+.22*i, x0+.42+.22*i, 3.0-.1*(i % 2), 3.2, 0, .06, BL) for i in range(4)]
    [f.box('concrete', x, x+.28, .8, .95, 0, .1, '#b0a48c') for x in (36.95, 37.3, 37.65)]; f.box('concrete', 36.85, 38.02, .95, 1.12, 0, .12, '#b0a48c'); f.prism('sign', ellipse(39.9, 3.05, .24, .2, 20), .1, .13, '#e4e6e6'); f.text('sign', '31а', 39.9, 2.96, .19, .135, '#23304a', maxw=.3)
    # слуховые окна-щипцы кирпичные по карнизу и большой щипец с флюгером
    def dorm(um, w, yt, ys, hole=True):
        h = w/2; P_ = Polygon([(um-h, 8.55), (um+h, 8.55), (um+h, ys), (um+h*.66, ys), (um, yt), (um-h*.66, ys), (um-h, ys)]); a = shapely.union_all([box(um-w*.19, 8.72, um+w*.19, 8.95), ellipse(um, 8.95, w*.19, w*.17, 18)]) if hole else None; f.prism(W, P_.difference(a) if hole else P_, 0, .16, BR); f.prism(W, P_.difference(affinity.translate(P_, 0, -.22)), .16, .27, BL)
        if hole: f.edges(W, a, -.4, .16, BD, inward=True); f.face('dark', a, -.4, '#17120f'); f.prism(W, a.buffer(.16).difference(a).intersection(box(0, 8.8, L, 12)), .16, .21, BL); tooth(f, um-h, um+h, 8.58, .12, .28, .2)
        else: b_ = shapely.union_all([box(um-w*.24, 8.9, um+w*.24, 9.6), ellipse(um, 9.6, w*.24, w*.2, 20)]); f.prism(W, b_.buffer(.1).difference(b_), .16, .21, BL)
        for s in (-1, 1):
            X = lambda q: um+s*q; f.box(W, *sorted((X(h), X(h-.03))), 8.5, ys, -1.5, .16, BD, back=True); pts = [(X(h+.08), ys), (X(h*.66), ys+.04), (um, yt+.05)]
            for p, q in zip(pts, pts[1:]): r_ = [(p[0], p[1], .33), (q[0], q[1], .33), (q[0], q[1], -2.6 if hole else -1.6), (p[0], p[1], -2.6 if hole else -1.6)]; r_ = r_ if s > 0 else r_[::-1]; f.quad('zinc', *r_[::-1], '#98a1a5'); f.quad('zinc', *[(x, y-.03, z) for x, y, z in r_], '#6d7478'); f.prism('zinc', Polygon([(p[0], p[1]-.1), (q[0], q[1]-.1), (q[0], q[1]+.01), (p[0], p[1]+.01)]).buffer(0), .32, .34, ZN)
    for um, w in ((6.9, 2.2), (16.69, 2.2), (22.95, 2.3), (30.6, 2.4)): dorm(um, w, 10.22, 9.7)
    dorm(37.4, 3.3, 10.95, 10.0, False); f.tube('metal', [(37.4, 10.9, 0), (37.4, 12.2, 0)], .02, '#3a3a3c', 5); [f.tube('metal', [(37.4-a_, 11.45, -b_), (37.4+a_, 11.45, b_)], .012, '#3a3a3c', 4) for a_, b_ in ((.35, 0), (0, .35))]; f.text('metal', 'BAR', 37.55, 12.0, .26, 0, '#3a3a3c', maxw=.6); f.text('metal', 'BAR', 37.55, 12.0, .26, -.02, '#3a3a3c', maxw=.6)
    # боковая стена, крыло с выступом, двор
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); dj, wj = 5.3, 1.9; q = [win(r, (x, x+.65, 5.2, 7.05), (.33, .66), False, '#cfccc0') for x in (1.05, 2.9)]; r.wall(W, box(0, G0, dj, E), BR, q, step=.8); g = S(L, -dj, 'f'); g.wall(W, box(0, G0, wj, E), BR, [], step=.8); h = S(L+wj, -dj, 'r'); q = [win(h, (x, x+.7, y, y+1.85), (.33, .66), False, '#cfccc0') for x in (1.3, 3.0, 5.3) for y in (1.3, 5.2)]; h.wall(W, box(0, G0, D-dj, E), BR, q, step=.8)
    ub = [(x, x+1.05, y, y+2.0) for x in np.arange(2.2, L-2, 3.5) for y in (.95, 5.2)]; q = [win(b, u_, (.33, .66), False, '#cfccc0') for u_ in ub]; b.wall(W, box(-wj, G0, L, E), BR, q, step=1); l.wall(W, box(0, G0, D, E), BR, [win(l, (x, x+1.0, 5.2, 7.2), (.33, .66), False, '#cfccc0') for x in (2.5, 8.7)], step=1)
    for g, x0, x1 in ((r, 0, dj), (S(L, -dj, 'f'), 0, wj), (h, 0, D-dj), (b, -wj, L), (l, 0, D)):
        for y in (3.48, 8.0): g.box(W, x0, x1, y, y+.12, 0, .1, BL, step=1); tooth(g, x0, x1, y+.12); g.box(W, x0, x1, y+.34, y+.5, 0, .18, BL, step=1)
        g.box('zinc', x0, x1, 3.98, 4.04, -.02, .26, '#8f979b', step=2); g.box(W, x0, x0+.4, G0, 8, 0, .09, BR, step=1); g.box(W, x1-.4, x1, G0, 8, 0, .09, BR, step=1)
        if g is not b: frill(g, x0, x1, 3.88, .26); frill(g, x0, x1, 8.62, .42)
    # вальмовая железная крыша с жёлобом
    o, zr = .45, 11.35; dm = -D/2; Cn = [Q(-o, o, E), Q(L+o, o, E), Q(L+o, -D-o, E), Q(-o, -D-o, E)]; K0, K1 = Q(6.2, dm, zr), Q(L-6.0, dm, zr); tin(k, [Cn[0], Cn[1], K1, K0], '#a9b4b8', U, .62); tin(k, [Cn[2], Cn[3], K0, K1], '#9ca8ad', U, .62); tin(k, [Cn[3], Cn[0], K0], '#9ca8ad', U, .62); tin(k, [Cn[1], Cn[2], K1], '#aeb8bc', U, .62); ridge(k, K0, K1, '#b5bec1', .06); [ridge(k, c_, K_, '#b5bec1', .05) for c_, K_ in ((Cn[0], K0), (Cn[3], K0), (Cn[1], K1), (Cn[2], K1))]
    xw = L+wj+o; zt = E+(zr-E)*.62; tin(k, [Q(xw, -dj+o, E), Q(xw, -D-o, E), Q(L-1.2, -D/2-2.65, zt), Q(L-1.2, -D/2-2.65, zt)], '#aeb8bc', U, .62); tin(k, [Q(L-1.2, -dj+o, E+.6), Q(xw, -dj+o, E), Q(L-1.2, -D/2-2.65, zt)], '#a3adb1', U, .62); tin(k, [Q(xw, -D-o, E), Q(L-1.2, -D-o, E), Q(L-1.2, -D/2-2.65, zt)], '#9ca8ad', U, .62)
    f.box('zinc', -o, L+o, E-.16, E+.03, o-.04, o+.02, '#7d868a', step=2); frill(f, 0, L+o, E-.24, o-.02); f.quad('boards', (-o, E-.12, 0), (-o, E-.12, o), (L+o, E-.12, o), (L+o, E-.12, 0), '#8c8a83')
    for g, w in ((S(L+o, o, 'r'), dj), (S(-o, -D-o, 'l'), D+2*o), (S(xw, -dj+o, 'r'), D-dj), (S(xw, -D-o, 'b'), L+wj+2*o)): g.box('zinc', 0, w, E-.16, E+.03, -.04, .02, '#7d868a', step=2); g.box('boards', 0, w, E-.14, E-.1, -.45, 0, '#8c8a83', step=2)
    S(L, -dj+o, 'f').box('zinc', o, wj+o, E-.16, E+.03, -.04, .02, '#7d868a')
    for u in (-.1, 13.48, 20.02, 26.72, 35.1, L-.12): f.prism('zinc', Polygon([(u-.2, 8.75), (u+.2, 8.75), (u+.09, 8.15), (u-.09, 8.15)]), .2, .42, '#8f989c'); [f.box('zinc', u-.2+.1*i, u-.12+.1*i, 8.75, 8.86, .4, .42, '#8f989c') for i in range(4)]; f.tube('zinc', [(u, 8.2, .3), (u, 4.35, .24), (u, 3.95, .38), (u, 3.5, .24), (u, .45, .2), (u-.18, .25, .42)], .065, '#8f989c', 8)
    for u, d in ((8.0, -7.9), (12.9, -5.5), (30.4, -2.9), (31.8, -8.4), (35.9, -2.9), (.9, -8.2)): z = E+(zr-E)*min(1, (min(-d, D+d)+o)/(D/2+o)); g = Frame(k, Q(u, d, 0)[:2], f.t, Z); g.box('zinc', -.24, .24, z-.4, z+.75, -.24, .24, '#a9b0b2', back=True); g.box('zinc', -.3, .3, z+.85, z+.92, -.3, .3, '#8f979b', back=True); [g.box('metal', x-.02, x+.02, z+.7, z+.88, -.2, .2, '#4a4e50', back=True) for x in (-.2, .2)]
    # вывески: выцветший короб, две вертикальные, буквы над карнизом на растяжках
    for x0, x1, c in ((16.15, 18.94, '#a3a7aa'), (18.94, 22.4, '#b1aea2'), (22.4, 24.57, '#a3a7ac')): f.box('sign', x0, x1, 4.24, 4.8, .05, .28, c)
    f.text('sign', 'РЕСТОРАН', 17.5, 4.38, .27, .285, '#8d9194', maxw=2.3); f.text('sign', 'БАР', 23.7, 4.38, .27, .285, '#8d9194', maxw=1.1); r0 = np.random.default_rng(31); [f.box('sign', x, x+r0.uniform(.1, .4), y, y+r0.uniform(.04, .16), .28, .283, ('#8c8574', '#c9c7ba', '#7f8f7c')[int(r0.integers(3))]) for x, y in zip(r0.uniform(19, 22, 16), r0.uniform(4.28, 4.62, 16))]
    for u, tx in ((13.55, 'РЕСТОРАН'), (27.35, 'МАГАЗИН')):
        for s in (1, -1):
            g = Frame(k, Q(u-.05*s, .2 if s > 0 else .95, 0)[:2], (Q(u, .2+s, 0)-Q(u, .2, 0))[:2], Z).sub(); g.box('sign', 0, .75, 4.75, 8.55, -.09, 0, '#2f5f87', back=True); g.prism('sign', shapely.union_all([box(.1, 5.0, .65, 8.3), ellipse(.375, 5.0, .275, .16, 16), ellipse(.375, 8.3, .275, .16, 16)]), 0, .01, '#dbe3e8'); n_ = len(tx); [g.text('sign', c_, .375, 8.14-3.2*(i+.62)/n_, .3, .015, '#2a567f', maxw=.34) for i, c_ in enumerate(tx)]
    for tx, x, w, y in (('Бар', 14.4, 1.7, 9.25), ('Ресторан', 19.9, 3.4, 9.3), ('Магазин', 27.4, 3.1, 9.3)): [f.text('metal', tx, x, y, .62, z, '#6d4146', maxw=w) for z in (.12, .1)]
    for y in (9.2, 9.62): f.tube('metal', [(12, y, .06), (34.5, y, .06)], .01, '#4c4a4a', 4)
    [f.tube('metal', [(x, 8.8, .3), (x+.05, 9.7, .06)], .012, '#4c4a4a', 4) for x in np.arange(12.2, 34.5, 1.7)]
    # кондиционеры и тарелки
    for x0, y0, x1, y1 in ((24.75, 5.55, 25.8, 6.35), (24.75, 4.4, 25.7, 5.35)): f.box('sign', x0, x1, y0, y1, .12, .5, '#d3d1c6'); f.prism('metal', ellipse((x0+x1)/2+.1, (y0+y1)/2, .32, .32, 22), .5, .51, '#8f8f88'); f.prism('metal', ellipse((x0+x1)/2+.1, (y0+y1)/2, .1, .1, 14), .51, .52, '#c4c2b8')
    r.box('sign', .6, 1.55, 3.55, 4.35, .1, .55, '#d3d1c6'); r.prism('metal', ellipse(1.12, 3.95, .32, .32, 22), .55, .56, '#8f8f88'); [dish(k, Q(u, 0, 0)[:2], f.n+f.t*v, Z+z_, r_, '#d6d7d3', .4) for u, v, z_, r_ in ((16.5, -.5, 8.0, .42), (14.4, -.3, 4.75, .38))]
    # вход «Изумруд»: кирпичный тамбур под двускатной крышей с кружевом
    x0, x1, o_ = 14.65, 17.05, 1.25; g = S(x0, o_, 'f'); w = x1-x0; dq = box(.38, .25, 1.72, 2.5); g.wall(W, box(0, G0, w, 2.72), '#8f6353', [dq], step=.6); [S(x_, d_, s_).wall(W, box(0, G0, o_, 2.72), '#8f6353', [], step=.6) for x_, d_, s_ in ((x0, 0, 'l'), (x1, o_, 'r'))]; g.edges(W, dq, -.1, 0, '#cfccc0', inward=True); g.prism('trim', dq.difference(box(.62, .75, 1.5, 2.28)), -.1, -.04, WH); g.face('glassl', box(.62, .75, 1.5, 2.28), -.08, '#1f2623'); g.text('sign', 'Изумруд', 1.06, 1.92, .16, -.07, '#7fae6a', maxw=.75); g.text('sign', '8-22', 1.06, 1.48, .22, -.07, '#5fae4f', maxw=.6); g.box('sign', .76, 1.36, 1.3, 1.36, -.075, -.07, '#c9cfc9'); g.box('sign', 1.86, 2.22, 1.35, 1.9, 0, .02, '#d5ddd6'); g.box('concrete', .2, 1.95, G0, .25, 0, .7, '#8f8a80', back=True)
    ym, zc, zd, dd = (14.27+17.22)/2, 3.36, 2.78, o_+.3
    for s, X in ((1, 17.22), (-1, 14.27)): both(k, [Q(X, dd, zd), Q(ym, dd, zc), Q(ym, 0, zc), Q(X, 0, zd)], '#98a1a5', 'zinc', '#7a7f80')
    g = S(0, dd-.06, 'f'); g.prism('boards', Polygon([(14.35, zd-.06), (17.14, zd-.06), (ym, zc-.05)]), 0, .02, '#c9c5b2'); g.prism('zinc', Polygon([(14.27, zd-.1), (ym, zc-.1), (17.22, zd-.1), (17.22, zd+.02), (ym, zc+.02), (14.27, zd+.02)]), .02, .05, ZN); [g.prism('zinc', Polygon([(x, zc-.1-abs(x-ym)*.393), (x+.14, zc-.1-abs(x+.14-ym)*.393), (x+.07, zc-.2-abs(x+.07-ym)*.393)]), .025, .045, ZN) for x in np.arange(14.3, 17.1, .14)]
    # белый пластиковый тамбур у левого края с остатком вывески
    p = [(3.35, 0), (3.35, 2.0), (6.1, 2.0), (6.95, 1.15), (6.95, 0)]
    for (u0, d0), (u1, d1) in zip(p, p[1:]):
        a_, b_ = Q(u0, d0, 0), Q(u1, d1, 0); w = float(np.hypot(*(b_-a_)[:2])); g = Frame(k, a_[:2], (b_-a_)[:2]/w, Z); g.box('trim', 0, w, .45, 2.68, -.05, 0, '#d9dcda', back=True); n_ = max(1, round(w/.7)); [g.box('glassl', w*i/n_+.07, w*(i+1)/n_-.07, 1.15, 2.55, 0, .01, '#4c555a') for i in range(n_)]; [g.box('trim', w*i/n_-.02, w*i/n_+.02, .5, 2.65, 0, .03, WH) for i in range(n_+1)]; g.box('concrete', -.05, w+.05, G0, .45, -.1, .05, '#8f8a80', back=True); g.box('boardsv', -.1, w+.1, 2.68, 3.1, -.05, .12, '#cfcfc6', back=True)
    k_ = [Q(u, d, 3.12) for u, d in ((3.2, 0), (3.2, 2.15), (6.2, 2.15), (7.1, 1.2), (7.1, 0))]; both(k, [k_[0], k_[1], k_[2], k_[3]], '#a9aeae', 'metal', '#8c8f8f'); both(k, [k_[0], k_[3], k_[4], k_[4]], '#a9aeae', 'metal', '#8c8f8f'); g = S(3.35, 2.12, 'f'); g.prism('sign', Polygon([(.1, 3.1), (.1, 3.45), (.5, 3.5), (.55, 3.4), (.9, 3.42), (1.0, 3.55), (1.5, 3.5), (1.6, 3.35), (2.1, 3.42), (2.7, 3.38), (2.7, 3.1)]), 0, .05, '#b9d0df'); S(3.4, 2.0, 'f').box('concrete', .2, 2.0, G0, .3, 0, .6, '#8a7a70', back=True)
    # вход у правого угла: навес на кирпичном столбе, двери, столб ворот с жестяной шапкой
    d0, d1, u0, u1 = -.1, -3.0, L, L+2.2; g = S(L+.05, -2.6, 'f'); g.box('trim', 0, 1.35, .4, 2.62, -.06, 0, '#c9cdce', back=True); [g.box('glassl', x, x+w_, 1.15, 2.45, 0, .01, '#4c555a') for x, w_ in ((.12, .3), (.62, .55))]; g.box('trim', .5, .53, .4, 2.62, 0, .03, '#9aa0a2'); g.box('plaster', 0, 2.0, 2.62, 3.1, -.06, .0, '#8f8a82', back=True); g.box(W, 1.35, 1.9, G0, 3.0, -2.7, 0, BR, back=True); g.box('concrete', 0, 2.0, G0, .4, 0, 1.6, '#8f8a80', back=True)
    g = S(L+1.35, -1.0, 'f'); g.box(W, 0, .6, G0, 3.0, -.6, 0, BR, back=True); g.box('sign', .08, .5, 1.6, 2.4, 0, .02, '#dfe3e2'); both(k, [Q(L, d0, 3.12), Q(u1, d0, 3.12), Q(L+1.1, -1.55, 3.68), Q(L, -1.55, 3.68)], '#8f8a80', 'zinc', '#6b6e6e'); both(k, [Q(u1, d0, 3.12), Q(u1, d1, 3.12), Q(L+1.1, -1.55, 3.68), Q(L+1.1, -1.55, 3.68)], '#a0a6a6', 'zinc', '#6b6e6e'); both(k, [Q(L, d1, 3.12), Q(u1, d1, 3.12), Q(L+1.1, -1.55, 3.68), Q(L, -1.55, 3.68)], '#8f8a80', 'zinc', '#6b6e6e'); S(L, d0, 'f').box('zinc', 0, 2.2, 3.0, 3.14, -.05, .02, '#7d868a'); S(u1, d0, 'r').box('zinc', 0, 2.9, 3.0, 3.14, -.05, .02, '#7d868a'); S(L, d0, 'f').tube('zinc', [(2.15, 3.05, -.05), (2.1, 2.7, -.85), (2.1, .3, -.85), (2.25, .15, -.6)], .055, '#8f989c', 8)
    g = Frame(k, Q(L+3.0, -2.2, 0)[:2], f.t, Z); g.box(W, -.42, .42, G0, 3.05, -.42, .42, BR, back=True); A_ = [g.W([(x, 3.05, z)])[0] for x, z in ((-.55, .55), (.55, .55), (.55, -.55), (-.55, -.55))]; T_ = g.W([(0, 3.62, 0)])[0]; [both(k, [p_, q_, T_], '#b3babc', 'zinc', '#8a9194') for p_, q_ in zip(A_, A_[1:]+A_[:1])]; g.box('metal', -.45, .55, .1, 1.35, .5, 1.1, '#8a5148', back=True)


def b9(k):
    """Красная 9: двухэтажный дом в светло-зелёном сайдинге под синей крышей, четыре окна подряд вверху и три внизу, тарелка на щипце, синие трубы; слева гараж с синими воротами под односкатной крышей, справа длинный тёмный сарай под шифером.
    Решено по 46.284700,60.770150 на 350 и 46.284350,60.770280 на 75 (2025-08) с остатком 0-6 px вместе со спутником z=21. Зад виден только сверху."""
    Z = ZB['b9']; f, Q, S = wall_frame(k, (-1026.75, 1117.06), 137.13, Z); L, D, E, G0, B0 = 9.4, 10.4, 6.95, .2, 1.25; SD, WH, BL, U, PL = '#92967d', '#e3e6e0', '#2b4a9c', '#c9ccc4', '#3c5a50'
    um, m, o, of = L/2, .52, .5, .5; zr = E+.1+m*(um+o); top = lambda u: zr-.12-m*abs(u-um)
    def win(g, x0, x1, y0, y1, v=(.5,), c='#5c666a', w=.09):
        q = box(x0, y0, x1, y1); g.edges('trim', q, -.1, .02, WH, inward=True); g.prism('trim', q.buffer(w, join_style=2).difference(q), 0, .035, WH); g.prism('trim', q.difference(q.buffer(-.06, join_style=2)), -.1, -.06, WH); g.face('glassl', q.buffer(-.05, join_style=2), -.09, c); [g.box('trim', x0+(x1-x0)*t-.035, x0+(x1-x0)*t+.035, y0, y1, -.1, -.06, WH) for t in v]; g.box('trim', x0-.1, x1+.1, y0-.09, y0-.03, 0, .09, WH); return q
    def side(g, w, wins, x=(), low=True):
        g.wall('boards', box(0, B0, w, E+.05), SD, wins, step=.6); g.box('trim', 0, w, 4.36, 4.46, 0, .05, '#b9bfa4', step=2); g.box('concrete', 0, w, G0, B0, -.05, .05, PL, step=2); [g.box('trim', a, a+.1, B0, E, 0, .045, WH) for a in (0, w-.1, *x)]
    up = [win(f, a, b, 5.42, 6.68, v, c) for a, b, v, c in ((1.15, 2.7, (.36, .68), '#7f8a8c'), (3.05, 4.7, (.33, .66), '#59636a'), (4.98, 6.6, (.33, .66), '#5a6468'), (6.88, 8.45, (.36, .68), '#626d70'))]; dn = [win(f, a, b, 2.4, 3.78, (.5,), '#565f63') for a, b in ((1.05, 2.55), (3.35, 4.82), (6.95, 8.42))]
    side(f, L, up+dn); [f.box('trim', a, a+.07, B0, 4.36, 0, .05, WH) for a in (5.8, 6.2)]; [f.box('trim', a, a+.06, 4.46, 6.95, 0, .045, '#c4c9b4') for a in (2.86, 6.72)]
    f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), SD, [], step=.6); f.box('trim', um-.03, um+.03, 6.95, top(um), 0, .04, WH); [f.box('metal', a, a+.34, 7.62, 8.0, 0, .03, '#8d9488') for a in (3.92, 4.92)]
    f.tube('metal', [(5.25, 8.05, 0), (5.25, 8.1, .3)], .025, '#8f9496', 5); f.prism('metal', ellipse(5.3, 8.28, .33, .36, 20), .3, .34, '#d7d9d8')
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); side(r, D, [win(r, 5.55, 6.33, 5.5, 6.65, (), '#8b9599'), win(r, 6.52, 7.3, 5.5, 6.65, (), '#8b9599'), win(r, 5.8, 7.2, 2.4, 3.75)], (3.6,)); side(l, D, [win(l, 2.05, 2.8, 5.52, 6.7, ()), win(l, 4.2, 5.1, 5.48, 6.7, ()), win(l, 4.1, 5.6, 2.35, 3.7, (.5,))], (6.6,)); side(b, L, [win(b, a, a+1.4, y, y+1.3) for a in (1.5, 6.3) for y in (2.4, 5.4)])
    b.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), SD, [], step=.8)
    ze = zr-m*(um+o); P = lambda u, d: Q(u, d, zr-m*abs(u-um)); both(k, [P(-o, of), P(um, of), P(um, -D-.5), P(-o, -D-.5)], BL, 'metal', U); both(k, [P(L+o, of), P(L+o, -D-.5), P(um, -D-.5), P(um, of)], BL, 'metal', U); ridge(k, P(um, of), P(um, -D-.5), '#24418c', .08)
    for g in (S(0, of, 'f'), S(L, -D-.5, 'b')): g.prism('trim', Polygon([(-o, ze-.2), (um, zr-.2), (L+o, ze-.2), (L+o, ze+.01), (um, zr+.01), (-o, ze+.01)]), -.04, .02, BL)
    [both(k, [Q(um, of-.04, zr-.12), Q(um, 0, zr-.12), Q(u, 0, zr-.12-m*(um+o)), Q(u, of-.04, zr-.12-m*(um+o))], U, 'trim', U) for u in (-o, L+o)]
    for g in (S(L+o, of, 'r'), S(-o, -D-.5, 'l')): w = D+of+.5; g.quad('trim', (0, ze-.12, -o), (0, ze-.12, 0), (w, ze-.12, 0), (w, ze-.12, -o), U); g.tube('zinc', [(0, ze-.05, .07), (w, ze-.09, .07)], .07, BL, 8); [g.box('metal', x, x+.05, ze+.12, ze+.3, -.45, -.4, BL, back=True) for x in np.arange(.4, w, .8)]; g.tube('metal', [(.2, ze+.28, -.42), (w-.2, ze+.28, -.42)], .02, BL, 5)
    [g.tube('zinc', [(x, ze-.12, o+.05), (x, E-.35, .1), (x, 3.9, .1), (x, 3.7, .12), (x, B0+.1, .12)], .06, BL, 8) for g, x in ((r, .18), (l, D-.18))]; chim(k, Q, 3.7, -9.3, .5, zr-1.2, zr+.45, '#2b4a9c'); f.box('sign', .3, .62, 3.25, 3.6, .02, .05, '#eef0ee'); f.text('sign', '9', .46, 3.31, .22, .055, '#2b2f55', maxw=.26)
    # гараж с синими воротами
    a, w, d0, dp, gb = -10.5, 4.3, 3.5, 6.0, .75; SG = '#d3d4bf'; tp = lambda x: 3.2+.75*x/w; g = S(a, d0, 'f'); dq = box(.78, gb, 3.45, 2.98); g.wall('boards', Polygon([(0, G0), (w, G0), (w, tp(w)), (0, tp(0))]), SG, [dq], step=.6); g.edges('trim', dq, -.12, .02, WH, inward=True); g.prism('trim', box(.68, gb, 3.55, 3.08).difference(dq), 0, .04, WH); g.face('trim', dq, -.1, '#2158ab'); [g.box('metal', .78, 3.45, y, y+.02, -.1, -.085, '#22488c') for y in np.arange(gb+.45, 2.9, .45)]; [g.box('trim', x, x+.12, G0, tp(x), 0, .05, WH) for x in (0, w-.12)]
    h = S(a+w, d0, 'r'); h.wall('boards', box(0, G0, dp, tp(w)), SG, [], step=.7); S(a, d0-dp, 'l').wall('boards', box(0, G0, dp, tp(0)), '#6d6a62', [], step=.7); S(a+w, d0-dp, 'b').wall('boards', Polygon([(0, G0), (w, G0), (w, tp(0)), (0, tp(w))]), SG, [], step=.7)
    both(k, [Q(a-.35, d0+.35, tp(0)+.0), Q(a+w+.45, d0+.35, tp(w)+.13), Q(a+w+.45, d0-dp-.2, tp(w)+.13), Q(a-.35, d0-dp-.2, tp(0)+.0)], '#9fabb0', 'metal', '#8d8a80'); g.prism('trim', Polygon([(-.35, tp(0)-.12), (w+.45, tp(w)+.01), (w+.45, tp(w)+.14), (-.35, tp(0)+.01)]), .33, .37, WH)
    # тёмный сарай под шифером вдоль двора
    a, w, d0, dp, E1 = 11.8, 7.1, 4.1, 4.5, 2.35; g = S(a, d0, 'f'); mz = dp/2; rz = E1+.95; g.wall('boardsv', box(0, 0, w, E1), '#4d423a', [], step=.6); S(a+w, d0-dp, 'b').wall('boardsv', box(0, 0, w, E1), '#5a5048', [], step=.7)
    for s, x in (('l', a), ('r', a+w)): S(x, d0-dp if s == 'l' else d0, s).wall('boardsv', Polygon([(0, 0), (dp, 0), (dp, E1), (mz, rz-.05), (0, E1)]), '#4d423a', [], step=.6)
    rx, zz = d0-mz, E1-.08; both(k, [Q(a-.25, d0+.35, zz), Q(a+w+.25, d0+.35, zz), Q(a+w+.25, rx, rz), Q(a-.25, rx, rz)], '#aaa69c', 'slate', '#5a5048'); both(k, [Q(a-.25, rx, rz), Q(a+w+.25, rx, rz), Q(a+w+.25, d0-dp-.35, zz), Q(a-.25, d0-dp-.35, zz)], '#aaa69c', 'slate', '#5a5048'); ridge(k, Q(a-.25, rx, rz), Q(a+w+.25, rx, rz), '#8f9896', .06)


def b11(k):
    """Красная 11 (Коммунальная 39): двухэтажный дом под тёмно-серый кирпич с мансардой из старых досок и зелёной крышей, низ к Красной обшит серо-зелёной доской, вдоль него зелёный навес на стальных стойках, слева под ним пристройка с дверью. Сзади к Коммунальной бревенчатый дом под полосатой крышей.
    Решено по 46.284700,60.770150 на 70 и 46.285200,60.769900 на 345 (2025-08) с остатком 0-5 px вместе со спутником z=21. Зад и двор видны только сверху."""
    Z = ZB['b11']; f, Q, S = wall_frame(k, (-1010.04, 1099.98), 133.48, Z); L, D, E, G0, H1 = 8.93, 6.85, 6.5, -.1, 3.85; BK, SD, WD, WH, GR, GC, U, DK = '#74736f', '#56625a', '#6d513a', '#e6e8e6', '#3f8055', '#2a5c49', '#8d8a80', '#23262a'
    um, m, o, of = L/2, .62, .55, .5; zr = E+.1+m*(um+o); top = lambda u: zr-.12-m*abs(u-um)
    def win(g, x0, x1, y0, y1, v=(.5,), c='#4d565b', d=.14):
        q = box(x0, y0, x1, y1); g.edges('boards', q, -d, .01, '#a57a44', inward=True); g.prism('trim', q.difference(q.buffer(-.07, join_style=2)), -d, -d+.05, WH); g.face('glassl', q.buffer(-.06, join_style=2), -d+.01, c); [g.box('trim', x0+(x1-x0)*t-.035, x0+(x1-x0)*t+.035, y0, y1, -d, -d+.05, WH) for t in v]; g.box('trim', x0-.06, x1+.06, y0-.05, y0+.01, -.02, .08, WH, back=True); return q
    # к Красной: низ в серо-зелёной доске, верх под кирпич
    g1, g2 = box(1.66, .75, 2.95, 3.3), box(5.3, .6, 7.5, 2.72); f.wall('boards', box(0, G0, L, H1), SD, [g1, g2], step=.6); f.edges('boards', g1, -.14, .02, '#a57a44', inward=True); f.prism('trim', g1.difference(g1.buffer(-.08, join_style=2)), -.14, -.08, WH); f.face('glassl', g1, -.12, DK); f.box('trim', 2.0, 2.08, .75, 3.3, -.13, -.08, WH); f.edges('trim', g2, -.2, 0, '#4a5450', inward=True); f.face('glassl', g2, -.2, DK)
    q = [win(f, 1.7, 3.0, 4.4, 5.57, (.42,)), win(f, 5.86, 7.08, 4.4, 5.6, (.35,))]; f.wall('brickp', box(0, H1, L, E), BK, q, step=.6)
    gq = win(f, 3.95, 4.95, 7.0, 8.42, (.5,), '#9aa6ac', .08); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), WD, [gq], step=.6); f.box('boards', -o, L+o, E-.02, E+.1, of-.03, of+.02, '#a57a44', step=2)
    both(k, [Q(-o, of+.03, E+.12), Q(L+o, of+.03, E+.12), Q(L+.2, 0, E+.5), Q(-.2, 0, E+.5)], GC, 'prof', U); f.quad('trim', (-o, E, .0), (-o, E, of), (L+o, E, of), (L+o, E, .0), U)
    # к Коммунальной, назад и во двор
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b')
    wr = [win(r, 1.35, 2.75, 4.35, 5.62, (.38,), '#8b979d'), win(r, 4.18, 5.6, 4.4, 5.68, (.33,)), win(r, 4.18, 5.65, 1.92, 2.42, ()), win(r, 1.35, 2.75, 1.92, 2.42, ())]; r.wall('brickp', box(0, G0, D, E), BK, wr, step=.6)
    wl = [win(l, 5.05, 5.98, 4.4, 5.57, (.5,)), win(l, 2.1, 2.95, 4.4, 5.57, (.5,))]; l.wall('brickp', box(0, H1-.6, D, E), BK, wl, step=.6); l.wall('boards', box(0, G0, D, H1-.6), SD, [], step=.7)
    b.wall('brickp', box(0, G0, L, E), BK, [win(b, x, x+1.2, y, y+1.2) for x in (1.6, 6.0) for y in (1.5, 4.4)], step=.7); b.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), WD, [], step=.8)
    ze = zr-m*(um+o); P = lambda u, d: Q(u, d, zr-m*abs(u-um)); both(k, [P(-o, of), P(um, of), P(um, -D-.45), P(-o, -D-.45)], GR, 'prof', U); both(k, [P(L+o, of), P(L+o, -D-.45), P(um, -D-.45), P(um, of)], GR, 'prof', U); ridge(k, P(um, of), P(um, -D-.45), '#357a4c', .07)
    for d in (of, -D-.45): g = S(0, of, 'f') if d == of else S(L, d, 'b'); g.prism('trim', Polygon([(-o, ze-.16), (um, zr-.16), (L+o, ze-.16), (L+o, ze+.01), (um, zr+.01), (-o, ze+.01)]), -.03, .02, '#4c8a66' if d == of else GC)
    for g in (S(L+o, of, 'r'), S(-o, -D-.45, 'l')): w = D+of+.45; g.quad('trim', (0, ze-.12, -o), (0, ze-.12, 0), (w, ze-.12, 0), (w, ze-.12, -o), U); g.tube('zinc', [(0, ze-.06, .07), (w, ze-.1, .07)], .06, '#3a2f2a', 8)
    [r.tube('metal', [(.2, zr-m*(um+o-.45)+h, o-.45), (D-.1, zr-m*(um+o-.45)+h, o-.45)], .018, '#8a5a3c', 5) for h in (.1, .2)]; [r.box('metal', x, x+.03, zr-m*(um+o-.45), zr-m*(um+o-.45)+.22, o-.47, o-.43, '#8a5a3c', back=True) for x in np.arange(.3, D, 1.05)]
    # лестница на левом скате у задней трети
    gl = S(0, 0, 'f')
    for d in (-4.0, -4.4): gl.tube('metal', [(-.2, zr-m*(um+.2)+.1, d), (um, zr+.1, d), (um+.25, zr+.55, d)], .025, '#3b3d3f', 5)
    [gl.tube('metal', [(u, zr-m*abs(u-um)+.1, -4.0), (u, zr-m*abs(u-um)+.1, -4.4)], .018, '#3b3d3f', 4) for u in np.arange(.1, um, .42)]
    l.tube('zinc', [(.15, E+.05, o), (.15, E-.25, o-.05), (.15, E-.6, .08), (.15, 3.7, .08)], .05, '#2f3133', 7)
    # навес: спереди и слева, угол вальмой; под левым крылом пристройка
    uL, dF, hW, hE, d1 = -2.1, 2.75, 3.93, 3.32, -5.0; cn = Q(0, 0, hW)
    both(k, [cn, Q(uL, dF, hE), Q(L+.12, dF, hE), Q(L+.12, 0, hW)], GC, 'prof', '#6a5a44'); both(k, [cn, Q(0, d1, hW), Q(uL, d1, hE), Q(uL, dF, hE)], GC, 'prof', '#6a5a44'); ridge(k, cn, Q(uL, dF, hE), GC, .05)
    g = S(uL, dF, 'f'); w = L+.12-uL; g.box('boards', 0, w, hE-.16, hE-.02, -.05, -.02, '#5d4a38', step=2); g.tube('zinc', [(0, hE-.03, .06), (w, hE-.07, .06)], .06, '#3a2f2a', 8); S(uL, d1, 'l').box('boards', 0, dF-d1, hE-.14, hE-.02, -.05, -.02, '#5d4a38', step=2); S(L+.12, dF, 'r').prism('metal', Polygon([(0, hE-.14), (dF, hE-.14), (dF, hW), (0, hE)]), -.03, 0, '#5b666b')
    [f.tube('metal', [(u, G0, dF-.2), (u, hE-.05, dF-.2)], .035, '#5e666a', 7) for u in (-1.8, -.7, 1.0, 2.7, 4.5, 6.9, 8.85)]; f.tube('metal', [(uL+.1, G0, -3.6), (uL+.1, hE-.05, -3.6)], .035, '#2f3133', 7); f.tube('metal', [(8.85, 2.35, dF-.2), (8.2, hE-.05, dF-.2)], .03, '#2f3133', 6)
    a, da, db = -1.9, -1.0, -4.3; g = S(a, da, 'f'); dq, nq = box(.62, .5, 1.4, 3.0), box(1.5, .9, 1.84, 3.05); g.wall('boards', box(0, G0, -a, 3.75), SD, [dq, nq], step=.6); g.edges('boards', dq, -.1, .02, '#8a6238', inward=True); g.prism('boards', box(.5, .5, 1.4, 3.1).difference(dq), 0, .03, '#8a6238'); g.face('metal', dq, -.08, '#1f2633'); g.lathe('metal', [(.02, 0), (.02, .07), (.035, .09)], 1.3, -.08, '#b8bcbe', 6, y=1.6); g.edges('trim', nq, -.1, 0, WH, inward=True); g.face('glassl', nq, -.1, DK)
    h = S(a, db, 'l'); w = da-db; wn = [box(w-1.1, 1.75, w-.65, 3.0), box(w-2.4, 1.75, w-1.9, 3.0)]; h.wall('boards', box(0, G0, w, 3.4), SD, wn, step=.6); [(h.edges('trim', q, -.08, .02, WH, inward=True), h.prism('trim', q.buffer(.06, join_style=2).difference(q), 0, .03, WH), h.face('glassl', q, -.07, '#7d8a8c')) for q in wn]; S(0, db, 'b').wall('boards', box(0, G0, -a, 3.75), SD, [], step=.7)
    g.lathe('metal', [(.1, 0), (.14, .1), (.12, .16)], .3, .22, '#a5533a', 8, y=2.35); [g.lathe('metal', [(.0, 0), (.07, .05), (0, .1)], .3+x, .2+z, c, 6, y=2.5+y) for x, y, z, c in ((-.12, .1, .05, '#c04a6a'), (.1, .18, .08, '#d88aa0'), (0, .28, .02, '#e6e0e2'), (.16, .02, .0, '#5c7a42'), (-.05, .05, .1, '#5c7a42'))]; f.box('concrete', -2.0, L, G0, .55, 0, .25, '#5a5c59', step=2); g.box('boards', -.0, -a, G0, .5, 0, 1.2, '#7a6a55', back=True)

    # бревенчатый дом позади, к Коммунальной: щипец с окнами, полосатая крыша (белый, голубой, бордовый)
    Z2 = 59.85; f, Q, S = wall_frame(k, (-993.0, 1103.6), 43.0, Z2); L, D, E = 7.0, 10.2, 4.35; um, m, o, of = L/2, .95, .85, .7; LG, LD = '#8a4e2c', '#6f3d24'; zr = E+.1+m*um; top = lambda u: zr-.12-m*abs(u-um)
    q = [win(f, x, x+1.05, 1.2, 2.55, (.5,), '#7f8c90') for x in (1.0, 4.9)]; f.wall('logs', box(0, -.5, L, E), LG, q, step=.5); gq = win(f, um-1.15, um+1.15, 5.0, 6.35, (.33, .66), '#8d9a9f'); f.wall('boards', Polygon([(0, E), (L, E), (um, top(um))]), LG, [gq], step=.5)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); wl = [win(l, D-x-1.0, D-x, 1.2, 2.55, (.5,), '#7f8c90') for x in (1.2, 5.0, 7.8)]; l.wall('logs', box(0, -.5, D, E), LG, wl, step=.6); r.wall('logs', box(0, -.5, D, E), LG, [], step=.6); b.wall('logs', Polygon([(0, -.5), (L, -.5), (L, E), (um, top(um)), (0, E)]), LG, [], step=.7)
    for g, w in ((f, L), (l, D), (r, D)): [g.box('boards', x, x+.24, y, y+.22, 0, .16, '#d9d6c8' if j % 2 else '#4a3024') for x in (0, w-.24) for j, y in enumerate(np.arange(-.3, E-.2, .24))]
    zz = lambda u: zr-m*abs(u-um)
    for s in (-1, 1):
        for a, c, col in ((0, .36, '#c9ced2'), (.36, .68, '#4a94c8'), (.68, 1.0, '#743646')):
            u0, u1 = um+s*a*(um+o), um+s*c*(um+o); p = [Q(u0, of, zz(u0)), Q(u1, of, zz(u1)), Q(u1, -D-.5, zz(u1)), Q(u0, -D-.5, zz(u0))]; both(k, p if s < 0 else p[::-1], col, 'prof', '#5a3a26')
    ridge(k, Q(um, of, zr), Q(um, -D-.5, zr), '#c9ced2', .08); ze = zz(-o); g = S(0, of, 'f'); g.prism('boards', Polygon([(-o, ze-.2), (um, zr-.2), (L+o, ze-.2), (L+o, ze), (um, zr), (-o, ze)]), -.04, .02, '#5d2f24')
    S(0, -D, 'l').tube('zinc', [(D-.2, E+.05, o-.1), (D-.2, E-.3, .09), (D-.2, .1, .09)], .06, '#2f62b0', 7)


def b14(k):
    """Красная 14 (Коммунальная 30): жёлтый дощатый дом под бордовым профлистом, щипец с белым окошком, красный железный отлив, одно окно к улице, три к Коммунальной, слева жёлтая пристройка под красной крышей и зелёные ворота, перед домом бирюзовый штакетник.
    Уличные стены перемерены 31.12.2026 по 46.285031,60.769978 на 175 (2025-08) вместе со спутником z=21, остаток до 0,4 м. Стены к огороду и зад видны только сверху."""
    Z = ZB['b14']; f, Q, S = wall_frame(k, (-1000.37, 1056.29), 311.2, Z); L, D, E, G0, B0 = 7.5, 14.85, 3.0, -.5, .1; YL, YD, WH, RF, U, RD = '#c98f2a', '#b57f24', '#e4e6e2', '#4a2f22', '#4a2c2c', '#8a3a2c'; um, m, o, of = L/2, .70, .5, .5; zr = E+.05+m*(um+o); top = lambda u: zr-.1-m*abs(u-um)
    q = [owin(f, (2.19, 3.17, .72, 2.18), WH, '#e9ebe8', cw=.11, cols=2, top=.3)]; f.wall('boards', box(0, B0, L, E+.05), YL, q, step=.6); [f.box('boards', x, x+.16, B0, E, 0, .05, YD) for x in (0, L-.16)]
    gq = [owin(f, (3.4, 4.27, 3.62, 4.86), WH, '#e9ebe8', cw=.11, cols=2, top=.3)]; f.wall('boards', Polygon([(0, E+.05), (L, E+.05), (L, top(L)), (um, top(um)), (0, top(0))]), YL, gq, step=.6)
    tin(k, [Q(-o, of+.1, E-.08), Q(L+o, of+.1, E-.08), Q(L+.2, 0, E+.5), Q(-.2, 0, E+.5)], RD, '#6b4a22', .55); f.box('trim', -o, L+o, E-.2, E-.07, of+.06, of+.12, '#7d3427', step=2); f.quad('boards', (-o, E-.18, .02), (-o, E-.18, of+.08), (L+o, E-.18, of+.08), (L+o, E-.18, .02), YD)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); wr = [owin(r, (x-.58, x+.58, .64, 2.2), WH, '#e9ebe8', cw=.12, cols=2, top=.0) for x in (5.15, 9.6, 13.6)]; r.wall('boards', box(0, B0, D, E), YL, wr, step=.7); wl = [owin(l, (x, x+1.15, .72, 2.2), WH, '#e9ebe8', cw=.11, cols=2, top=.28) for x in (2.2, 5.6)]; l.wall('boards', box(0, B0, D, E), YL, wl, step=.7); b.wall('boards', Polygon([(0, B0), (L, B0), (L, top(L)), (um, top(um)), (0, top(0))]), YL, [], step=.8)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): g.box('boards', 0, w, G0, B0, -.05, .06, '#a5721f', step=2); g.box('boards', 0, .16, B0, E, 0, .05, YD); g.box('boards', w-.16, w, B0, E, 0, .05, YD)
    ze = zr-m*(um+o); P = lambda u, d: Q(u, d, zr-m*abs(u-um)); both(k, [P(-o, of), P(um, of), P(um, -D-.5), P(-o, -D-.5)], '#7a5450', 'prof', U); both(k, [P(L+o, of), P(L+o, -D-.5), P(um, -D-.5), P(um, of)], RF, 'prof', U); ridge(k, P(um, of), P(um, -D-.5), '#5a3436', .07)
    g = S(0, of, 'f'); g.prism('trim', Polygon([(-o, ze-.15), (um, zr-.15), (L+o, ze-.15), (L+o, ze), (um, zr), (-o, ze)]), -.03, .02, U); [both(k, [Q(um, of-.04, zr-.09), Q(um, 0, zr-.09), Q(u, 0, zr-.09-m*(um+o)), Q(u, of-.04, zr-.09-m*(um+o))], YD, 'boards', YD) for u in (-o, L+o)]
    for g, w in ((S(L+o, of, 'r'), D+of+.5), (S(-o, -D-.5, 'l'), D+of+.5)): g.box('trim', 0, w, ze-.14, ze, -.03, .01, U, step=2); g.box('boards', 0, w, ze-.13, ze-.09, -o, 0, YD, step=2)
    [chim(k, Q, u, d, .5, zr-m*abs(u-um)-.4, zr+.45, '#a9a49c', cap=False) for u, d in ((4.0, -5.4), (2.0, -4.4))]; r.box('sign', .22, .6, 1.95, 2.35, .05, .07, '#eef0ee'); f.box('sign', L-.62, L-.12, 2.05, 2.5, .05, .07, '#eef0ee'); f.text('sign', '14', L-.37, 2.16, .24, .075, '#2b2f55', maxw=.36); f.box('sign', L-.68, L-.06, 1.9, 2.0, .05, .07, '#e2e8ea')
    # жёлтая пристройка-крыльцо слева под красной крышей
    u0, d0, d1 = -2.6, -2.2, -5.6; g = S(u0, d0, 'f'); dq = box(.6, .15, 1.5, 2.05); g.wall('boards', box(0, B0-.2, -u0, 2.5), YL, [dq], step=.6); g.edges('trim', dq, -.06, .02, WH, inward=True); g.face('boardsv', dq, -.05, '#8a5a34'); S(u0, d1, 'l').wall('boards', box(0, B0-.2, d0-d1, 2.3), YL, [], step=.7); S(0, d1, 'b').wall('boards', box(0, B0-.2, -u0, 2.4), YL, [], step=.7); g.box('boards', 0, -u0, G0, B0-.2, -3.4, 0, '#a5721f', back=True); both(k, [Q(u0-.35, d0+.4, 2.3), Q(.02, d0+.4, 2.75), Q(.02, d1-.3, 2.75), Q(u0-.35, d1-.3, 2.3)], '#a8402e', 'metal', '#6b4a22'); g.box('trim', -.35, -u0, 2.3, 2.42, .36, .4, '#8a3424')


def b16(k):
    """Красная 16: красно-бурый дощатый дом под бурым железом, голубой щипец с забитым сеткой окошком, железный отлив над белым карнизом, три белых окна, справа отступившее крыльцо с остеклённой дверью и фрамугой.
    По 46.285643,60.769713 на 228 (зима 2020, проёмы) и 46.285566,60.769738 на 212 (2025-08), контур по спутнику z=20. Летом фасад до правого угла за сиренью; двор и зад со спутника."""
    Z = ZB['b16']; f, Q, S = wall_frame(k, (-974.74, 1036.08), 311.7, Z); L, D, E, G0, B0 = 6.94, 10.8, 3.45, -.9, .3; RB, BLU, WH, RF, U = '#6e3526', '#4a86b4', '#dfe1dd', '#5e3b33', '#4a332b'; um, m, o, of = L/2, .66, .55, .6; zr = E+.08+m*(um+o); top = lambda u: zr-.12-m*abs(u-um)
    q = [owin(f, (x-.1, x+1.08, 1.25, 3.0), WH, WH, cw=.13, cols=2, top=.3) for x in (1.0, 2.8, 4.6)]; f.wall('boards', box(0, B0, L, E+.1), RB, q, step=.6); [f.box('boards', x, x+.42, B0, E, 0, .07, '#7a3e2c') for x in (0, L-.42)]; f.box('trim', -.1, L+.1, E-.08, E+.1, 0, .2, '#c9c5b2', step=2)
    gq = box(3.2, 4.55, 3.85, 5.35); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), BLU, [gq], step=.6); f.edges('trim', gq, -.08, .03, '#b8bcb6', inward=True); f.prism('trim', gq.buffer(.09, join_style=2).difference(gq), 0, .04, '#b8bcb6'); f.face('metal', gq, -.05, '#8d8c86'); [f.box('metal', x, x+.012, 4.55, 5.35, -.05, -.035, '#5f5e5a') for x in np.arange(3.25, 3.85, .08)]
    both(k, [Q(-o, of+.05, E+.12), Q(L+o, of+.05, E+.12), Q(L+.3, 0, E+.72), Q(-.3, 0, E+.72)], RF, 'metal', U); [f.tube('metal', [(x, E+.15, of+.05), (x, E+.75, .02)], .018, '#533229', 4) for x in np.arange(0, L+.1, .7)]; f.box('trim', -o, L+o, E+.0, E+.13, of+.02, of+.07, '#7d3c2c', step=2)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); wl = [owin(l, (D-x-1.0, D-x, 1.25, 2.9), WH, WH, cw=.12, cols=2, top=.3) for x in (1.3, 3.8, 6.6)]; r.wall('boards', box(0, B0, D, E), RB, [owin(r, (1.6, 2.6, 1.25, 2.9), WH, WH, cw=.12, cols=2, top=.3)], step=.7); l.wall('boards', box(0, B0, D, E), RB, wl, step=.7); b.wall('boards', Polygon([(0, B0), (L, B0), (L, top(L)), (um, top(um)), (0, top(0))]), '#5f4a3c', [], step=.8)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): g.box('boards', 0, w, G0, B0, -.05, .06, '#5a3a2e', step=2)
    ze = zr-m*(um+o); P = lambda u, d: Q(u, d, zr-m*abs(u-um)); tin(k, [P(-o, of), P(um, of), P(um, -D-.5), P(-o, -D-.5)], '#664038', U, .6); tin(k, [P(L+o, of), P(L+o, -D-.5), P(um, -D-.5), P(um, of)], RF, U, .6); ridge(k, P(um, of), P(um, -D-.5), '#533229', .06)
    g = S(0, of, 'f'); g.prism('trim', Polygon([(-o, ze-.2), (um, zr-.2), (L+o, ze-.2), (L+o, ze-.01), (um, zr-.01), (-o, ze-.01)]), -.04, .02, '#7d3c2c'); [both(k, [Q(um, of-.04, zr-.1), Q(um, 0, zr-.1), Q(u, 0, zr-.1-m*(um+o)), Q(u, of-.04, zr-.1-m*(um+o))], '#b7b4a4', 'boards', '#b7b4a4') for u in (-o, L+o)]
    for g, w in ((S(L+o, of, 'r'), D+of+.5), (S(-o, -D-.5, 'l'), D+of+.5)): g.box('trim', 0, w, ze-.18, ze-.02, -.04, 0, '#7d3c2c', step=2); g.box('boards', 0, w, ze-.16, ze-.12, -o, 0, '#8f8a78', step=2)
    f.tube('zinc', [(L-.15, E-.1, .16), (L-.15, .3, .16), (L-.05, .1, .35)], .05, '#8d9596', 7)
    # крыльцо справа, отступившее от улицы
    x1, d0, d1, h = L+2.3, -3.6, -7.2, 2.75; g = S(L, d0, 'f'); w = x1-L; dq, tq = box(.75, .2, 1.75, 2.0), box(.45, 2.18, 1.95, 2.5); g.wall('boards', box(0, B0-.2, w, h), '#54291f', [dq, tq], step=.6); g.edges('trim', dq, -.06, .02, '#6b3426', inward=True); g.face('boardsv', dq, -.05, '#6b3426'); [g.box('glassl', x, x+.32, 1.05, 1.8, -.045, -.035, '#4a5458') for x in (.86, 1.32)]; g.edges('trim', tq, -.06, .02, '#b9bdb6', inward=True); g.face('glassl', tq, -.05, '#5a646a'); g.prism('trim', tq.buffer(.05, join_style=2).difference(tq), 0, .03, '#b9bdb6'); [g.box('trim', x, x+.025, 2.18, 2.5, -.05, -.02, '#b9bdb6') for x in np.arange(.65, 1.9, .2)]
    S(x1, d0, 'r').wall('boards', box(0, B0-.2, d0-d1, h), '#54291f', [], step=.7); S(x1, d1, 'b').wall('boards', box(0, B0-.2, w, h), '#54291f', [], step=.7); g.box('boards', 0, w, G0, B0-.2, -3.6, 0, '#4a2c22', back=True); g.box('boards', .4, 2.1, G0, .15, 0, .8, '#6b5646', back=True); a = [Q(L-.02, d0+.4, h+.28), Q(x1+.35, d0+.4, h+.0), Q(x1+.35, d1-.3, h+.0), Q(L-.02, d1-.3, h+.28)]; both(k, a, RF, 'metal', U); g.box('trim', -.1, w+.35, h-.08, h+.05, .36, .4, '#5a3329')
    chim(k, Q, um+.95, -5.2, .55, zr-1.1, zr+.35, '#4a3a34', cap=True); chim(k, Q, um-.6, -8.2, .5, zr-.9, zr+.3, '#5a443a')


def b15(k):
    """Красная 15: длинный дом под ярко-синей металлочерепицей с вальмой и коньковым «домиком», спереди гараж с белыми подъёмными воротами в блок-хаусе, рядом недостроенное крыльцо под общей крышей с чёрной дверью, синий забор с калиткой, табличка, ящик, тарелка.
    Решено по 46.285643,60.769713 на 4 и 48 (2025-08) с остатком 0 px вместе со спутником z=21. Точка одна; правый бок и зад видны только сверху, окна там по шагу."""
    Z = ZB['b15']; f, Q, S = wall_frame(k, (-971.12, 1062.62), 131.5, Z); L, D, E, G0 = 7.35, 21.8, 3.2, -.8; LG, BR, BL, U, WH = '#ab925c', '#3b2824', '#2f62b8', '#8d8f92', '#e4e6e4'; ze, zr, um, dh, o, of = 3.32, 6.25, 3.57, -3.9, .75, .65
    gd = box(.94, .3, 3.3, 2.42); f.wall('logs', box(0, .1, 3.81, E), LG, [gd], step=.6); f.edges('trim', gd, -.1, .02, BR, inward=True); f.prism('trim', box(.6, .15, 3.42, 2.62).difference(gd), 0, .06, BR); f.face('boards', gd, -.08, '#d9dbd8'); f.box('trim', 0, .1, .1, E, 0, .06, BR); f.box('trim', 3.66, 3.81, .1, E, 0, .06, BR); f.box('trim', 1.9, 1.98, 2.62, E, 0, .05, '#bfa66c')
    # недостроенное крыльцо под общей крышей
    dp = -4.4; g = S(3.81, 0, 'r'); wq = box(2.7, 1.3, 3.35, 2.45); g.wall('logs', box(0, .1, -dp, E), LG, [wq], step=.6); g.edges('trim', wq, -.08, .03, BR, inward=True); g.prism('trim', wq.buffer(.09, join_style=2).difference(wq), 0, .05, BR); g.face('glassl', wq, -.07, '#5b656a'); g = S(3.81, dp, 'f'); w = L-3.81; dq = box(1.75, .55, 2.65, 2.6); g.wall('plaster', box(0, .1, w, E), '#7d7a75', [dq], step=.6); g.face('metal', dq, .0, '#232428'); g.prism('trim', dq.buffer(.09, join_style=2).difference(dq), 0, .04, '#8a8780'); [g.box('trim', x, x+.07, .4, E, 0, .06, '#9a9791') for x in (.35, .85, 1.35)]; g.box('boards', 2.85, 3.05, .4, E, 0, .06, '#8a5a34'); g.box('boards', w-.12, w, .1, E, 0, .08, BR); f.tube('trim', [(6.98, .1, -.1), (6.98, E, -.1)], .09, '#6e5a4e', 10); f.box('concrete', 3.81, L, G0, .45, dp, 0, '#9b978e', back=True)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); q = [box(x, 1.2, x+1.1, 2.6) for x in (6.2, 9.4, 13.2, 16.4, 19.4)]; r.wall('logs', box(-dp, .1, D, E), LG, q, step=.8); q2 = [box(D-x-1.1, 1.2, D-x, 2.6) for x in (13.2, 16.4, 19.4)]; l.wall('logs', box(0, .1, D, E), LG, q2, step=.8); b.wall('logs', Polygon([(0, .1), (L, .1), (L, E), (L-um, zr-.15), (0, E)]), LG, [], step=.8)
    for g, qq in ((r, q), (l, q2)):
        for x in qq: h = x.buffer(-.07, join_style=2); g.edges('trim', x, -.09, 0, WH, inward=True); g.prism('trim', x.difference(h), -.09, -.03, WH); g.prism('trim', x.buffer(.09, join_style=2).difference(x), 0, .04, BR); g.face('glassl', h, -.08, '#566065'); a, _, c, _ = x.bounds; g.box('trim', (a+c)/2-.03, (a+c)/2+.03, 1.25, 2.55, -.08, -.03, WH)
    for g, x0, x1 in ((f, 0, .6), (f, 3.42, 3.81), (r, -dp, D), (l, 0, D), (b, 0, L)): g.box('concrete', x0, x1, G0, .12, -.05, .03, '#8d8a83', step=2)
    # синяя металлочерепица: вальма спереди, конёк с домиком, щипец сзади
    xl, xr, db, zh = -o, L+.52, -D-.5, 5.88; dt = -3.75; K0, K1 = Q(um, dt, zh), Q(um, db, zr); A, B, C, E_ = Q(xl, of, ze), Q(xr, of, ze), Q(xr, db, ze), Q(xl, db, ze); R0 = Q(um, dt+.35, zr); n = 14
    def tile(P0, P1, T1, T0, c, n):                                                                                                                 # ряды черепицы ступеньками вдоль ската: низ P0-P1, верх T0-T1
        P0, P1, T0, T1 = (np.asarray(p, float) for p in (P0, P1, T0, T1))
        for i in range(n): a, b_ = i/n, (i+1)/n; u = np.array((0, 0, .035)); both(k, [P0+(T0-P0)*a+u, P1+(T1-P1)*a+u, P1+(T1-P1)*b_, P0+(T0-P0)*b_], c, 'metal', U)
    tile(A, B, K0+np.array((0, 0, 0)), K0, '#3a70cc', 11); Kb = Q(um, db, zr); tile(B, C, Kb, Q(um, dt, zr), '#4a7fd6', 11); tile(E_, A, Q(um, dt, zr), Kb, '#2a56a4', 11)
    both(k, [R0, Q(um+.75, dt-.1, zr-.62), Q(um, dt, zh-.05)], '#22468a', 'metal', U); both(k, [R0, Q(um-.75, dt-.1, zr-.62), Q(um, dt, zh-.05)], '#22468a', 'metal', U); ridge(k, R0, Kb+np.array((0, 0, .03)), '#2b57a6', .08); [ridge(k, p, K0+np.array((0, 0, .05)), '#5c7fb8', .07) for p in (A, B)]
    for g, w in ((S(xl, of, 'f'), xr-xl), (S(xr, of, 'r'), of-db), (S(xl, db, 'l'), of-db)): g.box('trim', 0, w, ze-.2, ze+.02, -.04, .01, '#dcdedb', step=2)
    f.quad('boards', (xl, ze-.18, of), (xr, ze-.18, of), (xr, ze-.18, dp), (xl, ze-.18, dp), '#cfcdc6'); [S(x, db, s_).box('boards', *((0, of-db) if s_ == 'l' else (0, of-db)), ze-.19, ze-.17, -.75, 0, '#cfcdc6', step=2) if s_ == 'l' else S(x, of, s_).box('boards', 0, of-db, ze-.19, ze-.17, -.55, 0, '#cfcdc6', step=2) for x, s_ in ((xl, 'l'), (xr, 'r'))]
    chim(k, Q, um+.35, -15.3, .5, zr-.55, 6.95, '#8a5a48'); g = Frame(k, Q(um+.3, -13.1, 0)[:2], f.t, Z); g.box('metal', -.16, .16, zr-.4, 7.0, -.16, .16, '#a9b0b2', back=True)
    # тарелка, синий забор с калиткой, табличка и ящик
    e = Frame(k, Q(4.0, .35, 0)[:2], f.t, Z); e.prism('trim', ellipse(0, 2.72, .42, .44, 24), 0, .04, '#d4d5d2'); e.tube('metal', [(0, .9, -.05), (0, 2.6, -.05)], .03, '#b9bcba', 6)
    P_ = [(3.85, .1), (8.6, .38), (15.4, 1.35)]
    for (u0, d0), (u1, d1) in zip(P_, P_[1:]): p, q_ = Q(u0, d0, 0), Q(u1, d1, 0); w = float(np.hypot(*(q_-p)[:2])); g = Frame(k, p[:2], (q_-p)[:2]/w, Z); g.box('prof', 0, w, .1, 1.78, -.02, .02, '#2a549c', back=True)
    g.box('sign', 1.55, 2.0, 1.15, 1.55, .02, .04, '#dfe3e6'); g.text('sign', '15', 1.78, 1.25, .24, .045, '#32445a', maxw=.34); g.box('metal', .35, .78, 1.05, 1.45, .02, .16, '#23488f'); g.box('metal', 1.0, 1.12, 1.05, 1.22, .02, .05, '#c9c7bb'); [g.box('dark', x, x+.012, .1, 1.78, .021, .024, '#16294a') for x in (.02, 1.18)]


def b13(k):
    """Красная 13 на углу с Коммунальной: низкий охристый дощатый дом под старой шиферной крышей с вальмой сзади, жёлтый щипец с чердачным окошком, шиферный отлив, три окна справа, железный навес сбоку, труба с жестяным фартуком, низкий красно-бурый штакетник.
    Обе уличные стены перемерены 31.12.2026 по 46.285031,60.769978 на 85 (2025-08) вместе со спутником z=21, остаток до 0,3 м. Двор и зад со спутника."""
    Z = ZB['b13']; f, Q, S = wall_frame(k, (-989.36, 1078.93), 132.5, Z); L, D, E, G0, B0 = 9.2, 10.5, 2.26, -.5, .1; OC, WH, SL, GB = '#b99a55', '#e2e4de', '#d8cfc0', '#c2a154'; m, zr, um, o, of = .77, 5.97, 4.6, .3, .45; top = lambda u: zr-.12-m*abs(u-um)
    win = lambda g, b: owin(g, b, WH, WH, cw=.1, cols=2, top=.66)
    f.wall('boards', box(0, B0, L, E), OC, [owin(f, (x, x+.81, .5, 1.58), WH, WH, cw=.06, cols=2, top=.36) for x in (4.21, 5.76, 7.29)], step=.6); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), GB, [owin(f, (4.1, 4.88, 3.6, 4.62), '#b08a40', '#a58443', cw=.07, cols=2, top=.36)], step=.6); [f.box('boardsv', x, x+w, B0, 2.1, 0, .06, '#c4a55e') for x, w in ((0, .42), (3.45, .4), (L-.42, .42))]
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); r.wall('boards', box(0, B0, D, E), OC, [win(r, (x, x+.75, .7, 1.75)) for x in (1.2, 2.95, 4.65)], step=.7); r.box('boardsv', 0, .4, B0, E, 0, .06, '#c4a55e'); l.wall('boards', box(0, B0, D, E), OC, [owin(l, (D-x-1.44, D-x, .6, 2.12), WH, WH, cw=.16, cols=2, top=.32) for x in (.94, 3.87, 8.31)], step=.7); [l.box('boardsv', D-x-w, D-x, B0, E, 0, .06, '#c4a55e') for x, w in ((.0, .5), (5.73, .35), (D-.3, .3))]; [l.box('trim', D-x-1.5, D-x+.06, 2.05, 2.15, 0, .07, WH) for x in (.94, 3.87, 8.31)]; b.wall('boardsv', box(0, B0, L, E), '#7f745f', [], step=.8)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): g.box('boards', 0, w, G0, B0, -.05, .05, '#8a7b5c', step=2)
    ze = zr-m*(um+o); dr_, db = -7.9, -D-.45; P = lambda u, d: Q(u, d, zr-m*abs(u-um)); both(k, [P(-o, of), P(um, of), P(um, dr_), P(-o, db)], '#cdc2ae', 'slate', '#4a4740'); both(k, [P(L+o, of), P(L+o, db), P(um, dr_), P(um, of)], SL, 'slate', '#4a4740'); both(k, [P(L+o, db), P(-o, db), P(um, dr_)], '#c3b9a6', 'slate', '#4a4740'); [ridge(k, p, q, '#b4bcbf', .06) for p, q in ((Q(um, of, zr+.03), Q(um, dr_, zr+.03)), (P(-o, db), P(um, dr_)), (P(L+o, db), P(um, dr_)))]
    g = S(0, of, 'f'); g.prism('trim', Polygon([(-o, ze-.18), (um, zr-.18), (L+o, ze-.18), (L+o, ze-.01), (um, zr-.01), (-o, ze-.01)]), -.04, .02, '#c9aa62'); [both(k, [Q(um, of-.04, zr-.1), Q(um, 0, zr-.1), Q(u, 0, zr-.1-m*(um+o)), Q(u, of-.04, zr-.1-m*(um+o))], '#b59650', 'boards', '#b59650') for u in (-o, L+o)]
    tin(k, [Q(-.25, of+.1, 2.08), Q(L+.25, of+.1, 2.08), Q(L+.05, 0, 2.52), Q(-.05, 0, 2.52)], '#b9c0c2', '#6d6a62', 1.2); f.box('trim', -.25, L+.25, 1.93, 2.09, of+.06, of+.1, '#c9aa62', step=2); f.quad('boards', (-.25, 1.95, of+.08), (L+.25, 1.95, of+.08), (L+.25, 1.98, 0), (-.25, 1.98, 0), '#a08a52')
    f.box('sign', .02, .36, 1.62, 1.94, .06, .08, '#c9c3a8'); f.text('sign', '13', .19, 1.69, .2, .084, '#2b2f35', maxw=.28); f.lathe('metal', [(0, 0), (.2, .02), (.3, .07), (.33, .1), (.3, .09), (.18, .05), (0, .03)], .75, of+.16, '#d9dcdc', 18, y=2.2) if False else None; f.prism('metal', ellipse(.95, 2.3, .12, .33, 18), of+.1, of+.15, '#d9dcdc'); f.tube('metal', [(.95, 2.3, of+.1), (.95, 2.05, .02)], .02, '#8f9496', 5)
    for g, w in ((S(L+o, of, 'r'), of-db), (S(-o, db, 'l'), of-db), (S(L+o, db, 'b'), L+2*o)): g.box('trim', 0, w, ze-.17, ze-.02, -.04, .0, '#b59b5e', step=2)
    both(k, [Q(L+o-.2, -4.9, ze+.12), Q(L+1.75, -4.9, 2.12), Q(L+1.75, -10.6, 2.12), Q(L+o-.2, -10.6, ze+.12)], '#9fa9ad', 'metal', '#6d6a62'); [f.tube('boards', [(L+1.6, -.3, d), (L+1.6, 2.1, d)], .05, '#6f6657', 5) for d in (-5.0, -7.8, -10.5)]
    chim(k, Q, um+.1, -4.1, .5, zr-.35, 6.85, '#4a3a34'); g = Frame(k, Q(um+.35, -4.1, 0)[:2], f.t, Z); g.box('metal', -.55, .4, zr-.75, zr+.16, -.38, .38, '#9ba6ab', back=True); f.tube('metal', [(um, zr, -1.5), (um, zr+1.6, -1.5)], .025, '#46443f', 5); f.tube('metal', [(um+.1, zr, -6.2), (um+.6, zr+1.8, -6.4)], .025, '#46443f', 5); f.tube('metal', [(um-.4, zr+1.5, -6.4), (um+1.3, zr+1.6, -6.4)], .012, '#46443f', 4)


def b21(k):
    """Красная 21: охристый дощатый дом под светлой железной крышей с двумя трубами в жестяных колпаках, спереди три окна и бирюзовый отлив, справа крыльцо с голубой дверью и веранда с широким окном под продолженным скатом.
    Решено по 46.286814,60.769189 на 12 (2025-08) с готовой камеры дома 23 и спутнику z=21; фасад за рябиной взят по зиме 2020, поэтому точность 0,5 м. Зад и левый бок по спутнику."""
    Z = ZB['b21']; f, Q, S = wall_frame(k, (-922.6, 1020.0), 130.2, Z); L, D, E, G0, B0 = 6.6, 11.2, 3.35, -.8, .75; OC, WH, TQ, RF, U = '#b58c40', '#e6e8e2', '#4f8f84', '#98a3a8', '#5a6266'; m, zr, um, UA = .63, 5.8, L/2, 7.5; H = lambda u, d: Q(u, d, zr-m*abs(u-um)); top = lambda u: zr-.1-m*abs(u-um)
    win = lambda g, b: owin(g, b, WH, WH, cw=.11, cols=2, top=.68)
    f.wall('boards', box(0, B0, L, E), OC, [win(f, (x, x+.86, 1.38, 2.62)) for x in (.95, 2.87, 4.79)], step=.6); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), OC, [win(f, (2.95, 3.65, 4.05, 4.9))], step=.6)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); r.wall('boards', box(0, B0, 3.7, 3.5), OC, [win(r, (1.45, 2.4, 1.2, 2.58))], step=.6); dr = box(2.58, .75, 3.3, 2.05); r.face('dark', dr, .01, '#2b2a28'); r.prism('trim', dr.buffer(.06, join_style=2).difference(dr), 0, .04, '#6fa79d'); e = Frame(k, Q(L, -2.58, 0)[:2], (Q(L+.75, -2.75, 0)-Q(L, -2.58, 0))[:2]/np.hypot(*(Q(L+.75, -2.75, 0)-Q(L, -2.58, 0))[:2]), Z); e.box('boards', 0, .72, .8, 2.03, -.03, .03, '#79aba2', back=True); [e.box('glassl', x, x+.12, 1.45, 1.92, .03, .04, '#5d6c6c') for x in (.1, .3, .5)]
    l.wall('boards', box(0, B0, D, E+.1), OC, [win(l, (x, x+.86, 1.3, 2.58)) for x in (2.0, 5.0, 8.2)], step=.7); b.wall('boardsv', Polygon([(0, B0), (L, B0), (L, top(L)), (um, top(um)), (0, top(0))]), '#8a6d38', [], step=.8)
    for g, w in ((f, L), (r, 3.7), (l, D)): g.box('boards', 0, .5, B0, 3.05, 0, .05, '#bd9547'); g.box('boards', w-(.5 if w > 5 else 0), w, B0, 3.05, 0, .05, '#bd9547') if w > 5 else None; g.box('boardsv', 0, w, 3.05, 3.3, 0, .08, '#a87f38', step=2)
    p0, p1 = -3.7, -D; g = S(L, p0, 'f'); g.wall('boards', box(0, G0, UA-L, 3.0), '#a89668', [], step=.6); v = S(UA, p0, 'r'); q = [box(.95, 1.3, 2.75, 2.5), box(4.35, 1.3, 5.8, 2.5)]; v.wall('boards', box(0, G0, p0-p1, 2.95), OC, q, step=.7)
    for x in q:
        h = x.buffer(-.05, join_style=2); a, c, e_, d = h.bounds; v.edges('trim', x, -.07, 0, WH, inward=True); v.prism('trim', x.difference(h), -.07, -.02, WH); v.prism('trim', x.buffer(.09, join_style=2).difference(x), 0, .04, WH); v.face('glassl', h, -.06, '#3c4443'); [v.box('trim', a+(e_-a)*i/7-.02, a+(e_-a)*i/7+.02, c, d, -.06, -.02, WH) for i in range(1, 7)]; v.box('trim', a, e_, 2.08, 2.13, -.06, -.02, WH)
    S(UA, p1, 'b').wall('boardsv', box(0, G0, UA-L, 2.95), '#8a6d38', [], step=.8)
    for g, w in ((f, L), (r, 3.7), (l, D), (b, L)): g.box('brickp', 0, w, G0, B0, -.04, .02, '#7d6a58', step=2)
    # крыша, отлив, трубы
    o, of, db = .45, .5, -D-.35; ua = UA+.4; tin(k, [H(-o, of), H(um, of), H(um, db), H(-o, db)], '#8a969c', U, .6); tin(k, [H(L+o, of), H(L+o, p0+.35), H(um, p0+.35), H(um, of)], RF, U, .6); tin(k, [H(ua, p0+.35), H(ua, db), H(um, db), H(um, p0+.35)], RF, U, .6); ridge(k, Q(um, of, zr+.02), Q(um, db, zr+.02), '#a5afb4', .05)
    tin(k, [Q(-o, of+.04, 3.36), Q(L+o, of+.04, 3.36), Q(L+o-.4, 0, 3.72), Q(-o+.4, 0, 3.72)], '#47867b', U, .6); f.box('trim', -o, L+o, 3.2, 3.36, of-.03, of+.02, '#c9cbc4', step=2); f.quad('boards', (-o, 3.24, of), (L+o, 3.24, of), (L+o, 3.28, 0), (-o, 3.28, 0), '#9a8a60')
    g = S(0, of, 'f'); ze = zr-m*(um+o); g.prism('trim', Polygon([(-o, ze-.02), (um, zr-.16), (L+o, ze-.02), (L+o, ze+.01), (um, zr+.01), (-o, ze+.01)]), 0, .04, '#aab2b4'); g = S(0, p0+.35, 'f'); g.prism('trim', Polygon([(L+o, ze-.12), (ua, zr-m*(ua-um)-.12), (ua, zr-m*(ua-um)+.01), (L+o, ze+.01)]), 0, .04, '#aab2b4')
    for g, w, h_ in ((S(L+o, of, 'r'), of-p0-.35, ze), (S(-o, db, 'l'), of-db, ze), (S(ua, p0+.35, 'r'), p0+.35-db, zr-m*(ua-um))): g.box('trim', 0, w, h_-.16, h_-.02, -.05, 0, '#c4c6be', step=2)
    for d in (-5.2, -8.7): g = Frame(k, Q(um+.1, d, 0)[:2], f.t, Z); g.box('metal', -.2, .2, 5.4, 6.2, -.2, .2, '#8f999d', back=True); g.box('metal', -.27, .27, 6.15, 6.6, -.27, .27, '#a9b4b8', back=True); [both(k, [g.W([(s*.3, 6.6, .3)])[0], g.W([(0, 6.86, .3)])[0], g.W([(0, 6.86, -.3)])[0], g.W([(s*.3, 6.6, -.3)])[0]], '#a9b4b8', 'metal', '#6a7276') for s in (-1, 1)]
    f.tube('metal', [(um-.1, zr, -1.4), (um-.1, zr+1.7, -1.4), (um-.4, zr+1.8, -1.4)], .02, '#4a4a48', 4)


def b19(k):
    """Красная 19: дом в мятном сайдинге с кремовым фронтоном и высокой крышей из профлиста: три окна, бирюзовая дверь под двускатным козырьком, чердачное окно, табличка; справа длинный оштукатуренный сарай соседей, зелёная калитка с воротами.
    Решено по 46.285980,60.769570 на 48 и 92 и 46.286424,60.769367 на 340 (2025-08) с остатком 0-2 px и спутнику z=21. Левый бок за черёмухой, правый за рябиной: окна там частью по шагу, зад по спутнику."""
    Z = ZB['b19']; f, Q, S = wall_frame(k, (-937.71, 1033.83), 129.94, Z); L, D, E, G0, B0 = 8.7, 10.05, 3.6, -1.0, .4; MT, CR, WH, RF, U = '#a8c0a4', '#d6d1c0', '#e6e8e4', '#87939a', '#59646a'; m = .808; zr = 7.42; um = L/2; H = lambda u, d: Q(u, d, zr-m*abs(u-um)); top = lambda u: zr-.1-m*abs(u-um)
    def win(g, b, cols=2, tr=None):
        q = box(b[0]+.07, b[2]+.06, b[1]-.07, b[3]-.07); h = q.buffer(-.05, join_style=2); g.edges('trim', q, -.1, 0, WH, inward=True); g.prism('trim', q.difference(h), -.09, -.04, WH); g.prism('trim', box(b[0], b[2], b[1], b[3]).difference(q), 0, .03, WH); g.face('glassl', h, -.09, '#4d5659'); x0, y0, x1, y1 = h.bounds
        for i in range(1, cols): x = x0+(x1-x0)*i/cols; g.box('trim', x-.035, x+.035, y0, y1, -.08, -.04, WH)
        if tr: g.box('trim', x0, x1, y0+(y1-y0)*tr-.025, y0+(y1-y0)*tr+.025, -.08, -.04, WH)
        return q
    dr = box(6.12, .55, 6.9, 2.4); q = [win(f, (.9, 1.9, 1.73, 3.07)), win(f, (2.53, 3.52, 1.73, 3.07)), win(f, (4.14, 5.14, 1.73, 3.07)), win(f, (6.24, 6.8, 2.6, 2.94), 1), dr]; f.wall('boards', box(0, B0, L, E), MT, q, step=.6); f.edges('trim', dr, -.08, 0, WH, inward=True); f.prism('trim', box(6.05, .55, 6.97, 2.47).difference(dr), 0, .03, WH); f.face('boardsv', dr, -.07, '#3f9c92'); [f.box('trim', x, x+.03, .7, 2.2, -.07, -.045, '#35877e') for x in (6.32, 6.5, 6.68)]; f.box('concrete', 5.9, 7.2, G0, .5, 0, 1.0, '#9a968c', back=True)
    f.box('sign', 8.31, 8.62, 2.06, 2.42, 0, .03, '#e8ebee'); f.text('sign', '19', 8.465, 2.15, .2, .035, '#22324a', maxw=.25); [f.box('trim', x-.03, x+.03, B0, E, 0, .035, WH) for x in (3.76, 5.03)]; f.box('trim', 0, L, E-.03, E+.03, 0, .04, '#d5d0be', step=2)
    aw = win(f, (3.93, 4.87, 4.6, 5.52), 3, .62); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (um, top(um)), (0, top(0))]), CR, [aw], step=.6); f.tube('metal', [(5.02, 5.55, 0), (5.02, 5.55, .25), (5.12, 5.8, .3)], .02, '#6a6a66', 5)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); r.wall('boards', box(0, B0, D, E), MT, [win(r, (.92, 1.44, 2.38, 2.76), 1), win(r, (4.0, 5.0, 1.73, 3.0)), win(r, (7.0, 8.0, 1.73, 3.0))], step=.7); l.wall('boards', box(0, B0, D, E), MT, [win(l, (D-5.7, D-4.72, 1.66, 2.56)), win(l, (D-8.95, D-8.2, 1.66, 2.4))], step=.7); b.wall('boards', Polygon([(0, B0), (L, B0), (L, top(L)), (um, top(um)), (0, top(0))]), MT, [win(b, (2.2, 3.2, 1.73, 3.0)), win(b, (5.5, 6.5, 1.73, 3.0))], step=.8)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): g.box('boards', 0, w, G0, B0, -.06, .0, '#24413f', step=2); g.box('trim', -.02, .1, B0, E, 0, .035, WH); g.box('trim', w-.1, w+.02, B0, E, 0, .035, WH)
    # крыша из профлиста, светлая подшивка
    o, of, db = .3, .45, -D-.3; both(k, [H(-o, of), H(um, of), H(um, db), H(-o, db)], RF, 'prof', '#c4bfae'); both(k, [H(L+o, of), H(L+o, db), H(um, db), H(um, of)], '#9aa6ac', 'prof', '#c4bfae'); ridge(k, Q(um, of, zr+.02), Q(um, db, zr+.02), '#7d898f', .07)
    for d, z0 in ((of, -.02), (db, -.03)): g = S(0, d, 'f'); g.prism('trim', Polygon([(-o, zr-m*(um+o)-.17), (um, zr-.17), (L+o, zr-m*(um+o)-.17), (L+o, zr-m*(um+o)-.01), (um, zr-.01), (-o, zr-m*(um+o)-.01)]), z0, z0+.05, '#c9c4b2')
    for g in (S(L+o, of, 'r'), S(-o, db, 'l')): g.box('trim', 0, of-db, zr-m*(um+o)-.17, zr-m*(um+o)-.02, -.05, .0, '#c2bdaa', step=2); g.box('boards', 0, of-db, zr-m*(um+o)-.15, zr-m*(um+o)-.12, -o, 0, '#aeb0a0', step=2)
    # козырёк двускатный над дверью
    a0, a1, am, zc, zd, dd = 5.2, 8.0, 6.6, 3.42, 2.98, .92; [both(k, [Q(x0, dd, zd), Q(am, dd, zc), Q(am, 0, zc), Q(x0, 0, zd)], c_, 'metal', '#8f9692') for x0, c_ in ((a0, '#77848a'), (a1, '#8a969b'))]; g = S(0, dd, 'f'); g.prism('metal', Polygon([(a0, zd-.05), (a1, zd-.05), (a1, zd+.02), (am, zc+.02), (a0, zd+.02)]), -.05, .0, '#6f7c80'); g.prism('trim', ellipse(am, 3.14, .09, .09, 14), 0, .02, '#3a3f40'); [f.tube('metal', [(x, 2.55, 0), (x, 2.95, .8)], .015, '#5a5f60', 5) for x in (a0+.12, a1-.12)]
    # оштукатуренный сарай соседей под плоской железной крышей
    u0, u1, d0, d1 = 12.1, 17.6, 3.3, -15.8; w = u1-u0; g = S(u0, d0, 'f'); zs = lambda x: 2.56-.05*x; dg = box(1.5, .15, 4.0, 2.05); g.wall('plaster', Polygon([(0, G0), (w, G0), (w, zs(w)), (0, zs(0))]), '#b9b6ad', [dg], step=.8); g.edges('plaster', dg, -.12, 0, '#a39f96', inward=True); g.face('metal', dg, -.1, '#a8a096'); g.box('metal', 2.73, 2.77, .15, 2.05, -.1, -.08, '#7d776e'); S(u0, d1, 'l').wall('plaster', box(0, G0, d0-d1, zs(0)), '#a5a39c', [], step=1); S(u1, d0, 'r').wall('plaster', box(0, G0, d0-d1, zs(w)), '#a5a39c', [], step=1); S(u1, d1, 'b').wall('boardsv', Polygon([(0, G0), (w, G0), (w, zs(0)), (0, zs(w))]), '#7c776c', [], step=1)
    both(k, [Q(u0-.25, d0+.45, zs(0)+.1), Q(u1+.3, d0+.45, zs(w)+.08), Q(u1+.3, d1-.3, zs(w)+.08), Q(u0-.25, d1-.3, zs(0)+.1)], '#c2cacd', 'metal', '#6a675f')
    # зелёная калитка с аркой и ворота
    GR = '#1f4a3c'; g = Frame(k, Q(6.0, 3.4, 0)[:2], (Q(10.0, 4.0, 0)-Q(6.0, 3.4, 0))[:2]/4.045, Z); g.prism('metal', shapely.union_all([box(.05, .4, .98, 1.78), ellipse(.515, 1.78, .465, .16, 16)]), -.02, .02, GR); g.back('metal', box(.05, .4, .98, 1.78), GR, -.021) if hasattr(g, 'back') else None; [g.box('prof', x0, x1, .35, 1.88, -.02, .02, GR, back=True) for x0, x1 in ((1.02, 1.95), (2.0, 4.0))]; [g.box('metal', x-.04, x+.04, G0, 1.92, -.04, .04, '#1a3d32', back=True) for x in (0, 1.0, 1.97, 4.04)]; g.box('sign', 1.3, 1.56, 1.5, 1.85, .02, .04, '#dfe3e4'); g.text('sign', '19', 1.43, 1.58, .2, .045, '#30363a', maxw=.2); g.box('metal', 1.1, 1.34, 1.05, 1.32, .02, .12, '#14312a')


def b17k(k):
    """Красная 17: дом в кремовом сайдинге с тёмными наличниками, бурой дверью и чердачным окном под старым шифером, правый скат продолжен над низким приделом с трубой; сзади недостроенная двухэтажная коробка из газоблоков с уступом и железным навесом на столбах; штабель бруса под листами шифера.
    Решено по 46.285980,60.769570 на 4 и 48 (2025-08) с остатком 0-3 px и спутнику z=21. Точка одна, ширина взята по спутнику; левый бок, зад и крыша коробки по спутнику."""
    Z = ZB['b17k']; f, Q, S = wall_frame(k, (-954.38, 1047.52), 131.55, Z); G0, B0 = -.7, .4; CR, DK, BR, WH = '#bab29d', '#3c4047', '#4a322d', '#e6e8e6'; U = 9.83; ur, zr = 3.71, 7.0; dr1 = -8.5
    zt = lambda u: zr-.85*(ur-u) if u < ur else (zr-.767*(u-ur) if u < 7.92 else 3.77-.4*(u-7.92))
    def win(g, b, low=.42, cs=True):
        q = box(b[0]+.1, b[2]+.1, b[1]-.1, b[3]-.1); h = q.buffer(-.06, join_style=2); g.edges('trim', q, -.09, 0, WH, inward=True); g.prism('trim', q.difference(h), -.09, -.03, WH); g.prism('trim', box(b[0], b[2], b[1], b[3]).difference(q), 0, .05, DK); g.face('glassl', h, -.08, '#50595b'); x0, y0, x1, y1 = h.bounds; yt = y0+(y1-y0)*.74
        g.box('trim', x0, x1, yt-.035, yt+.035, -.08, -.02, WH); g.box('trim', (x0+x1)/2-.035, (x0+x1)/2+.035, y0, yt, -.08, -.02, WH); g.box('trim', x0, (x0+x1)/2, y0+(yt-y0)*low-.02, y0+(yt-y0)*low+.02, -.08, -.03, WH); return q
    L = 9.2; dq = box(7.67, .35, 8.58, 2.25); q = [win(f, (1.15, 2.42, 1.3, 2.98)), win(f, (3.05, 4.27, 1.3, 2.98)), win(f, (4.95, 6.2, 1.3, 2.98)), dq]; f.wall('boards', Polygon([(0, B0), (L, B0), (L, 2.75), (L, zt(L)-.12), (7.9, zt(7.9)-.12), (7.4, 3.7), (0, 3.7)]), CR, q, step=.6); f.face('metal', dq, .02, BR); f.prism('metal', dq.buffer(.05, join_style=2).difference(dq), 0, .05, '#3a2723'); f.prism('metal', ellipse(8.12, 1.55, .27, .42, 20).difference(ellipse(8.12, 1.55, .23, .38, 20)), .02, .035, '#5a3d37'); f.box('metal', 8.0, 8.26, 1.05, 1.4, .02, .11, '#553a34'); f.text('sign', '17', 8.12, 1.62, .15, .03, '#d7d8d6', maxw=.2)
    [f.box('trim', x-.025, x+.025, B0, 3.7, 0, .035, '#cbc4b0') for x in (7.0,)]; f.box('trim', 0, .1, B0, 3.6, 0, .05, DK); f.box('trim', L-.1, L, B0, 2.75, 0, .06, DK)
    aq = win(f, (3.34, 4.6, 4.15, 5.77)); f.wall('boards', Polygon([(.35, 3.95), (7.35, 3.95), (ur, zt(ur)-.15)]), CR, [aq], step=.6)
    # уступ справа, низкий придел, левая стена, зад
    S(L, 0, 'r').wall('boards', box(0, B0, 1.16, 2.95), '#c3bba6', [], step=.6); g = S(L, -1.16, 'f'); g.wall('boards', box(0, B0, U-L, 2.95), '#b5ab92', [], step=.6); g.box('trim', U-L-.09, U-L, B0, 2.9, 0, .05, DK); g.box('trim', 0, .06, B0, 2.9, 0, .04, DK)
    r = S(U, -1.16, 'r'); w = -1.16-dr1; rq = box(.42, 2.02, 1.18, 2.48); r.wall('boards', box(0, B0, w, 2.9), '#c1b9a5', [rq], step=.7); r.edges('trim', rq, -.08, .03, DK, inward=True); r.prism('trim', rq.buffer(.05, join_style=2).difference(rq), 0, .04, DK); r.face('glassl', rq, -.07, '#4a3a34'); r.box('trim', 0, .09, B0, 2.9, 0, .05, DK); r.box('trim', w-.09, w, B0, 2.9, 0, .05, DK); r.box('trim', 5.2, 5.25, B0, 2.7, 0, .03, '#cbc4b0'); r.tube('metal', [(4.35, 2.45, .02), (4.35, 2.45, .5), (4.35, 3.75, .5)], .07, '#a3a6a5', 8)
    S(0, dr1, 'l').wall('boards', box(0, B0, -dr1, 3.7), CR, [win(S(0, dr1, 'l'), (3.0, 4.2, 1.3, 2.98))], step=.8); b = S(U, dr1, 'b'); b.wall('boards', Polygon([(0, B0)]+[(U, B0)]+[(U-u, zt(u)-.12) for u in (0, ur, 7.92, U)]), CR, [], step=.8)
    for g, x0, x1 in ((f, 0, L), (S(L, 0, 'r'), 0, 1.16), (S(L, -1.16, 'f'), 0, U-L), (r, 0, w), (S(0, dr1, 'l'), 0, -dr1), (b, 0, U)): g.box('boardsv', x0, x1, G0, B0+.02, -.06, .02, '#432e2b', step=1)
    # старый шифер: два ската и отлогое продолжение направо
    o, of, db = -.34, .55, dr1-.3; P = lambda u, d: Q(u, d, zt(u)); SL = '#b4b0a8'; both(k, [P(o, of), P(ur, of), P(ur, db), P(o, db)], '#a8a49c', 'slate', '#3b3a38'); both(k, [P(7.92, of), P(7.92, db), P(ur, db), P(ur, of)], SL, 'slate', '#3b3a38'); both(k, [P(7.92, of), P(9.65, of), P(9.65, -.75), P(7.92, -.75)], '#bcb8b0', 'slate', '#3b3a38'); both(k, [P(7.92, -.75), P(10.2, -.75), P(10.2, db), P(7.92, db)], '#bcb8b0', 'slate', '#3b3a38'); ridge(k, Q(ur, of, zr+.03), Q(ur, db, zr+.03), '#a9b2b6', .07)
    g = S(0, of, 'f'); X = (o, ur, 7.92, 9.65); g.prism('trim', Polygon([(u, zt(u)-.02) for u in X]+[(u, zt(u)-.2) for u in X[::-1]]), -.05, .02, '#474a50'); g = S(0, -.75, 'f'); g.prism('trim', Polygon([(9.65, zt(9.65)-.02), (10.2, zt(10.2)-.02), (10.2, 2.68), (9.65, 2.68)]), -.05, .0, CR); S(9.65, of, 'r').box('trim', 0, of+.75, zt(9.65)-.36, zt(9.65)-.04, -.05, 0, CR)
    g = S(10.2, -.75, 'r'); g.box('trim', 0, -.75-db, 2.66, zt(10.2)-.02, -.04, .0, '#4a383a', step=2); g.box('boards', 0, -.75-db, 2.68, 2.72, -.37, 0, '#6a655c', step=2); f.quad('boards', (L, 2.74, of-.1), (9.65, 2.74, of-.1), (9.65, 2.74, -1.16), (L, 2.74, -1.16), '#a9a28e')
    both(k, [Q(o, of+.03, 3.56), Q(8.0, of+.03, 3.56), Q(7.45, 0, 4.03), Q(.28, 0, 4.03)], BR, 'prof', '#5a4a44'); f.box('trim', o, 8.05, 3.42, 3.58, of-.02, of+.04, '#4a4d54', step=2); f.quad('boards', (o, 3.46, of), (8.0, 3.46, of), (8.0, 3.5, 0), (o, 3.5, 0), '#7a746a')
    # коробка из газоблоков
    BL, GY = '#bfb8a9', '#8f8c85'; e0, e1, e2, u0, u1, u2, H1 = -10.7, -15.1, -20.1, -1.4, 8.1, 9.72, 8.72; g = S(u0, e0, 'f'); g.wall('brickw', box(0, G0, u1-u0, H1), BL, [], step=.8)
    r0 = np.random.default_rng(17)
    def blk(g, w, h0, h1, c, n):                                                                                                                  # серые потёки раствора между крупными блоками
        [g.box('plaster', x, min(x+.03, w), y, y+.24, 0, .004, '#8d8a84') for x, y in ((float(r0.uniform(.1, w-.1)), h0+.25*int(r0.integers(0, int((h1-h0)/.25)-1))) for _ in range(n))]; [g.box('plaster', 0, w, y, y+.014, 0, .003, c) for y in np.arange(h0, h1, .25)]
    blk(g, u1-u0, 3.8, H1, '#a29c90', 90); K_ = S(u1, e0, 'r'); w = e0-e1; q = [shapely.union_all([box(1.95, 4.85, 4.2, 6.3), box(3.25, 4.0, 4.2, 6.3)])]; K_.wall('brickw', box(0, 3.8, w, H1), BL, q, step=.8); dq = box(.5, .5, 1.45, 2.6); K_.wall('brickw', box(0, G0, w, 3.8), GY, [dq], step=.8); K_.face('metal', dq, -.05, '#2c2a2c'); blk(K_, w, 3.8, H1, '#a29c90', 30)
    N_ = S(u1, e1, 'f'); N_.wall('brickw', box(0, 3.8, u2-u1, H1), BL, [], step=.8); N_.wall('brickw', box(0, G0, u2-u1, 3.8), GY, [], step=.8); blk(N_, u2-u1, 3.8, H1, '#a29c90', 24); V = S(u2, e1, 'r'); wv = e1-e2; q2 = [box(1.85, 5.0, 3.6, 6.42), box(1.85, 1.55, 3.6, 2.95)]; V.wall('brickw', box(0, 3.8, wv, H1), BL, q2[:1], step=.8); V.wall('brickw', box(0, G0, wv, 3.8), GY, q2[1:], step=.8); blk(V, wv, 3.8, H1, '#a29c90', 30)
    for g, x in ((K_, q[0]), (V, q2[0]), (V, q2[1])):
        h = x.buffer(-.07, join_style=2); g.edges('brickw', x, -.16, 0, BL, inward=True); g.prism('trim', x.difference(h), -.16, -.1, WH); g.face('glassl', h, -.15, '#56636a'); a, b_, c, d = x.bounds; xm = a+(c-a)*.58; g.box('trim', xm-.03, xm+.03, b_ if g is not K_ else 4.9, d, -.15, -.1, WH)
    K_.box('trim', 3.3, 4.15, 4.86, 4.93, -.15, -.1, WH); S(u2, e2, 'b').wall('brickw', box(0, G0, u2-u0, H1), BL, [box(2, 5, 3.4, 6.4), box(7, 5, 8.4, 6.4), box(2, 1.5, 3.4, 2.9)], step=.9); [S(u2, e2, 'b').face('glassl', x, -.12, '#56636a') for x in (box(2, 5, 3.4, 6.4), box(7, 5, 8.4, 6.4), box(2, 1.5, 3.4, 2.9))]; lw = box(4.6, 5.0, 5.7, 6.4); l_ = S(u0, e2, 'l'); l_.wall('brickw', box(0, G0, e0-e2, H1), BL, [lw], step=.9); l_.edges('brickw', lw, -.16, 0, BL, inward=True); l_.face('glassl', lw, -.15, '#56636a'); l_.prism('trim', lw.difference(lw.buffer(-.07, join_style=2)), -.14, -.09, WH); l_.box('trim', 5.12, 5.18, 5.0, 6.4, -.14, -.09, WH); l_.tube('metal', [(.6, 2.0, .25), (.6, 9.0, .25)], .09, '#a3a6a5', 8)
    both(k, [Q(u0+.25, e0-.25, 8.35), Q(u1-.25, e0-.25, 8.35), Q(u1-.25, e2+.25, 8.1), Q(u0+.25, e2+.25, 8.1)], '#a9b8ba', 'prof', '#6a6a66'); both(k, [Q(u1-.25, e1-.25, 8.23), Q(u2-.25, e1-.25, 8.23), Q(u2-.25, e2+.25, 8.1), Q(u1-.25, e2+.25, 8.1)], '#a9b8ba', 'prof', '#6a6a66')
    for x0, y0, x1, y1 in ((u0, e0, u1, e0), (u1, e0, u1, e1), (u1, e1, u2, e1), (u2, e1, u2, e2), (u2, e2, u0, e2), (u0, e2, u0, e0)):
        p, q_ = np.array((x0, y0), float), np.array((x1, y1), float); l_ = np.hypot(*(q_-p)); g = Frame(k, Q(*p, 0)[:2], (Q(*q_, 0)-Q(*p, 0))[:2]/l_, Z); g.box('plaster', 0, l_, H1-.03, H1, -.25, 0, '#a9a59b', back=True, step=2); g.quad('brickw', (0, H1, -.25), (l_, H1, -.25), (l_, 8.0, -.25), (0, 8.0, -.25), BL)
    # железный навес на столбах, помост с цветами
    ST = '#6f767b'; [f.tube('metal', [(10.0, .1, d), (10.0, 3.6, d)], .045, ST, 4) for d in (-9.65, -12.1, -14.3)]; g = S(8.1, -9.6, 'f'); g.box('metal', -.05, 1.95, 3.6, 3.72, -.05, .05, ST, back=True); g = S(10.0, -9.6, 'r'); g.box('metal', 0, 5.2, 3.6, 3.72, -.05, .05, ST, back=True); both(k, [Q(8.1, -9.55, 3.8), Q(10.1, -9.55, 3.74), Q(10.1, -15.0, 3.74), Q(8.1, -15.0, 3.8)], '#8f979a', 'metal', '#5a5f60'); g = S(8.1, -9.7, 'f'); g.box('boards', 0, 1.9, .38, .48, -5.3, 0, '#7d766b', back=True, step=.4); g.box('boardsv', 0, 1.9, -.3, .38, -.06, -.02, '#5a544b')
    for i in range(7): x, d = 9.75, -9.9-.62*i; c_ = Q(x, d, 0); e = Frame(k, c_[:2], f.t, Z); e.box('paint', -.12, .12, .48, .7, -.12, .12, '#8a4a36', back=True); e.box('cloth', -.16, .16, .7, .95, -.14, .14, ('#4d6b34', '#a8455a', '#c79a3c', '#4d6b34')[i % 4], back=True)
    # штабель бруса под шифером
    g = Frame(k, Q(10.7, -2.9, 0)[:2], -f.n, Z); [g.box('boards', .1, 4.0, .02+.17*j, .17+.17*j, .15+.32*i, .4+.32*i, ('#3f3a35', '#4a443d', '#37332f')[(i+j) % 3], back=True) for j in range(2) for i in range(5)]; both(k, [Q(10.55, -2.6, .42), Q(12.6, -2.7, .52), Q(12.8, -7.4, .62), Q(10.75, -7.2, .55)], '#b9b7b2', 'slate', '#5a5752')


def b23(k):
    """Красная 23: жёлтый дощатый дом с тремя окнами в белых наличниках, зубчатым подзором, красной железной крышей с отливом под фронтоном и тарелкой; сзади охристая половина, справа веранда с широким окном, за домом серый сарай, спереди вишнёвые железные ворота с калиткой.
    Решено по 46.286814,60.769189 на 12 и 48 и 46.286424,60.769367 на 85 (2025-08) с остатком 0-1 px и спутнику z=21. Среднее окно фасада закрыто яблоней, взято по зиме 2020; зад и сарай сзади по спутнику."""
    Z = ZB['b23']; f, Q, S = wall_frame(k, (-904.8, 1007.07), 130.16, Z); L, D, E, G0, B0 = 6.0, 12.4, 3.1, -.9, .72; YL, OC, WH, RF, U = '#c6b455', '#8f7434', '#e9ebe6', '#97413a', '#4a2a26'; m = .65; ze, zr = 3.2, 5.54
    def win(g, b, low=.22): return owin(g, b, WH, WH, cw=.1, cols=2, top=.68, low=low)
    def zub(g, x0, x1, c): g.box('boardsv', x0, x1, 2.86, 3.14, 0, .1, c); g.prism('trim', shapely.union_all([Polygon([(x, 2.87), (x+.1, 2.87), (x+.05, 2.79)]) for x in np.arange(x0, x1-.05, .1)]), .06, .1, c)
    def pil(g, x0, x1, c): g.box('boards', x0, x1, B0, 2.86, 0, .06, c)
    q = [win(f, (x0, x1, 1.22, 2.46)) for x0, x1 in ((1.13, 1.9), (2.63, 3.4), (4.16, 4.93))]; f.wall('boards', box(0, B0, L, E), YL, q, step=.6); pil(f, 0, .56, YL); pil(f, 5.46, L, YL); zub(f, 0, L, '#b3a149')
    f.box('sign', 5.08, 5.42, 2.03, 2.38, 0, .03, '#e8ebee'); f.text('sign', '23', 5.25, 2.12, .2, .035, '#22324a', maxw=.27)
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); r.wall('boards', box(0, B0, D, E), YL, [win(r, z_) for z_ in ((.88, 1.68, 1.27, 2.46), (2.43, 3.23, 1.28, 2.46))], step=.7); pil(r, 0, .42, YL); pil(r, 4.55, 5.05, YL); r.box('boardsv', 0, 5.05, 2.86, 3.14, 0, .1, '#b3a149')
    q = [win(l, z_) for z_ in ((1.01, 1.88, 1.64, 2.86), (3.85, 4.78, 1.58, 2.8), (8.89, 9.65, 1.4, 2.56), (10.12, 10.88, 1.38, 2.54))]; l.wall('boards', box(0, B0, 6.36, 3.24), OC, q[:2], step=.7); l.wall('boards', box(6.36, B0, D, E), YL, q[2:], step=.7)
    pil(l, 0, .36, OC); pil(l, 2.83, 3.25, OC); pil(l, 6.18, 6.56, YL); pil(l, D-.5, D, YL); zub(l, 6.56, D, '#b3a149'); l.box('boardsv', 0, 6.18, 2.98, 3.2, 0, .1, '#75602c'); b.wall('boardsv', box(0, B0, L, E), '#6f6656', [], step=.8)
    for g, w in ((f, L), (r, D), (l, D), (b, L)): g.box('brickp', 0, w, G0, B0, -.05, .03, '#7a5a4a', step=2)
    # фронтон с окошком, отлив, тарелка
    gw = box(2.72, 4.03, 3.46, 4.93); a_ = win(f, (2.72, 3.46, 4.03, 4.93)); top = lambda u: zr-.1-m*abs(u-L/2); f.wall('boards', Polygon([(0, E), (L, E), (L, top(L)), (L/2, top(L/2)), (0, top(0))]), YL, [a_], step=.6)
    o, of, db = .6, .62, -D-.35; H = lambda u, d: Q(u, d, zr-m*abs(u-L/2)); tin(k, [Q(-o, of+.05, ze+.02), Q(L+o, of+.05, ze+.02), Q(L+o-.36, 0, 3.85), Q(-o+.36, 0, 3.85)], '#8d3a35', U, .55)
    tin(k, [H(-o, of), H(L/2, of), H(L/2, db), H(-o, db)], '#8c3f38', U, .6); tin(k, [H(L+o, of), H(L+o, db), H(L/2, db), H(L/2, of)], RF, U, .6); ridge(k, Q(L/2, of, zr+.02), Q(L/2, db, zr+.02), '#8f3d37', .05)
    for d, z0 in ((of, 0), (db, -.04)): g = S(0, d, 'f'); g.prism('trim', Polygon([(-o, ze-.02), (L/2, zr-.16), (L+o, ze-.02), (L+o, ze+.02), (L/2, zr+.01), (-o, ze+.02)]), z0, z0+.05, '#8d3a35')
    both(k, [Q(L/2, of-.02, zr-.08), Q(L/2, 0, zr-.08), Q(-.25, 0, top(-.25)), Q(-.25, of-.02, top(-.25))], '#8d8a80', 'boards', '#8d8a80'); both(k, [Q(L/2, of-.02, zr-.08), Q(L/2, 0, zr-.08), Q(L+.25, 0, top(-.25)), Q(L+.25, of-.02, top(-.25))], '#8d8a80', 'boards', '#8d8a80')
    f.box('trim', -o, L+o, 3.06, 3.2, of-.02, of+.03, '#c9c7bd', step=2); f.quad('boards', (-o, 3.12, of), (L+o, 3.12, of), (L+o, 3.14, 0), (-o, 3.14, 0), '#a49a72')
    for g, w in ((S(L+o, of, 'r'), of+5.2), (S(-o, db, 'l'), of-db)): g.box('trim', 0, w, 3.03, 3.2, -.05, .02, '#c4c2b8', step=2); g.box('boards', 0, w, 3.05, 3.1, -o, 0, '#8d8460', step=2)
    n_ = f.n; e = Frame(k, Q(1.75, .5, 0)[:2], f.t, Z); e.prism('trim', ellipse(0, 4.12, .42, .46, 24), 0, .05, '#cfd1cf'); e.tube('metal', [(0, 4.12, .05), (.0, 3.95, .32)], .02, '#8d9090', 5); e.tube('metal', [(.05, 3.75, -.45), (.05, 4.1, 0)], .025, '#7d8080', 5)
    chim(k, Q, 2.35, -3.95, .5, zr-m*.65-.2, 6.12, '#8f7f72', skirt='#8a3a34'); g = Frame(k, Q(2.35, -3.95, 0)[:2], f.t, Z); g.box('metal', -.4, .4, 6.05, 6.24, -.4, .4, '#a9b0b2', back=True); g.box('metal', -.24, .24, 6.24, 6.42, -.24, .24, '#8d9496', back=True); f.tube('metal', [(.95, 4.0, -9.2), (.95, 5.35, -9.2)], .055, '#8a7a6c', 7)
    # веранда справа
    d0, d1, u1 = -5.1, -13.2, 8.68; mz = lambda u: 3.12-.225*(u-L); g = Frame(k, Q(L, d0, 0)[:2], f.t, Z); w = u1-L; wq = box(.55, 1.32, 2.1, 2.42); g.wall('boards', Polygon([(0, G0), (w, G0), (w, mz(u1)-.05), (0, mz(L)-.05)]), YL, [wq], step=.6); hh = wq.buffer(-.06, join_style=2); g.edges('trim', wq, -.08, 0, WH, inward=True); g.prism('trim', wq.difference(hh), -.08, -.03, WH); g.prism('trim', wq.buffer(.09, join_style=2).difference(wq), 0, .04, WH); g.face('glassl', hh, -.07, '#5c625f')
    for x in (.86, 1.17, 1.48, 1.79): g.box('trim', x-.025, x+.025, 1.36, 2.38, -.07, -.03, WH)
    g.box('trim', .6, 2.05, 1.98, 2.05, -.07, -.03, WH); g.box('boardsv', 0, w, 2.52, 2.62, 0, .03, '#b3a149')
    h = S(u1, d0, 'r'); wd_ = d0-d1; dr = box(2.1, .55, 2.95, 2.35); h.wall('boards', box(0, G0, wd_, mz(u1)-.05), YL, [win(h, (.25, .95, 1.3, 2.42)), win(h, (4.2, 5.2, 1.3, 2.42)), dr], step=.8); h.face('boardsv', dr, -.05, '#8a7a4a'); h.box('boards', 1.7, 3.3, G0, .5, 0, .9, '#8c8577', back=True); S(u1, d1, 'b').wall('boardsv', box(0, G0, w, 2.5), '#6f6656', [], step=.8)
    T = lambda u, d: Q(u, d, mz(u)+.02); tin(k, [T(L+.45, d0+.28), T(u1+.5, d0+.28), T(u1+.5, d1-.3), T(L+.45, d1-.3)], RF, U, .6); g = Frame(k, Q(L, d0+.28, 0)[:2], f.t, Z); g.prism('trim', Polygon([(.45, mz(L+.45)-.1), (w+.5, mz(u1+.5)-.1), (w+.5, mz(u1+.5)+.03), (.45, mz(L+.45)+.03)]), -.02, .02, '#8d3a35'); h.tube('boards', [(1.2, 1.75, 0), (1.2, 2.45, .42)], .035, '#b3a149', 4); h.box('metal', 0, wd_, 2.38, 2.46, .42, .5, '#a9adab', step=2)
    # серый сарай за домом под шиферной крышей назад
    x0, x1, e0, e1 = -.25, 5.0, -D, -19.1; GR = '#5f5a54'; zt = lambda d: 3.0-.19*(e0-d); S(x0, e1, 'l').wall('boardsv', Polygon([(0, G0), (e0-e1, G0), (e0-e1, zt(e0)), (0, zt(e1))]), GR, [], step=.8); S(x1, e0, 'r').wall('boardsv', Polygon([(0, G0), (e0-e1, G0), (e0-e1, zt(e1)), (0, zt(e0))]), GR, [], step=.8); S(x1, e1, 'b').wall('boardsv', box(0, G0, x1-x0, zt(e1)), GR, [], step=.8)
    both(k, [Q(x0-.3, e0-.05, zt(e0)+.1), Q(x1+.3, e0-.05, zt(e0)+.1), Q(x1+.3, e1-.3, zt(e1)+.04), Q(x0-.3, e1-.3, zt(e1)+.04)], '#8f8c87', 'slate', '#5a554f')
    # ворота с калиткой
    MG, MP = '#5f352d', '#522c27'; g = S(0, 4.74, 'f'); [(g.box('trim', x-.09, x+.09, G0, t_, -.09, .09, MP, back=True), g.box('trim', x-.1, x+.1, t_, t_+.02, -.1, .1, '#5a3431', back=True)) for x, t_ in ((6.3, 1.5), (7.5, 1.5), (11.56, 1.46))]
    for x0, x1 in ((6.4, 7.4), (7.6, 9.34), (9.39, 11.46)):
        g.box('trim', x0, x1, -.34, 1.18, -.02, .02, MG, back=True); [g.box('trim', x0, x1, y, y+.04, -.03, .03, MP, back=True) for y in (-.34, .4, 1.16, 1.42)]; [g.box('trim', x, x+.035, -.34, 1.45, -.03, .03, MP, back=True) for x in (x0, x1-.035)]
        if x0 > 7.5: n = 6; dx = (x1-x0)/n; [g.tube('trim', [(x0+dx*i+(dx if s else 0), 1.2, 0), (x0+dx*i+(0 if s else dx), 1.43, 0)], .008, MP, 4) for i in range(n) for s in (0, 1)]
    # кирпичный гараж соседей с жёлтым фронтоном
    u0, u1, d0, d1 = 13.82, 19.45, 4.1, -6.4; SI = '#b9b4a6'; w = u1-u0; um = w/2; g = S(u0, d0, 'f'); mg = .325; zg = 2.37+mg*(um+.32); tg = lambda x: zg-.08-mg*abs(x-um); dr = box(1.73, .04, 4.73, 2.32); g.wall('brickp', box(0, G0, w, 2.33), SI, [dr], step=.7); g.edges('brickp', dr, -.12, 0, SI, inward=True); g.face('trim', dr, -.1, '#562a1e'); [g.box('trim', x, x+.03, .04, 2.32, -.1, -.07, '#552a22') for x in (1.76, 3.21, 4.68)]; g.box('trim', 1.3, 5.1, 2.3, 2.39, 0, .03, '#4f2c24')
    g.wall('boards', Polygon([(0, 2.33), (w, 2.33), (w, tg(w)), (um, tg(um)), (0, tg(0))]), '#b09a34', [], step=.7); g.quad('metal', (-.3, 2.35, .32), (w+.3, 2.35, .32), (w+.1, 2.55, .0), (-.1, 2.55, .0), '#878c8e'); h = S(u0, d1, 'l'); wl = d0-d1; q = [box(wl-2.1, 1.35, wl-1.45, 2.3), box(wl-4.6, 1.35, wl-3.95, 2.3)]; h.wall('brickp', box(0, G0, wl, 2.42), SI, q, step=.8)
    for x in q: h.edges('brickp', x, -.15, 0, SI, inward=True); h.face('glassl', x, -.12, '#5b6468')
    S(u1, d0, 'r').wall('brickp', box(0, G0, wl, 2.42), SI, [], step=1); S(u1, d1, 'b').wall('boards', Polygon([(0, G0), (w, G0), (w, tg(w)), (um, tg(um)), (0, tg(0))]), '#a39140', [], step=1)
    J = lambda u, d: Q(u0+u, d, zg-mg*abs(u-um)); tin(k, [J(-.32, d0+.34), J(um, d0+.34), J(um, d1-.3), J(-.32, d1-.3)], '#8d999f', '#5a5f61', .6); tin(k, [J(w+.32, d0+.34), J(w+.32, d1-.3), J(um, d1-.3), J(um, d0+.34)], '#a7b1b5', '#5a5f61', .6); g = S(u0, d0+.34, 'f'); g.prism('trim', Polygon([(-.32, 2.25), (um, zg-.13), (w+.32, 2.25), (w+.32, 2.37), (um, zg), (-.32, 2.37)]), -.02, .02, '#7f8587')


def b22(k):
    """Красная 22: кирпичный дом с мансардой под железной двускатной крышей: белёсый силикатный кирпич с красными углами и обкладкой окон, выступ-эркер красного кирпича с широким окном, бетонной перемычкой, аркой и круглым окошком во фронтоне, козырёк-арка над входом, поперечные красные щипцы на обоих боках, ржаво-белая труба; у забора новый гараж из газоблоков под односкатной крышей.
    Решено по 46.286424,60.769367 на 190 и 205 и 46.286814,60.769189 на 262 (2025-08) с остатком 0-6 px и спутнику z=21 (гараж моложе спутника, поставлен по двум точкам). Левая половина фасада за кустами повторена по правой, зад виден только сверху."""
    Z = ZB['b22']; f, Q, S = wall_frame(k, (-925.85, 982.97), 312.15, Z); L, D, E, PL, G0 = 12.3, 11.3, 4.15, .7, -1.2; SI, RD, WH, RF, U = '#928c81', '#754b3d', '#eceeee', '#8f9aa0', '#5a5f61'; um = L/2; ze, m = 3.85, .78; zr = ze+m*(um+.5); W = 'brickp'
    arch = lambda x0, x1, y0, y1: shapely.union_all([box(x0, y0, x1, y1-(x1-x0)*.42), ellipse((x0+x1)/2, y1-(x1-x0)*.42, (x1-x0)/2, (x1-x0)*.42, 16)])
    def win(g, q, c=None, cw=.3, cols=1, bar=None, top=None):                                                                                          # q проём, c цвет кирпичной обкладки
        a, b_, c0, d0 = q.bounds; h = q.buffer(-.07); g.edges(W, q, -.12, 0, '#a5a096', inward=True); g.prism('trim', q.difference(h), -.12, -.06, WH); g.face('glassl', h, -.1, '#56646c')
        for i in range(1, cols): x = a+(c0-a)*i/cols; g.prism('trim', h.intersection(box(x-.035, b_, x+.035, d0)), -.1, -.055, WH)
        if bar: g.prism('trim', h.intersection(box(a, bar-.03, c0, bar+.03)), -.1, -.06, WH)
        g.box('metal', a-.04, c0+.04, b_-.05, b_, -.05, .08, '#c9cdce')
        if c: g.prism(W, (top or box(a-cw, b_-cw*.8, c0+cw, d0+cw)).difference(q), 0, .015, c)
        return q
    b0, b1, pr = um-1.8, um+1.8, 2.3; gz = lambda x: zr-.12-m*abs(x-um)
    # главная стена
    q = [win(f, box(9.42, 2.0, 10.6, 3.42), RD, .28, 1), win(f, box(L-10.6, 2.0, L-9.42, 3.42), RD, .28, 1), win(f, box(9.24, 4.74, 9.7, 5.34), RD, .3), win(f, box(L-9.7, 4.74, L-9.24, 5.34), RD, .3)]; [f.box('trim', x-.03, x+.03, 2.05, 3.37, -.1, -.05, WH) for x in (9.85, L-10.17)]
    f.wall(W, Polygon([(0, PL), (L, PL), (L, E), (um+(zr-.12-E)/m, E), (um, zr-.12), (um-(zr-.12-E)/m, E), (0, E)]), SI, q, step=.8); [f.box(W, x0, x1, PL, 4.0, 0, .03, RD) for x0, x1 in ((0, .62), (L-.62, L))]
    # боковые стены с поперечными щипцами
    y0, y1, za, zs = 3.55, 7.45, 8.15, 6.45; ym = (y0+y1)/2
    for g, X in ((S(L, 0, 'r'), lambda d: d), (S(0, -D, 'l'), lambda d: D-d)):
        g.wall(W, box(0, PL, D, E), SI, [], step=.8); a, c = sorted((X(y0), X(y1))); [g.box(W, *sorted((X(x0), X(x1))), PL, E, 0, .03, RD) for x0, x1 in ((0, .55), (D-.55, D))]; g.box(W, a, c, PL, E-.2, 0, .05, RD); g.box(W, a-.05, c+.05, E-.2, E-.02, 0, .11, SI)
        wq = win(g, arch(X(ym)-.38, X(ym)+.38, 4.72, 5.85), SI, .24, 1, 5.3, arch(X(ym)-.62, X(ym)+.62, 4.5, 6.12)); oc = ellipse(X(ym), 7.2, .2, .2, 16); g.face('dark', oc, .055, '#1b1816'); g.wall(W, Polygon([(a, E-.02), (c, E-.02), (c, zs), ((a+c)/2, za-.1), (a, zs)]), RD, [wq], step=.7)
    b = S(L, -D, 'b'); b.wall(W, Polygon([(0, PL), (L, PL), (L, E), (um+(zr-.12-E)/m, E), (um, zr-.12), (um-(zr-.12-E)/m, E), (0, E)]), SI, [win(b, box(x, 1.95, x+1.2, 3.4), RD, .28, 2) for x in (1.8, 5.5, 9.2)]+[win(b, box(5.5, 5.0, 6.8, 6.4), RD, .28, 2)], step=.9)
    for g, w in ((f, L), (S(L, 0, 'r'), D), (b, L), (S(0, -D, 'l'), D)): g.box(W, 0, w, G0, PL, -.02, .07, '#8a5644', step=2); g.box('concrete', 0, w, PL-.02, PL+.06, 0, .1, '#a49e92', step=2)
    for x0, x1 in ((0, b0), (b1, L)): f.box(W, x0, x1, 3.98, 4.08, 0, .07, SI, step=1); f.box(W, x0, x1, 4.08, 4.2, 0, .13, '#bcb7ac', step=1)
    # эркер
    g = S(b0, pr, 'f'); w = 3.6; bw = box(.62, 4.78, 3.12, 6.36); dr = box(1.1, .75, 2.2, 2.85); win(g, bw, None, cols=4); g.wall(W, Polygon([(0, PL), (w, PL), (w, gz(b1)), (w/2, zr-.12), (0, gz(b0))]), RD, [bw, dr], step=.7); g.edges(W, dr, -.5, 0, SI, inward=True); g.face('dark', dr, -.5, '#2a211e'); [g.box('trim', x, x+.03, .8, 2.8, -.5, -.47, '#3a2e2a') for x in (1.3, 1.62, 1.95)]; [g.box(W, x0, x1, .75, 3.0, 0, .015, SI) for x0, x1 in ((.85, 1.1), (2.2, 2.45))]
    g.box('concrete', 0, w, 6.38, 6.6, 0, .02, '#8f8c84'); tz = box(.12, 6.6, w-.12, 7.3).difference(ellipse(w/2, 6.6, 1.45, .42, 24)); g.prism(W, tz, 0, .02, SI); g.prism(W, ellipse(w/2, 6.6, 1.6, .55, 24).difference(ellipse(w/2, 6.6, 1.45, .42, 24)).intersection(box(0, 6.6, w, 8)), 0, .05, '#bcb7ac'); [g.box(W, -.02, w+.02, y, y+.1, 0, z, SI, step=1) for y, z in ((7.18, .05), (7.28, .1), (7.38, .15))]; g.face('dark', ellipse(w/2, 8.05, .21, .21, 18), .01, '#16130f')
    for h, X in ((S(b1, pr, 'r'), lambda x: x), (S(b0, 0, 'l'), lambda x: pr-x)):
        r_ = lambda x0, x1: tuple(sorted((X(x0), X(x1)))); a, c = r_(.62, 1.4); q = [win(h, arch(a, c, 4.85, 6.24), SI, .22, 1, 5.75, box(a-.24, 4.62, c+.24, 6.46)), win(h, box(a, 1.92, c, 3.42), SI, .22, 1, None)]; h.wall(W, box(0, PL, pr, 7.2), RD, q, step=.7); [h.box(W, 0, pr, y, y+.1, 0, z, SI, step=1) for y, z in ((7.02, .05), (7.12, .1))]; h.box(W, 0, pr, G0, PL, -.02, .06, '#8a5644')
    g.box(W, 0, w, G0, PL, -.02, .06, '#8a5644'); g.box('concrete', .3, 3.3, G0, .55, 0, 1.3, '#8f8a80', back=True); g.box('concrete', .3, 3.3, G0, .3, 1.3, 1.65, '#8f8a80', back=True)
    n = 12; pts = [(w/2-2.0*math.cos(math.pi*i/n), 3.05+.85*math.sin(math.pi*i/n)) for i in range(n+1)]; V = lambda x, y, z: g.W([(x, y, z)])[0]; [both(k, [V(*p0, 1.5), V(*p1, 1.5), V(*p1, 0), V(*p0, 0)], '#7a4a37', 'metal', '#8a5a3c') for p0, p1 in zip(pts, pts[1:])]; g.prism('trim', shapely.LineString(pts).buffer(.05, cap_style=2), 1.42, 1.5, '#6a4032'); [g.tube('metal', [(x, .5, 1.4), (x, 3.05, 1.4)], .04, '#5f4338', 6) for x in (-.15, w+.15)]
    # крыша: два главных ската, продолжение над эркером, поперечные щипцы
    o, of = .5, .4; A = lambda u, d: Q(u, d, zr-m*abs(u-um)); rb = -D-.45; eb = b1+.42
    tin(k, [A(-o, of), A(um, of), A(um, rb), A(-o, rb)], '#9aa5ab', U, .6); tin(k, [A(L+o, of), A(L+o, rb), A(um, rb), A(um, of)], RF, U, .6); tin(k, [A(b0-.42, pr+.5), A(um, pr+.5), A(um, of), A(b0-.42, of)], '#9aa5ab', U, .6); tin(k, [A(eb, pr+.5), A(eb, of), A(um, of), A(um, pr+.5)], RF, U, .6); ridge(k, Q(um, pr+.5, zr+.02), Q(um, rb, zr+.02), '#a5afb4', .06)
    for d, x0, x1 in ((of, -o, b0-.4), (of, b1+.4, L+o), (rb, -o, L+o), (pr+.5, b0-.42, eb)):
        g = S(0, d, 'f'); P_ = [(x0, zr-m*abs(x0-um))]+([(um, zr)] if x0 < um < x1 else [])+[(x1, zr-m*abs(x1-um))]; g.prism('trim', Polygon(P_+[(x, y-.17) for x, y in P_[::-1]]), -.04, .02, '#7d8588')
    for s, ue in ((1, L+.45), (-1, -.45)):
        ej = lambda z: um+s*(zr-z)/m; zl = zs-.25; hh = (y1-y0)/2+.3; ml = (za-zl)/hh
        for d, c_ in ((-y0+.3, RF), (-y1-.3, '#97a2a8')): tin(k, [Q(ue, d, zl), Q(ue, -ym, za), Q(ej(za), -ym, za), Q(ej(zl), d, zl)], c_, U, .6)
        ridge(k, Q(ue, -ym, za+.02), Q(ej(za), -ym, za+.02), '#a5afb4', .05); g = S(ue, -y0+.3, 'r') if s > 0 else S(ue, -y1-.3, 'l'); g.prism('trim', Polygon([(0, zl-.15), (hh, za-.15), (2*hh, zl-.15), (2*hh, zl), (hh, za), (0, zl)]), -.04, .02, '#5d5148')
        for d, sg in ((-y0, 1), (-y1, -1)): both(k, [Q(L if s > 0 else 0, d, E-.1), Q(L if s > 0 else 0, d, zs), Q(ej(zs), d, zs)], RD, W, '#7a4a3a')
    # низкая пристройка сзади, труба, антенна
    x0, x1, d1 = 2.6, 8.6, -D-1.5; S(x0, d1, 'l').wall(W, Polygon([(0, G0), (1.5, G0), (1.5, 3.2), (0, 2.6)]), SI, [], step=1); S(x1, -D, 'r').wall(W, Polygon([(0, G0), (1.5, G0), (1.5, 2.6), (0, 3.2)]), SI, [], step=1); S(x1, d1, 'b').wall(W, box(0, G0, x1-x0, 2.6), SI, [], step=1); tin(k, [Q(x0-.2, -D, 3.32), Q(x1+.2, -D, 3.32), Q(x1+.2, d1-.3, 2.6), Q(x0-.2, d1-.3, 2.6)], '#b9c2c6', U, .6)
    g = Frame(k, Q(9.9, -4.5, 0)[:2], f.t, Z); g.box('plaster', -.36, .36, 6.2, 9.5, -.36, .36, '#c6beae', back=True); g.box('metal', -.42, .42, 8.95, 9.12, -.42, .42, '#8a6448', back=True); g.box('metal', -.34, .34, 9.5, 9.62, -.34, .34, '#9a978c', back=True); f.tube('metal', [(um+.2, zr-.1, -3.2), (um+.2, zr+1.9, -3.2)], .025, '#4a4a48', 5); f.tube('metal', [(um-.3, zr+1.85, -3.2), (um+.5, zr+1.85, -3.2)], .012, '#4a4a48', 4)
    # новый гараж у забора: газоблок, доска ОСП, односкатная крыша
    u0, u1, d0, d1 = -8.15, -3.6, 8.0, -.35; GB, OS = '#bdc1c0', '#a5834e'; g = S(u0, d0, 'f'); w = u1-u0; dr = box(1.07, -.5, 3.68, 1.79); g.wall('plaster', box(0, G0, w, 2.36), GB, [dr], step=.8); g.edges('plaster', dr, -.22, 0, GB, inward=True); g.face('dark', dr, -1.2, '#15130f'); g.box('boards', .93, 3.96, 1.79, 1.86, 0, .05, '#4a3a2e'); g.wall('cloth', Polygon([(0, 2.36), (w, 2.36), (w, 2.42), (0, 3.02)]), OS, [], step=1); [g.box('plaster', a, b, y, y+.012, 0, .003, '#a9aca9') for y in (-.35, -.05, .25, .55, .85, 1.15, 1.45, 1.78, 2.07) for a, b in (((0, 1.07), (3.68, w)) if y < 1.79 else ((0, w),))]; [g.box('plaster', x+(.3 if i % 2 else 0), x+(.3 if i % 2 else 0)+.012, y, y+.3, 0, .003, '#a3a7a5') for i, y in enumerate((.25, .55, .85, 1.15, 1.45)) for x in np.arange(.35, w-.35, .6) if not (.8 < x+(.3 if i % 2 else 0) < 3.9)]
    h = S(u0, d1, 'l'); wd = box(4.75, .95, 5.6, 1.6); h.wall('plaster', box(1.7, G0, d0-d1, 2.36), GB, [wd], step=.8); h.face('dark', wd, -.05, '#23282a'); h.wall('cloth', shapely.union_all([box(0, G0, 1.7, 3.0), box(1.7, 2.15, d0-d1, 3.0)]), OS, [], step=1); S(u1, d0, 'r').wall('plaster', box(0, G0, d0-d1, 2.42), GB, [], step=1); S(u1, d1, 'b').wall('cloth', Polygon([(0, G0), (w, G0), (w, 3.02), (0, 2.42)]), OS, [], step=1)
    both(k, [Q(u0-.85, d0+.45, 3.28), Q(u1+.4, d0+.45, 2.5), Q(u1+.4, d1-.4, 2.5), Q(u0-.85, d1-.4, 3.28)], '#c3c9cb', 'prof', '#b08a55'); g = S(u0-.85, d0+.4, 'f'); [k_.tube('boards', [(0, 3.14, -z), (w+1.2, 2.38, -z)], .05, '#a9824e', 4) for k_ in (g,) for z in np.arange(0, d0-d1+.7, .75)]


def b24(k):
    """Красная 24 на углу с Неводчикова (Неводчикова 33): дом под рыжей доской с резными белёсыми наличниками и пластиковыми окнами, тёмно-коричневая крыша из профлиста, бирюзовый щипец к Неводчикова, гирлянда под карнизом, стальная труба; сзади поперечный щипец и низкая пристройка.
    Решено по 46.287420,60.768924 на 222 и 260 и 46.287700,60.768800 на 245 (2025-08) с остатком 0-3 px и спутнику z=21. Бок к Неводчикова наполовину за рябиной, двор виден только сверху, окна там по шагу."""
    Z = ZB['b24']; f, Q, S = wall_frame(k, (-876.88, 948.28), 313.4, Z); L, D, E, G0 = 10.2, 9.8, 3.72, -1.6; OR, NL, WH, RF, U = '#9b6a4e', '#b4bcc0', '#e4e7e8', '#4a4043', '#352e2e'
    def wall(g, w, q, p=None, c=OR, sd=0): g.wall('boards', p if p is not None else box(0, 0, w, E), c, q, step=.8); p is None and (weather(g, w, .05, E-.1, sd, ('#a27054', '#926046', '#a6785c'), q, n=26), g.box('boards', 0, w, G0, 0, -.02, .05, '#7a4538', step=2))
    def nal(g, b, i, big=0):                                                                                                                          # резной наличник b, белый пластик i
        x0, x1, y0, y1 = b; q = box(i[0]+.04, i[2]+.05, i[1]-.04, i[3]-.04); w, h = i[1]-i[0]-.08, i[3]-i[2]-.09; window(g, (i[0]+i[1])/2, i[2]+.05, w, h, 0, 1, (), frame=WH, depth=.08, sill=None, reveal=WH, wallmat='trim'); xs = i[0]+w*(.33 if big else .46); g.box('trim', xs-.03, xs+.03, i[2]+.05, i[3]-.04, -.07, -.02, WH); g.box('trim', xs, i[1]-.04, i[2]+h*.68, i[2]+h*.68+.045, -.07, -.02, WH); g.box('trim', i[0]+.04, xs, i[2]+h*.5, i[2]+h*.5+.04, -.07, -.03, WH)
        g.prism('trim', box(i[0], i[2], i[1], i[3]).difference(q), 0, .05, WH); fr = box(x0+.05, y0, x1-.05, y1).difference(box(i[0]-.02, i[2]-.06, i[1]+.02, i[3]+.03)); g.prism('trim', fr, 0, .045, NL); [g.box('trim', a+.045, a+.11, y0+.2, y1-.3, .045, .07, '#cdd4d7') for a in (x0+.03, x1-.18)]; [g.prism('trim', ellipse(a, y0+(y1-y0)*.47, .045, .045, 10), .045, .085, '#cdd4d7') for a in (x0+.105, x1-.105)]
        [g.prism('trim', Polygon([(a, y0), (a+.13, y0), (a+.1, y0-.13), (a+.03, y0-.13)]), 0, .05, NL) for a in (x0+.05, x1-.18)]; g.box('trim', x0-.03, x1+.03, y1-.02, y1+.04, 0, .11, NL); xm, w2 = (x0+x1)/2, (x1-x0)/2; g.prism('trim', Polygon([(xm-w2*.8, y1+.04), (xm-w2*.3, y1+.17), (xm-.09, y1+.2), (xm-.06, y1+.1), (xm+.06, y1+.1), (xm+.09, y1+.2), (xm+w2*.3, y1+.17), (xm+w2*.8, y1+.04)]), 0, .06, NL); g.prism('trim', ellipse(xm, y1-.13, .05, .04, 10), .045, .08, '#cdd4d7'); return q
    q = [nal(f, (.88, 2.12, .9, 2.74), (1.1, 1.96, 1.0, 2.54)), nal(f, (4.32, 5.98, .95, 2.82), (4.48, 5.87, 1.16, 2.63), 1), nal(f, (7.62, 8.8, 1.03, 2.86), (7.75, 8.7, 1.22, 2.66))]; wall(f, L, q, sd=241)
    z_ = lambda g, x: nal(g, (x, x+.98, .87, 2.76), (x+.1, x+.88, 1.0, 2.56)); r = S(0, -D, 'l'); wall(r, D, [z_(r, x) for x in (1.65, 3.66, 5.68, 7.7)], sd=242); l = S(L, 0, 'r'); wall(l, D, [z_(l, 1.83), nal(l, (4.5, 5.72, .87, 2.76), (4.62, 5.6, 1.0, 2.56))], sd=243); b = S(L, -D, 'b'); wall(b, L, [z_(b, 6.8)], sd=244)
    # крыша: конёк вдоль Красной, щипцы на боках
    o, d0, dr, d1, ze, zr = .75, .6, -4.3, -10.4, 3.72, 6.7; m1, m2 = (zr-ze)/(d0-dr), (zr-ze)/(dr-d1); P0, P1 = Q(-o, dr, zr), Q(L+o, dr, zr); both(k, [Q(-o, d0, ze), Q(L+o, d0, ze), P1, P0], RF, 'prof', U); both(k, [Q(L+o, d1, ze), Q(-o, d1, ze), P0, P1], RF, 'prof', U); ridge(k, P0, P1, '#544a4d', .07)
    for g, c in ((r, '#43909f'), (l, '#43909f')):
        s = (lambda d: D+d) if g is r else (lambda d: -d); g.wall('boards', Polygon([(0, E), (D, E), (s(0), ze+m1*d0-.04) if g is r else (D, ze+m2*(-D-d1)-.04), (s(dr), zr-.08), (0, ze+m2*(-D-d1)-.04) if g is r else (0, ze+m1*d0-.04)]), c, [], step=.8); x = s(dr); wd = box(x-.4, 4.35, x+.4, 5.35); g.face('glassl', wd, .01, '#3f484c'); g.prism('trim', wd.buffer(.1, join_style=2).difference(wd), 0, .05, NL); g.box('trim', x-.02, x+.02, 4.35, 5.35, .01, .04, NL); g.box('trim', 0, D, E-.05, E+.08, 0, .1, NL)
    for u, s in ((-o, 'l'), (L+o, 'r')):
        g = S(u, d1, 'l') if s == 'l' else S(u, d0, 'r'); X = (lambda d: d-d1) if s == 'l' else (lambda d: d0-d); g.prism('trim', Polygon([(X(d0), ze-.18), (X(dr), zr-.18), (X(d1), ze-.18), (X(d1), ze), (X(dr), zr), (X(d0), ze)]), -.02, .03, '#3b3335')
    for g, w in ((S(-o, d0, 'f'), L+2*o), (S(L+o, d1, 'b'), L+2*o)): g.box('trim', 0, w, ze-.2, ze-.01, -.05, .0, '#3b3335', step=3); g.box('trim', 0, w, ze-.21, ze-.17, -.6, 0, '#6b5f5a', step=3)
    [f.tube('metal', [(-.6, ze+.62*m1+h_, -.02), (1.6, ze+.62*m1+h_, -.02)], .018, '#3a2c2a', 5) for h_ in (.08, .17)]; rg = np.random.default_rng(24); [f.box('trim', x, x+.012, 3.5-rg.uniform(.08, .42), 3.5, .03, .04, '#cfd3d2', back=True) for x in np.arange(.2, L, .33)]
    p = Q(3.25, -3.55, 0); g = Frame(k, p[:2], f.t, Z); g.box('metal', -.2, .2, zr-1.0, 7.15, -.2, .2, '#4a4142', back=True); g.box('metal', -.25, .25, 6.95, 7.2, -.25, .25, '#40383a', back=True); g.box('metal', -.17, .17, 7.28, 7.32, -.17, .17, '#2f2a2b', back=True)
    # поперечный щипец во двор
    u0, u1 = 4.75, 10.3; um = (u0+u1)/2; za = 5.75; g = S(u1, d1+.1, 'b'); w = u1-u0; g.wall('boards', Polygon([(.1, ze-.1), (w-.1, ze-.1), (w/2, za-.1)]), '#43909f', [], step=.8); di = d1+(za-ze)/m2; [both(k, [Q(ue, d1-.25, ze), Q(um, d1-.25, za), Q(um, di, za), Q(ue, d1, ze)], RF, 'prof', U) for ue in (u0-.2, u1+.2)]
    # пристройка на северо-западе: низ рыжий, верх голубой, односкат высокой стороной к улице
    v0, v1, e0, e1 = L, 15.75, -6.2, -12.05; BU, hf, hb = '#43909f', 4.22, 2.36; g = S(v0, e0, 'f'); w = v1-v0; g.wall('boards', box(0, G0, w, 2.4), OR, [], step=.8); g.wall('boardsv', box(0, 2.4, w, hf), BU, [], step=.8); g.box('trim', w-.09, w+.02, G0, hf, 0, .04, OR); h = S(v1, e0, 'r'); dd = e0-e1; sl = lambda x: hf+(hb-hf)*x/dd; q = [box(2.6, 1.55, 3.28, 2.05)]
    h.wall('boards', Polygon([(0, G0), (dd, G0), (dd, hb), (0, 2.4)]) if hb < 2.4 else box(0, G0, dd, 2.4), OR, q, step=.8); h.wall('boardsv', Polygon([(0, 2.4), (dd, hb), (dd, hb+.01), (0, hf)]), BU, [], step=.8); h.face('glassl', q[0], -.05, '#4d565a'); h.prism('trim', q[0].buffer(.08, join_style=2).difference(q[0]), 0, .04, WH); S(v1, e1, 'b').wall('boards', box(0, G0, w, hb), OR, [], step=.8); S(v0, e1, 'l').wall('boards', box(0, G0, -D-e1, hb), OR, [], step=1)
    p_ = [Q(v0-.02, e0+.4, hf+.24), Q(v1+.42, e0+.4, hf+.24), Q(v1+.42, e1-.35, hb+.02), Q(v0-.02, e1-.35, hb+.02)]; both(k, p_, RF, 'prof', U); g = S(v0, e0+.4, 'f'); g.box('trim', 0, w+.42, hf+.04, hf+.22, -.03, .01, '#8b8b86', step=2); h = S(v1+.42, e0+.4, 'r'); h.prism('trim', Polygon([(0, hf+.05), (dd+.75, hb-.17), (dd+.75, hb+.03), (0, hf+.25)]), -.03, .01, '#55504e'); g = Frame(k, Q(14.6, -7.4, 0)[:2], f.t, Z); g.tube('zinc', [(0, 3.7, 0), (0, 4.75, 0), (.0, 4.95, .0)], .13, '#8d8f90', 8); g.tube('zinc', [(-.16, 5.0, 0), (0, 5.12, 0), (.16, 5.0, 0)], .06, '#7d7f80', 6)


b26.abs = b9.abs = b11.abs = b14.abs = b16.abs = b31u.abs = b31.abs = b31a.abs = b15.abs = b13.abs = b21.abs = b19.abs = b17k.abs = b23.abs = b22.abs = b24.abs = b28.abs = b38.abs = b36.abs = b32.abs = b40.abs = b76.abs = b78.abs = b17.abs = b70.abs = b73.abs = b75.abs = b71.abs = b69.abs = b68.abs = b67.abs = b64a.abs = b65.abs = b63v.abs = b64m.abs = b61f.abs = b59.abs = b53.abs = b51.abs = b62.abs = b60.abs = b56.abs = b41.abs = b52.abs = b50.abs = b48.abs = b35.abs = b37.abs = b33.abs = b46.abs = b44.abs = b42.abs = True
ZB = dict(b9=59.5, b11=59.65, b14=59.25, b16=59.6, b31u=60.6, b31=61.0, b31a=61.0, b15=59.65, b13=59.25, b21=60.1, b19=60.05, b17k=60.05, b23=60.2, b22=60.15, b26=60.55, b24=60.46, b28=60.85, b40=61.0, b38=60.95, b36=60.95, b32=60.94, b76=59.95, b78=59.78, b17=60.0, b70=60.7, b73=60.0, b75=59.75, b71=60.6, b69=60.92, b68=60.95, b67=61.1, b64a=61.3, b65=61.3, b63v=61.2, b64m=60.95, b61f=61.0, b59=61.05, b53=60.5, b51=61.1, b62=60.62, b60=60.42, b56=60.2, b41=60.78, b52=60.0, b50=60.0, b48=60.3, b35=60.3, b37=60.3, b33=60.35, b46=60.2, b44=60.8)                                                         # высота земли у стены
WT69 = '#e4e2da'
PS17 = (30.8, 23.8, 20.6, 14.5, 11.1, 7.8, 4.6, 1.3)                       # столбы ограды 17: метры от угла дома 78 вдоль улицы
ALL = [b76, b78, b17, b70, b73, b75, b71, b69, b68, b67, b64a, b65, b63v, b64m, b61f, b59, b53, b51, b62, b60, b56, b41, b52, b50, b48, b35, b37, b33, b46, b44, b42, b40, b38, b36, b32, b28, b26, b24, b22, b23, b21, b19, b17k, b15, b13, b31a, b31, b31u, b16, b14, b11, b9]
