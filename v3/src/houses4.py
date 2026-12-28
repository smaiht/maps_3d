"""Пятый круг у музея, 28.12.2026: Октябрьский 1А (почта Деда Мороза) и дальше. Стены и камеры решены вместе по 3-5 панорамам 2025 и спутнику
(game/src/tools/bun.py), высоты от уровня моря: Z = земля у стены. Приёмы и помощники те же, что в houses3.py."""
from kit import *
from houses3 import P2, raw, slope, roof


def wall_frame(k, A, az, Z):
    """Рама стены по левому нижнему углу и азимуту (слева направо, если смотреть с улицы). Возвращает раму, Q(u, d наружу, h) и раму любой другой стены."""
    A = np.array(A, float); a = math.radians(az); t = np.array([math.sin(a), math.cos(a)]); f = Frame(k, A, t, Z); n = f.n
    Q = lambda u, d, y: np.array([*(A+t*u+n*d), Z+y]); S = lambda u, d, dr: Frame(k, A+t*u+n*d, {'f': t, 'r': -n, 'b': -t, 'l': n}[dr], Z)      # f к улице, r правый бок, b зад, l левый бок
    return f, Q, S


def both(k, P, col, mat, under='#d8d2c4', th=.05):
    """Скат с подшивкой снизу."""
    slope(k, P, col, mat); slope(k, [np.array(p, float)-[0, 0, th] for p in P], under, 'boards', True)


def snowman(f, x, z, h, hat, scarf, s=1.):
    """Снеговик-скульптура высотой h."""
    W = '#e6e2d8'; f.lathe('plaster', [(.02, 0), (.3*s, .02), (.4*s, .2*h), (.42*s, .32*h), (.36*s, .46*h), (.24*s, .56*h), (.2*s, .6*h)], x, z, W, 14); f.lathe('plaster', [(.12*s, .58*h), (.2*s, .64*h), (.21*s, .72*h), (.16*s, .8*h), (.02, .84*h)], x, z, W, 12)
    f.lathe('paint', [(.17*s, .8*h), (.17*s, .82*h), (.12*s, .82*h), (.15*s, 1.0*h), (.01, 1.0*h)], x, z, hat, 12); f.lathe('paint', [(.19*s, .57*h), (.25*s, .6*h), (.18*s, .63*h)], x, z, scarf, 12); f.tube('paint', [(x+.06, .6*h, z+.2*s), (x+.1, .47*h, z+.37*s)], .05, scarf, 6)
    for a in (-1, 1): f.tube('plaster', [(x+a*.24*s, .55*h, z), (x+a*.42*s, .45*h, z+.12), (x+a*.2*s, .42*h, z+.42*s)], .07*s, W, 7); f.lathe('plaster', [(.02, 0), (.13*s, .03), (.12*s, .12), (.02, .16)], x+a*.2*s, z+.38*s, W, 8); f.lathe('iron', [(.02, 0), (.025, .02), (.002, .04)], x+a*.07*s, z+.19*s, '#22201f', 6, y=.73*h)
    f.tube('paint', [(x, .7*h, z+.18*s), (x, .69*h, z+.32*s)], [.035, .006], '#c8702e', 6)
    for y in (.3, .37, .44): f.lathe('iron', [(.004, 0), (.03, .02), (.004, .04)], x, z+.41*s-.12*abs(y-.33), '#2a2827', 6, y=y*h)


