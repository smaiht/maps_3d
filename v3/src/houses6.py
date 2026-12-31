"""Точки полного круга, с 31.12.2026: дома и мелочи дворов по обеим сторонам улицы. Место камеры решено по всему кругу сразу (game/src/tools/pan.py), контуры по спутнику z=21, цвета сверены с кадром самой веб-версии (./u krug).
Помощники те же, что в houses5.py. Мелочи дворов (клумбы из шин, качели, кучи) в props.py."""
from kit import *
from houses4 import wall_frame, both, ridge
from houses5 import tin, owin, weather, logends, chim, dish, hip, lace
import props as PR


def pvc(g, x0, x1, y0, y1, v=(.5,), c='#4d565b', d=.1, w=.07, fc='#e6e8e6', case=0, cc='#e6e8e6', sill=True, rev=None):
    """Пластиковое окно: рама w, стойки в долях v, стекло цвета c, наличник case шириной из cc."""
    q = box(x0, y0, x1, y1); h = q.buffer(-w, join_style=2); g.edges('trim', q, -d, .01, rev or fc, inward=True); g.prism('trim', q.difference(h), -d, -d+.05, fc); g.face('glassl', h, -d+.01, c); [g.box('trim', x0+(x1-x0)*t-.035, x0+(x1-x0)*t+.035, y0, y1, -d, -d+.05, fc) for t in v]
    if case: g.prism('trim', q.buffer(case, join_style=2).difference(q), 0, .035, cc)
    if sill: g.box('trim', x0-.06-case, x1+.06+case, y0-.05-case, y0+.01-case, -.02, .09, fc, back=True)
    return q


def planks(g, P, seed, base, cols, y0, y1, w, holes=(), mat='boards', n=60, h=.16):
    """Стена из старых тёсин: ровный слой и доски разного тона поверх."""
    g.wall(mat, P, base, list(holes), step=.6); weather(g, w, y0, y1, seed, cols, list(holes), n, h)


def b37m(k):
    """Коммунальная 37: старый длинный сруб вдоль Красной под серым шифером, справа поперечный щипец с железными воротами под шиферным козырьком, за ним пристройка под плоским железом. Белое пластиковое окно, жёлтая табличка газа, труба с ржавым фартуком.
    По 46.284700,60.770150 на 200 и 210 и 46.284350,60.770280 на 125 (2025-08), спутник z=21. Торец к Коммунальной закрыт деревьями, двор и зад видны только сверху."""
    Z = ZB['b37m']; f, Q, S = wall_frame(k, (-1018.49, 1076.59), -44.53, Z); D = 6.9; E = 3.3; LG, HW, DK, GY, U = '#54463a', '#4a3529', '#2e2722', '#6a635a', '#3a3029'; SL = '#b9b4a8'; OLD = ('#5b3f2e', '#3f2e25', '#644734', '#4c4038', '#6d5444', '#37291f')
    a0, a1, a2, a3 = .3, 6.92, 10.9, 14.1
    # сруб слева из круглых брёвен, торцы у стыка
    f.wall('logs', box(a0, -1.1, a1, E), LG, [], step=.6); n = 13
    for i in range(n): y = -.75+i*.3; f.lathe('logs', [(0, 0), (.135, .0), (.135, .27), (0, .27)], a1-.02, .02, '#6d5c4b' if i % 2 else '#4a3d32', 8, y=y); f.box('logs', a1-.14, a1+.12, y+.02, y+.26, -.1, .16 if i % 2 else .1, '#5f5143')
    # тёсаная середина с окном
    q = [pvc(f, 9.5, 10.45, .97, 2.33, (), '#7f8886', .06, .06, sill=False)]; f.box('trim', 9.44, 10.51, .9, .97, 0, .07, '#4a3a2e'); f.face('cloth', box(9.58, 1.05, 10.0, 2.25), -.045, '#a9b1ad'); f.box('trim', 9.95, 10.1, 1.05, 1.3, -.05, -.03, '#4f6a3a')
    P = box(a1, -.7, a3, E); planks(f, P, 37, HW, OLD, -.5, E, a3, [*q, box(a0, -1, a1, E+1)], n=150, h=.19)
    f.box('boards', a2-.08, a2+.09, -.5, E, 0, .12, '#574c42'); f.tube('metal', [(7.45, .1, .05), (7.45, 2.5, .05), (7.0, 2.6, .05)], .02, '#6b4030', 5); f.box('sign', 8.5, 8.68, 1.54, 1.78, .01, .03, '#d8a818')
    # поперечный щипец: ворота, козырёк, тёмный тёс
    um, zr, m = 16.26, 5.78, .78; top = lambda u: zr-.1-m*abs(u-um); g0, g1 = 14.22, 17.1; gq = box(g0, -.05, g1, 2.34)
    P = Polygon([(a3, -.5), (19.3, -.5), (19.3, top(19.3)), (um, top(um)), (a3, top(a3))]); planks(f, P, 38, DK, ('#3a322b', '#2a231f', '#463b32', '#332a24'), -.3, 5.5, 19.3, [gq, box(0, -1, a3, 9), Polygon([(a3, top(a3)), (um, top(um)), (19.3, top(19.3)), (19.3, 9), (a3, 9)])], n=90, h=.2)
    f.edges('boards', gq, -.12, .03, '#4a4036', inward=True); [f.box('metal', x0, x1, -.02, 2.3, -.08, -.03, c) for x0, x1, c in ((g0, 15.66, '#c9cbc6'), (15.69, g1, '#c2c4c0'))]; [f.box('boards', x, x+.16, -.4, 2.6, 0, .08, '#5a5047') for x in (g0-.16, g1)]; f.box('boards', g0-.3, g1+.3, 2.36, 2.56, 0, .1, '#5f554b'); f.box('concrete', g0-.05, g1+.05, -.5, -.03, -.1, .28, '#7d5a48', back=True)
    both(k, [Q(13.75, .62, 2.88), Q(18.9, .62, 2.88), Q(18.9, 0, 3.5), Q(13.75, 0, 3.5)], '#d9d3c6', 'slate', U); f.box('boards', 13.7, 18.95, 2.8, 2.89, .55, .6, '#5f564c')
    # бока, зад
    r, l, b = S(19.3, 0, 'r'), S(a0, -D, 'l'), S(19.3, -D-.4, 'b'); l.wall('logs', box(0, -1.2, D, E), LG, [owin(l, (1.3, 2.4, .7, 2.2), '#8f8b80', '#c9c7bd'), owin(l, (4.4, 5.5, .7, 2.2), '#8f8b80', '#c9c7bd')], step=.6); l.wall('boards', Polygon([(0, E), (D, E), (D/2, E+.72*D/2)]), GY, [], step=.7); S(a3, -D, 'b').wall('logs', box(0, -.9, a3-a0, E), LG, [], step=.7); b.wall('boards', Polygon([(0, -.5), (5.2, -.5), (5.2, 3.2), (3.04, zr-.15), (0, 3.3)]), DK, [], step=.7); S(a3, -D-.4, 'l').wall('boards', box(0, -.5, .5, E), DK, [], step=.7)
    # крыши: главная с вальмочкой у щипца, поперечная, заплаты
    rd, ze, zt, e0, e1 = -3.5, 3.3, 6.12, .38, -7.32; uL, uR = -.05, 14.0
    F = [Q(uL, e0, ze), Q(uR+1.0, e0, ze), Q(uR, rd, zt), Q(uL, rd, zt)]; both(k, F, SL, 'slate', U); both(k, [Q(uR+1.0, e1, ze), Q(uL, e1, ze), Q(uL, rd, zt), Q(uR, rd, zt)], '#c0bbb0', 'slate', U); both(k, [Q(uR+1.0, e0, ze), Q(uR+3.9, rd, ze), Q(uR, rd, zt)], SL, 'slate', U); both(k, [Q(uR+3.9, rd, ze), Q(uR+1.0, e1, ze), Q(uR, rd, zt)], SL, 'slate', U)
    zc = lambda u: zr-m*abs(u-um); both(k, [Q(13.0, .45, zc(13.0)), Q(um, .45, zr), Q(um, -7.75, zr), Q(13.0, -7.75, zc(13.0))], '#c4beb2', 'slate', U); both(k, [Q(um, .45, zr), Q(19.35, .45, zc(19.35)), Q(19.35, -7.75, zc(19.35)), Q(um, -7.75, zr)], '#a09a8f', 'slate', U)
    ridge(k, Q(uL, rd, zt), Q(uR, rd, zt), '#8f9294', .06); ridge(k, Q(uR, rd, zt), Q(uR+1.6, rd+1.5, zt-1.15), '#b4babd', .07); ridge(k, Q(um, .45, zr), Q(um, -7.75, zr), '#8f9294', .06); up = np.array((0, 0, .035)); both(k, [Q(10.05, rd, zt)+up, Q(10.5, rd, zt)+up, Q(10.75, rd+1.5, zt-1.08)+up, Q(10.45, rd+1.5, zt-1.08)+up], '#b8c0c5', 'metal', U)
    [both(k, [Q(u0, rd, zt)+up, Q(u1, rd, zt)+up, Q(u1, rd+.5, zt-.36)+up, Q(u0, rd+.5, zt-.36)+up], '#8a7a66', 'metalrust', U) for u0, u1 in ((4.3, 5.2), (8.4, 9.0))]
    g = S(0, .45, 'f'); g.prism('boards', Polygon([(13.0, zc(13.0)-.2), (um, zr-.2), (19.35, zc(19.35)-.2), (19.35, zc(19.35)), (um, zr), (13.0, zc(13.0))]), -.05, .0, '#5a524a')
    for d in (e0, e1): S(0, d, 'f').box('boards', uL, a3-1.0 if d > 0 else 13.2, ze-.12, ze-.03, -.03, .0, '#4a4038', step=2)
    [f.box('boards', x, x+.1, E-.12, E, 0, e0-.05, '#4a3f35', back=True) for x in np.arange(.8, 13, .95)]; S(uL, e1, 'l').prism('boards', Polygon([(0, ze-.18), (e0-e1, ze-.18), (e0-e1, ze), ((e0-e1)/2, zt), (0, ze)]).difference(Polygon([(.3, ze-.2), (e0-e1-.3, ze-.2), ((e0-e1)/2, zt-.25)])), -.04, .0, '#5a524a')
    chim(k, Q, 7.9, rd+.15, .5, zt-.7, 7.05, '#a19e98', skirt=None); both(k, [Q(7.45, rd+.02, zt+.05), Q(8.45, rd+.02, zt+.05), Q(8.55, rd+.85, zt-.52), Q(7.35, rd+.85, zt-.52)], '#8a5f3c', 'metalrust', U)
    # пристройка под плоским железом
    x0, x1, d0, d1 = 19.3, 22.7, .45, -7.9; h = lambda u: 3.45-.23*(u-x0); g = S(0, d0, 'f'); planks(g, Polygon([(x0, -.4), (x1, -.4), (x1, h(x1)), (x0, h(x0))]), 39, '#3d362f', ('#4a4138', '#332c26', '#564b40'), -.3, 2.6, x1, [box(0, -1, x0, 9), Polygon([(x0, h(x0)), (x1, h(x1)), (x1, 9), (x0, 9)])], n=40, h=.2)
    S(x1, d0, 'r').wall('boards', box(0, -.4, d0-d1, h(x1)), '#4a443c', [], step=.6); S(x1, d1, 'b').wall('boards', Polygon([(0, -.4), (x1-x0, -.4), (x1-x0, h(x0)), (0, h(x1))]), '#4a443c', [], step=.6); both(k, [Q(x0-.1, d0+.35, h(x0-.1)+.05), Q(x1+.3, d0+.35, h(x1+.3)+.05), Q(x1+.3, d1-.3, h(x1+.3)+.05), Q(x0-.1, d1-.3, h(x0-.1)+.05)], '#a4b0b6', 'prof', U); S(x1+.3, d0+.35, 'r').box('boards', 0, d0-d1+.65, h(x1+.3)-.1, h(x1+.3)+.04, -.04, 0, '#5a524a', step=2)


