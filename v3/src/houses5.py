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


def swin(g, x0, x1, y0, y1, cs, fc='#e6e4dc', top=.29, mid=.5, sill=True, dark=None, case=.09):
    """Окно налоговой: цельная фрамуга сверху, две створки с перекладиной; наличник из узкой доски."""
    x, w, h = (x0+x1)/2, x1-x0, y1-y0; q = window(g, x, y0, w, h, 0, 1, (top,), frame=fc, depth=.09, sill=None, reveal=fc, wallmat='trim', dark=dark); g.box('trim', x-.05, x+.05, y0, y1-h*top, -.09, -.015, fc); g.box('trim', x0, x1, y1-h*mid-.02, y1-h*mid+.02, -.09, -.025, fc)
    g.bevel('trim', box(x0-case, y0-case, x1+case, y1+case).difference(q), 0, .035, .01, cs); g.box('zinc', x0-case-.02, x1+case+.02, y0-case-.03, y0-case, 0, .07, cs) if sill else None; return q


def shut(g, x0, x1, y0, y1, col='#b9aa9d', hd='#a8978a', st=.075):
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
    g.bevel('boardp', box(x0-cw, y0-cw, x1+cw, y1+cw).difference(q), 0, .04, .01, cs); g.box('zinc', x0-.03, x1+.03, y0-.05, y0, 0, .08, '#d9dcdc'); return q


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
    Z = ZB['b73']; f, Q, S = wall_frame(k, (-209.31, 334.05), 133.74, Z); L, D, E, W = 15.53, 26.4, 5.98, 'boards'; BR, RD, PK, OR, CS, FS, SF, RF = '#8d7c70', '#93715f', '#b08c80', '#b0764e', '#a39a8c', '#7f8b92', '#bdb9ae', '#aab6bc'
    def base(g, w, c): g.box('boardp', 0, w, -.18, .02, 0, .02, OR if c else '#8c776d', step=2); g.quad('metal', (-.05, -.32, .32), (w+.05, -.32, .32), (w+.05, -.18, .02), (-.05, -.18, .02), '#a7adae'); g.box('concrete', 0, w, -1.4, -.33, -.05, .14, '#8e877d', step=2)
    def cor(g, w): [g.box('boardp', x, x+.13, -.18, E, 0, .03, '#a28e84') for x in (0, w-.13)]
    WX = ((1.28, 2.41, None), (3.17, 4.32, None), (5.33, 6.47, 0), (7.31, 8.44, 1), (10.1, 11.22, 0), (12.93, 14.04, None)); SX = ((1.27, 2.4, 0), (3.15, 4.33, None), (5.34, 6.5, None), (7.32, 8.46, None), (10.11, 11.23, None), (12.93, 14.09, None))
    q = [pwin(f, a, b, 3.92, 5.4, CS, bar=c) for a, b, c in WX]+[pwin(f, a, b, .85, 2.33, CS, bar=c) for a, b, c in SX]
    lo, hi = box(0, -.18, L, 3.35), box(0, 3.35, L, E+.05); f.wall(W, lo, BR, [x for x in q if x.bounds[1] < 3], step=.7); f.wall(W, hi, RD, [x for x in q if x.bounds[1] > 3], step=.7); base(f, L, 1); cor(f, L)
    f.box('sign', .33, .67, 1.62, 1.98, 0, .02, '#cbb48a'); f.text('sign', '73', .5, 1.7, .17, .024, '#8b6f4d'); f.box('sign', .2, .36, 1.02, 1.24, 0, .02, '#d9b93a'); f.box('boardp', 2.72, 2.92, 4.42, 4.66, 0, .16, '#3b3532'); f.tube('zinc', [(11.95, 1.1, .015), (11.92, 3.9, .015)], .01, '#8d8578', 4)
    # бок к проезду (северо-запад): рамка идёт от заднего угла к улице, s от улицы
    l = S(0, -D, 'l'); I = lambda s, w: (D-s-w/2, D-s+w/2); OF = '#5a3f36'
    up = ((4.35, .95, 1), (6.0, .95, 1), (7.95, .95, 1), (10.0, .9, 0), (13.0, .9, 0), (15.9, .85, 0), (17.9, .85, 0), (20.1, .85, 0), (22.9, .8, 2), (24.8, .8, 2)); dn = ((4.3, .95, 1), (5.95, .95, 1), (7.85, .95, 1), (13.0, .9, 2), (15.9, .85, 2), (17.9, .85, 2), (22.9, .8, 2), (24.8, .8, 2)); FC = ('#5a3f36', '#eceeec', '#cfccc4')
    q = [pwin(l, *I(s, w), 3.9, 5.32, CS, FC[c], bar=0 if c != 0 else None) for s, w, c in up]+[pwin(l, *I(s, w), .86, 2.3, CS, FC[c]) for s, w, c in dn]; dr = [box(D-s-.5, .05, D-s+.5, 2.1) for s in (10.0, 19.5)]
    l.wall(W, box(0, 0, D, E+.05), PK, q+dr, step=.8); base(l, D, 0); cor(l, D)
    for d_ in dr:
        x = (d_.bounds[0]+d_.bounds[2])/2; l.face('boardp', d_, -.08, '#3f322d'); l.edges('trim', d_, -.08, .03, CS, inward=True); l.box('boardp', x-.5, x+.5, 2.1, 2.42, 0, .02, '#7f9094'); l.quad('metal', (x-1.0, 1.95, 1.95), (x+1.0, 1.95, 1.95), (x+1.0, 2.38, .02), (x-1.0, 2.38, .02), '#6d757a'); l.quad('metal', (x+1.0, 1.93, 1.95), (x-1.0, 1.93, 1.95), (x-1.0, 2.36, .02), (x+1.0, 2.36, .02), '#4a4f53')
        for e in (-.92, .92): l.box('boardp', x+e-.05, x+e+.05, -.3, 1.95, 1.78, 1.88, '#8f867a', back=True); l.tube('iron', [(x+e, 1.95, 1.8), (x+e, 1.25, .03)], .02, '#4b4743', 5)
        l.box('boards', x-.75, x+.75, -.6, 0, 0, 1.3, '#8b8378'); l.box('boards', x-.75, x+.75, -.6, -.2, 1.3, 1.6, '#8b8378'); l.box('boardp', x-1.0, x-.72, 0, .95, .1, 1.3, '#5b3530', back=True)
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
    Z = ZB['b75']; f, Q, S = wall_frame(k, (-189.46, 314.88), 136.11, Z); L, D, W = 10.06, 19.7, 'boards'; Y, GY, WH, TY, RB, SL, MT, SF = '#c6bb90', '#b3aea2', '#d9d7cf', '#8a7650', '#6b3526', '#8a8780', '#98a5ac', '#c4bea6'
    u0, u1, EL, EU = 2.47, 7.6, 3.72, 6.18
    def low(g, w): g.box('plasterw', 0, w, -1.0, .22, -.04, .05, WH, step=1.5); g.quad('zinc', (0, .22, .09), (w, .22, .09), (w, .3, 0), (0, .3, 0), '#8d8a80'); [g.box('boardp', x, x+.13, .22, EL, 0, .03, '#cdc49c') for x in (0, w-.13)]
    q = [pwin(f, a, a+.86, 1.42, 2.98, GY, top=.27, bar=1 if i in (1, 4) else None) for i, a in enumerate((.92, 2.85, 4.65, 6.5, 8.32))]; f.wall(W, box(0, .2, L, EL+.05), Y, q, step=.7)
    q = [swin(f, a, a+.84, 4.5, 5.69, GY, RB, .33, .33, dark=1) for a in (3.21, 4.64, 6.07)]; [f.box('trim', c-.04, c+.04, 5.28, 5.69, -.09, -.02, RB) for c in (3.63, 5.06, 6.49)]; f.wall(W, box(u0, EL, u1, EU+.05), Y, q, step=.7); low(f, L); [f.box('boardp', x, x+.12, 4.0, EU, 0, .03, '#cdc49c') for x in (u0, u1-.12)]
    f.box('sign', .2, .56, 2.26, 2.62, 0, .025, '#dcd6d2'); f.text('sign', '75', .38, 2.35, .18, .03, '#9a4b44'); f.box('sign', .1, .26, 1.0, 1.25, 0, .02, '#d9b93a'); f.box('sign', L-.3, L-.16, 1.2, 1.42, 0, .02, '#d9b93a'); f.text('sign', 'PhotoXXX', 7.55, .72, .26, .006, '#5d5c55', maxw=1.75)
    # боковые стены высокой части и низкие боковые стены
    r, l, b = S(L, 0, 'r'), S(0, -D, 'l'), S(L, -D, 'b'); S(u1, 0, 'r').wall(W, box(0, EL, D, EU+.05), Y, step=.8); S(u0, -D, 'l').wall(W, box(0, EL, D, EU+.05), Y, step=.8)
    rx = ((3.05, 3.95, 1.4, 2.95), (6.2, 7.05, 1.38, 2.93), (8.45, 9.25, 1.38, 2.9), (10.8, 11.6, 1.38, 2.88), (13.2, 13.95, 1.32, 2.4), (15.2, 15.9, 1.3, 2.4)); q = [pwin(r, a, c, y0, y1, '#c9c6ba', top=.27 if i < 4 else None) for i, (a, c, y0, y1) in enumerate(rx)]; bd = box(.98, 1.4, 1.9, 3.02)
    r.wall(W, box(0, .2, D, EL+.05), Y, q+[bd], step=.8); low(r, D); r.face('boards', bd, -.02, '#8a5a34'); r.bevel('boardp', bd.buffer(.1, join_style=2).difference(bd), 0, .035, .01, '#c9c6ba'); r.tube('zinc', [(5.35, .3, .03), (5.35, 3.2, .03), (2.7, 3.3, .03)], .025, '#6a5a4a', 5)
    q = [pwin(l, D-s-.8, D-s, 1.4, 2.95, '#c9c6ba', top=.27) for s in (9.2, 12.0, 15.0)]; l.wall(W, box(0, .2, D, EL+.05), Y, q, step=.8); low(l, D); b.wall(W, box(0, .2, L, EL+.05), Y, step=1); b.wall(W, box(L-u1, EL, L-u0, EU+.05), Y, step=1); low(b, L)
    # щипец к улице: стена в глубине свеса, тёмная доска, узкий ржавый скат понизу, слуховое окошко
    of, os = .56, .68; xm = (u0+u1)/2; hw = (u1-u0)/2; za = 8.05; sl = (za-EU-.05)/(hw+os); zu = EU+.05; ap = zu+sl*hw+.0
    for g, rear in ((f, 0), (b, 1)):
        c = xm if not rear else L-xm; g.wall(W, Polygon([(c-hw, zu), (c+hw, zu), (c, za-.12)]), TY, step=.7); g.quad('metal', (c-hw-os, zu, of), (c+hw+os, zu, of), (c+hw, zu+.3, 0), (c-hw, zu+.3, 0), '#6d4a3c'); g.box('boardp', c-hw-os, c+hw+os, EU-.02, zu+.0, of-.05, of, '#b7ad97', step=2); g.box('boards', c-hw-os, c+hw+os, EU-.03, EU+.02, 0, of, SF, step=2)
        for v in (-1, 1): g.prism('boardp', Polygon([(c+v*(hw+os), zu-.02), (c, za+.02), (c, za-.17), (c+v*(hw+os-.25), zu-.02)]).buffer(0), of-.03, of+.02, '#8f8268')
    f.prism('trim', ellipse(xm+.02, 7.3, .2, .2).difference(ellipse(xm+.02, 7.3, .13, .13)), 0, .04, '#4a4236'); f.face('glassl', ellipse(xm+.02, 7.3, .13, .13), .01, '#59605f')
    for v in (-1, 1):
        x = xm+v*(hw+os); P_ = [Q(x, of, zu), Q(xm, of, za), Q(xm, -D-of, za), Q(x, -D-of, zu)]; both(k, P_, SL, 'slate', '#a79f86'); g = S(x, of, 'r') if v > 0 else S(x, -D-of, 'l'); g.box('boardp', 0, D+2*of, EU-.05, zu+.0, -.05, 0, '#b7ad97', step=3); g.box('boards', 0, D+2*of, EU-.03, EU+.01, -os, 0, SF, step=3)
    ridge(k, Q(xm, of, za), Q(xm, -D-of, za), '#77736b', .07)
    # низкие скаты: спереди и сзади вальма, посередине поперечный щипец
    o, zl, zw = .6, 3.84, 4.78; sc, sw, za2 = 8.4, 6.1, 6.0
    for v, ue, uw in ((1, L, u1), (-1, 0, u0)):
        x = ue+v*o; run = abs(uw-x); hp = run*(1.0); T = lambda *p: tin(k, [Q(*q_) for q_ in p], MT, SF, .8); d1, d2 = -sc+sw, -sc-sw
        T((uw, .5, zl), (x, .5, zl), (uw, -2.0, zw)); T((x, .5, zl), (x, d1, zl), (uw, d1, zw), (uw, -2.0, zw)); T((uw, -D-.5, zl), (x, -D-.5, zl), (uw, -D+2.0, zw)); T((x, -D-.5, zl), (x, d2, zl), (uw, d2, zw), (uw, -D+2.0, zw))
        xe = ue+v*.45; yy = lambda d: zl-.05+(za2-zl+.05)*(1-abs(d+sc)/sw)
        for s_ in (-1, 1): T((xe, -sc+s_*sw, zl-.05), (xe, -sc, za2), (xm+v*(hw-.3), -sc, za2), (xm+v*(hw-.3), -sc+s_*sw, zl-.05))
        g = S(ue, 0, 'r') if v > 0 else S(ue, -D, 'l'); c = sc if v > 0 else D-sc; wq = swin(g, c-.55, c+.35, 4.55, 5.3, '#c9c6ba', '#d9d8d2', .0001, .5); g.wall(W, Polygon([(c-sw+.7, zl+.1), (c+sw-.7, zl+.1), (c, za2-.2)]), Y, [wq], step=.8); g.box('boardp', c-.5, c+.3, 4.08, 4.45, 0, .03, '#6b3a2c')
        g.quad('metal', (c-sw+.3, zl-.02, .5), (c+sw-.3, zl-.02, .5), (c+sw-.5, zl+.22, 0), (c-sw+.5, zl+.22, 0), '#5a4a42')
        for s_ in (-1, 1): g.prism('zinc', Polygon([(c+s_*sw, zl-.08), (c, za2+.03), (c, za2-.17), (c+s_*(sw-.45), zl-.08)]).buffer(0), .42, .48, '#aab6bc'); g.quad('boards', *((( c+s_*(sw-.2), zl-.1, .44), (c, za2-.1, .44), (c, za2-.1, 0), (c+s_*(sw-.2), zl-.1, 0))[::-s_]), '#9a937f')
        for g, w0, w1 in ((S(ue, 0, 'r') if v > 0 else S(ue, -D, 'l'), -.5, D+.5),): g.box('boardp', w0, w1, EL-.03, zl-.02, o-.05, o, '#a39a86', step=3); g.box('boards', w0, w1, EL-.05, EL, 0, o, SF, step=3)
        for g, a_, b_ in ((f, *sorted((uw, x))), (b, *sorted((L-uw, L-x)))): g.box('boardp', a_, b_, EL-.03, zl-.02, .45, .5, '#a39a86'); g.box('boards', a_, b_, EL-.05, EL, 0, .5, SF)
        ww = S(u1, 0, 'r') if v > 0 else S(u0, -D, 'l'); m = (lambda s: s) if v > 0 else (lambda s: D-s); ww.prism('zinc', LineString([(m(0), 4.1), (m(2.0), zw+.05), (m(3.4), zw+.05), (m(6.9), EU-.05)]).buffer(.09, cap_style=2), 0, .03, '#a9b6bc')
    # крыльцо-пристройка слева, трубы нет, антенны и тарелки
    dp0, dp1, pu = -2.45, -7.9, -1.52; g = Frame(k, Q(pu, dp0, 0)[:2], f.t, Z); w = -pu; dr = box(.5, .55, 1.32, 2.5); g.wall(W, Polygon([(0, -.2), (w, -.2), (w, 3.5), (0, 2.98)]), Y, [dr], step=.7); g.face('boardp', dr, -.05, '#5a3024'); g.face('glassl', box(.66, 1.65, 1.16, 2.35), -.045, '#7d7a5c'); [g.box('trim', x-.02, x+.02, 1.65, 2.35, -.05, -.03, '#5a3024') for x in (.82, 1.0)]; g.bevel('trim', dr.buffer(.09, join_style=2).difference(dr), 0, .03, .01, GY); g.box('boards', .3, 1.5, -.5, .5, 0, .9, '#8b8272'); g.box('boards', .3, 1.5, -.5, .2, .9, 1.25, '#8b8272')
    h = S(pu, dp1, 'l'); h.wall(W, box(0, -.2, dp0-dp1, 3.0), Y, step=.8); h = S(0, dp1, 'b'); h.wall(W, Polygon([(0, -.2), (w, -.2), (w, 2.98), (0, 3.5)]), Y, step=1); both(k, [Q(pu-.35, dp0+.4, 2.86), Q(0, dp0+.4, 3.55), Q(0, dp1-.2, 3.55), Q(pu-.35, dp1-.2, 2.86)], '#5b5450', 'metal', '#8a7f66'); g.sub(dz=.4).box('boardp', -.35, w, 2.76, 2.8, -.02, .0, '#8a7f66')
    n = f.n; dish(k, Q(u1-.1, 0, 0)[:2], n+f.t*.25, Z+5.84, .3, '#dfe0de', .35); dish(k, Q(u1, -1.75, 0)[:2], f.t+n*.6, Z+5.42, .32, '#d9dad8', .3)
    for u, d, z1, a in ((u1-1.1, -3.5, 10.3, .5), (u1-.9, -7.5, 10.4, .7)):
        h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.tube('zinc', [(0, 7.3, 0), (0, z1, 0)], .02, '#5d6264', 5); [h.tube('zinc', [(-a*j, z1-.12*i, 0), (a*j, z1-.12*i, .05)], .008, '#5d6264', 4) for i, j in enumerate((1, .8, .8, .6))]


b76.abs = b78.abs = b17.abs = b70.abs = b73.abs = b75.abs = True
ZB = dict(b76=59.95, b78=59.78, b17=60.0, b70=60.6, b73=59.93, b75=59.75)                                                         # высота земли у стены
PS17 = (30.8, 23.8, 20.6, 14.5, 11.1, 7.8, 4.6, 1.3)                       # столбы ограды 17: метры от угла дома 78 вдоль улицы
ALL = [b76, b78, b17, b70, b73, b75]