def b1a(k):
    """Октябрьский переулок 1А, почта Деда Мороза: голубой дом из блок-хауса, шатёр над входом, арочные окна в белых наличниках, крыльцо на точёных столбах.
    Решено по пяти видам 2025 (46.300556,60.761095; 46.300337,60.761004; 46.300772,60.761183) и спутнику."""
    Z = ZB['b1a']; f, Q, S = wall_frame(k, (-171.86, 91.94), 49.94, Z); L, D1, D = 10.05, 9.05, 19.1; WL, WH, RF, BR = '#a9c2cb', '#e9e8e3', '#b0582c', '#b5674a'; H, E = 4.42, 4.6; o = .4
    def case_(g, x, y, w, h, r, low=.62):                                                          # широкая белая доска вокруг окна: дуга, ступенька плеч и острые концы ниже окна
        ot, i, b = w/2+.36, w/2+.1, y-.12; top = arch(x, y+.75, 2*ot, h-.75+.33, r+.3 if r else 0, 20).difference(arch(x, y+.7, 2*i, h-.7+.1, r+.08 if r else 0, 20)); g.bevel('trim', top, 0, .06, .015, WH)
        for s in (-1, 1):
            g.bevel('trim', Polygon([(x+s*i, y+.76), (x+s*(ot-.07), y+.76), (x+s*(ot-.07), y+.1), (x+s*(ot-.02), y-.02), (x+s*(ot-.02), y-.22), (x+s*(ot-.13), y-low), (x+s*(i+.02), y-.22), (x+s*i, y-.02)]).buffer(0), 0, .06, .015, WH)
            for q in ((ot-.11, y+h-.9),): g.lathe('iron', [(.03, 0), (.03, .012)], x+s*q[0], .06, '#55585a', 6, y=q[1])
        if r:
            for a in np.radians((20, 45, 70, 90, 110, 135, 160)): c = (x+(ot-.13)*math.cos(a), y+h-r+(r+.17)*math.sin(a)); g.prism('iron', ellipse(*c, .028, .028, 7), .055, .068, '#7b7f80')
    def awin(g, x, w=1.1, y=1.5, h=2.0, r=.55, cols=2):
        q = window(g, x, y, w, h, r, cols, (.5, .76), frame='#eeeeea', depth=.12, sill=None, reveal='#dcdcd6', wallmat='trim', dark=1); g.box('trim', x-w/2, x+w/2, y+h-r-.045, y+h-r+.045, -.08, -.02, '#eeeeea'); case_(g, x, y, w, h, r); g.box('trim', x-w/2-.12, x+w/2+.12, y-.13, y, 0, .07, WH); return q
    def skin(g, u0, u1, holes, h1=H, belts=True, cor=(1, 1), skip=()):
        g.wall('logs', box(u0, .61, u1, h1), WL, holes, step=.7); g.wall('brickp', box(u0, -.9, u1, .55), BR, z=.03, step=1); g.box('trim', u0-.02, u1+.02, .54, .66, 0, .07, WH, step=2)
        if belts:
            free = shapely.LineString([(u0, 0), (u1, 0)]).difference(unary_union([box(a, -1, b, 1) for a, b in skip])) if skip else shapely.LineString([(u0, 0), (u1, 0)])
            for y in (1.36, 3.05):
                for s_ in (free.geoms if hasattr(free, 'geoms') else [free]): a, b = s_.bounds[0], s_.bounds[2]; g.box('trim', a, b, y-.05, y+.05, 0, .045, WH, step=2)
            for x, on_ in ((u0, cor[0]), (u1, cor[1])):
                if on_: [g.prism('trim', Polygon([(x-.1, y), (x, y-.1), (x+.1, y), (x, y+.1)]), .04, .075, WH) for y in (1.36, 3.05)]
    # фасад
    UW = (1.8, 8.35); U0, U1, P = 3.8, 6.2, 1.45; door = box(4.2, .62, 5.65, 2.55); H_ = [awin(f, u) for u in UW]; skin(f, 0, L, H_+[door], skip=[(u-.92, u+.92) for u in UW]+[(U0, U1)])
    f.edges('trim', door, -.12, .03, '#e6e2d6', inward=True); f.bevel('trim', box(4.06, .62, 5.79, 2.69).difference(door), 0, .07, .015, '#e6e2d6'); f.prism('trim', door, -.13, -.1, '#ded9cc'); f.box('iron', 4.91, 4.94, .62, 2.55, -.1, -.085, '#6d6a62')
    for c in (4.56, 5.29):
        for y0, y1 in ((.78, 1.38), (1.5, 1.95), (2.05, 2.5)): f.prism('boardp', box(c-.24, y0, c+.24, y1), -.1, -.09, '#7aa3b0')
    f.box('sign', 4.42, 4.76, 1.5, 1.93, -.09, .1, '#1f55b4'); f.text('sign', 'ПОЧТА', 4.59, 1.71, .07, .104, '#f2f4f8', maxw=.26); f.box('sign', 4.46, 4.72, 2.05, 2.35, .02, .04, '#b9cdda')
    # шатровый выступ над входом: стены начинаются выше прохода, боковые стены с четвертью арки
    g = f.sub(dz=P); g.wall('logs', box(U0, 2.62, U1, H), WL, step=.7); g.box('trim', U0, U1, 2.56, 2.66, -.12, .05, WH, back=True)
    for u, d_ in ((U0, 'l'), (U1, 'r')):
        q = S(u, P if d_ == 'r' else 0, d_); m = (lambda x: x) if d_ == 'r' else (lambda x: P-x); arc = [(m(P*(1-math.sin(a))), 1.85+.8*(1-math.cos(a))) for a in np.linspace(0, math.pi/2, 13)]
        w = Polygon([(m(0), H), (m(P), H), (m(P), 1.85)]+arc[::-1][1:]).buffer(0); q.wall('logs', w, WL, step=.7); q.edges('trim', w.intersection(box(-9, 0, 9, 2.7)), -.16, 0, WH); b_ = shapely.LineString(arc).buffer(.13, cap_style=2).intersection(w.buffer(.01)); q.prism('trim', b_, 0, .05, WH); r_ = Frame(k, q.o+q.t*P-q.n*.14, -q.t, Z); r_.wall('boards', affinity.scale(affinity.translate(w, -P, 0), -1, 1, origin=(0, 0)), '#9fb6bd', step=1)
    # афиша «Почта Деда Мороза»
    g.box('boardp', U0+.32, U1-.2, 2.98, 4.22, 0, .06, '#b98a5c'); g.box('sign', U0+.38, U1-.26, 3.04, 4.16, .05, .075, '#c9d8e4'); c = (U0+U1)/2+.06
    for p_, col_ in ((ellipse(c, 3.74, .17, .26), '#f3f1ee'), (Polygon([(c-.17, 3.88), (c+.17, 3.88), (c+.05, 4.08), (c-.07, 4.06)]), '#c33a2c'), (Polygon([(c-.2, 3.8), (c-.42, 3.62), (c-.34, 3.5), (c-.16, 3.62)]), '#c8432f'), (Polygon([(c+.2, 3.8), (c+.42, 3.62), (c+.34, 3.5), (c+.16, 3.62)]), '#c8432f'), (ellipse(c, 3.92, .1, .07), '#e8b59a'), (box(c-.16, 3.44, c+.16, 3.56), '#c8432f')): g.face('sign', p_, .08, col_); g = g.sub(dz=.003)
    g.text('sign', 'ПОЧТА', c, 3.29, .15, .08, '#c23a30', 'slav', maxw=.62); g.text('sign', 'Деда Мороза', c, 3.12, .15, .08, '#c23a30', 'slav', maxw=1.15); g = f.sub(dz=P)
    q = S(U0-.12, P-.1, 'l'); q.box('sign', .12, .72, 3.38, 3.86, -.09, .09, '#2f6fb2', back=True); q.box('sign', .72, .74, 3.36, 3.88, -.1, .1, '#e8eef2'); q.text('sign', 'Почта', .42, 3.58, .15, .095, '#e2513f', maxw=.5); q2 = S(U0-.12, P-.1+.84, 'r'); q2.text('sign', 'Почта', .42, 3.58, .15, .095, '#e2513f', maxw=.5)
    for y, s in ((3.92, 1), (3.3, -1)): q.tube('iron', [(-.05, y, 0), (.8, y, 0)], .012, '#2b2a2a', 5); q.tube('iron', [(.1+.13*math.cos(a), y+s*(.15+.12*math.sin(a)), 0) for a in np.linspace(0, 5, 14)], .01, '#2b2a2a', 4); q.tube('iron', [(.48+.1*math.cos(a), y+s*(.12+.09*math.sin(a)), 0) for a in np.linspace(0, 5, 14)], .01, '#2b2a2a', 4)
    # бок к проезду: три арочных окна, дальше крыло с прямыми окнами
    ur = (1.85, 4.22, 6.65); rw = (10.95, 13.3, 15.7, 17.8); sl = [(u-.95, u+.95) for u in ur]+[(u-.85, u+.85) for u in rw]
    def rwin(g, x, w=1.15): q = window(g, x, 1.45, w, 1.45, 0, 2, (.33, .66), frame='#eeeeea', depth=.1, sill=None, reveal='#dcdcd6', wallmat='trim', dark=5); case_(g, x, 1.45, w, 1.45, 0, .55); g.box('trim', x-w/2-.36, x+w/2+.36, 2.98, 3.22, 0, .08, WH); g.box('trim', x-w/2-.12, x+w/2+.12, 1.32, 1.45, 0, .07, WH); return q
    r = S(L, 0, 'r'); skin(r, 0, D, [awin(r, u, 1.2) for u in ur]+[rwin(r, u) for u in rw], skip=sl); ac(r, 3.55, 3.55, .95, .68)
    b = S(L, -D, 'b'); skin(b, 0, L, [rwin(b, u) for u in (2.2, 5.0, 7.8)], belts=False); b.wall('logs', Polygon([(0, H), (L, H), (L, 3.7), (L/2, 6.6), (0, 3.7)]).buffer(0).union(Polygon([(0, 3.7), (L, 3.7), (L/2, 6.65)])), WL, step=1)
    l = S(0, -D, 'l'); skin(l, 0, D, [awin(l, D-u, 1.2) for u in ur]+[rwin(l, D-u) for u in rw[1:]], skip=[(D-b_, D-a_) for a_, b_ in sl if a_ > 0 and not (10 < a_ < 10.2)])
    # крыша: вальма над передней частью, крыло пониже, шатёр и щипцы по бокам
    R, rd, ra, rb = 8.17, -4.67, 3.64, 6.42; sl_ = (R-E)/(o-rd); dz = 2*rd-o; e = [Q(-o, o, E), Q(L+o, o, E), Q(L+o, dz, E), Q(-o, dz, E)]; a, c = Q(ra, rd, R), Q(rb, rd, R); T = 'tile'
    both(k, [e[0], e[1], c, a], RF, T); both(k, [e[1], e[2], c], RF, T); both(k, [e[2], e[3], a, c], RF, T); both(k, [e[3], e[0], a], RF, T)
    hr, ew, rw_ = 6.83, 3.68, 5.05; dv = rd-(R-hr)/sl_; both(k, [Q(L+.5, -D-.35, ew), Q(L+.5, dz+.4, ew), Q(rw_, dv, hr), Q(rw_, -D-.35, hr)], RF, T); both(k, [Q(-.5, dz+.4, ew), Q(-.5, -D-.35, ew), Q(rw_, -D-.35, hr), Q(rw_, dv, hr)], RF, T)
    for p, q_ in ((e[0], a), (e[1], c), (e[2], c), (e[3], a), (a, c), (Q(rw_, dv, hr), Q(rw_, -D-.35, hr))): ridge(k, p, q_, '#8a4630')
    for fr, l0, l1 in ((f.sub(dz=o), -o, U0-.4), (f.sub(dz=o), U1+.4, L+o), (S(L, o, 'r').sub(dz=o), 0, o-dz), (S(0, dz, 'l').sub(dz=o), 0, o-dz)): fr.box('trim', l0, l1, H, E-.01, -.03, .02, WH, step=2); fr.box('boards', l0, l1, H-.01, H+.03, -o, 0, '#dcd9cf', step=2)
    for fr, l0, l1 in ((S(L, dz, 'r').sub(dz=.5), 0, D+dz+.35), (S(0, -D-.35, 'l').sub(dz=.5), 0, D+dz+.35)): fr.box('trim', l0, l1, ew-.16, ew-.01, -.03, .02, WH, step=2)
    # юбка и шатёр
    sk = [(U0-.4, P+.5), (U1+.4, P+.5), (U1+.4, -.6), (U0-.4, -.6)]; bs = [(3.93, 1.22), (6.18, 1.22), (6.18, -1.75), (3.93, -1.75)]; tp = [(4.68, .06), (5.42, .06), (5.42, -.45), (4.68, -.45)]; ZE = 4.52
    for i in range(4):
        j = (i+1) % 4; both(k, [Q(*sk[i], ZE), Q(*sk[j], ZE), Q(*bs[j], 5.06), Q(*bs[i], 5.06)], RF, T); slope(k, [Q(*bs[i], 5.05), Q(*bs[j], 5.05), Q(*tp[j], 9.08), Q(*tp[i], 9.08)], RF, T); ridge(k, Q(*sk[i], ZE), Q(*bs[i], 5.06), '#7c3d28', .05); ridge(k, Q(*bs[i], 5.05), Q(*tp[i], 9.08), '#7c3d28', .07)
    slope(k, [Q(*p, 9.09) for p in tp], '#9a4529', 'metal'); f.sub(dz=P+.5).box('trim', U0-.42, U1+.42, H-.1, ZE-.01, -.04, .02, WH); f.sub(dz=P).box('boards', U0-.4, U1+.4, H-.08, H-.04, 0, .5, '#dcd9cf')
    for q in (S(U1+.4, P+.5, 'r'), S(U0-.4, -.5, 'l')): q.box('trim', 0, P+1.0, H-.1, ZE-.01, -.04, .02, WH); q.box('boards', 0, P+1.0, H-.08, H-.04, -.42, 0, '#dcd9cf')
    y = 7.45; dk = rd+(R-y)/sl_; both(k, [Q(5.05, -.6, y), Q(5.05, dk, y), Q(6.2, rd+(R-6.3)/sl_, 6.3), Q(6.2, -.6, 6.3)], RF, T); both(k, [Q(5.05, dk, y), Q(5.05, -.6, y), Q(3.9, -.6, 6.3), Q(3.9, rd+(R-6.3)/sl_, 6.3)], RF, T)
    for side, u, s in (('r', L, 1), ('l', 0, -1)):                                                 # щипцы с полукруглым окошком
        d0 = 4.37; q = S(u, 0, 'r').sub(dz=.28) if s > 0 else S(u, -2*d0, 'l').sub(dz=.28); w = arch(d0, 5.18, 1.3, .6, .6, 14); window(q, d0, 5.18, 1.3, .6, .6, 3, (.62,), frame='#eeeeea', depth=.1, sill=None, reveal=WH, wallmat='trim', dark=1); q.wall('boardp', Polygon([(d0-1.75, 5.08), (d0+1.75, 5.08), (d0, 6.52)]), '#d6d4cc', [w], step=.8); q.bevel('trim', arch(d0, 5.12, 1.5, .76, .7, 14).difference(w), 0, .04, .01, WH)
        for v in (-1, 1): both(k, [Q(u+s*.6, -d0-v*1.95, 5.05), Q(u+s*.6, -d0, 6.62), Q(u-s*3.1, -d0, 6.62), Q(u-s*.9, -d0-v*1.95, 5.05)], RF, T); q.sub(dz=.3).prism('trim', Polygon([(d0+v*1.98, 5.05), (d0, 6.63), (d0, 6.43), (d0+v*1.82, 4.98)]).buffer(0), -.03, .02, WH)
    # крыльцо
    for i, (ua, ub, d, h) in enumerate(((3.0, 7.08, 2.86, .16), (3.15, 6.93, 2.52, .33), (3.3, 6.78, 2.18, .5), (3.42, 6.66, 1.85, .58))): f.box('boards', ua, ub, -.6, h, 0, d, ('#9a4a3a', '#a35140', '#a35140', '#93503f')[i], step=1.2); f.box('boardp', ua-.02, ub+.02, h-.035, h+.005, d-.3, d+.03, '#b06a52', step=1.2)
    f.box('cloth', 4.3, 5.6, .585, .6, .5, 1.7, '#5a3f36')
    def post(x, z, y0, y1): f.lathe('trim', [(.075, 0), (.075, .55), (.095, .56), (.095, .9), (.06, .95), (.085, 1.05), (.055, 1.1), (.075, 1.25), (.055, 1.4), (.08, 1.45), (.055, 1.5), (.075, 1.7), (.055, 1.82), (.08, 1.87), (.06, 1.95), (.075, y1-y0)], x, z, WH, 10, y=y0)
    for x in (3.2, 6.86): post(x, 2.66, .15, 2.48); post(x+(.42 if x < 4 else -.42), 1.4, .55, 2.72)
    def rail(p, q_, ya, yb):                                                                       # пропильная решётка между точками (u, d): ya, yb верх у концов
        p, q_ = np.array(p, float), np.array(q_, float); l = float(np.hypot(*(q_-p))); A_, B_ = Q(*p, 0)[:2], Q(*q_, 0)[:2]; g = Frame(k, A_, B_-A_, Z); n_ = max(2, int(l/.24)); yy = lambda x: ya+(yb-ya)*x/l; h = .82
        for y0, y1 in ((0, -.07), (-h, -h+.06)): g.prism('trim', Polygon([(0, yy(0)+y0), (l, yy(l)+y0), (l, yy(l)+y1), (0, yy(0)+y1)]).buffer(0), -.03, .03, WH); g.face('trim', Polygon([(0, yy(0)+y0), (l, yy(l)+y0), (l, yy(l)+y1), (0, yy(0)+y1)]).buffer(0), -.03, WH)
        for i in range(n_):
            c = (i+.5)*l/n_; b_ = yy(c)-h+.06; w = l/n_/2*.98; P_ = Polygon([(c-w*.75, b_), (c+w*.75, b_), (c+w*.45, b_+.1), (c+w, b_+.2), (c+w*.4, b_+.32), (c+w, b_+.44), (c+w*.4, b_+.56), (c+w*.75, b_+h-.12), (c-w*.75, b_+h-.12), (c-w*.4, b_+.56), (c-w, b_+.44), (c-w*.4, b_+.32), (c-w, b_+.2), (c-w*.45, b_+.1)]).difference(unary_union([ellipse(c, b_+y, w*.42, .06, 8) for y in (.2, .44)]))
            g.prism('trim', P_, -.015, .015, WH); Frame(k, B_, A_-B_, Z).face('trim', affinity.scale(affinity.translate(P_, -l, 0), -1, 1, origin=(0, 0)), .015, WH)
    rail((3.62, .05), (3.62, 1.33), 1.5, 1.5); rail((6.44, .05), (6.44, 1.33), 1.5, 1.5); rail((3.6, 1.47), (3.22, 2.58), 1.5, 1.15); rail((6.46, 1.47), (6.84, 2.58), 1.5, 1.15)
    ce = [Q(2.98, 2.84, 2.53), Q(7.1, 2.84, 2.53), Q(6.55, P, 2.95), Q(3.55, P, 2.95)]; both(k, ce, '#b03a3e', T, '#d9d5ca'); both(k, [ce[0], ce[3], Q(2.98, P, 2.58)], '#b03a3e', T); both(k, [ce[1], Q(7.1, P, 2.58), ce[2]], '#b03a3e', T)
    f.sub(dz=2.84).box('trim', 2.96, 7.12, 2.38, 2.53, -.04, .02, WH); [q.box('trim', 0, 1.4, 2.38, 2.55, -.04, .02, WH) for q in (S(2.98, P, 'l'), S(7.1, 2.84, 'r'))]
    snowman(f, 2.04, 1.9, 1.75, '#5b93bd', '#6fa9cf', 1.05); snowman(f, 8.22, 1.75, 1.72, '#d58fa0', '#e0a3b2', 1.05); f.box('boardp', 7.95, 8.45, .78, .95, 2.05, 2.3, '#c9b65a', back=True); f.box('boardp', 6.95, 7.6, -.1, .5, 2.05, 2.45, '#5f93bb', back=True); f.box('boardp', 7.22, 7.32, -.1, .51, 2.04, 2.46, '#b5604a', back=True)
    # ограда садика: столбики, арка с калиткой, решётки, лавки, карта, верстовой столб «0 км»
    PK, GR = '#c98d77', '#7d878c'; pts = [(-10.21, 2.8), (-7.27, 3.0), (-4.55, 3.04), (-3.05, 3.04), (-.3, .1)]
    for u, d in (pts[0], pts[1], pts[4]): p = Q(u, d, 0)[:2]; g = Frame(k, p, f.t, Z); g.box('brickp', -.24, .24, -.5, 1.55, -.24, .24, PK, back=True); [g.quad('metal', *q_, GR) for q_ in (((-.3, 1.55, .3), (.3, 1.55, .3), (.02, 1.8, .02), (-.02, 1.8, .02)), ((.3, 1.55, .3), (.3, 1.55, -.3), (.02, 1.8, -.02), (.02, 1.8, .02)), ((.3, 1.55, -.3), (-.3, 1.55, -.3), (-.02, 1.8, -.02), (.02, 1.8, -.02)), ((-.3, 1.55, -.3), (-.3, 1.55, .3), (-.02, 1.8, .02), (-.02, 1.8, -.02)))]
    g = Frame(k, Q(-3.8, 3.04, 0)[:2], f.t, Z); hole = arch(0, -.5, 1.15, 2.55, .57, 16); ou = arch(0, -.5, 1.95, 2.98, .97, 16); g.slab('brickp', ou.difference(hole), -.2, .2, PK); g.edges('brickp', hole, -.2, .2, PK, inward=True); Frame(k, Q(-3.8, 2.84, 0)[:2], -f.t, Z).face('brickp', ou.difference(hole), 0, PK); g.sweep('metal', [(-.26, 0), (-.26, .05), (.26, .05), (.26, 0)][::-1], arc_path(0, 1.45, 1.97, 1.05, .985, 16)[1:-1], GR); g.box('metalred', -.52, .52, .0, .95, -.03, .03, '#6b3630', back=True)
    def lattice(p, q_, arc=.25):
        A_, B_ = Q(*p, 0)[:2], Q(*q_, 0)[:2]; l = float(np.hypot(*(B_-A_))); g = Frame(k, A_, B_-A_, Z); g.box('brickp', .2, l-.2, -.5, .42, -.13, .13, PK, back=True, step=1.5); top = [(x, 1.15+arc*math.sin(math.pi*(x-.2)/(l-.4)), 0) for x in np.linspace(.2, l-.2, 9)]; g.tube('iron', top, .018, '#6b3a2c', 5); g.tube('iron', [(.2, .55, 0), (l-.2, .55, 0)], .015, '#6b3a2c', 5)
        for x in np.arange(.35, l-.25, .14): g.tube('iron', [(x, .42, 0), (x, 1.15+arc*math.sin(math.pi*(x-.2)/(l-.4)), 0)], .008, '#5f3428', 4)
    lattice(pts[0], pts[1]); lattice(pts[1], pts[2]); lattice(pts[3], pts[4])
    def bench(u, d, l, dr=0.):
        g = Frame(k, Q(u, d, 0)[:2], f.t*math.cos(dr)+f.n*math.sin(dr), Z)
        for i, c_ in enumerate(('#c9743c', '#3f8fb8', '#c9743c', '#3f8fb8')): g.box('boardp', -l/2, l/2, .44, .48, -.2+i*.1, -.11+i*.1, c_, back=True)
        for s in (-1, 1): g.tube('iron', [(s*(l/2-.2), .44, -.15), (s*(l/2-.35), .2, 0), (s*(l/2-.15), 0, -.18)], .016, '#2a2a2c', 5); g.tube('iron', [(s*(l/2-.2), .44, .15), (s*(l/2-.35), .2, 0), (s*(l/2-.15), 0, .18)], .016, '#2a2a2c', 5)
    bench(-5.9, 3.5, 2.2); bench(-1.05, 1.85, 1.8, -.8)
    g = Frame(k, Q(-6.0, 1.6, 0)[:2], f.t, Z); g.box('sign', -.95, .95, 1.55, 3.0, -.03, .03, '#8fd0dd', back=True); [g.face('sign', p_, .034, c_) for p_, c_ in ((ellipse(-.1, 2.55, .32, .2), '#e3cf5c'), (ellipse(.3, 2.6, .45, .22), '#e8d86a'), (Polygon([(-.2, 2.4), (.15, 2.45), (.12, 2.1), (0, 1.8), (-.15, 2.15)]), '#5fae62'), (Polygon([(-.75, 2.65), (-.5, 2.6), (-.55, 2.35), (-.45, 2.0), (-.65, 2.25)]), '#d99a4c'), (ellipse(.6, 2.05, .14, .09), '#6fb35c'))]; [g.box('iron', s*.8-.03, s*.8+.03, -.4, 1.55, -.03, .03, '#59606a', back=True) for s in (-1, 1)]
    g = Frame(k, Q(.13, 1.46, 0)[:2], f.t, Z); g.lathe('trim', [(.085, -.2), (.085, 2.35)], 0, 0, '#ecebe6', 12)
    for i in range(9): y = .05+i*.25; g.lathe('paint', [(.087, y), (.087, y+.12)], 0, 0, '#26262a', 12)
    for y, l, a_ in ((2.62, .75, 0), (2.4, .8, .25), (2.38, .7, -.3)): h = Frame(k, Q(.13, 1.46, 0)[:2], f.t*math.cos(a_)+f.n*math.sin(a_), Z); h.box('boardp', -l/2+.2*(a_ != 0), l/2+.2*(a_ != 0), y, y+.17, .08, .11, '#3b3a3c', back=True); h.text('sign', {0: 'Великий Устюг', .25: 'Москва', -.3: 'Вологда'}[a_], .2*(a_ != 0), y+.05, .08, .113, '#e4e2dc', maxw=l-.12)
    # Дед Мороз у лавки: шуба, борода, шапка, посох
    g = Frame(k, Q(-8.75, 3.85, 0)[:2], f.t, Z); RD = '#b0302a'; g.box('concrete', -.5, .5, -.2, .06, -.4, .4, '#6c6a66', back=True); g.lathe('paint', [(.36, .08), (.4, .12), (.4, .22), (.37, .24)], 0, 0, '#ece9e2', 14); g.lathe('paint', [(.37, .22), (.33, .7), (.3, 1.1), (.27, 1.45), (.13, 1.62)], 0, 0, RD, 14); g.lathe('plaster', [(.1, 1.52), (.14, 1.62), (.14, 1.75), (.1, 1.82)], 0, 0, '#e0b59c', 10); g.lathe('paint', [(.16, 1.78), (.18, 1.82), (.17, 1.9)], 0, 0, '#ece9e2', 12); g.lathe('paint', [(.16, 1.88), (.15, 2.0), (.02, 2.07)], 0, 0, RD, 12)
    g.slab('plaster', Polygon([(-.14, 1.7), (.14, 1.7), (.17, 1.4), (.08, 1.0), (0, .9), (-.08, 1.0), (-.17, 1.4)]), .1, .34, '#efece6'); g.box('paint', -.05, .05, .2, .95, .3, .4, '#ece9e2'); [g.tube('paint', [(s*.24, 1.42, 0), (s*.42, 1.15, .08), (s*(.55 if s < 0 else .5), 1.25, .25)], [.1, .09, .08], RD, 8) for s in (-1, 1)]; [g.lathe('paint', [(.02, 0), (.09, .04), (.02, .12)], s*(.56 if s < 0 else .5), .27, '#ece9e2', 8, y=1.22) for s in (-1, 1)]; g.tube('trim', [(.5, .06, .3), (.5, 2.05, .3)], .025, '#d8d2c4', 6); g.lathe('trim', [(.01, 2.02), (.08, 2.1), (.01, 2.18)], .5, .3, '#c9b070', 6)
    # шлагбаум на проезде
    g = Frame(k, Q(12.19, -.55, 0)[:2], f.t, Z); g.box('iron', -.17, .17, -.4, 1.05, -.14, .14, '#2d2f31', back=True); g.box('trim', .1, 4.1, .82, .92, -.03, .03, '#e9e9e6', back=True); [g.box('trim', x, x+.35, .815, .925, -.035, .035, '#c5372f', back=True) for x in np.arange(.5, 4.0, .75)]; g.tube('iron', [(4.05, -.4, 0), (4.05, .85, 0)], .035, '#55585a', 6); [g.box('concrete', -.1+x_, .1+x_, -.4, .62, z_-.1, z_+.1, '#a85a48', back=True) for x_, z_ in ((-.07, .74), (-.07, -.88))]