def under(P, x0, x1, y0, drop=.1):
    """Стена под крышей: многоугольник от x0 до x1 и от y0 до профиля крыши P = [(u, h), ...] слева направо, на drop ниже ската."""
    P = [(float(a), float(b)-drop) for a, b in P]; X = [p[0] for p in P]; Y = [p[1] for p in P]; q = [(x0, float(np.interp(x0, X, Y)))]+[p for p in P if x0+.02 < p[0] < x1-.02]+[(x1, float(np.interp(x1, X, Y)))]; return Polygon([(x0, y0), (x1, y0), *q[::-1]])


def vault(k, Q, S, P, d0, d1, col, mat='slate', un='#c9c4b8', edge='#e2e4e2', eh=.18, cols=None, cap='#8f9294', gut=None, rib=False):
    """Крыша по профилю P (два ската или ломаная), от d0 у улицы до d1 во дворе: скаты с подшивкой, ветровые доски eh по обоим торцам, конёк, карнизные доски."""
    for i, (a, b) in enumerate(zip(P, P[1:])):
        F = [Q(a[0], d0, a[1]), Q(b[0], d0, b[1]), Q(b[0], d1, b[1]), Q(a[0], d1, a[1])]; c = cols[i] if cols else col
        if a[1] < b[1]: F = [F[0], F[3], F[2], F[1]]
        else: F = [F[1], F[2], F[3], F[0]]
        (tin(k, F, c, un) if rib else both(k, F, c, mat, un))
    j = max(range(len(P)), key=lambda q: P[q][1]); ridge(k, Q(P[j][0], d0, P[j][1]), Q(P[j][0], d1, P[j][1]), cap, .06); w = d0-d1
    if edge:
        for g, sg in ((S(0, d0, 'f'), 1), (S(0, d1, 'b'), -1)): q = Polygon([(sg*a, b-eh) for a, b in P]+[(sg*a, b+.02) for a, b in P[::-1]]); g.prism('trim', q if q.is_valid else q.buffer(0), -.03, .015, edge)
        for (u, h), sd in ((P[0], 'l'), (P[-1], 'r')): g = S(u, d1 if sd == 'l' else d0, sd); g.box('trim', 0, w, h-eh*.8, h-.02, -.03, .0, edge, step=2)
    if gut:
        for (u, h), sd in ((P[0], 'l'), (P[-1], 'r')): g = S(u, d1 if sd == 'l' else d0, sd); g.tube('zinc', [(0, h-.04, .06), (w, h-.08, .06)], .06, gut, 7)


def laps(g, P, col, holes=(), st=.115, dk=.7, step=.7):
    """Виниловый сайдинг: гладкая стена и тонкая тень под каждой ламелью."""
    g.wall('trim', P, col, list(holes), step=step); H = shapely.union_all(list(holes)) if len(holes) else None; a, b, c, d = P.bounds; dc = '#%02x%02x%02x' % tuple(int(int(col[i:i+2], 16)*dk) for i in (1, 3, 5))
    for y in np.arange(b+st*.5, d, st):
        q = box(a, y, c, y+.016).intersection(P); q = q.difference(H) if H is not None else q
        for r in polys(q):
            if r.area > .002: g.face('trim', r, .004, dc)


def case(g, q, w, c, z=.035, mat='trim', low=True):
    """Наличник из досок вокруг проёма q."""
    b = q.buffer(w, join_style=2); b = b if low else b.intersection(box(-99, q.bounds[1], 99, 99)); g.prism(mat, b.difference(q), 0, z, c)


def pipech(k, Q, u, d, w, z0, z1, col='#9fa6aa', cap='#7f868a', lip=.05):
    """Труба в кожухе из листа с зонтиком."""
    p, t = Q(u, d, 0), Q(u+1, d, 0)-Q(u, d, 0); g = Frame(k, p[:2], t[:2], p[2]); h = w/2; g.box('metal', -h, h, z0, z1, -h, h, col, back=True); [g.box('metal', a-.015, a+.015, z1, z1+.14, b-.015, b+.015, cap, back=True) for a in (-h+.03, h-.03) for b in (-h+.03, h-.03)]
    [g.quad('metal', (sg*(h+lip), z1+.12, h+lip), (sg*(h+lip), z1+.12, -h-lip), (0, z1+.24, -h-lip), (0, z1+.24, h+lip), cap) if sg > 0 else g.quad('metal', (-h-lip, z1+.12, -h-lip), (-h-lip, z1+.12, h+lip), (0, z1+.24, h+lip), (0, z1+.24, -h-lip), cap) for sg in (1, -1)]; g.quad('metal', (-h-lip, z1+.12, -h-lip), (h+lip, z1+.12, -h-lip), (h+lip, z1+.12, h+lip), (-h-lip, z1+.12, h+lip), '#4a4e50')


def aerial(k, Q, u, d, z0, z1, az=20., c='#8a9092'):
    """Телеантенна «волновой канал» на трубе."""
    p = Q(u, d, 0); a = math.radians(az); f = Frame(k, p[:2], (math.sin(a), math.cos(a)), p[2]); f.tube('zinc', [(0, z0, 0), (0, z1, 0)], .022, c, 5); f.tube('zinc', [(-.7, z1-.08, 0), (.7, z1-.02, 0)], .012, c, 4); [f.tube('zinc', [(x, z1-.05, -l), (x, z1-.05, l)], .008, c, 4) for x, l in ((-.6, .42), (-.35, .36), (-.1, .33), (.15, .3), (.4, .27), (.62, .24))]