def sash6(g, x, y, w, h, frame='#e4e1d6', depth=.16, rows=(.32, .86), mat='plaster', dark=None):
    """Окно в две створки: фрамуга сверху, низкая перемычка снизу."""
    return window(g, x, y, w, h, 0, 2, rows, frame=frame, depth=depth, sill=None, reveal='#e9e6de', wallmat=mat, dark=dark)


def b3o(k):
    """Октябрьский переулок 3, дом Красильникова: белый рустованный низ, жёлтый верх на 9 окон в лепных наличниках, мезонин с фронтоном, ворота справа.
    Решено по четырём видам 2025 (46.300772,60.761183, азимуты 270, 310 и 351; 46.300556,60.761095) и спутнику."""
    Z = ZB['b3o']; f, Q, S = wall_frame(k, (-154.54, 102.41), 51.78, Z); L, D = 17.1, 12.6; YL, WH, CR, MT = '#e6cf94', '#f0ece2', '#dcc48c', '#a3b4be'; E = 6.88
    def garland(g, x, y, bal=False, plain=False):                                                 # филёнка под окном: гирлянда или балясины
        g.box('plasterw', x-.66, x+.66, y, y+.76, 0, .07, WH); q = box(x-.47, y+.17, x+.47, y+.55); g.face('plasterw', q, .072, '#b9b2a2' if bal else CR); g.edges('plasterw', q, .04, .075, '#cfc9ba', inward=True)
        if bal: [baluster(g, x-.4+i*.115, y+.17, .38, .06, WH) for i in range(8)]
        elif not plain: g.tube('plasterw', [(x-.4, y+.24, .09), (x-.38, y+.47, .1), (x-.2, y+.36, .11), (x, y+.29, .12), (x+.2, y+.36, .11), (x+.38, y+.47, .1), (x+.4, y+.24, .09)], [.03, .045, .04, .055, .04, .045, .03], WH, 6)
        g.mould('plasterw', [(.07, y+.74), (.13, y+.78), (.15, y+.86), (.08, y+.9)], x-.72, x+.72, WH); g.box('zinc', x-.72, x+.72, y+.9, y+.92, 0, .15, '#9aa6ac')
    def upper(g, x, bal=False, w=.95, plain=False):
        q = sash6(g, x, 3.86, w, 1.95); c = box(x-.62, 3.74, x+.62, 6.6).difference(q); g.prism('plasterw', c, 0, .07, WH); fr = box(x-.45, 6.05, x+.45, 6.27); g.face('plasterw', fr, .072, '#d9cfb8'); g.edges('plasterw', fr, .03, .075, '#c9c2b2', inward=True)
        for i in range(5): g.sweep('plasterw', [(.075, -.02), (.1, 0), (.075, .02)], [(x-.36+i*.18+.065*math.cos(a), 6.16+.065*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11)[:-1]], WH, closed=True, caps=False)
        g.mould('plasterw', [(.07, 6.5), (.11, 6.56), (.12, 6.62), (.19, 6.68), (.2, 6.76), (.07, 6.8)], x-.7, x+.7, WH); garland(g, x, 2.95, bal, plain); return q
    def rust(g, u0, u1, ups, downs, blind=(), corner=(1, 1)):                                     # низ: белая стена с жёлтыми углублениями между окнами
        q = []
        for x in downs: q.append(sash6(g, x, .52, .95, 1.12, rows=(.33, .82))); g.bevel('trim', box(x-.6, .4, x+.6, 1.76).difference(q[-1]), .1, .14, .012, '#e2dfd4')
        g.wall('plasterw', box(u0, .3, u1, 2.86), WH, q, z=.1, step=.8); g.wall('plasterw', box(u0, -.9, u1, .3), '#a9a294', z=.1, step=1)
        g.box('plasterw', u0, u1, 2.36, 2.42, .1, .104, '#cfa868', step=2); mid = sorted([u0-.0]+[*downs, *blind]+[u1])
        for x in downs: g.box('plasterw', x-.52, x+.52, 1.86, 2.1, .1, .104, CR); g.box('dark', x-.45, x+.45, -.02, .16, .1, .104, '#4c4842')
        for x in blind: b = box(x-.62, .25, x+.62, 1.74); g.face('plasterw', b, .104, CR); g.edges('plasterw', b, .1, .13, '#cbc4b4'); g.box('plasterw', x-.6, x+.6, 1.9, 2.1, .1, .104, CR)
        for a, b in zip(mid[:-1], mid[1:]):
            a2, b2 = (a if a == u0 else a+.66), (b if b == u1 else b-.66); m = (a2+b2)/2; hw = min(.26, (b2-a2)/2-.03) if a != u0 and b != u1 else (b2-a2)/2-.02
            if hw > .06: [g.box('plasterw', m-hw, m+hw, y, y+.09, .1, .104, CR) for y in (.24, .64, 1.02, 1.4, 1.78, 2.14)]
        g.quad('metal', (u0-.1, 2.84, .3), (u1+.1, 2.84, .3), (u1+.1, 2.98, 0), (u0-.1, 2.98, 0), '#8f9da6'); g.box('zinc', u0-.1, u1+.1, 2.79, 2.85, .1, .31, '#98a5ad', step=2); H_ = [upper(g, *(x if isinstance(x, tuple) else (x,))) for x in ups]
        g.wall('plasterw', box(u0, 2.9, u1, E), YL, H_, step=.8); [g.prism('plasterw', box(a, 2.95, b, E), 0, .05, WH) for a, b in ((u0, u0+.45), (u1-.45, u1))]
    U = (1.55, 3.34, 5.18, 6.96, 8.81, 10.6, 12.39, 14.16, 15.77); rust(f, 0, L, [(x, 3 <= i < 6) for i, x in enumerate(U)], [1.58, 3.36, 5.24, 7.08, 8.92, 10.74, 12.62, 14.47], [16.15])
    f.box('sign', 14.95, 15.35, 1.86, 2.32, .11, .14, '#4b4f4a'); f.box('sign', 16.5, 16.85, 1.75, 2.2, .11, .14, '#eef0f2'); f.text('sign', '3', 16.68, 1.82, .3, .145, '#4f7fa8')
    l = S(0, -D, 'l'); rust(l, 0, D, [(x, False, .95, i == 3) for i, x in enumerate((1.27, 3.37, 5.38, 7.31, 9.32, 11.36))], [1.1, 3.1, 5.18, 9.2], [7.17, 11.28]); ac(l, 1.75, .25, .8, .6, .35)
    r = S(L, 0, 'r'); rust(r, 0, D, [(x, False) for x in (1.3, 3.3, 5.3, 7.3, 9.3, 11.3)], [1.3, 3.3, 5.3, 7.3, 9.3, 11.3]); b = S(L, -D, 'b'); b.wall('plasterw', box(0, -.6, L, E), WH, [sash6(b, x, 3.86, .95, 1.6) for x in (1.5, 3.5)], step=1.2)
    # крыша: вальма, подшивной свес, желоб; мезонин насквозь
    o = .6; Ze = 6.95; al = .36; hf = D/2+o; R = Ze+al*hf; e = [Q(-o, o, Ze), Q(L+o, o, Ze), Q(L+o, -D-o, Ze), Q(-o, -D-o, Ze)]; a, c = Q(hf-o, -D/2, R), Q(L-hf+o, -D/2, R)
    m0, m1 = 5.45, 11.6
    for p in ([e[0], Q(m0, o, Ze), Q(m0, -m0, Ze+al*(m0+o))], [Q(m1, o, Ze), e[1], Q(m1, m1-L, Ze+al*(L-m1+o))], [e[1], e[2], c], [e[2], e[3], a, c], [e[3], e[0], a]): both(k, p, MT, 'seam')
    for g, k0, k1 in ((f, -o, m0), (f, m1, L+o), (l, -o, D+o), (r, -o, D+o), (b, -o, L+o)): g.box('boards', k0, k1, E-.03, E+.04, 0, o, '#e0dbcd', step=2); g.box('boards', k0, k1, E-.02, Ze+.02, o-.03, o+.01, '#d3cdbd', step=2); g.box('zinc', k0, k1, Ze-.02, Ze+.05, o-.02, o+.08, '#7f8a91', step=3)
    HM, mo = 9.42, .62; g = f; cm = (m0+m1)/2; W = [sash6(g, x, 7.6, .85, 1.5, rows=(.36, .84)) for x in (6.92, 8.72, 10.5)]; g.wall('plasterw', box(m0, E-.1, m1, HM), YL, W, step=.8); g.mould('plasterw', [(0, 6.92), (.07, 6.96), (.13, 7.04), (.05, 7.12)], m0, m1, WH)
    for x, w in zip((6.92, 8.72, 10.5), W): g.prism('plasterw', box(x-.68, 7.1, x+.68, HM).difference(unary_union([w, box(x-.52, 7.2, x+.52, 7.44), box(x-.52, 9.22, x+.52, 9.33)])), 0, .06, WH); g.box('zinc', x-.5, x+.5, 7.53, 7.58, 0, .12, '#a9b0b2')
    for x0, x1 in ((m0, m0+.38), (m1-.38, m1)): g.prism('plasterw', box(x0, 6.95, x1, HM), 0, .07, WH); g.mould('plasterw', [(.07, 9.08), (.13, 9.14), (.13, 9.24), (.2, 9.32), (.2, 9.42)], x0-.05, x1+.05, WH)
    for s, u in (('l', m0), ('r', m1)): h = S(u, -D, 'l') if s == 'l' else S(u, 0, 'r'); h.wall('boards', box(0, E, D, HM), '#d9cda4', step=1.5)
    S(m1, -D, 'b').wall('plasterw', Polygon([(0, E-.5), (m1-m0, E-.5), (m1-m0, HM), ((m1-m0)/2, 11.0), (0, HM)]), WH, [sash6(S(m1, -D, 'b'), x, 7.6, .85, 1.5) for x in (1.6, 4.5)], step=1)
    ap = 10.98; ze = 9.58; hw = (m1-m0)/2; g.wall('plasterw', Polygon([(m0, HM), (m1, HM), (cm, HM+1.32)]), '#ebe7dc', step=1); g.box('plasterw', m0, m1, HM-.04, HM+.06, 0, .08, WH); g.prism('dark', ellipse(cm, 9.95, .28, .22), 0, .02, '#4a4a46')
    for s in (-1, 1): both(k, [Q(cm+s*(hw+mo), mo, ze), Q(cm, mo, ap), Q(cm, -D-.4, ap), Q(cm+s*(hw+mo), -D-.4, ze)], MT, 'seam', '#ddd8ca', .08); g.prism('boards', Polygon([(cm+s*(hw+mo), ze+.02), (cm, ap+.02), (cm, ap-.2), (cm+s*(hw+mo), ze-.18)]).buffer(0), mo-.05, mo+.02, '#d6d0c0'); g.prism('plasterw', Polygon([(cm+s*(hw+.02), HM+.02), (cm, HM+1.36), (cm, HM+1.1), (cm+s*(hw-.4), HM+.02)]).buffer(0), 0, .1, WH)
    ridge(k, Q(cm, mo, ap), Q(cm, -D-.4, ap), '#8d9ba4', .06)
    # круглые слуховые окна на боковых скатах, трубы
    for s, u, d in ((-1, .55, -6.0), (1, L-1.6, -4.6)):
        y = Ze+al*(u+o if s < 0 else L+o-u); h = Frame(k, Q(u, d+(.5 if s < 0 else -.5), 0)[:2], Q(0, -1, 0)[:2]-Q(0, 0, 0)[:2] if s > 0 else Q(0, 1, 0)[:2]-Q(0, 0, 0)[:2], Z); h = S(u, d-.45, 'l') if s < 0 else S(u, d+.45, 'r'); c_ = arch(.45, y-.1, .85, .85, .42, 14); h.prism('dark', c_, -.2, -.12, '#2f3336'); h.edges('metal', c_, -1.9, .12, '#93a1aa'); h.edges('metal', c_.buffer(-.03), -.15, .12, '#93a1aa', inward=True); h.face('metal', c_.difference(c_.buffer(-.09)), .12, '#a4b1b8')
    for u, d in ((2.8, -5.4), (L-2.9, -5.6)): h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.box('brickw', -.3, .3, 7.4, 9.6, -.3, .3, '#d8d2c6', back=True); h.box('zinc', -.36, .36, 9.6, 9.68, -.36, .36, '#8d979c', back=True)
    # трубы водостока
    for g, x, s in ((f, -.02, -1), (f, L+.05, 1), (l, .1, -1)): g.lathe('zinc', [(.07, 6.86), (.15, 7.02), (.16, 7.1)], x+s*.5, .55, '#8c989f', 10); g.tube('zinc', [(x+s*.5, 6.9, .55), (x+s*.5, 6.75, .5), (x+s*.12, 6.45, .2), (x+s*.12, 3.3, .2), (x-s*.05, 2.95, .4), (x-s*.12, 2.6, .24), (x-s*.12, .08, .24)], .06, '#8c989f', 8)
    # крылья во двор: левое вровень с боковой стеной, два ниже
    def wing(u0, u1, d0, d1, h, hr, wl, rf, U1=(), U2=(), side='l'):
        for g, l_ in ((S(u0, d1, 'l'), d0-d1), (S(u1, d1, 'b'), u1-u0), (S(u1, d0, 'r'), d0-d1)):
            q = [sash6(g, x*l_, y, .9, h_, dark=2) for x in (U1 if g.t @ f.n > .5 else U2) for y, h_ in ((3.86, 1.45), (.45, 1.2))]; g.wall('plasterw', box(0, -.8, l_, h), wl, q, step=1)
        um = (u0+u1)/2; [both(k, [Q(um+s*((u1-u0)/2+.35), d0+.2, h), Q(um, d0+.2, hr), Q(um, d1-.35, hr), Q(um+s*((u1-u0)/2+.35), d1-.35, h)], rf, 'seam') for s in (-1, 1)]; S(u1, d1, 'b').wall('plasterw', Polygon([(0, h), (u1-u0, h), ((u1-u0)/2, hr)]), wl)
    wing(.05, 6.4, -D, -D-6.5, 6.1, 7.4, '#ece9e2', '#93a3ae', (.23, .52, .8), (.25, .7)); g = S(0, -D-6.5, 'l'); g.quad('metal', (0, 2.84, .14), (6.5, 2.84, .14), (6.5, 2.95, 0), (0, 2.95, 0), '#8f9da6')
    wing(6.4, 13.6, -D, -D-2.6, 5.4, 6.4, '#ddd8cc', '#8b9ba6', (), (.3, .7)); wing(6.4, 10.4, -D-2.6, -D-5.2, 4.6, 5.4, '#ddd8cc', '#8494a0', (), (.5,))
    fancy_gate(k, Q(17.36, 0, 0)[:2], f.t*math.cos(.09)+f.n*math.sin(.09), Z)


def lattice(g, x0, x1, y0, y1, col='#c3cfca', z=0.):
    """Кованая решётка ограды: прутья с пиками, пояс колец сверху, ромбы из полос."""
    r = .011; n = max(3, int(round((x1-x0)/.13))); X = np.linspace(x0, x1, n+1)
    for x in X[1:-1]: g.tube('iron', [(x, y0, z), (x, y1+.1, z)], r, col, 5); g.lathe('iron', [(.022, 0), (.002, .09)], x, z, col, 5, y=y1+.09)
    for y in (y0+.06, y1-.34, y1-.2, y1): g.tube('iron', [(x0, y, z), (x1, y, z)], .015, col, 5)
    m = max(1, int(round((x1-x0)/.6))); w = (x1-x0)/m
    for i in range(m):
        a = x0+i*w
        for h in (.12, .3): g.tube('iron', [(a+.03, y1-.36, z+.015), (a+w/2, y0+h, z+.015), (a+w-.03, y1-.36, z+.015)], .012, col, 5)
    for a in (X[:-1]+X[1:])/2: g.sweep('iron', [(-.008, 0), (0, .01), (.008, 0)], [(a+.055*math.cos(q), y1-.27+.055*math.sin(q)) for q in np.linspace(0, 2*math.pi, 9)[:-1]], col, closed=True, caps=False)