def b10k(k):
    """Красная 10: кирпичный дом под жёлтый кирпич с тёмно-коричневой крышей, щипец на улицу с арочным окном, слева вход под шатровым козырьком и поперечное крыло; отдельно гараж с секционными воротами.
    Место камер решено вместе по 46.284350,60.770280 и 46.283900,60.770420 и спутнику z=21, остаток 0-4 px. Двор и зад видны только сверху."""
    Z = ZB['b10k']; f, Q, S = wall_frame(k, (-1054.04, 1106.73), -45.45, Z); BR, CS, RF, ED, U, FR_ = '#c9ae72', '#54392d', '#7c665f', '#33241f', '#4a3831', '#3a2822'; w0 = -.65; W = -12.1; E = 5.0; zr = 9.03; ur = 6.1; m = (zr-4.85)/3.35
    P = [(2.68, zr-m*(ur-2.68)), (ur, zr), (9.42, zr-m*(9.42-ur))]; g = S(0, w0, 'f')
    def win(g, x0, x1, y0, y1, c0, v, hy, dk='#59615f'):
        q = pvc(g, x0, x1, y0, y1, v, dk, .13, .07, FR_, sill=False); g.prism('brickp', box(*c0).difference(q), -.02, .02, CS); [g.box('trim', x0, x1, y-.035, y+.035, -.13, -.08, FR_) for y in hy]; g.box('metal', x0-.06, x1+.06, y0-.05, y0, -.02, .09, ED, back=True); return q
    q1 = win(g, 5.11, 7.07, 1.88, 3.79, (4.98, 1.78, 7.2, 3.91), (.32, .68), (3.3,), '#6b7773'); q2 = win(g, 1.84, 2.91, 2.17, 3.46, (1.71, 2.06, 3.04, 3.58), (.5,), ()); a = arch(6.17, 5.18, 1.0, 1.47, .5, 14); b = arch(6.2, 5.08, 1.3, 1.8, .65, 16)
    g.edges('trim', a, -.13, .01, FR_, inward=True); g.prism('trim', a.difference(a.buffer(-.07)), -.13, -.08, FR_); g.face('glassl', a.buffer(-.06), -.12, '#8d979b'); g.box('trim', 5.67, 6.67, 6.05, 6.12, -.13, -.08, FR_); g.box('trim', 6.14, 6.2, 5.2, 6.08, -.13, -.08, FR_); g.prism('brickp', b.difference(a), -.02, .02, CS)
    g.wall('bricky', box(1.24, -.3, 8.67, 4.3), BR, [q1, q2], step=.6); g.wall('bricky', under(P, 3.5, 8.67, 4.3), BR, [a, b.intersection(a)], step=.6); g.prism('metal', Polygon([(6.02, 7.95), (6.38, 7.95), (6.2, 8.2)]), 0, .03, CS); g.box('brickp', 1.24, 8.67, -.4, .35, -.05, .04, '#6e4434', step=2)
    r = S(8.67, w0, 'r'); q3 = win(r, 5.0, 7.1, 1.9, 3.55, (4.87, 1.78, 7.23, 3.67), (.33, .66), ()); q4 = win(r, 9.0, 10.2, 1.95, 3.5, (8.87, 1.83, 10.33, 3.62), (.5,), ()); r.wall('bricky', box(0, -.3, w0-W, E), BR, [q3, q4], step=.7); r.box('brickp', 0, w0-W, -.4, .85, -.05, .03, '#7a3f2c', step=2); r.tube('zinc', [(.25, E-.25, .1), (.25, .2, .1)], .05, ED, 7)
    bk = S(8.67, W, 'b'); qb = win(bk, 1.6, 3.0, 1.9, 3.5, (1.47, 1.78, 3.13, 3.62), (.5,), ()); bk.wall('bricky', Polygon([(8.67-x, y) for x, y in under(P, 3.5, 8.67, -.3).exterior.coords[:-1]]).buffer(0), BR, [qb], step=.8); S(1.24, W, 'l').wall('bricky', box(0, -.3, w0-W, 3.9), BR, [], step=.8); S(3.5, w0-3.0, 'l').wall('bricky', box(0, 3.8, 3.0, E), BR, [], step=.8)
    vault(k, Q, S, P, 0, -11.95, RF, 'prof', U, ED, .24, cap=ED, gut=ED)
    # поперечное крыло влево: торец на юго-восток
    dw, dr, de = -3.95, -6.3, -8.75; h_ = lambda d: zr-.05-m*abs(d-dr); u0 = -.5; g = S(u0, 0, 'f').sub(); g = S(0, dw, 'f'); g.wall('bricky', box(u0, -.3, 3.5, 5.35), BR, [], step=.7); c = S(u0, de, 'l'); q5 = win(c, 1.6, 3.1, 1.95, 3.55, (1.47, 1.83, 3.23, 3.67), (.5,), ()); q6 = win(c, 1.9, 2.9, 5.6, 6.9, (1.78, 5.5, 3.02, 7.02), (.5,), ())
    c.wall('bricky', Polygon([(0, -.3), (dw-de, -.3), (dw-de, h_(dw)-.1), (dr-de, zr-.2), (0, h_(de)-.1)]), BR, [q5, q6], step=.7); S(3.5, de, 'b').wall('bricky', box(0, -.3, 3.5-u0, 5.3), BR, [], step=.8); x0, x1 = -1.1, ur; df, db = -3.45, -9.2
    both(k, [Q(x0, df, h_(df)), Q(3.0, df, h_(df)), Q(x1, dr, zr-.05), Q(x0, dr, zr-.05)], RF, 'prof', U); both(k, [Q(x0, dr, zr-.05), Q(x1, dr, zr-.05), Q(3.0, db, h_(db)), Q(x0, db, h_(db))], RF, 'prof', U); ridge(k, Q(x0, dr, zr-.05), Q(x1, dr, zr-.05), ED, .07); g = S(x0, db, 'l'); g.prism('trim', Polygon([(0, h_(db)-.24), (dr-db, zr-.3), (df-db, h_(df)-.24), (df-db, h_(df)), (dr-db, zr-.03), (0, h_(db))]), -.03, .02, ED)
    for d, sd in ((df, 'f'), (db, 'b')): g = S(x0 if sd == 'f' else 3.0, d, sd); g.box('trim', 0, 3.0-x0, h_(d)-.24, h_(d)-.01, -.03, 0, ED, step=2)
    # низ за крылом
    x0, d0 = 0., de; S(x0, W+.4, 'l').wall('bricky', box(0, -.3, d0-W-.4, 3.0), BR, [], step=.8); S(3.5, W+.4, 'b').wall('bricky', box(0, -.3, 3.5, 3.2), BR, [], step=.8); both(k, [Q(-.4, W, 2.95), Q(-.4, d0, 2.95), Q(3.6, d0, 4.6), Q(3.6, W, 4.6)], RF, 'prof', U)
    # вход: столб, козырёк, дверь с крыльца
    f.wall('bricky', box(-.35, -.3, .08, 3.6), BR, [], z=.5, step=.7); [S(u, .5 if s == 'r' else .1, s).wall('bricky', box(0, -.3, .4, 3.6), BR, [], step=.7) for u, s in ((.08, 'r'), (-.35, 'l'))]; S(.08, .1, 'b').wall('bricky', box(0, -.3, .43, 3.6), BR, [], step=.7); l = S(1.24, dw, 'l'); dq = box(1.3, .45, 2.3, 2.75); l.wall('bricky', box(0, -.3, w0-dw, 3.75), BR, [], step=.7); l.box('trim', 1.3, 2.3, .45, 2.75, 0, .05, FR_); l.prism('brickp', dq.buffer(.12, join_style=2).difference(dq), 0, .06, CS)
    f.box('concrete', -.4, 1.24, -.3, .42, dw, .5, '#9a948a', back=True); [f.box('concrete', -.2, 1.15, -.3, .42-.14*(i+1), .5+.3*i, .8+.3*i, '#9a948a', back=True) for i in range(2)]; f.tube('metal', [(1.05, 1.3, 1.05), (.95, 1.35, .3)], .025, '#2a2624', 5); f.tube('zinc', [(-.45, 3.7, .75), (-.42, 3.4, .6), (-.42, .1, .6)], .05, ED, 7)
    A = [(-.88, .95, 3.86), (3.3, .95, 3.86), (3.3, w0, 4.5), (.75, w0, 4.5)]; both(k, [Q(*p) for p in A], '#6b4a3f', 'prof', U); both(k, [Q(-.88, .95, 3.86), Q(.75, w0, 4.5), Q(.75, dw, 4.5), Q(-.88, dw, 3.86)], '#6b4a3f', 'prof', U); ridge(k, Q(-.88, .95, 3.86), Q(.75, w0, 4.5), ED, .05); f.box('trim', -.9, 3.32, 3.66, 3.86, .92, .97, ED, step=2); S(-.88, dw, 'l').box('trim', 0, .95-dw, 3.66, 3.86, -.02, .02, ED, step=2); f.quad('trim', (-.88, 3.68, dw), (3.3, 3.68, dw), (3.3, 3.68, .93), (-.88, 3.68, .93), U)
    pipech(k, Q, 4.0, -5.35, .62, 6.0, 9.35, '#4a3730', ED); pipech(k, Q, 4.2, -8.7, .6, 6.0, 9.2, '#4a3730', ED); f.k and dish(k, Q(-.55, -5.0, 0)[:2]*1., (-1., -.2), Z+7.1, .33, '#c9cbc9')
    # гараж
    f, Q, S = wall_frame(k, (-1047.53, 1104.55), -45.45, Z); L, D, H1 = 4.92, 5.6, 2.62; gq = box(1.01, .2, 3.94, 2.3); f.wall('bricky', box(-.15, -.2, L, H1), BR, [gq], step=.6); f.edges('brickp', gq, -.18, 0, CS, inward=True); f.face('trim', gq, -.16, '#43271d'); [f.box('metal', 1.01, 3.94, y, y+.018, -.16, -.145, '#22140f') for y in np.arange(.3, 2.3, .125)]; f.box('metal', 1.25, 1.5, .5, .56, -.15, -.12, '#1c1412')
    S(L, 0, 'r').wall('bricky', box(0, -.2, D, H1), BR, [box(1.0, .3, 1.9, 2.3)], step=.7); S(L, 0, 'r').box('trim', 1.0, 1.9, .3, 2.3, -.06, -.02, FR_); S(-.15, -D, 'l').wall('bricky', box(0, -.2, D, H1), BR, [], step=.7); S(L, -D, 'b').wall('bricky', box(0, -.2, L+.15, H1), BR, [], step=.7); hip(k, Q, -.65, 5.42, .45, -D-.5, H1+.02, .47, '#8b7e78', U, 'prof', '#7a6e68'); [S(u, d, s).box('trim', 0, w, H1-.18, H1+.03, -.03, .02, ED, step=2) for u, d, s, w in ((-.65, .45, 'f', 6.07), (5.42, .45, 'r', D+.95), (-.65, -D-.5, 'l', D+.95), (5.42, -D-.5, 'b', 6.07))]; f.quad('trim', (-.65, H1-.1, -D-.5), (5.42, H1-.1, -D-.5), (5.42, H1-.1, .45), (-.65, H1-.1, .45), U)
    for h in (.12, .22): f.tube('metal', [(1.1, H1+.42+h, -.5), (4.0, H1+.42+h, -.5)], .014, '#4a3a34', 5)
    [f.box('metal', x-.015, x+.015, H1+.36, H1+.68, -.52, -.48, '#4a3a34', back=True) for x in (1.3, 2.2, 3.1, 3.8)]
    # калитка со столбами, серая доска с номером, коричневый забор до угла
    f.box('boards', 4.93, 5.43, .0, 1.79, -.1, -.05, '#5d5a55', back=True); [f.box('boards', x, x+.008, .0, 1.79, -.05, -.045, '#3a3835') for x in (5.05, 5.18, 5.31)]; f.box('sign', 5.11, 5.38, 1.1, 1.52, -.04, -.02, '#e9ecec'); f.text('sign', '10', 5.245, 1.2, .24, -.018, '#25305e', 'serif', maxw=.22); f.box('metal', 4.96, 5.1, 1.2, 1.5, -.04, .02, '#3a2320', back=True)
    for x0, x1 in ((5.46, 5.89), (6.91, 7.36)): f.box('bricky', x0, x1, .22, 2.09, -.22, .2, BR, back=True); f.box('concrete', x0-.03, x1+.03, -.3, .24, -.25, .23, '#8d8880', back=True); f.box('metal', x0-.05, x1+.05, 2.09, 2.16, -.27, .25, '#4a332b', back=True); c = ((x0+x1)/2, 2.32, -.01); [f.raw('metal', [a, b, c], [np.cross(np.subtract(b, a), np.subtract(c, a))/np.linalg.norm(np.cross(np.subtract(b, a), np.subtract(c, a)))]*3, [[0, 1, 2]], '#4a332b') for a, b in (((x0-.05, 2.16, .25), (x1+.05, 2.16, .25)), ((x1+.05, 2.16, .25), (x1+.05, 2.16, -.27)), ((x1+.05, 2.16, -.27), (x0-.05, 2.16, -.27)), ((x0-.05, 2.16, -.27), (x0-.05, 2.16, .25)))]
    prof_(f, 5.92, 6.89, .2, 1.84, '#7a5040', 0.); f.box('sign', 5.62, 5.7, 1.35, 1.55, .2, .23, '#25282b')