def fancy_gate(k, o, t, Z):
    """Ворота дома Красильникова: две пары столбов с арочными калитками под кокошниками, между ними проезд, дальше решётка на цоколе со столбами под шатриками.
    По видам 46.301013,60.761277 (2025) и 46.300949,60.761256 (2020, без листвы)."""
    def sw(q, mat, prof, path, col): q.sweep(mat, [(z, r) for r, z in prof], path[::-1], col)      # тяга по дуге: профиль (наружу, вперёд) от лица назад
    g = Frame(k, o, t, Z); WT, YL, GM, BS = '#ebe6dc', '#e6cf9c', '#6f8186', '#8f8578'; D = .36
    def pier(x0, x1):
        m = (x0+x1)/2; h = 2.84; g.box('concrete', x0-.05, x1+.05, -.7, .26, -D-.05, D+.05, BS, back=True); g.box('plasterw', x0, x1, .2, h, -D, D, WT, back=True)
        for q in (Frame(k, g.o, g.t, Z), Frame(k, g.o+g.t*(2*m), -g.t, Z)):                                       # лицо и такая же изнанка
            w = (x1-x0)/2
            q.box('plasterw', m-w-.03, m+w+.03, 1.74, 1.84, D, D+.07, WT); lo = box(m-w+.14, .3, m+w-.14, 1.72); up = box(m-w+.13, 1.94, m+w-.13, 2.56)
            for b in (lo, up): q.face('plasterw', b, D+.004, YL); fr = b.buffer(.09, join_style=2).difference(b); q.prism('plasterw', fr, D, D+.035, WT); q.edges('plasterw', b, D, D+.035, WT, inward=True)
            st = [(m-w+.17+i*.065*(w/.48), 2.56-i*.112) for i in range(6)]; P = [(m-w+.17, 2.56)]                 # ступенчатый клин остриём вниз
            for i in range(1, 6): P += [(st[i][0], st[i-1][1]), (st[i][0], st[i][1])]
            P += [(2*m-x, y) for x, y in P[::-1]]; q.prism('plasterw', Polygon(P).buffer(0), D, D+.05, WT)
            rh = Polygon([(m, .74), (m+.1, .86), (m+.17, 1.0), (m+.1, 1.14), (m, 1.27), (m-.1, 1.14), (m-.17, 1.0), (m-.1, .86)]); q.bevel('plasterw', rh, D, D+.07, .02, WT); q.lathe('plasterw', [(.03, 0), (.002, .02)], m, D+.07, YL, 6, y=1.0)
            for y, r in ((.36, .2), (1.42, .19)): sw(q, 'plasterw', [(-.03, D), (-.03, D+.045), (.03, D+.045), (.03, D)], [(m+r*math.cos(a), y+r*math.sin(a)) for a in np.linspace(math.pi, 0, 11)], WT)
            for i in range(int(2*w/.13)): q.box('plasterw', m-w+.02+i*.13, m-w+.085+i*.13, 2.66, 2.72, D, D+.04, WT)
            q.mould('plasterw', [(D, 2.72), (D+.05, 2.74), (D+.06, 2.8), (D+.12, 2.86), (D, 2.88)], m-w-.06, m+w+.06, WT)
        w = (x1-x0)/2+.3; r = (x1-x0)/2-.03; a = [(m-w, 2.92), (m-w+.12, 2.92), (m-w+.22, 2.96), (m-r-.02, 3.06)]+[(m+r*math.cos(q), 3.06+.4*math.sin(q)) for q in np.linspace(math.pi*.92, math.pi*.08, 13)]+[(m+r+.02, 3.06), (m+w-.22, 2.96), (m+w-.12, 2.92), (m+w, 2.92)]      # килевидная кровля
        g.slab('plasterw', Polygon([(m-w+.02, 2.84)]+a[1:-1]+[(m+w-.02, 2.84)]).buffer(0), -D, D+.02, '#8d7560'); Frame(k, g.o+g.t*(2*m), -g.t, Z).face('plasterw', Polygon([(m-w+.02, 2.84)]+a[1:-1]+[(m+w-.02, 2.84)]).buffer(0), D, '#8d7560')
        sw(g, 'metal', [(-.02, D+.16), (.06, D+.16), (.06, -D-.16), (-.02, -D-.16)], a, GM); sw(g, 'metal', [(-.045, D+.12), (-.045, D+.18), (.05, D+.18), (.05, D+.12)], a, '#5d7278')
    def wicket(x0, x1):                                                                          # арка между столбами, над ней решётка
        m = (x0+x1)/2; r = (x1-x0)/2; hole = [(m+r*math.cos(a), 1.72+min(r, .46)/r*r*math.sin(a)) for a in np.linspace(math.pi, 0, 15)]; ou = [(m+(r+.16)*math.cos(a), 1.72+(min(r, .46)+.17)*math.sin(a)) for a in np.linspace(0, math.pi, 15)]
        a = Polygon(hole+ou).buffer(0); g.prism('plasterw', a.intersection(box(x0-.01, 0, x1+.01, 4)), -D, D, WT); sw(g, 'plasterw', [(-.02, D), (-.02, D+.07), (.05, D+.07), (.05, D)], [(m+(r+.08)*math.cos(q), 1.72+(min(r, .46)+.09)*math.sin(q)) for q in np.linspace(math.pi, 0, 15)], YL)
        for i in range(5): x = x0+(i+.5)*(x1-x0)/5; g.tube('iron', [(x, 2.3, 0), (x, 2.8, 0)], .01, '#6f7a78', 5)
        for y in (2.42, 2.56, 2.7): g.tube('iron', [(x0, y, 0), (x1, y, 0)], .01, '#6f7a78', 5)
    def post(x0, x1, h=1.86, d=.24):
        g.box('concrete', x0-.04, x1+.04, -.7, .24, -d-.04, d+.04, BS, back=True); g.box('plasterw', x0, x1, .2, h, -d, d, WT, back=True); g.box('plasterw', x0-.05, x1+.05, h-.32, h-.26, -d-.05, d+.05, WT, back=True); g.box('plasterw', x0-.07, x1+.07, h-.1, h, -d-.07, d+.07, WT, back=True)
        b = box(x0+.12, .5, x1-.12, h-.42); g.face('plasterw', b, d+.004, YL); g.edges('plasterw', b, d, d+.012, '#cfc6b2', inward=True); a = (x0+x1)/2; e = (x1-x0)/2+.17; q = d+.17; C = [(a-e, h, q), (a+e, h, q), (a+e, h, -q), (a-e, h, -q)]
        for i in range(4): p, n = C[i], C[(i+1) % 4]; s_ = (a, h+.24, 0); L = np.array([p, n, s_]); nn = np.cross(L[1]-L[0], L[2]-L[0]); nn = nn/np.linalg.norm(nn); g.raw('metal', L, [nn]*3, [[0, 1, 2]], GM)
        g.box('metal', a-e, a+e, h-.03, h+.005, -q, q, GM, back=True)
    def fence(x0, x1):
        g.box('brickp', x0, x1, -.7, .4, -.2, .2, '#a08a7c', back=True, step=1.5); g.box('plasterw', x0, x1, .28, .42, -.22, .22, WT, back=True, step=1.5); g.quad('metal', (x0, .42, .28), (x1, .42, .28), (x1, .5, 0), (x0, .5, 0), GM); g.quad('metal', (x1, .42, -.28), (x0, .42, -.28), (x0, .5, 0), (x1, .5, 0), GM); lattice(g, x0, x1, .5, 1.72)
    post(0, .42); fence(.42, 1.5); post(1.5, 1.78, 1.8); pier(1.78, 2.74); wicket(2.74, 3.64); pier(3.64, 4.6)
    pier(7.55, 8.51); wicket(8.51, 9.41); pier(9.41, 10.37); post(10.37, 10.65, 1.8); fence(10.65, 12.2); post(12.2, 12.75); fence(12.75, 15.0); post(15.0, 15.5)
    h = Frame(k, (g.o+g.t*7.42+g.n*.1)[:2], g.t*math.cos(1.0)-g.n*math.sin(1.0), Z); L = 1.45                 # створка, распахнута во двор
    h.box('iron', 0, L, .16, .7, -.012, .012, '#b9cbc2', back=True); lattice(h, 0, L, .72, 1.95, '#c3d3ca'); [h.box('iron', x, x+.05, .12, 2.1, -.025, .025, '#b9cbc2', back=True) for x in (0, L-.05)]; h.box('iron', 0, L, 2.05, 2.1, -.025, .025, '#b9cbc2', back=True); [h.box('iron', 0, L, y, y+.05, -.025, .025, '#b9cbc2', back=True) for y in (.14, .7)]
    h2 = Frame(k, (g.o+g.t*4.72+g.n*.1)[:2], g.t*math.cos(1.75)-g.n*math.sin(1.75), Z); h2.box('iron', 0, L, .16, .7, -.012, .012, '#b9cbc2', back=True); lattice(h2, 0, L, .72, 1.95, '#c3d3ca'); [h2.box('iron', x, x+.05, .12, 2.1, -.025, .025, '#b9cbc2', back=True) for x in (0, L-.05)]


def pvc(g, x, y, w, h, frame='#eceeec', rows=(.3,), low=True, mat='trim', dark=None):
    """Пластиковое окно: фрамуга на всю ширину, под ней две створки."""
    q = box(x-w/2, y, x+w/2, y+h); yt = y+h*(1-rows[0]); window(g, x, y, w, h, 0, 1, rows, frame=frame, depth=.1, sill=None, reveal=frame, wallmat=mat, dark=dark); low and g.box('trim', x-.035, x+.035, y, yt, -.09, -.02, frame); return q


def cased(g, x, y0, y1, wo, c=.15, ears=False, col='#e9eae5', frame='#eceeec'):
    """Окно в плоском дощатом наличнике; y0, y1, wo снаружи наличника."""
    q = pvc(g, x, y0+c, wo-2*c, y1-y0-2*c, frame); g.bevel('trim', box(x-wo/2, y0, x+wo/2, y1).difference(q), 0, .05, .012, col); g.box('trim', x-wo/2-.02, x+wo/2+.02, y0-.02, y0+.05, 0, .08, col)
    if ears: g.box('trim', x-wo/2-.02, x+wo/2+.02, y1, y1+.05, 0, .09, col); [g.prism('trim', Polygon([(e-.07, y1-.35), (e+.07, y1-.35), (e+.07, y1+.08), (e, y1+.2), (e-.07, y1+.08)]), 0, .07, col) for e in (x-wo/2+.05, x+wo/2-.05)]
    return q


def brow2(k, g, l, y, o, h, col='#e4e2da'):
    """Белёный дощатый карниз раструбом: низ у стены на y, верх на выносе o."""
    g.quad('boards', (-.0, y, .03), (l, y, .03), (l+o, y+h, o), (-o, y+h, o), col); g.box('boards', 0, l, y-.1, y, 0, .06, col, step=2); g.box('boards', -o, l+o, y+h, y+h+.08, o-.06, o+.02, '#efeee8', step=2)


def b51(k):
    """Набережная 51: зелёный дощатый дом щипцом к реке, белый карниз раструбом, пять окон с ушками, веранда справа. Решено по 46.294814,60.761337 (азимуты 11, 57) и спутнику."""
    Z = ZB['b51']; f, Q, S = wall_frame(k, (-475.53, 131.54), 121.22, Z); L, D = 11.53, 10.9; GR, WT = '#2f8765', '#e6e5df'; H = 3.1; cm = L/2
    q = [cased(f, x, .87, 2.66, 1.15, ears=True) for x in (1.9, 3.93, 6.11, 8.01, 10.03)]; f.wall('boards', box(0, .4, L, H), GR, q, step=.7)
    for x0, x1, s in ((0, .72, 1), (4.7, 5.25, 1), (10.95, L, -1)):                                 # лопатки, обшитые ёлочкой
        p = box(x0, .4, x1, H); f.prism('boards', p, 0, .12, GR); [f.prism('boards', shapely.LineString([(x0-1, y-s*1), (x1+1, y+s*(x1-x0+1))]).buffer(.012).intersection(p), .12, .126, '#1f5f47') for y in np.arange(-.6, 4, .16)]
    f.box('boards', -.02, L+.02, -.5, .36, 0, .1, '#b06a58', step=1.5); f.quad('boards', (-.02, .36, .12), (L+.02, .36, .12), (L+.02, .44, 0), (-.02, .44, 0), '#c98672'); f.box('sign', 11.0, 11.5, 1.72, 2.17, .13, .15, '#eceef0'); f.text('sign', '51', 11.25, 1.8, .28, .155, '#a9b0bd', maxw=.34)
    l, r, b = S(0, -D, 'l'), S(L, 0, 'r'), S(L, -D, 'b'); l.wall('boards', box(0, .3, D, H), GR, [cased(l, x, .95, 2.6, 1.05) for x in (3, 7.5)], step=1); l.wall('boards', box(0, -.6, D, .3), '#a8655a', step=2); r.wall('boards', box(0, -.6, D, H), GR, [cased(r, 5.55, 1.0, 2.3, .6)], step=1); r.box('boards', 4.7, 5.0, 0, H, 0, .1, GR); b.wall('boards', box(0, -.6, L, H), GR, step=1.5)
    for g, l_ in ((f, L), (l, D), (r, D)): brow2(k, g, l_, H, .5, .48)
    ap, ze, o = 6.3, 3.62, .58; g = f; w = cased(g, 5.82, 4.18, 5.33, .8, .1); g.wall('boards', Polygon([(.35, 3.7), (L-.35, 3.7), (cm, 6.12)]), GR, [w], step=.7); b.wall('boards', Polygon([(0, H), (L, H), (L, 3.65), (cm, 6.12), (0, 3.65)]), GR, step=1.5)
    slope(k, [Q(-.3, o-.02, 3.68), Q(L+.3, o-.02, 3.68), Q(L-.2, 0, 4.0), Q(.2, 0, 4.0)], '#a39a86', 'prof'); g.box('zinc', -.35, L+.35, 3.62, 3.68, o-.06, o, '#c9c5b8')
    for s in (-1, 1): e = [Q(cm+s*(cm+.55), o, ze), Q(cm, o, ap), Q(cm, -D-.3, ap), Q(cm+s*(cm+.55), -D-.3, ze)]; both(k, e, '#d3dadd', 'prof', '#e4e2da', .07); g.prism('boards', Polygon([(cm+s*(cm+.57), ze+.0), (cm, ap), (cm, ap-.2), (cm+s*(cm+.57), ze-.2)]).buffer(0), o-.04, o+.03, '#efeee8')
    ridge(k, Q(cm, o, ap), Q(cm, -D-.3, ap), '#b9c2c6', .06); h = Frame(k, Q(3.9, -5.0, 0)[:2], f.t, Z); h.box('brickw', -.33, .33, 4.6, 6.6, -.33, .33, '#d9d4c8', back=True)
    g = S(L+1.55, -5.4, 'r'); g.wall('boards', box(0, -.4, 5.5, 2.35), GR, [pvc(g, x, .95, 1.2, 1.05) for x in (1.3, 3.6)], step=1); g = S(L, -5.4, 'f'); g.wall('boards', box(0, -.4, 1.55, 3.0), GR, [cased(g, .85, .85, 2.05, 1.0, .08, col='#c9b48c')], step=.8); S(L+1.55, -D, 'b').wall('boards', box(0, -.4, 1.55, 3.0), GR); both(k, [Q(L-.1, -5.1, 3.2), Q(L+1.95, -5.1, 2.3), Q(L+1.95, -D-.2, 2.3), Q(L-.1, -D-.2, 3.2)], '#7a4a42', 'prof')
    # забор с калиткой до гаража соседнего дома
    p, e = Q(L+.02, .3, 0)[:2], np.array(ZG); l_ = float(np.hypot(*(e-p))); g = Frame(k, p, e-p, Z); PG = '#2c6e54'
    for x0, x1 in ((0, .85), (1.0, 1.95), (2.08, l_)): g.box('prof', x0, x1, .08, 1.75, -.02, .02, PG, back=True, step=1)
    for x in (.92, 2.02, l_-.05): g.box('iron', x-.04, x+.04, -.5, 1.85, -.05, .05, '#a9a59a', back=True)
    g.box('iron', .88, 2.06, 1.76, 1.82, -.03, .03, '#a9a59a', back=True); g.box('pavers', .95, 2.0, -.1, .02, 0, 1.6, '#c9a59a')


ZG = (-461.23, 123.59)                                                                            # левый передний угол гаража дома 52