def prof_(g, x0, x1, y0, y1, col, z=0., st=.115, back=True):
    """Лист профнастила: полки и канавки волной, видно с обеих сторон."""
    n = max(1, int(round((x1-x0)/st))); s = (x1-x0)/n; dk = '#%02x%02x%02x' % tuple(int(int(col[i:i+2], 16)*.8) for i in (1, 3, 5))
    for i in range(n):
        a = x0+s*i; P = [(a, 0), (a+s*.42, 0), (a+s*.54, .02), (a+s*.88, .02), (a+s, 0)]
        for (p, u), (q, v) in zip(P, P[1:]):
            c = col if u == v == .02 else dk; g.quad('metal', (p, y0, z+u), (q, y0, z+v), (q, y1, z+v), (p, y1, z+u), c)
            if back: g.quad('metal', (q, y0, z+v-.004), (p, y0, z+u-.004), (p, y1, z+u-.004), (q, y1, z+v-.004), col)


def b8k(k):
    """Красная 8: одноэтажный дом в жёлтом сайдинге под серым шифером, широкий пологий щипец с большим выносом, правый скат переломлен к пристройке; за домом сине-серый гараж с ломаной крышей.
    Решено вместе по 46.283900,60.770420 на 215 и 46.284350,60.770280 на 305 и спутнику z=21, остаток 0-1 px. Зад виден только сверху."""
    Z = ZB['b8k']; f, Q, S = wall_frame(k, (-1067.50, 1120.03), -47.15, Z); SD, CS, WH, PL, U = '#948b61', '#7a6a66', '#e6e8e6', '#77736a', '#d9d6c6'; P = [(-.3, 3.22), (3.9, 6.25), (7.0, 3.95), (10.1, 3.2)]; w0, W = -.55, -11.6; y0 = .5
    def win(g, x0, x1, y0=1.12, y1=2.32, v=(.5,)): q = pvc(g, x0, x1, y0, y1, v, '#646f70', .09, .07, WH); case(g, q, .1, CS); return q
    g = S(0, w0, 'f'); q = [win(g, *a) for a in ((1.64, 2.56), (3.55, 4.43), (5.42, 6.28), (8.06, 9.04))]; ch = box(4.0, 3.95, 4.4, 4.88); g.face('glassl', ch, .02, '#4a5150'); case(g, ch, .07, '#4c4442')
    laps(g, under(P, .6, 9.95, y0, .16), SD, [*q, ch]); g.box('concrete', .6, 9.95, -.8, y0, -.05, .05, PL, step=2); g.box('trim', 6.98, 7.05, y0, 3.8, 0, .03, '#d5cf9f'); [g.box('trim', u-.05, u+.05, y0, h, 0, .05, '#4a4238') for u, h in ((.65, 3.6), (9.9, 3.1))]
    g.box('sign', 9.38, 9.68, 2.03, 2.33, .02, .04, '#a9764a'); g.text('sign', '8', 9.53, 2.09, .18, .045, '#7d4f2c', maxw=.16); g.box('metal', 5.0, 5.3, 4.12, 4.42, 0, .14, '#8f918c', back=True); g.tube('zinc', [(4.65, 5.2, .5), (4.7, 4.3, .06)], .012, '#3c3c3c', 4); g.tube('metal', [(7.05, 3.02, .04), (7.65, 3.04, .04), (7.65, 2.96, .04)], .02, '#b5ad80', 5)
    r, l, b = S(9.95, w0, 'r'), S(.6, W, 'l'), S(9.95, W, 'b'); D = w0-W
    ql = [win(l, a, a+.68) for a in (.95, 2.6, 4.1, 6.2, 7.75, 9.45)]; laps(l, box(0, y0, D, 3.75), SD, ql); l.box('concrete', 0, D, -.8, y0, -.05, .05, PL, step=2); b.box('concrete', 0, 9.35, -.8, y0, -.05, .05, PL, step=2); qr = [win(r, 7.4, 8.3)]; laps(r, box(0, y0, D, 3.1), SD, qr); r.box('concrete', 0, D, -.8, y0, -.05, .05, PL, step=2); laps(b, Polygon([(9.95-x+0, y) for x, y in under(P, .6, 9.95, y0, .16).exterior.coords[:-1]]).buffer(0), SD, [win(b, 2.0, 2.9), win(b, 5.6, 6.5)])
    vault(k, Q, S, P, 0, -12.2, '#918b7e', 'slate', '#dedbcb', '#c4ccd0', .2, cols=['#8d897f', '#7f7b72', '#a9b2b6'], cap='#a2a8aa')
    [both(k, [Q(a, -4.6, h+.03), Q(a+.45, -4.6, h2+.03), Q(a+.45, -6.4, h2+.03), Q(a, -6.4, h+.03)], '#c3c9cb', 'metal', U) for a, h, h2 in ((5.1, 5.36, 5.03),)]
    pipech(k, Q, 4.75, -7.55, .5, 5.0, 6.45, '#8b9396', '#5b4a40'); pipech(k, Q, 5.3, -8.0, .36, 4.7, 6.55, '#98a1a5', '#8b9396'); aerial(k, Q, 3.9, -9.8, 6.1, 9.1, 20)
    # жёлтое крыльцо сбоку, за углом
    YL = '#c9b23a'; x0, x1, d0, d1 = 9.95, 11.75, -4.0, -6.4; g = S(x0, d0, 'f'); laps(g, box(0, .3, .9, 2.35), SD, []); g.box('trim', .95, 1.75, .3, .42, -.05, .02, '#8a7f3c', back=True); [f.box('trim', x-.04, x+.04, .1, 2.35, d-.04, d+.04, YL, back=True) for x in (x0+.95, x1-.05) for d in (d0, d1)]; S(x1, d0, 'r').box('trim', 0, d0-d1, .85, .93, -.06, 0, YL, back=True); [S(x1, d0, 'r').box('trim', q, q+.05, .3, .9, -.05, -.02, YL, back=True) for q in np.arange(.15, 2.3, .22)]
    f.box('boards', x0+.95, x1, -.7, .3, d1, d0, '#8a7a5c', back=True); r.box('trim', 5.0, 5.9, .35, 2.35, 0, .05, '#6b3d25'); both(k, [Q(x0-.05, d0+.3, 2.75), Q(x1+.35, d0+.3, 2.35), Q(x1+.35, d1-.3, 2.35), Q(x0-.05, d1-.3, 2.75)], '#a9b0b2', 'metal', YL); S(0, d0+.3, 'f').prism('trim', Polygon([(x0-.05, 2.6), (x1+.35, 2.2), (x1+.35, 2.36), (x0-.05, 2.76)]), -.03, .01, YL)
    # гараж с ломаной крышей в глубине двора
    d, dp, a, w = -10.4, 5.2, 11.0, 3.7; c = a+w/2; V = [(c-2.3, 2.05), (c-1.5, 3.78), (c, 4.25), (c+1.5, 3.78), (c+2.3, 2.05)]; g = S(0, d, 'f'); BL, GR = '#536068', '#8f8d80'; wq = box(c-.67, 2.35, c+.67, 3.55); [g.box('boards', c-.67+.67*i, c-.67+.67*(i+1)-.03, 2.35, 3.55, -.06, -.02, h) for i, h in enumerate(('#8a7058', '#7d6a58'))]; case(g, wq, .08, '#7f929a')
    laps(g, under(V, a-.1, a+w+.1, 1.9, .1), BL, [wq], .13); g.box('trim', a-.35, a+w+.35, 1.84, 1.92, 0, .12, '#7d8a8e'); gq = box(a+.55, .15, a+w-.55, 1.72); g.box('concrete', a, a+w, -.8, .12, -.05, .02, GR, step=2); [q_.box('concrete', 0, w_, -.8, .12, -.05, .02, GR, step=2) for q_, w_ in ((S(a, d-dp, 'l'), dp), (S(a+w, d, 'r'), dp), (S(a+w, d-dp, 'b'), w))]; laps(g, box(a, .1, a+w, 1.86), GR, [gq], .12); g.box('boards', a+.55, a+w-.55, .15, 1.72, -.05, -.01, '#99968a'); [g.box('boards', x, x+.012, .15, 1.72, -.01, .0, '#6a675c') for x in np.arange(a+.75, a+w-.6, .2)]; g.box('metal', c-.03, c+.03, .8, .95, 0, .05, '#3a3a3a')
    for s_, x in (('l', a), ('r', a+w)): laps(S(x, d-dp if s_ == 'l' else d, s_), box(0, .1, dp, 2.6), GR, [], .14)
    laps(S(a+w, d-dp, 'b'), Polygon([(a+w-x, y) for x, y in under(V, a, a+w, .1, .1).exterior.coords[:-1]]).buffer(0), BL, [], .14); vault(k, Q, S, V, d+.3, d-dp-.3, '#a4b2b8', 'metal', '#6d7a7e', '#8fa3ab', .14)


def b6k(k):
    """Красная 6: одноэтажный дом под серым железом, стены кремовые с тёмно-коричневым фахверком, мансардное окно со срезанными углами, справа остеклённое крыльцо; сзади старая бревенчатая часть.
    Решено по 46.283900,60.770420 на 305 и 215 (2025-08) вместе со спутником z=21. Правый бок и зад видны только сверху."""
    Z = ZB['b6k']; f, Q, S = wall_frame(k, (-1084.75, 1131.38), -46.85, Z); WL, BM, WH, U, RF = '#e0cda9', '#43302a', '#e8eae8', '#4a3e39', '#a5b1b6'; w0, W, y0 = -.4, -11.6, .1; P = [(-.12, 2.94), (5.33, 6.66), (10.8, 2.94)]; g = S(0, w0, 'f')
    def bar(g, x0, x1, y0, y1, w=.0): g.box('trim', x0, x1, y0, y1, 0, .035, BM, step=2)
    def win(g, x0, x1, y0, y1, v=(.5,)): q = pvc(g, x0, x1, y0, y1, v, '#5f6a68', .08, .08, WH); case(g, q, .11, BM); return q
    mz = Polygon([(4.36, 4.32), (6.2, 4.32), (6.2, 4.95), (5.78, 5.36), (4.78, 5.36), (4.36, 4.95)]); q = [win(g, 1.39, 2.39, 1.03, 2.17), win(g, 4.66, 5.58, 1.0, 2.16), win(g, 7.22, 7.83, 1.12, 2.07, ())]
    g.edges('trim', mz, -.08, .01, WH, inward=True); g.prism('trim', mz.difference(mz.buffer(-.08, join_style=2)), -.08, -.03, WH); g.face('glassl', mz.buffer(-.07, join_style=2), -.07, '#7c898c'); [g.box('trim', x-.035, x+.035, 4.36, 5.32, -.08, -.03, WH) for x in (4.98, 5.58)]; g.prism('trim', mz.buffer(.12, join_style=2).difference(mz), 0, .04, BM)
    g.wall('plaster', under(P, .33, 10.28, y0, .16), WL, [*q, mz], step=.6); H = shapely.union_all([a.buffer(.05) for a in (*q, mz)]); top = lambda u: float(np.interp(u, [p[0] for p in P], [p[1] for p in P]))-.2
    for u, a, b in ((.38, y0, 9), (2.26, y0, 9), (3.45, y0, 9), (4.68, 2.27, 4.2), (4.72, 5.45, 9), (5.91, .1, 4.2), (5.87, 5.45, 9), (7.11, 2.2, 9), (8.43, y0, 9), (9.54, 3.3, 9), (10.22, y0, 9)):
        for r_ in polys(box(u-.055, a, u+.055, min(b, top(u))).difference(H)): g.prism('trim', r_, 0, .035, BM)
    for r_ in polys(shapely.union_all([box(.33, 3.24, 9.9, 3.34), box(3.45, 4.13, 7.15, 4.23)]).difference(H)): g.prism('trim', r_, 0, .036, BM)
    g.tube('metal', [(.35, 2.42, .05), (6.9, 2.42, .05), (7.0, 2.36, .05), (7.0, .9, .05)], .018, '#8a7f6e', 5); g.box('sign', 7.92, 8.3, 2.26, 2.64, .02, .04, '#e9edee'); g.text('sign', '6', 8.11, 2.33, .24, .045, '#25305e', 'serif', maxw=.22)
    # остеклённое крыльцо справа
    g.box('trim', 8.74, 10.25, .1, 1.0, .02, .06, '#4d342b'); g.box('glassl', 8.8, 10.2, 1.0, 2.86, .02, .03, '#5a5648'); [g.box('trim', x-.05, x+.05, .1, 2.9, .02, .07, BM) for x in (8.76, 9.5, 10.24)]; [g.box('trim', 8.76, 10.24, y-.04, y+.04, .02, .07, BM) for y in (1.0, 2.1, 2.86)]
    # левый бок: стойки через 1,2 м, три окна; правый и зад проще
    l, r, b = S(.33, W, 'l'), S(10.28, w0, 'r'), S(10.28, W, 'b'); D = w0-W; ql = [win(l, a, a+.62, 1.0, 2.15, v) for a, v in ((1.95, (.3,)), (5.3, (.5,)), (9.75, (.35,)))]; l.wall('plaster', box(0, y0, D, 3.05), WL, ql, step=.7); H = shapely.union_all([a.buffer(.05) for a in ql])
    for u in (.05, .85, 2.25, 3.4, 4.5, 5.65, 6.7, 8.0, 9.2, 10.4, D-.05):
        for r_ in polys(box(u-.05, y0, u+.05, 3.05).difference(H)): l.prism('trim', r_, 0, .035, BM)
    l.tube('metal', [(0, 2.42, .05), (D, 2.42, .05)], .018, '#8a7f6e', 5); l.tube('zinc', [(D-1.0, 2.8, .4), (D-.25, 2.1, .08), (D-.25, .3, .08)], .05, '#3a302c', 6)
    # правый бок по 46.283500,60.770600 на 215: остеклённый угол крыльца, стойки, окно
    qr = [win(r, 5.82, 6.92, 1.0, 2.15), win(r, 9.7, 10.6, 1.0, 2.15)]; r.wall('plaster', box(1.35, y0, D, 3.05), WL, qr, step=.7); r.box('trim', 0, 1.35, y0, 1.0, .0, .05, '#4d342b'); r.box('glassl', .05, 1.3, 1.0, 2.86, .0, .02, '#5a5648'); [r.box('trim', u-.05, u+.05, y0, 2.95, 0, .06, BM) for u in (.05, .55, 1.32)]; [r.box('trim', 0, 1.35, y-.04, y+.04, 0, .06, BM) for y in (1.0, 2.1, 2.9)]; H = shapely.union_all([a.buffer(.05) for a in qr])
    for u in (2.6, 3.8, 5.0, 6.35, 7.4, 8.6, D-.05):
        for r_ in polys(box(u-.05, y0, u+.05, 3.05).difference(H)): r.prism('trim', r_, 0, .035, BM)
    r.tube('metal', [(1.3, 2.62, .05), (D, 2.62, .05)], .018, '#8a7f6e', 5); b.wall('plaster', Polygon([(10.28-x, y) for x, y in under(P, .33, 10.28, y0, .16).exterior.coords[:-1]]).buffer(0), WL, [], step=.8)
    vault(k, Q, S, P, 0, -12.0, '#b4bec2', 'prof', '#5a4a44', '#4a4f55', .2, cap='#8d989d', gut='#4d3b34')
    # сзади бревенчатая часть под таким же железом, чуть ниже
    B = [(.2, 2.75), (4.4, 5.6), (8.5, 2.75)]; d1 = -18.8; l = S(.6, d1, 'l'); q = [owin(l, (3.6, 4.5, .95, 2.2), '#dfe1dd', '#e6e8e5')]; l.wall('logs', box(0, -.2, W-d1, 2.75), '#7d5c38', q, step=.7); S(8.1, W, 'r').wall('logs', box(0, -.2, W-d1, 2.75), '#7d5c38', [], step=.7); S(8.1, d1, 'b').wall('boards', Polygon([(8.1-x, y) for x, y in under(B, .6, 8.1, -.2, .15).exterior.coords[:-1]]).buffer(0), '#7a5e3e', [], step=.8); vault(k, Q, S, B, -11.9, d1-.35, RF, 'metal', '#5a4a44', '#6b5a48', .16, cap='#8d989d', rib=True)
    chim(k, Q, 3.3, -5.9, .52, 4.9, 6.0, '#b5703c', '#a9b2b5', True); pipech(k, Q, 2.9, -11.3, .42, 4.4, 6.25, '#a9b2b5', '#8f989c'); chim(k, Q, 3.2, -16.2, .5, 4.4, 5.75, '#8a5a42', '#a9b2b5')
    # старая лестница на коньке
    for a, b_ in (((5.2, -2.9), (5.0, -4.6)), ((5.55, -2.9), (5.35, -4.6))): f.tube('boards', [(a[0], 6.75, a[1]), (b_[0], 6.95, b_[1])], .035, '#6a5a48', 4)
    [f.tube('boards', [(5.15+.0, 6.78+.05*i, -3.1-.4*i), (5.5, 6.78+.05*i, -3.1-.4*i)], .025, '#6a5a48', 4) for i in range(4)]