def b52(k):
    """Набережная 52: зелёный дом на шесть окон с белыми столбами, мезонин с тройным окном под фронтоном, шифер; слева гараж под бордовым профлистом и синяя калитка.
    Решено по 46.294814,60.761337 и 46.295071,60.761267 (азимуты 57, 87, 43) и спутнику."""
    Z = ZB['b52']; f, Q, S = wall_frame(k, (-455.24, 120.23), 119.29, Z); L, D, H = 13.06, 9.2, 3.45; GR, WT, SL = '#26805c', '#e8e7e2', '#a99c82'
    q = [cased(f, x, 1.12, 3.0, 1.08, .13) for x in (1.37, 2.89, 5.53, 7.35, 9.86, 11.56)]; f.wall('boards', box(0, .3, L, H), GR, q, step=.7); f.wall('boards', box(0, -.6, L, .3), '#7a4a3e', z=.03, step=1.5)
    for x0, x1 in ((0, .36), (3.98, 4.38), (8.45, 8.83), (12.66, L)): f.box('boards', x0, x1, .15, H-.1, 0, .14, WT, step=1.5); f.box('boards', x0-.04, x1+.04, H-.35, H-.2, 0, .18, WT)
    f.box('sign', 12.2, 12.55, 1.95, 2.3, .02, .04, '#eef0f2'); f.text('sign', '52', 12.375, 2.02, .2, .045, '#3f5f92', maxw=.27); l, r, b = S(0, -D, 'l'), S(L, 0, 'r'), S(L, -D, 'b')
    l.wall('boards', box(0, -.6, D, H), GR, [cased(l, 3.2, 1.1, 2.9, 1.0)], step=1); l.box('boards', D-.36, D, -.4, H-.1, 0, .12, WT); r.wall('boards', box(0, -.6, D, H), GR, [cased(r, x, 1.1, 2.9, 1.0) for x in (2.2, 5.0)], step=1); r.box('boards', 0, .36, -.4, H-.1, 0, .12, WT); b.wall('boards', box(0, -.6, L, H), GR, step=1.5)
    ze, o, sl = 3.76, .62, .45; m0, m1, dm = 3.75, 8.65, -.5; cm = (m0+m1)/2
    for g, l_ in ((f, L), (l, D), (r, D)): g.box('boards', -.02, l_+.02, H-.12, H+.1, 0, .06, WT, step=2); g.box('boards', -o, l_+o, H+.08, H+.12, 0, o, '#d9d6cc', step=2); g.box('boards', -o, l_+o, H+.1, ze-.02, o-.05, o, WT, step=2)
    zl, zr = ze+sl*(m0+o), ze+sl*(L+o-m1); hl, hr = Q(m0, o-(m0+o), zl), Q(m1, o-(L+o-m1), zr); FL, FR = Q(-o, o, ze), Q(L+o, o, ze)
    both(k, [FL, FR, hr, hl], SL, 'prof'); both(k, [FL, hl, Q(m0, -D-.4, zl), Q(-o, -D-.4, ze)], SL, 'prof'); both(k, [FR, Q(L+o, -D-.4, ze), Q(m1, -D-.4, zr), hr], '#b3a78e', 'prof'); ridge(k, FL, hl, '#7a7064', .06); ridge(k, FR, hr, '#7a7064', .06)
    b.wall('boards', Polygon([(0, H), (L, H), (L, ze), (L-m0, zl), (L-m1, zr), (0, ze)]), GR, step=1.5)
    # мезонин
    he = 6.05; g = f.sub(dz=dm); w = box(cm-.92, 4.5, cm+.92, 5.98); q = box(cm-.78, 4.63, cm+.78, 5.86); window(g, cm, 4.63, 1.56, 1.23, 0, 3, (.34,), frame=WT, depth=.1, sill=None, reveal=WT, wallmat='trim', colw=(.42, .74, .42)); g.bevel('trim', w.difference(q), 0, .05, .012, WT); g.wall('boards', box(m0, 3.9, m1, he), GR, [q], step=.7)
    for s_, u in (('l', m0), ('r', m1)): h = S(u, -D-.0, 'l') if s_ == 'l' else S(u, dm, 'r'); h.wall('boards', box(0, 3.9, D+dm, he), GR, step=1.2); brow2(k, h, D+dm, he, .5, .2)
    brow2(k, S(m0, dm, 'f'), m1-m0, he, .5, .2); ap, hw, zz = 7.95, (m1-m0)/2, he+.22; slope(k, [Q(m0-.3, dm+.5, zz), Q(m1+.3, dm+.5, zz), Q(m1, dm, zz+.3), Q(m0, dm, zz+.3)], '#a08f74', 'prof'); g.wall('boards', Polygon([(m0+.3, zz), (m1-.3, zz), (cm, ap-.2)]), GR, step=.7); S(m1, -D, 'b').wall('boards', Polygon([(0, 3.9), (m1-m0, 3.9), (m1-m0, zz), (hw, ap-.1), (0, zz)]), GR, step=1.5)
    for s in (-1, 1): e = [Q(cm+s*(hw+.55), dm+.55, zz), Q(cm, dm+.55, ap), Q(cm, -D-.5, ap), Q(cm+s*(hw+.55), -D-.5, zz)]; both(k, e, SL if s < 0 else '#b3a78e', 'prof', '#e4e2da', .06); g.prism('boards', Polygon([(cm+s*(hw+.57), zz), (cm, ap), (cm, ap-.2), (cm+s*(hw+.57), zz-.2)]).buffer(0), .51, .58, WT)
    ridge(k, Q(cm, dm+.55, ap), Q(cm, -D-.5, ap), '#7a7064', .07)
    for u, d, y0, y1 in ((2.7, -6.2, 4.4, 6.9), (10.4, -6.3, 4.4, 6.0)): h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.box('brickr', -.28, .28, y0, y1, -.28, .28, '#f0b89c', back=True); h.box('brickr', -.34, .34, y1-.35, y1-.15, -.34, .34, '#f0b89c', back=True)
    g = S(1.4, -D-3.2, 'l'); g.wall('boards', box(0, -.5, 3.2, 2.7), '#8a7f6e', step=1); S(11.6, -D-3.2, 'b').wall('boards', box(0, -.5, 10.2, 2.4), '#8a7f6e', step=1.5); S(11.6, -D, 'r').wall('boards', box(0, -.5, 3.2, 2.7), '#8a7f6e', step=1); both(k, [Q(1.2, -D, 3.3), Q(11.9, -D, 3.3), Q(11.9, -D-3.5, 2.4), Q(1.2, -D-3.5, 2.4)], '#a59e92', 'prof')
    # тарелка, газовая труба, водосток
    f.tube('iron', [(.62, 3.2, 0), (.62, 3.2, .4), (.8, 3.25, .5)], .02, '#8d9296', 6); f.tube('trim', [(.1, 3.32, .2), (.42, 3.32, .2), (.42, .1, .2)], .028, '#d8b23c', 6); h = Frame(k, Q(.8, .55, 0)[:2], f.t*.94-f.n*.34, Z); h.prism('trim', ellipse(0, 3.2, .36, .42), 0, .03, '#e6e8e8'); h.lathe('iron', [(.03, 0), (.03, .1)], 0, .3, '#777777', 6, y=3.0)
    f.tube('zinc', [(L+.5, ze-.05, .55), (L+.45, ze-.35, .5), (L+.12, 2.9, .22), (L+.12, .4, .22)], .055, '#a9a398', 7)
    # гараж: стена к улице трапецией, чёрные ворота, скат к дому 51
    GP, MR = '#235f48', '#6e3f3c'; x0, x1, h0, h1 = -6.9, -1.5, 2.0, 3.95; dr = box(-4.6, .0, -1.9, 2.62); f.wall('prof', Polygon([(x0, -.4), (x1, -.4), (x1, h1), (x0, h0)]), GP, [dr], step=.9); f.prism('metal', dr, -.03, .03, '#33312f'); f.box('iron', -3.27, -3.23, 0, 2.62, .03, .045, '#1f1e1d')
    ab = lambda d0, d1: (S(x0, d1, 'l').wall('prof', box(0, -.4, d0-d1, h0), GP, step=1.5), S(x1, d0, 'r').wall('prof', box(0, -.4, d0-d1, h1), GP, step=1.5)); ab(0, -9.6); ab(-9.6, -16.2); S(x1, -16.2, 'b').wall('prof', Polygon([(0, -.4), (x1-x0, -.4), (x1-x0, h0), (0, h1)]), GP, step=1.5)
    yy = lambda u, dz=0: h0+.08+(h1-h0)*(u-x0)/(x1-x0)+dz
    for d0, d1, dz in ((.35, -9.6, 0), (-9.6, -16.4, .1)): e = [Q(x0-.55, d0, yy(x0-.55, dz)), Q(x1+.25, d0, yy(x1+.25, dz)), Q(x1+.25, d1, yy(x1+.25, dz)), Q(x0-.55, d1, yy(x0-.55, dz))]; both(k, e, MR, 'prof', '#8a7a66', .06); f.sub(dz=d0).prism('boards', Polygon([(x0-.55, yy(x0-.55, dz)), (x1+.25, yy(x1+.25, dz)), (x1+.25, yy(x1+.25, dz)-.14), (x0-.55, yy(x0-.55, dz)-.14)]), -.03, .01, '#6a4a40')
    h = Frame(k, Q(-4.2, -12.5, 0)[:2], f.t, Z); h.tube('zinc', [(0, 2.8, 0), (0, 5.0, 0)], .1, '#c9ced0', 8); h.lathe('zinc', [(.1, 0), (.15, .02), (.15, .12), (.1, .14)], 0, 0, '#c9ced0', 8, y=4.9)
    for u in (-3.9, -2.6): g = f.sub(dy=0); g.box('metalrust', u-.28, u+.28, -.12, .03, .05, 1.7, '#a86a4e')
    f.box('prof', -1.4, -.12, .05, 1.96, -.03, .01, '#2f62bd', back=True); f.box('sign', -.95, -.6, 1.25, 1.6, .015, .1, '#7fb4e6'); f.box('sign', -1.2, -.95, 1.68, 1.85, .012, .02, '#e8e8e4')
    # забор к больнице: зелёный штакетник, калитка дугой
    p, e = Q(L+.25, -1.0, 0)[:2], Q(18.4, -.55, 0)[:2]; l_ = float(np.hypot(*(e-p))); g = Frame(k, p, e-p, Z); PG = '#2a855f'; [g.box('boardsv', x, x+.13, -.1, 1.5+.04*(i % 2), -.012, .012, PG, back=True) for i, x in enumerate(np.arange(0, l_-.1, .15))]; [g.box('iron', x-.04, x+.04, -.4, 1.62, -.05, .05, '#5f4a40', back=True) for x in (.0, l_)]; g.box('sign', 2.75, 3.4, 1.0, 1.36, .015, .03, '#dd4f32'); g.text('sign', 'ВЫЕЗД', 3.075, 1.21, .09, .034, '#f6efe9', maxw=.3); g.text('sign', 'НЕ ЗАГОРАЖИВАТЬ!', 3.075, 1.07, .085, .034, '#f6efe9', maxw=.58)
    p, e = Q(18.45, -.55, 0)[:2], Q(19.9, -.35, 0)[:2]; g = Frame(k, p, e-p, Z); c_ = Polygon([(0, 0), (1.45, 0), (1.45, 1.45)]+[(.725+.725*math.cos(a), 1.45+.28*math.sin(a)) for a in np.linspace(0, math.pi, 11)]); g.slab('boardsv', c_, -.02, .02, PG); g.box('sign', 1.16, 1.36, 1.05, 1.33, .02, .03, '#e6c22e'); [g.box('sign', 1.19, 1.33, y, y+.025, .03, .033, '#6f6120') for y in (1.1, 1.16, 1.22)]; g.box('iron', .58, .62, .35, 1.0, .02, .035, '#1f6a4c'); Frame(k, e, p-e, Z).face('boardsv', c_, .02, PG)
    lamp(k, (-456.94, 116.43), f.n, Z-.12)