def b5k(k):
    """Красная 5: дом в кремовом сайдинге под бордовой ломаной крышей, слева гараж с бордовыми секционными воротами, сзади поперечное двухэтажное крыло и пристройка с белой дверью под арочным козырьком.
    Решено по 46.283900,60.770420 на 35 (2025-08) вместе со спутником z=21, остаток 0-7 px. Зад и двор видны только сверху."""
    Z = ZB['b5k']; f, Q, S = wall_frame(k, (-1068.06, 1149.28), 124.5, Z); SD, RD, WH, RF, U = '#9f9672', '#4e1f26', '#e8eae6', '#74392f', '#d8d2b8'; w0, W, y0 = -.45, -7.4, .15; P = [(.02, 3.98), (1.22, 6.3), (3.36, 7.92), (5.52, 6.3), (7.08, 4.0)]; g = S(0, w0, 'f')
    def win(g, x0, x1, y0, y1, v=(.38,), dk='#565f60'): q = pvc(g, x0, x1, y0, y1, v, dk, .09, .075, WH); case(g, q, .1, RD); return q
    q = [win(g, 1.45, 2.71, 2.0, 3.14), win(g, 4.26, 5.54, 2.03, 3.17, (.6,)), win(g, 2.93, 3.87, 4.55, 5.44, (.5,), '#6b777b')]; [g.face('cloth', box(a, b, c, d), -.075, '#8d948e') for a, b, c, d in ((1.55, 2.08, 1.85, 3.05), (2.3, 2.08, 2.62, 3.05), (4.36, 2.1, 4.95, 3.08))]
    laps(g, under(P, .47, 6.55, y0, .14), SD, q); g.box('trim', 3.33, 3.4, y0, 7.6, 0, .03, '#d3caa2'); [g.box('trim', u, u+.12, y0, 3.8, 0, .05, RD) for u in (.45, 6.45)]; g.box('concrete', .47, 6.55, -.2, .3, -.05, .05, '#8a857b')
    g.box('trim', 3.22, 3.48, 7.22, 7.46, 0, .04, '#8d8a76'); g.box('metal', 4.48, 4.77, 5.6, 5.9, 0, .16, '#c9ccc6', back=True); g.box('sign', 5.88, 6.24, 2.89, 3.27, .02, .04, '#e9edef'); g.text('sign', '5', 6.06, 2.95, .25, .045, '#25305e', 'serif', maxw=.22); dish(k, Q(.83, w0, 0)[:2], (-.55, -.85), Z+3.35, .31, '#d8dad8')
    # шиферные козырьки над углами
    for a, b in ((.0, 2.1), (4.96, 6.95)): both(k, [Q(a, .12, 3.74), Q(b, .12, 3.74), Q(b, w0, 4.12), Q(a, w0, 4.12)], '#6a3a34', 'slate', U); S(0, .12, 'f').box('trim', a, b, 3.6, 3.74, -.03, .01, '#c9c4b0'); f.quad('trim', (a, 3.62, w0), (b, 3.62, w0), (b, 3.62, .1), (a, 3.62, .1), U)
    l, r, b = S(.47, W, 'l'), S(6.55, w0, 'r'), S(6.55, W, 'b'); laps(l, box(0, y0, w0-W, 4.6), SD, []); laps(r, box(0, y0, w0-W, 4.6), SD, [win(r, 2.2, 3.3, 2.0, 3.15)]); laps(b, Polygon([(6.55-x, y) for x, y in under(P, .47, 6.55, y0, .14).exterior.coords[:-1]]).buffer(0), SD, [])
    vault(k, Q, S, P, 0, -7.7, RF, 'slate', U, '#5b2a2c', .1, cap='#4e2527')
    # гараж слева
    a0, D = -3.25, 6.6; tp = lambda u: 3.52+.16*(u+4.4); g = S(0, w0, 'f'); gq = box(-2.62, .3, -.06, 2.88); laps(g, Polygon([(a0, y0), (.47, y0), (.47, tp(.47)-.1), (a0, tp(a0)-.1)]), SD, [gq]); g.edges('trim', gq, -.16, .02, RD, inward=True); case(g, gq, .13, RD, low=False); g.face('trim', gq, -.14, '#5e1b22'); [g.box('metal', -2.62, -.06, y, y+.018, -.14, -.125, '#3d1117') for y in np.arange(.42, 2.88, .13)]; g.box('trim', a0, a0+.12, y0, tp(a0)-.1, 0, .05, RD); g.box('metal', -.55, -.2, 3.3, 3.36, 0, .3, '#4a4a4a', back=True)
    gl = S(a0, w0-D, 'l'); ql = [pvc(gl, a, a+1.28, 2.24, 2.92, (), '#66706c', .08, .07, WH) for a in (D-2.6, D-4.98)]; [case(gl, a, .12, RD) for a in ql]; laps(gl, box(0, y0, D, tp(a0)-.1), SD, ql); gl.box('trim', D-.12, D, y0, tp(a0)-.1, 0, .05, RD); laps(S(.47, w0-D, 'b'), box(0, y0, .47-a0, tp(a0)-.1), SD, []); both(k, [Q(-4.4, 0, tp(-4.4)), Q(.45, 0, tp(.45)), Q(.45, -7.2, tp(.45)), Q(-4.4, -7.2, tp(-4.4))], '#8d2f3d', 'metal', U); S(0, 0, 'f').prism('trim', Polygon([(-4.4, tp(-4.4)-.14), (.1, tp(.1)-.14), (.1, tp(.1)+.02), (-4.4, tp(-4.4)+.02)]), -.03, .01, RD); S(-4.4, -7.2, 'l').box('trim', 0, 7.2, tp(-4.4)-.14, tp(-4.4)+.02, -.03, .01, RD)
    # поперечное крыло в два этажа, конёк вдоль улицы
    d0, d1, x0, x1, E2, zr = -8.0, -11.6, .3, 9.55, 6.95, 8.2; dm = (d0+d1)/2; g = S(0, d0, 'f'); q = [win(g, 7.6, 8.75, 5.15, 6.2, (.5,)), win(g, 7.65, 8.8, 2.3, 3.2, (.5,))]; laps(g, box(x0, y0, x1, E2), SD, q); g.box('trim', x1-.12, x1, y0, E2, 0, .05, RD); r = S(x1, d0, 'r'); W2 = d0-d1; laps(r, Polygon([(0, y0), (W2, y0), (W2, E2), (W2/2, zr-.15), (0, E2)]), SD, []); gl = S(x0, d1, 'l'); ql = [win(gl, .65, 1.6, 5.15, 6.2, (.5,)), win(gl, .75, 1.2, 3.1, 3.65, ())]; laps(gl, Polygon([(0, y0), (W2, y0), (W2, E2), (W2/2, zr-.15), (0, E2)]), SD, ql); laps(S(x1, d1, 'b'), box(0, y0, x1-x0, E2), SD, [win(S(x1, d1, 'b'), u, u+1.2, y, y+1.1, (.5,)) for u in (1.6, 5.6) for y in (2.0, 5.0)])
    both(k, [Q(x0-.3, d0+.4, E2+.02), Q(x1+.4, d0+.4, E2+.02), Q(x1+.4, dm, zr), Q(x0-.3, dm, zr)], '#6a3a34', 'slate', U); both(k, [Q(x1+.4, d1-.4, E2+.02), Q(x0-.3, d1-.4, E2+.02), Q(x0-.3, dm, zr), Q(x1+.4, dm, zr)], '#a9b3b7', 'metal', U); ridge(k, Q(x0-.3, dm, zr), Q(x1+.4, dm, zr), '#4e2527', .07); S(0, d0+.4, 'f').box('trim', x0-.3, x1+.4, E2-.1, E2+.03, -.03, .01, '#cfcab6'); g = S(x1+.4, d0+.4, 'r'); w = W2+.8; g.prism('trim', Polygon([(0, E2-.12), (w/2, zr-.14), (w, E2-.12), (w, E2+.02), (w/2, zr+.02), (0, E2+.02)]), -.03, .01, RD); both(k, [Q(x0, -7.4, 4.3), Q(x1, -7.4, 4.3), Q(x1, d0, 4.5), Q(x0, d0, 4.5)], '#6a3a34', 'slate', U) if False else None
    pipech(k, Q, 6.05, dm+.1, .4, 7.8, 8.75, '#9ea6a8', '#7f878a')
    # пристройка с белой дверью
    d2 = -6.2; g = S(0, d2, 'f'); dq = box(9.38, .35, 10.2, 2.98); tp2 = lambda u: 3.72-.14*(u-9.3); laps(g, Polygon([(9.1, y0), (11.2, y0), (11.2, tp2(11.2)-.1), (9.1, tp2(9.1)-.1)]), SD, [dq]); g.face('trim', dq, -.05, WH); g.edges('trim', dq, -.06, 0, WH, inward=True); g.face('glassl', box(9.52, 1.7, 10.06, 2.8), -.045, '#4a5254'); case(g, dq, .06, WH, low=False); g.box('trim', 11.1, 11.2, y0, tp2(11.2)-.1, 0, .05, RD)
    laps(S(11.2, d2, 'r'), box(0, y0, 5.2, tp2(11.2)-.1), SD, [win(S(11.2, d2, 'r'), 1.8, 3.2, 1.6, 2.8, (.5,))]); laps(S(11.2, -11.4, 'b'), box(0, y0, 2.0, 3.3), SD, []); laps(S(9.1, d0, 'l'), box(0, y0, d2-d0, 3.5), SD, []); both(k, [Q(8.95, d2+.35, tp2(8.95)), Q(11.5, d2+.35, tp2(11.5)), Q(11.5, -11.6, tp2(11.5)), Q(8.95, -11.6, tp2(8.95))], '#b9c0c0', 'metal', U); S(0, d2+.35, 'f').prism('trim', Polygon([(8.95, tp2(8.95)-.12), (11.5, tp2(11.5)-.12), (11.5, tp2(11.5)+.02), (8.95, tp2(8.95)+.02)]), -.03, .01, '#d9dcd8')
    n = 9; A = [(9.79+.78*math.cos(t), 3.05+.42*math.sin(t)) for t in np.linspace(0, math.pi, n)]
    for (u, h), (v, i_) in zip(A, A[1:]): both(k, [Q(v, d2, i_), Q(u, d2, h), Q(u, d2+.85, h), Q(v, d2+.85, i_)], '#b4532f', 'metal', '#a34a2a')
    [S(0, d2+.85, 'f').tube('metal', [(u, h, 0) for u, h in A], .02, '#2c2a2a', 5)]; [g.tube('metal', [(9.79+sg*.78, 3.05, .8), (9.79+sg*.78, 3.0, .05), (9.79+sg*.74, 2.5, .03)], .018, '#2c2a2a', 5) for sg in (-1, 1)]