def b53(k):
    """Набережная 53, больница: белый каменный дом в два этажа, низ в руст с клиньями над окнами, середина на четыре окна под фронтоном, карниз с сухариками.
    Решено по 46.295071,60.761267, 46.295327,60.761199, 46.295557,60.761133 и спутнику."""
    Z = ZB['b53']; f, Q, S = wall_frame(k, (-439.23, 110.53), 118.0, Z); L, D = 24.2, 26.0; W = '#e6e8ec'; SH = '#8f959b'; P = 'peel2'; E = 9.42; lo = .14
    def up(g, x):
        q = pvc(g, x, 5.32, .86, 2.2, '#eef0ef', (.32,), mat=P, dark=(1, 2, 1, 5, 1, 2, 0)[int(x*3) % 7]); o = box(x-.6, 6.85, x+.6, 7.72).difference(box(x-.47, 6, x+.47, 7.58)); g.bevel(P, o, 0, .05, .015, W); [g.box(P, x+s*.6-.09, x+s*.6+.09, 6.78, 6.9, 0, .08, W) for s in (-1, 1)]; g.mould(P, [(0, 7.72), (.09, 7.74), (.11, 7.8), (0, 7.83)], x-.68, x+.68, W); g.box('zinc', x-.52, x+.52, 5.24, 5.31, 0, .1, '#b4b9ba')
        g.edges(P, box(x-.56, 8.1, x+.56, 8.36), 0, .05, W); g.prism(P, box(x-.6, 8.08, x+.6, 8.38).difference(box(x-.54, 8.13, x+.54, 8.33)), 0, .06, W); g.box(P, x-.54, x+.54, 8.13, 8.33, 0, .008, '#b4b9be'); g.box(P, x-.52, x+.52, 8.26, 8.3, 0, .05, W); [g.prism(P, ellipse(x-.42+i*.14, 8.22, .055, .07, 8), 0, .045, W) for i in range(7)]; return q
    def floor(g, l, U, V, blind=(), z=0., x0=0., c=(0, 0)):                                          # U верхние оси, V нижние
        g = g.sub(dz=z); x1 = x0+l; q = [up(g, x) for x in U]; g.wall(P, box(x0, 4.2, x1, E), W, q, step=.9); w = [pvc(g.sub(dz=lo), x, .8, .84, 1.85, '#eef0ef', (.3,), mat=P, dark=(2, 1, 4, 1, 5, 2, 1)[int(x*3) % 7]) for x in V]; h = g.sub(dz=lo); h.wall(P, box(x0-lo*c[0], -.9, x1+lo*c[1], 4.1), W, w, step=.9)
        g.quad(P, (x0-lo*c[0], 4.1, lo), (x1+lo*c[1], 4.1, lo), (x1, 4.26, 0), (x0, 4.26, 0), W); g.mould(P, [(lo, 3.98), (lo+.05, 4.02), (lo+.05, 4.1), (lo, 4.12)], x0-lo*c[0], x1+lo*c[1], W)
        gaps = sorted([*V, *blind]); ed = [x0]+[v for x in gaps for v in (x-.5, x+.5)]+[x1]
        for a, b in zip(ed[::2], ed[1::2]):                                                       # руст: бороздки между окнами, скошенные у клиньев
            if b-a < .15: continue
            for y in (.78, 1.12, 1.46, 1.8, 2.14, 2.48, 2.8, 3.2): h.box(P, a+.06, b-.06, y-.022, y+.022, 0, .006, SH)
            for e, s in ((a+.06, 1), (b-.06, -1)): h.box(P, e-.02, e+.02, .78, 2.8, 0, .006, SH); h.quad(P, *(((e-.02, 2.8, .006), (e+.02, 2.8, .006), (e+.02+s*.14, 3.2, .006), (e-.02+s*.14, 3.2, .006))), SH)
        for x in V: h.bevel(P, Polygon([(x-.14, 2.72), (x+.14, 2.72), (x+.2, 3.22), (x-.2, 3.22)]), 0, .08, .02, W); [h.box(P, x+s*.31-.018, x+s*.31+.018, 2.75, 3.2, 0, .006, SH) for s in (-1, 1)]; h.box('zinc', x-.5, x+.5, .73, .79, 0, .1, '#b4b9ba')
        for x in blind: h.bevel(P, box(x-.45, .85, x+.45, 2.6), 0, .02, .01, W)
        g.mould(P, [(0, 7.92), (.05, 7.94), (.05, 8.0), (.1, 8.04), (.1, 8.1), (0, 8.12)], x0, x1, W); g.mould(P, [(0, 8.42), (.06, 8.46), (.06, 8.55), (0, 8.56)], x0, x1, W); n = int(l/.36)
        for i in range(n): c_ = x0+(i+.5)*l/n; g.box(P, c_-.09, c_+.09, 8.64, 8.86, 0, .24, W)
        g.mould(P, [(0, 8.56), (.08, 8.6), (.08, 8.86), (.3, 8.9), (.32, 9.02), (.4, 9.1), (.44, 9.28), (.44, 9.36), (0, 9.42)], x0-.0, x1+.0, W)
    a_, b_ = 6.5, 16.6; floor(f, a_, (1.5, 3.45, 5.45), (1.45, 3.45, 5.45), c=(1, 0)); floor(f, b_-a_, (8.4, 10.55, 12.65, 14.8), (8.47, 10.6, 12.77, 14.85), z=.16, x0=a_); floor(f, L-b_, (17.75, 19.95, 22.15), (17.8, 20.0, 22.2), x0=b_, c=(0, 1))
    for x, d_ in ((a_, 'l'), (b_, 'r')): h = S(x, 0 if d_ == 'l' else .16, d_); h.wall(P, box(0, 4.2, .16, E), W); h.wall(P, box(0, -.9, .16+.14*(d_ == 'r'), 4.2), W)
    # фронтон
    g = f.sub(dz=.16); cm, ap = (a_+b_)/2, 11.05; hw = (b_-a_)/2; g.wall(P, Polygon([(a_, E-.05), (b_, E-.05), (cm, ap-.12)]), W, step=1); g.bevel(P, Polygon([(cm-2.9, 9.62), (cm+2.9, 9.62), (cm, 10.55)]).difference(Polygon([(cm-2.35, 9.7), (cm+2.35, 9.7), (cm, 10.44)])), 0, .04, .01, W)
    for s in (-1, 1):
        g.prism(P, Polygon([(cm+s*(hw+.4), E-.06), (cm+s*(hw+.4), E+.06), (cm, ap+.02), (cm, ap-.24)]).buffer(0), .0, .42, W); n = 13; [g.box(P, cm+s*hw*i/n-.08, cm+s*hw*i/n+.08, E+(ap-E)*(1-i/n)-.42, E+(ap-E)*(1-i/n)-.22, 0, .22, W) for i in range(1, n-1)]; both(k, [Q(cm+s*(hw+.45), .62, E+.02), Q(cm, .62, ap+.05), Q(cm, -5.2, ap+.05), Q(cm+s*(hw+.45), 0, E+.02)], '#a9bac8', 'seam')
    l = S(0, -D, 'l'); U = [D-x for x in (1.22, 2.95, 4.68, 6.41, 8.15, 9.9, 13.4, 15.25, 17.1, 18.95, 20.8, 22.65, 24.5)]; floor(l, D, U, U[4:], U[:4], c=(0, 1)); r = S(L, 0, 'r'); U = [1.5+1.9*i for i in range(13)]; floor(r, D, U, U, c=(1, 0)); b = S(L, -D, 'b'); floor(b, L, [1.6+2.1*i for i in range(11)], [1.6+2.1*i for i in range(11)])
    o, al, ze = .5, .27, 9.44; c0, c1, c2, c3 = Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze); hf = L/2+o; R = ze+al*hf; p, q = Q(L/2, o-hf, R), Q(L/2, -D-o+hf, R); RF = '#a4b6c4'
    for t_ in ([c0, c1, p], [c1, c2, q, p], [c2, c3, q], [c3, c0, p, q]): both(k, t_, RF, 'seam', '#d9d9d2')
    for g, l_ in ((f, L), (l, D), (r, D), (b, L)): g.box('zinc', -o, l_+o, ze-.06, ze+.04, o-.04, o+.05, '#8f9ba2', step=3)
    for u, d, s in ((17.8, -3.2, 'f'), (3.9, -13, 'l'), (20.4, -12.6, 'r')): y = ze+al*(u+o if s == 'l' else L+o-u if s == 'r' else o-d); h = S(u, d, s); a = arch(0, y-.1, .8, .75, .38, 12); h.prism('dark', a, -.2, -.1, '#3a3f42'); h.edges('metal', a, -1.8, .1, RF)
    for g, x in ((f, .06), (f, a_-.08), (f, b_+.1), (f, L-.06), (l, D-11.8)): pipe(g, x, .1, 9.2, '#9ba2a5', .07, .3, zt=.55)
    f.box('sign', 19.0, 19.4, 2.3, 2.62, lo+.01, lo+.03, '#e9ebee'); f.text('sign', '53', 19.2, 2.37, .18, lo+.035, '#7a8698', maxw=.3)
    lamp(k, (-426.9, 99.97), f.n, Z-.1)


def b54(k):
    """Набережная 54 (Красноармейская 1), дом Попова: белый двухэтажный в косом плане, окна с лучковым верхом в коричневых рамах, ступенчатые сандрики, рустованная середина низа.
    Решено по 46.295792,60.761064, 46.296042,60.760991, 46.296323,60.760985 и спутнику."""
    Z = ZB['b54']; A = np.array((-411.9, 95.86)); f, Q, S = wall_frame(k, A, 117.74, Z); L, E, P = 28.1, 9.5, 'peel2'; W, CR, BR, SH = '#e6e7ea', '#e3d8ca', '#7a4a3a', '#cfd0cc'; a = math.radians(50.5); sd = np.array([math.sin(a), math.cos(a)]); D = 13.0
    B = A+f.t*L; G, H_ = B+sd*D, A+sd*D; r, b, l = Frame(k, B, sd, Z), Frame(k, G, -f.t, Z), Frame(k, H_, -sd, Z)
    def bw(g, x, y, h, w=1.02): q = window(g, x, y, w, h, .13, 2, (.33, .84), frame=BR, depth=.14, sill=None, reveal=W, wallmat=P, dark=(1, 2, 1, 5, 1, 2)[int(x*3) % 6] if y > 4 else None); g.sweep('trim', [(-.1, 0), (-.02, 0), (-.02, .07), (-.1, .07)][::-1], arc_path(x, y, w-.14, h-.07, .11, 12), BR) if False else None; return q
    def axis(g, x, blind=False, low=True, rust=False):
        q = []
        for y, h in ((5.47, 2.13), (1.38, 1.85)):
            w = arch(x, y, 1.02, h, .13, 12); fr = box(x-.72, y-.18, x+.72, y+h+.25)
            if blind: g.edges(P, w, -.1, 0, W, inward=True); g.face(P, w, -.1, W); q.append(w)
            else: q.append(bw(g, x, y, h))
            (y > 5 or not rust) and [g.box(P, *e, 0, .035, W) for e in ((x-.75, x-.69, y-.2, y+h+.25), (x+.69, x+.75, y-.2, y+h+.25), (x-.75, x+.75, y-.2, y-.14))]
        g.prism(P, Polygon([(x-.8, 8.22), (x-.45, 8.22), (x-.45, 8.12), (x+.45, 8.12), (x+.45, 8.22), (x+.8, 8.22), (x+.8, 8.36), (x+.5, 8.36), (x+.5, 8.28), (x-.5, 8.28), (x-.5, 8.36), (x-.8, 8.36)]), 0, .07, W); g.box(P, x-.5, x+.5, 8.86, 8.98, 0, .05, W); g.box(P, x-.45, x+.45, 4.9, 5.12, 0, .06, W); g.bevel(P, box(x-.66, 4.2, x+.66, 4.72), 0, .035, .01, W) if not rust else g.bevel(P, box(x-.62, 4.35, x+.62, 5.1), 0, .035, .01, W); return q
    def side(g, l_, X, blind=(), c=(1, 1), rust=(), up=()):
        q = [w for x in X for w in axis(g, x, x in blind, rust=bool(rust) and rust[0] < x < rust[1])]; g.wall(P, box(0, .72, l_, E), W, q, step=.9); g.wall(P, box(0, -1.2, l_, .72), CR, z=.06, step=1.5); g.box(P, 0, l_, .68, .74, 0, .07, CR, step=3)
        g.mould(P, [(0, 8.5), (.06, 8.54), (.06, 8.62), (.12, 8.66), (.12, 8.74), (0, 8.76)], 0, l_, W); g.mould(P, [(0, 9.1), (.1, 9.14), (.12, 9.26), (.24, 9.34), (.26, 9.46), (0, 9.5)], 0, l_, W); g.box('boards', -.45, l_+.45, 9.5, 9.55, 0, .5, '#dcdad0', step=2); g.box('zinc', -.5, l_+.5, 9.52, 9.64, .47, .56, '#8f9aa0', step=2.5)
        for i, (x0, x1) in enumerate(((.0, .95), (l_-1.5, l_))): c[i] and [g.prism(P, box(x0, .74, x1, 9.1), 0, .1, W), g.mould(P, [(.1, 8.5), (.18, 8.56), (.2, 8.72), (.1, 8.76)], x0-.03, x1+.03, W)]
    X = (2.17, 4.25, 6.55, 8.85, 11.2, 13.7, 16.2, 18.6, 21.0, 23.3, 25.55); R_ = (9.95, 17.5); side(f, L, X, (2.17,), rust=R_); side(r, D, (2.35, 4.6, 6.8, 8.95, 11.2), (6.8,)); side(b, L, (3, 6, 9, 24), c=(0, 0)); side(l, D, (2.5, 5.5, 8.5), c=(0, 1))
    f.mould(P, [(0, 3.85), (.05, 3.9), (.05, 4.0), (.12, 4.06), (.14, 4.16), (0, 4.2)], *R_, W); [f.box(P, x-.5, x+.5, 3.7, 3.78, 0, .05, W) for x in (11.2, 13.7, 16.2)]
    for x0, x1 in ((R_[0], 10.6), (11.8, 13.1), (14.3, 15.6), (16.8, R_[1])): [f.box(P, x0+.05, x1-.05, y, y+.2, 0, .05, W) for y in np.arange(.95, 3.5, .27)]
    f.box('sign', 27.0, 27.6, 2.62, 3.05, .11, .13, '#eceef0'); f.text('sign', 'Дом Попова', 27.3, 2.78, .09, .135, '#6a6f78', maxw=.5); r.box('sign', .35, .85, 2.6, 3.25, .11, .13, '#e6eaee'); r.text('sign', '1', .6, 2.7, .42, .135, '#3a5f9a'); r.box('sign', .3, .9, 2.4, 2.53, .11, .13, '#dfe6ec'); r.text('sign', 'ул. Красноармейская', .6, 2.44, .06, .135, '#3a5f9a', maxw=.55)
    g = f; g.box(P, -.75, .05, -1.0, 2.2, -.5, .12, W, back=True); g.quad('metal', (-.8, 2.2, .18), (.05, 2.2, .18), (.05, 2.4, -.1), (-.8, 2.4, -.1), '#b9bdbd')
    for g, x in ((f, .06), (f, 9.9), (f, 17.55), (f, L-.05), (r, 6.0)): pipe(g, x, 4.0 if g is f and x > 1 and x < 20 else 3.6, 9.45, '#969da0', .07, .18, zt=.5)
    # крыша: вальма по косому плану, труба, круглые слуховые окна
    o = .52; ze = 9.6; qd = shapely.Polygon([A, B, G, H_]).buffer(o, join_style=2).exterior.coords[:4]; qd = [np.array(min(qd, key=lambda v: np.hypot(*(np.array(v)-p)))) for p in (A, B, G, H_)]; V = lambda p, y: np.array([p[0], p[1], Z+y]); R = ze+.4*6.6; m0, m1 = (qd[0]+qd[3])/2+f.t*4.4, (qd[1]+qd[2])/2-f.t*5.6; RF = '#a9b7c0'
    for p in ([V(qd[0], ze), V(qd[1], ze), V(m1, R), V(m0, R)], [V(qd[1], ze), V(qd[2], ze), V(m1, R)], [V(qd[2], ze), V(qd[3], ze), V(m0, R), V(m1, R)], [V(qd[3], ze), V(qd[0], ze), V(m0, R)]): both(k, p, RF, 'seam')
    for u, d in ((8.4, -2.6), (20.4, -2.4)): y = ze+.4*(o-d); h = S(u, d+.6, 'f'); c_ = arch(0, y-.3, .85, .8, .42, 12); h.prism('dark', c_, -.25, -.15, '#6a5a4a'); h.edges('metal', c_, -2.2, .1, RF); h.face('metal', c_.difference(c_.buffer(-.08)), .1, '#b9c4ca')
    for u in (11.6, 22.8, 27.0): h = Frame(k, Q(u, -6.7, 0)[:2], f.t, Z); h.box('brickr', -.3, .3, 11.2, 12.9, -.3, .3, '#d8a08a', back=True)
    # задняя часть пониже и деревянная галерея с крыльцом к Красноармейской
    g0 = [H_+f.t*3.5, H_+f.t*3.5+sd*8.2, H_+f.t*20.5+sd*8.2, H_+f.t*20.5]; cc = '#e9e6dc'
    for p, q in ((g0[1], g0[0]), (g0[2], g0[1]), (g0[3], g0[2])): h = Frame(k, p, q-p, Z); n_ = float(np.hypot(*(q-p))); h.wall(P, box(0, -1, n_, 8.0), cc, [bw(h, x, y, 1.6, .95) for x in np.arange(1.8, n_-1, 2.9) for y in (1.4, 5.3)], step=1.5)
    slope(k, [V(g0[0]-f.t*.4, 9.2), V(g0[3]+f.t*.4, 9.2), V(g0[2]+f.t*.4+sd*.4, 8.0), V(g0[1]-f.t*.4+sd*.4, 8.0)], '#97a7b2', 'seam')
    p0, p1 = G+sd*.02-f.t*.6, G+sd*4.0-f.t*.6; h = Frame(k, p0, p1-p0, Z); w = [window(h, x, 4.6, .75, 1.35, 0, 2, (.3, .65), frame='#eef0ec', depth=.06, sill=None, reveal='#e6e6e0', wallmat='trim') for x in (.6, 1.5, 2.4, 3.3)]; h.wall('boards', box(0, 3.3, 4.0, 6.3), '#dcdcd6', w, step=1); h.wall('boardsv', box(0, -.6, 4.0, 3.3), '#8f8a7e', step=1)
    g = Frame(k, p1, -f.t, Z); g.wall('boards', box(0, -.6, 4.5, 6.3), '#cfcdc4', step=1.2); slope(k, [V(p0+f.t*.4, 6.35), V(p1+f.t*.4+sd*.3, 6.35), V(p1-f.t*4.6+sd*.3, 7.4), V(p0-f.t*4.6, 7.4)], '#97a7b2', 'seam')
    h = Frame(k, p0+f.t*.02, p1-p0, Z); h.box('boards', .3, 3.6, -.6, .5, 0, 1.7, '#8a4a36', back=True); [h.box('boards', 3.6+.3*i, 3.9+.3*i, -.6, .35-.16*i, .1, 1.6, '#9a5a44', back=True) for i in range(3)]
    for x in np.arange(.35, 3.6, .3): h.box('trim', x-.03, x+.03, .5, 1.45, 1.6, 1.66, '#e9e9e4', back=True)
    h.box('trim', .3, 3.65, 1.42, 1.5, 1.58, 1.68, '#e9e9e4', back=True); [h.box('trim', x-.05, x+.05, .5, 2.9, 1.56, 1.66, '#e2e2dc', back=True) for x in (.35, 3.55)]; h.quad('metal', (.1, 2.9, 1.9), (3.8, 2.9, 1.9), (3.8, 3.5, 0), (.1, 3.5, 0), '#7f8a92')
    lamp(k, (-395.68, 82.88), f.n, Z-.1); h = Frame(k, Q(-2.0, .7, 0)[:2], f.t*.8-f.n*.6, Z); h.tube('zinc', [(0, -.4, 0), (0, 2.9, 0)], .03, '#9a9d9e', 7); h.box('zinc', -.34, .34, 1.98, 2.02, .02, .03, '#9a9d9e')      # знак у проезда
    h.prism('sign', ellipse(0, 2.62, .33, .33), .03, .05, '#b8402f'); h.face('sign', ellipse(0, 2.62, .24, .24), .052, '#e9e9e6'); h.prism('sign', box(-.33, 1.95, .33, 2.25), .03, .05, '#e6e6e2')