def b7k(k):
    """Красная 7: тёмный сруб под серым шифером торцом к улице, белые наличники, сбоку голубая веранда; за ним второй дом выше, обшит бирюзовой доской, с ржавым навесом по боку. Во дворе новый дровяник из рыжих реек.
    Решено по 46.284350,60.770280 на 35 и 46.283900,60.770420 на 125 (2025-08) вместе со спутником z=21, остаток до 18 px. Левый бок и зад видны только сверху."""
    Z = ZB['b7k']; f, Q, S = wall_frame(k, (-1049.46, 1137.14), 133.25, Z); LG, RD, WH, TQ, U = '#473c31', '#5a2f22', '#dfe2de', '#3f9a97', '#4a3a30'; SL = '#c0ae95'; P = [(-.02, 3.12), (3.0, 5.7), (6.03, 2.56)]; w0, W = -.45, -8.3; g = S(0, w0, 'f')
    q = [owin(g, (.95, 1.95, .75, 2.4), WH, '#c9ccc6'), owin(g, (3.35, 4.35, .75, 2.3), WH, '#c9ccc6')]; g.wall('logs', box(.35, -.2, 5.7, 2.75), LG, q, step=.6); logends(g, 5.35, 0, 2.7, '#5a4c3e') if False else [g.box('logs', u-.13, u+.13, y+.02, y+.25, 0, .16 if i_ % 2 else .1, '#5d5042') for u in (.38, 5.66) for i_, y in enumerate(np.arange(.0, 2.6, .27))]
    aw = box(2.2, 4.12, 2.86, 4.88); A = under(P, .35, 5.7, 2.75, .12); g.wall('boards', A, '#5d4a38', [aw], step=.6); weather(g, 5.7, 2.8, 4.9, 71, ('#6b5540', '#4f3f31', '#7a5f45'), [aw, Polygon([(0, 2.5), (.35, 2.9), (3.0, 5.5), (0, 5.6)]), Polygon([(3.0, 5.5), (6, 2.5), (6, 6), (3, 6)])], 26, .16) if False else None
    g.edges('trim', aw, -.06, .02, WH, inward=True); g.prism('trim', aw.buffer(.07, join_style=2).difference(aw), 0, .04, '#b9b9ae'); g.face('glassl', aw, -.05, '#5a625f'); g.box('trim', 2.5, 2.55, 4.12, 4.88, -.05, 0, '#b9b9ae'); g.box('boards', .3, 5.8, 2.7, 2.86, 0, .4, RD, step=2); g.prism('metal', Polygon([(.8, 2.88), (2.4, 2.88), (2.4, 3.75), (1.3, 3.75)]), .0, .02, '#6a3628')
    l, r, b = S(.35, W, 'l'), S(5.7, w0, 'r'), S(5.7, W, 'b'); D = w0-W; qr = [owin(r, (.35, 1.2, .75, 2.25), WH, '#c9ccc6'), owin(r, (3.2, 4.05, .75, 2.25), WH, '#c9ccc6')]; r.wall('logs', box(0, -.2, D, 2.75), LG, qr, step=.6); [r.box('logs', u-.13, u+.13, y+.02, y+.25, 0, .16 if i_ % 2 else .1, '#5d5042') for u in (.05, 4.95) for i_, y in enumerate(np.arange(.0, 2.4, .27))]; r.tube('metal', [(0, 2.5, .3), (D, 2.55, .3)], .06, '#6b4030', 6); [r.tube('metal', [(.05, 2.45, .3), (.05, .2, .25)], .035, '#6b4030', 5)]
    l.wall('logs', box(0, -.2, D, 3.0), LG, [owin(l, (2.0, 2.9, .8, 2.3), WH, '#c9ccc6'), owin(l, (5.2, 6.1, .8, 2.3), WH, '#c9ccc6')], step=.7); b.wall('boards', Polygon([(5.7-x, y) for x, y in under(P, .35, 5.7, -.2, .12).exterior.coords[:-1]]).buffer(0), LG, [], step=.8); vault(k, Q, S, P, 0, -8.55, SL, 'slate', U, RD, .2, cap='#a7adae')
    chim(k, Q, 2.95, -5.3, .55, 5.0, 6.45, '#b9ab98', '#6a3a2a'); pipech(k, Q, 3.7, -7.0, .36, 4.6, 6.3, '#7f8a90', '#6d777c'); f.tube('metal', [(2.2, 4.9, -1.6), (2.2, 7.6, -1.6), (2.35, 7.85, -1.6), (2.7, 7.9, -1.6), (2.9, 7.65, -1.6)], .035, '#3b3f42', 6); aerial(k, Q, 3.3, -.8, 5.4, 6.9, 60)
    # голубая верандочка сбоку
    x0, x1, d0, d1 = 5.7, 7.2, -5.5, -8.6; BL = '#4f7fa6'; g = S(x1, d0, 'r'); g.wall('boards', box(0, -.1, 2.0, .9), BL, [], step=.7); g.face('glassl', box(0, .9, 2.0, 1.95), -.02, '#5f6d72'); [g.box('trim', u-.03, u+.03, .9, 1.95, -.03, .02, '#d9ddd9') for u in np.linspace(.03, 1.97, 6)]; [g.box('trim', 0, 2.0, y-.03, y+.03, -.03, .02, '#d9ddd9') for y in (.92, 1.45, 1.93)]; g.box('boards', 2.05, 3.1, -.1, 1.95, -.02, .02, '#2f6f9e'); [g.box('boards', u, u+.1, -.1, 2.05, 0, .05, BL) for u in (2.0, 3.0)]; g = S(x0, d0, 'f'); g.wall('boards', box(0, -.1, 1.5, 2.1), BL, [], step=.7); g.face('glassl', box(.2, .95, 1.3, 1.85), .01, '#5f6d72'); [g.box('trim', u-.03, u+.03, .95, 1.85, .0, .03, '#d9ddd9') for u in (.2, .75, 1.3)]
    both(k, [Q(x1+.35, d0+.3, 1.98), Q(x1+.35, d1-.1, 1.98), Q(x0, d1-.1, 2.45), Q(x0, d0+.3, 2.45)], '#8a4a35', 'metalrust', U)
    # второй дом: бирюзовая доска, ржавый навес по боку
    P2_ = [(-1.7, 3.0), (2.3, 5.86), (6.35, 3.02)]; e0, e1 = -8.75, -15.6; g = S(0, e0, 'f'); g.wall('boardsv', under(P2_, -1.3, 6.0, -.2, .12), '#5a4a3b', [], step=.7); g.wall('boardsv', box(6.0, -.1, 7.6, 2.5), TQ, [], step=.7); r = S(7.6, e0, 'r'); rq = [box(4.6, 1.05, 6.6, 2.15)]; r.wall('boardsv', box(0, -.1, 6.7, 2.45), TQ, rq, step=.7); r.face('glassl', rq[0], -.03, '#7f8c8a'); [r.box('trim', u-.03, u+.03, 1.05, 2.15, -.04, .03, '#d5d8d2') for u in np.linspace(4.62, 6.58, 7)]; r.box('boards', 1.5, 2.45, -.1, 2.0, 0, .04, '#48a5a1'); r.box('trim', .9, 1.3, 1.45, 1.95, 0, .03, '#d5d8d2'); r.box('boards', 2.7, 2.95, -.1, 2.35, 0, .05, '#2f8380')
    S(-1.3, e1+.3, 'l').wall('boardsv', box(0, -.2, 6.5, 3.2), TQ, [owin(S(-1.3, e1+.3, 'l'), (2.4, 3.4, .9, 2.3), WH, '#c9ccc6')], step=.7); S(6.0, e1+.3, 'b').wall('boardsv', Polygon([(6.0-x, y) for x, y in under(P2_, -1.3, 6.0, -.2, .12).exterior.coords[:-1]]).buffer(0), TQ, [], step=.8); S(6.0, e0, 'r').wall('boardsv', box(0, 2.2, 6.6, 3.1), TQ, [], step=.8)
    vault(k, Q, S, P2_, -8.35, e1-.1, SL, 'slate', U, '#4a3f36', .2, cap='#a7adae'); tin(k, [Q(8.05, -8.6, 2.42), Q(8.05, -15.0, 2.42), Q(6.1, -15.0, 3.0), Q(6.1, -8.6, 3.0)], '#7f3f2e', U); S(8.05, -8.6, 'r').box('trim', 0, 6.4, 2.28, 2.42, -.03, .01, '#c9c6ba', step=2); chim(k, Q, 3.35, -12.1, .5, 4.6, 6.3, '#a4553c'); both(k, [Q(8.6, -11.4, 2.15), Q(8.6, -12.9, 2.15), Q(7.6, -12.9, 2.4), Q(7.6, -11.4, 2.4)], '#7f3f2e', 'metalrust', U)
    # дровяник из реек с просветами, односкатный
    d, a, b_, dp = -5.0, 11.85, 16.85, 3.6; OC = '#b0793c'; h = lambda u: 3.62-.125*(u-a); g = S(0, d, 'f'); [g.box('boards', u, u+.13, .15, h(u)-.12, 0, .03, OC, back=True) for u in np.arange(a+.18, b_-.1, .205)]; [f.box('boards', u-.07, u+.07, -.1, h(u)-.1, d-e-.07, d-e+.07, '#8a5a2a', back=True) for u in (a, (a+b_)/2, b_) for e in (0.05, dp)]; [g.box('boards', a, b_, y, y+.12, -.08, 0, '#8a5a2a', back=True) for y in (.35, 1.7)]
    for x in (a, b_):
        g = S(x, d, 'r'); [g.box('boards', u, u+.13, .15, h(x)-.12, 0, .03, OC, back=True) for u in np.arange(.15, dp, .205)]
    S(b_, d-dp, 'b').wall('boards', box(0, 0, b_-a, 2.85), OC, [], step=.8); rr = np.random.default_rng(3); [f.box('logs', a+.2+(b_-a-.4)*(i_ % 24)/24, a+.2+(b_-a-.4)*(i_ % 24+.9)/24, .2+.2*(i_//24), .38+.2*(i_//24), d-1.6, d-.9, ('#a58a63', '#c0a57c', '#8f7450')[int(rr.integers(3))]) for i_ in range(24*7)]
    tin(k, [Q(10.95, d+.5, h(10.95)+.12), Q(17.85, d+.5, h(17.85)+.12), Q(17.85, d-dp-.4, h(17.85)+.12), Q(10.95, d-dp-.4, h(10.95)+.12)], '#aeb6b9', '#9a7a50'); S(0, d+.5, 'f').prism('metal', Polygon([(10.95, h(10.95)-.03), (17.85, h(17.85)-.03), (17.85, h(17.85)+.13), (10.95, h(10.95)+.13)]), -.02, .01, '#c3c9cb')


def b3k(k):
    """Красная 3: тёмный бревенчатый дом с мансардой под ломаной крышей из серого железа, белые окна, рыжая труба по стене; прежний дом перед ним (белый шифер на спутнике) в 2025 году уже снесён.
    Решено по 46.283900,60.770420 на 35 (2025-08) вместе со спутником z=21. Бока и зад видны только сверху."""
    Z = ZB['b3k']; f, Q, S = wall_frame(k, (-1078.12, 1173.55), 130.2, Z); LG, WH, U, RF = '#5a4a3a', '#e6e8e4', '#5a4636', '#a9b5bb'; P = [(-.45, 3.6), (.55, 6.2), (3.42, 8.5), (6.55, 6.3), (7.75, 3.9)]; w0, W = -.5, -8.8; g = S(0, w0, 'f')
    def win(g, x0, x1, y0, y1, v): q = pvc(g, x0, x1, y0, y1, v, '#6d7470', .08, .07, WH); case(g, q, .05, WH); return q
    q = [win(g, 1.85, 3.18, 1.8, 2.95, (.38,)), win(g, 5.2, 6.62, 1.85, 2.98, (.62,)), win(g, 3.18, 5.02, 4.55, 5.88, (.34, .67))]; [g.face('cloth', box(a, b, c, d), -.07, h) for a, b, c, d, h in ((3.28, 4.65, 3.75, 5.75, '#b0705a'), (4.45, 4.65, 4.92, 5.75, '#b0705a'), (2.45, 1.9, 3.08, 2.85, '#aab0a8'))]
    A = under(P, .66, 7.3, .55, .12); g.wall('boards', A, LG, q, step=.6); no = [Polygon([(-1, .5), (.66, .5), (.66, 6.0), (3.42, 8.3), (3.42, 9), (-1, 9)]), Polygon([(8.5, .5), (7.3, .5), (7.3, 4.6), (6.5, 6.1), (3.42, 8.3), (3.42, 9), (8.5, 9)])]; weather(g, 7.4, .6, 7.9, 33, ('#4a3d31', '#6e5a43', '#3f342a', '#7a6246', '#564636'), [*q, *no], 170, .17); g.box('brick', .66, 7.3, -.2, .55, -.05, .04, '#a4604a', step=2)
    g.tube('trim', [(6.95, 2.95, .55), (6.95, 3.0, .12), (6.95, 6.65, .12)], .09, '#c0622f', 9); g.tube('trim', [(6.95, 2.98, .12), (7.5, 2.98, .12)], .08, '#c0622f', 8)
    r, l, b = S(7.3, w0, 'r'), S(.66, W, 'l'), S(7.3, W, 'b'); D = w0-W; r.wall('boards', box(0, .55, D, 4.6), LG, [win(r, 2.0, 3.2, 1.8, 2.95, (.5,))], step=.7); l.wall('boards', box(0, .55, D, 5.2), LG, [win(l, 2.0, 3.2, 1.8, 2.95, (.5,)), win(l, 5.4, 6.6, 1.8, 2.95, (.5,))], step=.7); b.wall('boards', Polygon([(7.3-x, y) for x, y in A.exterior.coords[:-1]]).buffer(0), LG, [win(b, 2.6, 4.2, 4.6, 5.9, (.5,))], step=.8); [S(u, d, s).box('brick', 0, w, -.2, .55, -.05, .04, '#a4604a', step=2) for u, d, s, w in ((7.3, w0, 'r', D), (.66, W, 'l', D), (7.3, W, 'b', 6.64))]
    vault(k, Q, S, P, -.05, -9.2, RF, 'metal', '#8a7256', '#7a7f80', .1, cols=['#9aa7ae', '#a4b1b8', '#a9b6bd', '#b3bfc5'], cap='#8d999f', rib=True)
    # слуховое окно в правом скате и пристройка под железом за углом
    g = S(7.12, -5.2, 'r'); g.box('boards', 0, 1.15, 5.25, 5.95, -.7, 0, '#5a4636', back=True); g.face('glassl', box(.15, 5.35, 1.0, 5.85), .01, '#7a5a4a'); g.prism('trim', box(.1, 5.3, 1.05, 5.9).difference(box(.18, 5.38, .97, 5.82)), 0, .03, WH); both(k, [Q(7.35, -5.05, 6.0), Q(7.35, -6.5, 6.0), Q(6.35, -6.5, 6.45), Q(6.35, -5.05, 6.45)], RF, 'metal', U)
    x0, x1, d0, d1 = 7.3, 12.0, -2.1, -8.6; S(x0, d0, 'f').wall('boards', Polygon([(0, .1), (x1-x0, .1), (x1-x0, 2.3), (0, 3.4)]), '#6a5844', [], step=.7); S(x1, d0, 'r').wall('boards', box(0, .1, d0-d1, 2.3), '#6a5844', [win(S(x1, d0, 'r'), 2.4, 3.6, 1.0, 1.95, (.5,))], step=.7); S(x1, d1, 'b').wall('boards', Polygon([(0, .1), (x1-x0, .1), (x1-x0, 3.4), (0, 2.3)]), '#6a5844', [], step=.7); tin(k, [Q(x1+.25, d0+.2, 2.3), Q(x1+.25, d1-.3, 2.3), Q(x0-.2, d1-.3, 3.6), Q(x0-.2, d0+.2, 3.6)], '#b3bfc5', U); f.box('concrete', 4.6, 6.2, -.1, .3, w0, .4, '#9a948a', back=True)


def b41n(k):
    """Коммунальная 41: низкий дом, обшитый бирюзовой доской, под ржавой железной крышей, белые наличники, кирпичная труба.
    Решено издали по 46.285031,60.769978 на 355 (2025-08, 70 м) и контуру карты: размеры верны до 0,3 м, торец к Коммунальной и зад не видны."""
    Z = ZB['b41n']; f, Q, S = wall_frame(k, (-971.8, 1142.5), 133.63, Z); TQ, WH, U = '#62a898', '#e4e7e2', '#6a5546'; x0, x1, D, E = 3.45, 12.9, 7.6, 3.85; q = [owin(f, (a, a+1.15, 1.75, 3.5), WH, '#d9dcd6') for a in (4.95, 7.95, 10.9)]; f.wall('boards', box(x0, .1, x1, E), TQ, q, step=.6); f.box('concrete', x0, x1, -.7, .35, -.05, .06, '#8a8278', step=2); [f.box('boards', u-.1, u+.1, .1, E, 0, .06, '#d9ddd6') for u in (x0+.1, x1-.1)]
    r, l, b = S(x1, 0, 'r'), S(x0, -D, 'l'), S(x1, -D, 'b'); [g.box('concrete', 0, w, -.7, .35, -.05, .06, '#8a8278', step=2) for g, w in ((r, D), (l, D), (b, x1-x0))]; P = [(-.45, 3.75), (D/2, 6.62), (D+.45, 3.75)]; G_ = under(P, 0, D, .1, .12); r.wall('boards', G_, TQ, [owin(r, (1.1, 2.25, 1.75, 3.5), WH, '#d9dcd6'), owin(r, (4.9, 6.05, 1.75, 3.5), WH, '#d9dcd6'), owin(r, (3.35, 4.25, 4.5, 5.5), WH, '#d9dcd6')], step=.6); l.wall('boards', G_, TQ, [], step=.7); b.wall('boards', box(0, .1, x1-x0, E), TQ, [owin(b, (2.0, 3.1, 1.75, 3.5), WH, '#d9dcd6')], step=.7)
    zr = 6.62; RF = '#8a4a33'; tin(k, [Q(x0-.35, .45, 3.75), Q(x1+.45, .45, 3.75), Q(x1+.45, -D/2, zr), Q(x0-.35, -D/2, zr)], RF, U); tin(k, [Q(x1+.45, -D-.45, 3.75), Q(x0-.35, -D-.45, 3.75), Q(x0-.35, -D/2, zr), Q(x1+.45, -D/2, zr)], RF, U); ridge(k, Q(x0-.35, -D/2, zr), Q(x1+.45, -D/2, zr), '#6e3b2a', .05); S(0, .45, 'f').box('trim', x0-.35, x1+.45, 3.6, 3.75, -.03, .0, '#d5d8d0', step=2); g = S(x1+.45, .45, 'r'); g.prism('trim', Polygon([(0, 3.58), (D/2+.45, zr-.18), (D+.9, 3.58), (D+.9, 3.77), (D/2+.45, zr+.02), (0, 3.77)]), -.03, .0, '#d5d8d0'); chim(k, Q, 7.75, -D/2-.1, .55, 6.0, 7.45, '#c9c3b8')


ZB = dict(b37m=59.8, b10k=60.2, b8k=60.0, b6k=60.0, b5k=60.0, b7k=60.2, b3k=60.4, b41n=59.8)                                                             # высота земли у стены, над морем
ALL = [b37m, b10k, b8k, b6k, b5k, b7k, b3k, b41n]
for _f in ALL: _f.abs = True
NAMES = {}                                                                       # подписи домов, которых нет в OSM
NEG = dict(b37m=95071872, b10k=95071967, b8k=95071977, b6k=95071923, b5k=95935868, b7k=95935878, b3k=95935885, b41n=95935859)                                                         # номер OSM или, если дома нет на карте, номер из outlines.json