def b3a(k):
    """Октябрьский переулок 3А, во дворе за воротами дома 3: белый каменный низ, тёмно-бурый дощатый верх с белыми окнами, вальма из светлого железа.
    Торец к воротам по зимнему виду 46.300949,60.761256 (2020, летом закрыт берёзами), крыша по спутнику; остальные стороны с улиц не видны, окна там по образцу торца."""
    Z = ZB['b3a']; A = np.array((-150.54, 134.96)); f, Q, S = wall_frame(k, A, math.degrees(math.atan2(9.37, 8.12)), Z); L, D, E = 12.4, 17.0, 7.75; DK, WH, RF, P = '#5b3c33', '#e4e2dc', '#c3cdd3', 'peel2'
    def face(g, l, U, low=None):
        w = [window(g, x, 1.5, .95, 1.5, 0, 2, (.32,), frame='#6b5a4c', depth=.16, sill='#b9b2a4', reveal='#d9cdb6', wallmat=P, dark=1) for x in (U if low is None else low)]; g.wall(P, box(0, .4, l, 4.25), WH, w, step=.9); g.wall('concrete', box(0, -.9, l, .4), '#6f665e', z=.05, step=2)
        for q in w: g.prism(P, q.buffer(.13, join_style=2).difference(q), 0, .035, '#dfd0b4')
        h = g.sub(dz=.06); u = [pvc(h, x, 5.2, 1.0, 1.75, '#e9ebea', (.3,), dark=(1, 2, 1)[i % 3]) for i, x in enumerate(U)]; h.wall('boards', box(-.06, 4.3, l+.06, E), DK, u, step=.8); h.quad('boards', (-.06, 4.16, .1), (l+.06, 4.16, .1), (l+.06, 4.34, 0), (-.06, 4.34, 0), '#4a312a')
        for q in u: h.prism('trim', q.buffer(.09, join_style=2).difference(q), 0, .04, '#e9ebea')
        for x in (.06, l-.06): h.box('boards', x-.1, x+.1, 4.3, E, 0, .04, '#50352d')
        g.box('boards', -.5, l+.5, E, E+.05, 0, .5, '#6a5347', step=2.5); g.box('zinc', -.52, l+.52, E+.02, E+.12, .47, .53, '#98a2a8', step=3)
    face(f, L, (1.75, 4.0, 6.25, 8.5, 10.7)); face(S(0, -D, 'l'), D, (1.8, 4.5, 7.2, 9.9, 12.6, 15.2)); face(S(L, 0, 'r'), D, (1.8, 4.5, 7.2, 9.9, 12.6, 15.2)); face(S(L, -D, 'b'), L, (1.7, 4.0, 6.25, 8.5, 10.7))
    o, al, ze = .52, .42, E+.08; hf = L/2+o; R = ze+al*hf; c = [Q(-o, o, ze), Q(L+o, o, ze), Q(L+o, -D-o, ze), Q(-o, -D-o, ze)]; p, q = Q(L/2, o-hf, R), Q(L/2, -D-o+hf, R)
    for t_ in ([c[0], c[1], p], [c[1], c[2], q, p], [c[2], c[3], q], [c[3], c[0], p, q]): both(k, t_, RF, 'seam', '#6a5347')
    for a, b in ((p, q), (c[0], p), (c[1], p), (c[2], q), (c[3], q)): ridge(k, a, b, '#aab6bd', .05)
    for u, d, s in ((L/2+.3, -2.2, 'f'), (2.6, -8.5, 'l')):                                              # треугольные слуховые окна
        y = ze+al*(o-d if s == 'f' else u+o); h = S(u, d, s); h.prism('boards', Polygon([(-.55, y-.05), (.55, y-.05), (0, y+.65)]), -.04, 0, '#6a5347'); [h.quad('metal', *(v if e > 0 else v[::-1]), RF) for e in (-1, 1) for v in [((e*.68, y-.08, .15), (e*.68*.0, y+.75, .15), (0, y+.75, -1.7), (e*.68, y-.08, -.05))]]
    for u, d in ((4.4, -7.0), (8.2, -11.5)): h = Frame(k, Q(u, d, 0)[:2], f.t, Z); h.box('brickr', -.35, .35, 9.0, 11.6, -.35, .35, '#c98f78', back=True)


def b71a(k):
    """Советский 71А, в глубине квартала: буро-красный кирпичный низ, тёмный дощатый верх, крутая двускатная крыша из светлого железа, слева на торце двухъярусный остеклённый эркер.
    С улиц не виден. План и крыша по спутнику, торец к юго-востоку и стена к северо-востоку по съёмке с воздуха 29.07.2026 (46.306208,60.759994); две другие стены условные."""
    Z = ZB['b71a']; f, Q, S = wall_frame(k, (-296.55, 247.4), 45.8, Z); L, D, E, H1 = 10.5, 9.4, 5.75, 3.0; BR, DK, WH, RF = '#8a5a50', '#5a5254', '#dcdad4', '#c3cdd4'; cm = L/2; ap = E+.55*(cm+.55)
    l, r, b = S(0, -D, 'l'), S(L, 0, 'r'), S(L, -D, 'b')
    for g, w, lo, up in ((f, L, [(8.2, 1.3, .9, 1.35)], [(8.4, 1.5, 3.95, 1.25)]), (r, D, [(2.6, 1.0, 1.0, 1.3), (6.6, 1.0, 1.0, 1.3)], [(2.6, 1.0, 3.9, 1.3), (6.6, 1.0, 3.9, 1.3)]), (b, L, [(3, 1.0, 1.0, 1.3), (7.5, 1.0, 1.0, 1.3)], [(3, 1.0, 3.9, 1.3), (7.5, 1.0, 3.9, 1.3)]), (l, D, [(3, 1.0, 1.0, 1.3), (6.6, 1.0, 1.0, 1.3)], [(3, 1.0, 3.9, 1.3), (6.6, 1.0, 3.9, 1.3)])):
        g.wall('brickp', box(0, -.8, w, H1), BR, [pvc(g, x, y, a, h, '#d9d6cf', mat='brickp') for x, a, y, h in lo], step=1); g.wall('boards', box(0, H1, w, E+.1), DK, [pvc(g, x, y, a, h, '#e4e4e0', dark=1) for x, a, y, h in up], step=1)
        g.quad('metal', (-.5, H1-.06, .5), (w+.5, H1-.06, .5), (w, H1+.22, 0), (0, H1+.22, 0), '#d3d6d6'); g.box('boards', -.5, w+.5, H1-.14, H1-.05, .44, .5, WH, step=2)
    for g in (f, b): g.wall('boards', Polygon([(0, E), (L, E), (cm, ap-.12)]), DK, step=1)
    for s in (-1, 1): e = [Q(cm+s*(cm+.55), .75, E), Q(cm, .75, ap), Q(cm, -D-.5, ap), Q(cm+s*(cm+.55), -D-.5, E)]; both(k, e, RF, 'prof', WH, .07); [h.prism('boards', Polygon([(cm+s*(cm+.57), E), (cm, ap), (cm, ap-.24), (cm+s*(cm+.57), E-.24)]).buffer(0), z, z+.05, WH) for h, z in ((f, .72),)]
    ridge(k, Q(cm, .75, ap), Q(cm, -D-.5, ap), '#aeb8be', .06)
    # эркер: низ с дверью, над ним два яруса остекления под белыми поясами
    u0, u1, d = 1.6, 6.4, 1.5
    for g, w in ((f.sub(dx=u0, dz=d), u1-u0), (S(u0, 0, 'l'), d), (S(u1, d, 'r'), d)):
        N_ = max(1, int(round(w/.8))); a = w/N_; hs = [box(i*a+.05, y0, (i+1)*a-.05, y1) for i in range(N_) for y0, y1 in ((3.95, 5.05), (6.05, 7.0))]; g.wall('boards', box(0, H1, w, 7.35), DK, hs, step=1)
        for i in range(N_):
            for y0, y1 in ((3.95, 5.05), (6.05, 7.0)): window(g, (i+.5)*a, y0, a-.1, y1-y0, 0, 1, (), frame='#cfcfca', depth=.06, sill=None, reveal='#cfcfca', wallmat='boards', dark=1)
        for y0, y1 in ((H1-.1, H1+.3), (5.35, 5.8), (7.2, 7.45)): g.box('boards', -.12, w+.12, y0, y1, 0, .14, WH, step=2)
        g.wall('brickp', box(0, -.8, w, H1), '#9a6e62', [arch(1.9, 0, 1.0, 2.2, .45, 10)] if w > 3 else [], step=1)
    g = f.sub(dx=u0, dz=d); dr = arch(1.9, 0, 1.0, 2.2, .45, 10); g.edges('brickp', dr, -.15, 0, '#c9b8ac', inward=True); g.face('boardsv', dr, -.12, '#5b2f2b'); g.wall('brickp', box(3.1, .9, 4.2, 2.1), '#9a6e62', z=.0); g.box('concrete', -.3, 3.4, -.5, 0, 0, 1.3, '#a9a39a', back=True)
    k0 = [Q(u0-.3, d+.45, 7.42), Q(u1+.3, d+.45, 7.42), Q(u1+.3, -.2, 7.75), Q(u0-.3, -.2, 7.75)]; both(k, k0, RF, 'prof', WH)
    g = f.sub(dz=.0); g.prism('dark', Polygon([(cm-.9, 7.75), (cm+.9, 7.75), (cm, 8.45)]), 0, .03, '#3a3a3c')
    # пристройка сзади под одним скатом, дощатый навес, сарай под железом
    for g, w, h0, h1 in ((S(14.0, -14.4, 'b'), 14.2, 2.6, 2.6), (S(-.2, -14.4, 'l'), 5.0, 2.6, 3.3), (S(14.0, -D, 'r'), 5.0, 3.3, 2.6), (S(L, -D, 'f'), 3.5, 3.3, 3.3)): g.wall('boardsv', Polygon([(0, -.5), (w, -.5), (w, h1), (0, h0)]), '#7a6c5e', step=1.5)
    both(k, [Q(-.6, -14.9, 2.55), Q(-.6, -D+.0, 3.4), Q(14.5, -D+.0, 3.4), Q(14.5, -14.9, 2.55)][::-1], '#b3bfc8', 'seam')
    both(k, [Q(-5.0, -14.0, 2.3), Q(-5.0, -9.3, 2.3), Q(-1.0, -9.5, 2.6), Q(-1.0, -14.1, 2.6)], '#b9b4a8', 'boardsv')
    for u0_, d0, w, h in ((-7.8, -16.4, 2.2, 6.5),): sh = [Q(u0_-.2, d0+h+.2, 2.5), Q(u0_+w+.2, d0+h+.2, 2.2), Q(u0_+w+.2, d0-.2, 2.2), Q(u0_-.2, d0-.2, 2.5)]; both(k, sh, '#c9d3d8', 'seam'); [S(*a_).wall('boardsv', box(0, -.5, b_, 2.25), '#857767', step=1.5) for a_, b_ in (((u0_, d0+h, 'f'), w), ((u0_+w, d0+h, 'r'), h), ((u0_+w, d0, 'b'), w), ((u0_, d0, 'l'), h))]


def b74(k):
    """Красная 74: длинный двухэтажный дощатый дом торцом к улице, охра с проседью, белые окна в серо-голубых наличниках, широкий щипец с жалюзи, шифер, четыре белёные трубы.
    Решено по 46.299164,60.763340, 46.299366,60.763244 и 46.299557,60.763154 (2025); задний торец и часть окон в глубине по шагу."""
    Z = ZB['b74']; f, Q, S = wall_frame(k, (-217.24, 312.41), 314.51, Z); L, D, E = 11.02, 23.0, 5.32; OC, GR, WT, SL = '#84683d', '#8a8f8e', '#eeeeea', '#aaa69d'; l, r, b = S(0, -D, 'l'), S(L, 0, 'r'), S(L, -D, 'b')
    def win(g, x0, x1, y0, y1, n=2, cs=None, fr=WT, dark=1):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, n, (), frame=fr, depth=.07, sill=None, reveal=fr, wallmat='trim', dark=dark)
        if cs: g.bevel('trim', box(x0-.17, y0-.17, x1+.17, y1+.17).difference(q), 0, .04, .01, cs)
        else: g.prism('trim', box(x0-.05, y0-.05, x1+.05, y1+.05).difference(q), 0, .02, WT)
        return q
    qf = [win(f, a, c, 3.38, 4.78, cs=GR) for a, c in ((1.36, 2.4), (3.62, 4.65), (6.5, 7.52), (8.7, 9.73))]+[win(f, a, c, .42, 1.98, dark=2) for a, c in ((1.24, 2.35), (3.48, 4.6), (6.43, 7.53), (8.6, 9.72))]
    qr = [win(r, 3.92, 4.98, 3.35, 4.75, cs=GR), win(r, 5.84, 6.44, 3.3, 4.85, 1, GR, '#6a5138'), win(r, 7.05, 7.66, 3.3, 4.85, 1, GR, '#6a5138'), win(r, 8.5, 9.5, 3.35, 4.75, cs=GR), win(r, 10.4, 12.5, 3.35, 4.7, 3, GR), win(r, 13.4, 15.4, 3.35, 4.7, 3, GR), win(r, 17.0, 18.0, 3.35, 4.7, cs=GR), win(r, 20.0, 21.0, 3.35, 4.7, cs=GR)]
    qr += [win(r, 3.82, 4.95, .42, 1.92), win(r, 6.98, 7.66, .5, 1.95, 1, None, '#d5d2c8'), win(r, 8.4, 9.3, .45, 1.95), win(r, 10.45, 12.6, .4, 1.95, 4, None, '#d8d5cb'), win(r, 13.3, 15.4, .4, 2.0, 3), win(r, 17.0, 18.0, .42, 1.95), win(r, 20.0, 21.0, .42, 1.95)]
    ql = [win(l, a, c, 3.35, 4.75, cs=GR) for a, c in ((1.6, 2.6), (4.8, 5.8), (8.0, 9.0), (10.8, 11.8), (13.7, 14.7), (16.8, 17.8), (20.9, 21.95))]+[win(l, a, c, .42, 1.95) for a, c in ((1.6, 2.6), (4.8, 5.8), (8.0, 9.0), (10.8, 11.8), (13.7, 14.7))]
    for g, w, q in ((f, L, qf), (r, D, qr), (l, D, ql), (b, L, [win(b, a, a+1.0, y, y+1.4, cs=GR) for a in (1.6, 5.0, 8.4) for y in (.45, 3.35)])):
        g.wall('boards', box(0, .12, w, E), OC, q, step=.7); g.box('boards', 0, w, -.8, .12, -.02, .03, '#6e655a', step=1.5); g.box('boards', -.03, .1, 0, E, 0, .04, '#8b7a60', step=2); g.box('boards', w-.1, w+.03, 0, E, 0, .04, '#8b7a60', step=2)
    r.box('trim', 5.72, 6.38, 1.24, 1.95, 0, .06, WT); r.box('boards', 5.7, 6.42, .2, 1.2, 0, .02, '#6e6a64')
    [r.tube('iron', p_, .02, '#7a6a52', 5) for p_ in ([(1.2, .3, .05), (1.2, 2.55, .05), (3.4, 2.6, .05)], [(1.75, .3, .05), (1.75, 2.05, .05), (6.2, 2.15, .05)], [(2.55, .3, .05), (2.55, 1.85, .05), (7.6, 1.95, .05), (7.6, 2.8, .05)])]; r.box('boards', 6.62, 6.76, .1, 2.6, 0, .1, '#5d574f')
    # щипец с тесовой полкой, жалюзи и окном
    cm, ap, o, ze = L/2, 8.3, .62, E+.05; w = box(5.2, 5.95, 5.9, 7.15); f.wall('boards', Polygon([(0, E), (L, E), (cm, ap-.12)]), '#7c6037', [w], step=.7); window(f, 5.55, 5.95, .7, 1.2, 0, 2, (.5,), frame='#a9702f', depth=.08, sill=None, reveal='#a9702f', wallmat='boards', dark=1)
    for x0, x1 in ((4.5, 5.14), (5.96, 6.66)): f.box('boards', x0, x1, 5.9, 7.2, 0, .03, '#4a3a24'); [f.quad('boards', (x0+.05, y, .1), (x1-.05, y, .1), (x1-.05, y+.1, .035), (x0+.05, y+.1, .035), '#b98a3e') for y in np.arange(5.95, 7.12, .11)]; [f.box('boards', *e, 0, .11, '#a5782f') for e in ((x0, x0+.06, 5.9, 7.2), (x1-.06, x1, 5.9, 7.2), (x0, x1, 5.86, 5.93), (x0, x1, 7.15, 7.22))]
    f.quad('boards', (-o, ze, .62), (L+o, ze, .62), (L+.2, ze+.42, 0), (-.2, ze+.42, 0), '#5f564a'); f.box('boards', -o, L+o, ze-.16, ze, .56, .62, '#5a7288', step=2); f.quad('boards', (L+o, ze-.1, .6), (-o, ze-.1, .6), (-o, ze-.1, 0), (L+o, ze-.1, 0), '#54483a')
    b.wall('boards', Polygon([(0, E), (L, E), (cm, ap-.12)]), '#7c6037', step=1.5)
    for s in (-1, 1): e = [Q(cm+s*(cm+o), .62, ze), Q(cm, .62, ap+.05), Q(cm, -D-.5, ap+.05), Q(cm+s*(cm+o), -D-.5, ze)]; both(k, e, SL, 'slate', '#5a4c3a', .08); [h.prism('boards', Polygon([(cm+s*(cm+o), ze-.02), (cm, ap+.03), (cm, ap-.15), (cm+s*(cm+o), ze-.18)]).buffer(0), .54, .6, '#4d443a') for h in (f,)]; S(0 if s < 0 else L, -D if s < 0 else 0, 'l' if s < 0 else 'r').box('boards', -.5, D+.5, ze-.14, ze-.02, 0, o, '#54483a', step=3)
    ridge(k, Q(cm, .62, ap+.05), Q(cm, -D-.5, ap+.05), '#8a857c', .08); sl = (ap+.05-ze)/(cm+o); y = lambda u: ze+sl*(L+o-u)+.02
    slope(k, [Q(L+o-.05, -2.4, y(L+o-.05)), Q(L+o-.05, -10.0, y(L+o-.05)), Q(L-.9, -10.0, y(L-.9)), Q(L-.9, -2.4, y(L-.9))][::-1], '#ccd2d6', 'prof')
    for d in (-9.4, -12.1, -15.75, -19.85): h = Frame(k, Q(cm+.3, d, 0)[:2], f.t, Z); h.box('brickw', -.36, .36, 7.4, 9.1, -.36, .36, '#cfc9bf', back=True); h.box('brickw', -.44, .44, 8.85, 9.02, -.44, .44, '#c4beb4', back=True); h.box('zinc', -.5, .5, 7.9, 8.15, -.5, .5, '#9fb0c0', back=True)
    f.box('sign', .28, .68, 1.92, 2.32, .02, .04, '#eceff2'); f.text('sign', '74', .48, 2.02, .22, .045, '#3a4f8a', maxw=.33); f.box('sign', .82, 1.04, 1.06, 1.34, .02, .04, '#7a2f28'); f.box('sign', .86, 1.02, 1.78, 1.92, .02, .04, '#e8e8e8')
    # крыльцо под бурым козырьком сбоку, тарелка
    g = S(0, -5.6, 'l'); g.quad('metal', (0, 2.45, 1.5), (3.0, 2.45, 1.5), (3.0, 2.85, 0), (0, 2.85, 0), '#7c4a42'); g.box('metal', 0, 3.0, 2.2, 2.46, 1.47, 1.5, '#7c4a42'); [g.box('iron', x-.04, x+.04, -.5, 2.45, 1.4, 1.48, '#4a4440', back=True) for x in (.05, 2.95)]; g.box('boards', 0, 3, .1, .95, 1.4, 1.45, '#6a5d4c', back=True); g.box('concrete', 0, 3, -.5, .1, 0, 1.5, '#a8a298', back=True); g.box('boardsv', 1.0, 1.95, .1, 2.1, .0, .05, '#4a5468')
    h = Frame(k, Q(-.55, -1.1, 0)[:2], (f.t*.6-f.n*.8), Z); h.prism('trim', ellipse(0, 4.6, .4, .46), 0, .04, '#d5d8d8'); h.tube('iron', [(0, 4.6, 0), (0, 4.2, -.35)], .025, '#777777', 5)


def b72(k):
    """Красная 72: двухэтажный дощатый дом, вылинявшая синяя краска; слева выступ под синим щипцом с тройным окном, справа глухая вальма, стальная крыша, водостоки.
    Решено по 46.298961,60.763437, 46.299164,60.763340 и 46.299366,60.763244 (2025); дом в плане косой, задняя стена по шагу."""
    Z = ZB['b72']; f, Q0, S0 = wall_frame(k, (-243.94, 323.34), 308.8, Z); a_ = math.radians(224.43); sd = np.array([math.sin(a_), math.cos(a_)]); A = np.array((-243.94, 323.34)); t = f.t; Q = lambda u, d, y: np.array([*(A+t*u-sd*d), Z+y]); W1, W2, L, D, E = 5.3, 12.03, 12.03, 20.1, 7.15
    BL, GY, GB, FR, WT = '#7e99ae', '#98a2a8', '#3a7199', '#7d6a5c', '#dfe3e4'; RF = '#7f888e'; P0 = lambda u, d: Q(u, d, 0)[:2]
    def fr(p, q): h = Frame(k, P0(*p), P0(*q)-P0(*p), Z); return h, float(np.hypot(*(P0(*q)-P0(*p))))
    (r2, l2), (l, lD), (r, rD), (b, lb), (st, ls) = fr((W1, -.6), (W2, -.6)), fr((0, -D), (0, 0)), fr((W2, -.6), (W2, -D)), fr((W2, -D), (0, -D)), fr((W1, 0), (W1, -.6))
    def win(g, x0, x1, y0, y1, n=2, fc=FR, cs=None, rows=(.33,)):
        q = window(g, (x0+x1)/2, y0, x1-x0, y1-y0, 0, n, rows, frame=fc, depth=.08, sill=None, reveal=fc, wallmat='trim', dark=1 if fc != WT else None); g.bevel('trim', box(x0-.12, y0-.12, x1+.12, y1+.12).difference(q), 0, .04, .01, cs or fc); return q
    q = [win(f, 1.73, 3.68, 5.02, 6.35, 3, WT, BL, ()), win(f, 1.3, 2.36, 1.22, 3.18), win(f, 2.52, 3.6, 1.22, 3.18)]; f.wall('boards', box(0, 0, W1, E), BL, q, step=.7)
    for c in (2.2, 3.2): f.prism('trim', Polygon([(c-.42, 6.5), (c, 6.78), (c+.42, 6.5), (c+.34, 6.5), (c, 6.7), (c-.34, 6.5)]), 0, .05, '#8a7a5a')
    for g, w, bs in ((f, W1, ((1.2, 3.29), (4.83, 6.49))), (r2, l2, ((1.0, 3.2), (4.2, E)))):                      # зашивка стояком между поясами
        x_ = [(0, 1.18), (3.72, w)] if g is f else [(0, 1.5), (3.0, 3.9), (5.2, w)]
        for i, (y0, y1) in enumerate(bs): [g.box('boardsv', x0, x1, y0, y1, 0, .025, BL) for x0, x1 in (x_ if i == 0 or g is not f else [(0, 1.55), (3.86, w)])]
        for y in {v for e in bs for v in e if v < 7}: g.box('boards', -.02, w+.02, y-.05, y+.05, 0, .05, '#66839b', step=2)
        g.box('boards', -.03, w+.03, -.7, .15, 0, .06, '#6f6a64', step=2)
    q = [win(r2, 1.7, 2.75, 4.88, 6.5, 2, WT, '#9db0bf'), win(r2, 4.16, 5.06, 4.88, 6.5, 2, WT, '#9db0bf'), win(r2, 1.7, 2.7, 1.22, 3.05), win(r2, 4.1, 5.08, 1.22, 3.05)]; r2.wall('boards', box(0, 0, l2, E), BL, q, step=.7); st.wall('boards', box(0, 0, ls, E), BL, step=1)
    q = [win(l, a, c, 4.92, 6.45, n, fc) for a, c, n, fc in ((2.95, 3.75, 2, WT), (5.3, 6.1, 2, WT), (8.3, 9.4, 2, WT), (12.4, 13.2, 2, FR), (15.1, 15.9, 2, FR), (18.32, 19.15, 2, FR))]+[win(l, a, c, 1.22, 3.02) for a, c in ((1.5, 2.25), (4.95, 5.75), (7.35, 8.2), (9.88, 10.62), (12.6, 13.5), (14.95, 15.82), (18.25, 19.15))]; l.wall('boards', box(0, 0, lD, E), GY, q, step=.7)
    q = [win(r, a, a+.85, 4.88, 6.5, 2, WT if i % 2 else FR) for i, a in enumerate((6.2, 8.6, 11.2, 13.8, 16.6))]+[win(r, a, a+.9, 1.15, 2.92, 2, WT) for a in (5.1, 7.55, 11.1, 13.7, 16.6)]; r.wall('boards', box(0, 0, rD, E), GY, q, step=.7); b.wall('boards', box(0, -.6, lb, E), GY, [win(b, a, a+.9, y, y+1.6) for a in (2, 5.5, 9) for y in (1.2, 4.9)], step=1.2)
    for g, w in ((l, lD), (r, rD)): g.box('boards', -.02, w+.02, -.7, .12, 0, .05, '#6f6a64', step=2)
    for g, x, z_ in ((f, .06, .1), (r2, l2-.02, .1), (l, 9.35, .1), (l, .15, .1), (r, 9.9, .1), (r, rD-.1, .1)): pipe(g, x, .15, E-.1, '#a9b3ba', .06, .2, zt=.65)
    # крыша: общий юго-восточный скат, вальма над правой частью, щипец над выступом
    s, o, ze = .62, .7, E+.06; z = lambda h: ze+s*h; ur = W1/2; hr = ur+o; um = L/2; hm = um+o; de = .1; zr, zm = z(hr), z(hm); rear = -D-o
    SE = [Q(-o, .7, ze), Q(ur, .7, zr), Q(ur, de-hr, zr), Q(um, de-hm, zm), Q(um, rear+hm, zm), Q(-o, rear, ze)]; i_ = [[0, 1, 2], [0, 2, 5], [2, 3, 4], [2, 4, 5]]
    for t_ in ([SE[0], SE[1], SE[2]], [SE[0], SE[2], SE[5]], [SE[2], SE[3], SE[4]], [SE[2], SE[4], SE[5]]): both(k, t_, RF, 'seam', '#2f5d7c')
    rt = W1+o
    both(k, [Q(ur, .7, zr), Q(rt, .7, ze), Q(rt, de, ze), Q(ur, de-hr, zr)], RF, 'seam', '#2f5d7c'); both(k, [Q(rt, de, ze), Q(L+o, de, ze), Q(um, de-hm, zm), Q(ur, de-hr, zr)], RF, 'seam', '#2f5d7c'); both(k, [Q(L+o, de, ze), Q(L+o, rear, ze), Q(um, rear+hm, zm), Q(um, de-hm, zm)], RF, 'seam', '#2f5d7c'); both(k, [Q(L+o, rear, ze), Q(-o, rear, ze), Q(um, rear+hm, zm)], RF, 'seam', '#2f5d7c')
    ridge(k, Q(um, de-hm, zm), Q(um, rear+hm, zm), '#5d5a55', .09); ridge(k, Q(ur, .7, zr), Q(ur, de-hr, zr), '#8a949b', .05)
    g = f.sub(dz=.02); g.wall('boardsv', Polygon([(-.35, E+.05), (W1+.35, E+.05), (ur, zr-.22)]), GB, step=.8); f.quad('metal', (-.4, E+.02, .5), (W1+.4, E+.02, .5), (W1+.3, E+.2, 0), (-.3, E+.2, 0), '#58626a')
    for e in (-1, 1): f.prism('boards', Polygon([(ur+e*(ur+o), ze-.02), (ur, zr), (ur, zr-.2), (ur+e*(ur+o), ze-.2)]).buffer(0), .62, .7, '#3f7294')
    for g, x0, x1 in ((r2, .5, l2+.65), (l, -.7, lD+.6), (r, -.6, rD+.6)): g.box('boards', x0, x1, E-.02, E+.05, 0, .68, '#2f5d7c', step=3); g.box('zinc', x0, x1, ze-.05, ze+.06, .66, .76, '#9aa5ac', step=3)
    h = Frame(k, P0(7.4, -2.7), t, Z); h.box('boardsv', -.55, .55, 8.3, 9.55, -.5, .5, '#6a6a68', back=True); h.box('zinc', -.95, .95, 9.55, 9.65, -.75, .75, '#7d868c', back=True); [h.box('boards', -.5, .5, y, y+.06, .5, .54, '#8f8d88') for y in np.arange(8.85, 9.5, .12)]
    for u, d in ((4.9, -8.0), (6.6, -5.9), (6.4, -14.5)): h = Frame(k, P0(u, d), t, Z); h.box('brickw', -.3, .3, 9.4, 12.2, -.3, .3, '#e2e2de', back=True); [h.box('iron', a-.02, a+.02, 12.2, 12.5, c-.02, c+.02, '#3c3f42', back=True) for a in (-.25, .25) for c in (-.25, .25)]; [h.quad('metal', *(v if e > 0 else v[::-1]), '#4c5155') for e in (-1, 1) for v in [((e*.5, 12.45, .45), (e*.5, 12.45, -.45), (0, 12.8, -.45), (0, 12.8, .45))]]
    f.box('sign', .2, 1.16, .88, 1.44, .03, .05, '#b3302c'); [f.text('sign', s_, .68, y, h_, .055, '#f0e8e6', maxw=.86) for s_, y, h_ in (('ВНИМАНИЕ!', 1.26, .12), ('СТОЯНКА АВТОМОБИЛЕЙ', 1.12, .06), ('ЗАПРЕЩЕНА', .95, .09))]; f.box('metalrust', .15, 1.0, -.4, .5, .15, .6, '#8a5a44', back=True)


def lamp(k, p, n, Z):
    """Уличный фонарь набережной: высокий оцинкованный столб, дуга над дорогой, на середине прожектор."""
    g = Frame(k, p, n, Z); c = '#8f8a80'; g.tube('zinc', [(0, -.4, 0), (0, 4.2, 0), (0, 8.0, 0)], [.095, .08, .06], c, 9); g.tube('zinc', [(0, 7.9, 0), (.12, 8.5, 0), (.5, 9.1, 0), (1.1, 9.6, 0), (1.7, 9.9, 0)], .035, c, 7); h = Frame(k, g.o+g.t*1.55, g.t, Z)
    h.sub(dy=0).prism('metal', Polygon([(0, 9.8), (.62, 10.08), (.58, 10.2), (-.03, 9.92)]), -.11, .11, '#5e6266'); g.box('metal', -.14, .14, 7.95, 8.2, .06, .2, '#6b6f72', back=True); g.box('sign', -.12, .12, 7.97, 8.18, .2, .205, '#d9dde0')


def ridge(k, p, q, col, r=.055):
    """Конёк или ребро: планка-труба между точками мира."""
    f = Frame(k, (0, 0), (1, 0), 0); f.tube('paint', [(p[0], p[2]+.02, -p[1]), (q[0], q[2]+.02, -q[1])], r, col, 6)


b1a.abs = b3o.abs = b3a.abs = b71a.abs = b74.abs = b72.abs = b51.abs = b52.abs = b53.abs = b54.abs = True
ZB = dict(b1a=62.2, b3o=62.1, b3a=62.6, b71a=60.05, b74=59.72, b72=59.75, b51=59.75, b52=59.9, b53=60.45, b54=60.12)                                                                                 # высота земли у стены
ALL = [b1a, b3o, b3a, b71a, b74, b72, b51, b52, b53, b54]
