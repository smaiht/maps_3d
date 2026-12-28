"""Советский проспект 64 (бывшие архиерейские палаты, диспансер) и угловая церковь Алексея митрополита.
Снято 28.12.2026: контуры по спутнику Яндекса z=20, размеры решены по панорамам 2025 с набережной (46.298531,60.759847; 46.298964,60.759665),
от соборов (46.298556,60.760573; 46.299136,60.760777) и с Советского (46.299881,60.760848). Высоты здесь сразу от уровня моря: низы стен у набережной и у соборов разные."""
from kit import *
from houses2 import hip, chim, row

WR, WL = '#f1efe9', '#ece4d2'; MT, RD = '#b3bcc1', '#74483c'; WF = '#e4e2da'; BR = '#7a3a22'


def P2(*q): return [np.array(p, float) for p in q]


def roof(k, R, z, h, o, col, hips=(1, 1), mat='metal', soff='#d8d2c4'):
    """Крыша над четырёхугольником R=(a, b, c, d): конёк вдоль ab, hips = вальмы у концов ad и bc, 0 = щипец."""
    a, b, c, d = P2(*R); t = (b-a)/np.hypot(*(b-a)); m = Polygon([a, b, c, d]); s = 1 if Polygon([a, b, c]).exterior.is_ccw else -1
    q = list(shapely.Polygon([a, b, c, d]).buffer(o, join_style=2).exterior.coords)[:4]; q = [np.array(min(q, key=lambda v: np.hypot(*(np.array(v)-p)))) for p in (a, b, c, d)]; a, b, c, d = q
    u, v = (a+d)/2, (b+c)/2; w = float(np.hypot(*(d-a))/2); L = float(np.hypot(*(v-u))); e0, e1 = u+(v-u)/L*(w if hips[0] else 0), v-(v-u)/L*(w if hips[1] else 0); V = lambda p, y: np.array([p[0], p[1], y]); f = Frame(k, (0, 0), (1, 0), 0)
    def face(*p):
        p = [np.array(x) for x in p]; n = np.cross(p[1]-p[0], p[2]-p[0]); n /= np.linalg.norm(n)
        if n[2] < 0: p = p[::-1]; n = -n
        x = np.cross([0, 0, 1.], n); x /= np.linalg.norm(x)+1e-9; y = np.cross(n, x); k_ = [[float((r-p[0])@x), float((r-p[0])@y)] for r in p]; raw(k, mat, p, n, col, k_)
    sl = math.hypot(w, h)
    face(V(a, z), V(b, z), V(e1, z+h), V(e0, z+h)); face(V(c, z), V(d, z), V(e0, z+h), V(e1, z+h))
    for i, (p, r, e) in enumerate(((d, a, e0), (b, c, e1))):
        if hips[i]: face(V(p, z), V(r, z), V(e, z+h))
    for p, r in ((a, b), (b, c), (c, d), (d, a)):                                               # подшивка свеса и кромка
        g = Frame(k, *((p, r-p) if s < 0 else (r, p-r)), 0); l = float(np.hypot(*(r-p))); g.box('zinc', 0, l, z-.1, z+.03, -.02, .02, '#8d979c', step=4)
    return e0, e1


def raw(k, mat, p, n, col, uv):
    """Плоский многоугольник в координатах мира."""
    f = Frame(k, (0, 0), (1, 0), 0)                                                             # t = +x, n = (0, -1): мир (x, y, z) -> (x, z, -y)
    L = [(q[0], q[2], -q[1]) for q in p]; N = [(n[0], n[2], -n[1])]*len(p); f.raw(mat, L, N, [[0, i, i+1] for i in range(1, len(p)-1)], col, uv=uv, dirt=0)


def sash(f, x, y, w, h, frame=WF, rise=0., case=WR, mat='plaster', d=None, rows=(.33,), cw=.2):
    """Окно в плоской белой раме с сандриком, как на стене к набережной."""
    g = window(f, x, y, w, h, rise, 2, rows, frame=frame, depth=.28, sill=None, dark=d, reveal=case)
    if cw: f.bevel(mat, box(x-w/2-cw, y-.1, x+w/2+cw, y+h+.16).difference(g), 0, .07, .02, case); f.mould(mat, [(.05, y+h+.14), (.13, y+h+.18), (.15, y+h+.25), (0, y+h+.27)], x-w/2-cw-.05, x+w/2+cw+.05, case)
    return g


def leaf(f, x, y, w, h, col, z=-.25, mat='boardp', rev=WR):
    g = box(x-w/2, y, x+w/2, y+h); f.edges('plaster', g, z, 0, rev, inward=True); f.prism(mat, g, z-.02, z+.05, col); f.box('plaster', x-w/2-.25, x+w/2+.25, y-.3, y-.02, 0, .7, '#8a7a66'); return g


def octo(f, r, y0, y1, col, mat, x=0., z=0., r1=None):
    """Восьмигранный ярус башни."""
    r1 = r1 or r; A = np.radians(np.arange(8)*45+22.5)
    for a, b in zip(A, A+math.pi/4): f.quad(mat, (x+r*math.cos(b), y0, z+r*math.sin(b)), (x+r*math.cos(a), y0, z+r*math.sin(a)), (x+r1*math.cos(a), y1, z+r1*math.sin(a)), (x+r1*math.cos(b), y1, z+r1*math.sin(b)), col)


def b64(k):
    # --- корпус к набережной: u от угла у церкви вправо, 60,5 м
    A0, A1 = P2((-266.05, -11.75), (-224.6, -56.1)); B0 = 59.9; t = (A1-A0)/np.hypot(*(A1-A0)); n = np.array([t[1], -t[0]]); W = 16.6; L = float(np.hypot(*(A1-A0))); f = Frame(k, A0, t, B0); H = []; E = 7.6; cut = 47.5
    for u in (1.25, 3.2, 6.2, 7.95, 10.6, 13.17, 15.05, 17.5, 20.0, 22.3, 24.7, 26.4, 29.2, 31.45, 33.65, 36.2, 38.7, 41.3, 44.1, 46.5): H.append(sash(f, u, 4.5, 1.0, 1.75))
    H2 = [sash(f, u, 4.6, 1.02, 1.85, BR) for u in (48.8, 51.1, 53.4, 56.15, 58.6)]
    arc = arch(7.7, -1.2, 4.95, 4.4, 1.75, 20); H.append(arc); f.edges('plaster', arc, -W, 0, '#d9d5ca', inward=True); f.sweep('plaster', [(0, 0), (.06, 0), (.06, .28), (0, .28)], arc_path(7.7, -1.2, 4.95, 4.4, 1.75, 20), WR)
    H += [leaf(f, 13.13, .0, 1.2, 2.05, '#c08a34'), leaf(f, 23.27, .0, 1.2, 2.05, '#c08a34'), leaf(f, 39.4, .0, 1.15, 2.1, '#a04a26')]
    for u in (16.0, 25.7, 30.1, 36.3, 42.35): H.append(window(f, u, 1.3, .84, .47, 0, 2, (), frame='#6d5a44', depth=.35, sill=None, reveal=WR))
    H2 += [window(f, u, 1.0, 1.08, 1.75, 0, 2, (.33,), frame='#6b4524', depth=.25, sill=None, reveal='#d2d1cc') for u in (50.95, 53.42, 56.25)]
    f.wall('plaster', box(0, -.2, cut, E-.55), WR, H, step=.9); f.wall('plaster', box(cut, -.2, L, E-.55), '#d3d2ce', H2, step=.9)
    f.wall('plaster', box(0, -2.4, L, -.2), '#c9c6bc', [arc], z=.06, step=2); f.wall('plaster', box(cut, -.2, L, .55), '#bfc0be', z=.05, step=2)
    for x0, x1 in ((10.4, L),): f.mould('plaster', [(0, 2.85), (.1, 2.9), (.13, 3.02), (.05, 3.08), (0, 3.12)], x0, x1, WR); f.box('zinc', x0, x1, 3.12, 3.15, 0, .15, '#6b5d55', step=4)
    f.mould('plaster', [(.02, E-.7), (.08, E-.66), (.08, E-.5), (.2, E-.4), (.22, E-.28), (.36, E-.15), (.4, E-.02), (0, E)], 0, L, WR); f.wall('plaster', box(0, E-.56, L, E), WR, step=2)
    c, hw = 28.0, 6.85; X = np.linspace(-1, 1, 41); Y = E+.02+3.35*(1-np.abs(X))**1.08*(1-.0*X); cp = list(zip(c+X*hw, Y)); sm = arch(c, E+.12, 4.4, 2.1, 2.1, 22)      # фронтон с полукруглым окном
    ped = Polygon([(c-hw, E), *cp, (c+hw, E)]).buffer(0); f.wall('plaster', ped, WR, [window(f, c, E+.12, 4.4, 2.1, 2.1, 7, (.3, .55, .78), frame=WF, depth=.25, sill=None, reveal=WR)], z=.02, step=.8)
    f.sweep('plaster', [(0, .14), (.07, .14), (.07, .3), (0, .3)], arc_path(c, E+.12, 4.4, 2.1, 2.1, 22), WR); f.sweep('plaster', [(.0, -.5), (.12, -.48), (.16, -.3), (.34, -.2), (.4, .02), (0, .05)][::-1], cp, WR)
    Vw = lambda x, y, z: tuple(np.append(A0+t*x+n*z, B0+y)); 
    for s in (-1, 1):                                                                           # крыша за фронтоном
        q = [Vw(c+s*hw*1.03, E+.05, .45), Vw(c, E+3.5, .45), Vw(c, E+3.5, -8.0), Vw(c+s*hw*1.03, E+.05, -.4)]; e1, e2 = np.subtract(q[1], q[0]), np.subtract(q[2], q[0]); m = np.cross(e1, e2); m /= np.linalg.norm(m); m = m if m[2] > 0 else -m
        q = q if np.dot(np.cross(e1, e2), m) > 0 else q[::-1]; raw(k, 'metal', [np.array(p) for p in q], m, MT, [(0, 0), (7, 0), (7, 8), (0, 8)])
    R = lambda u, v: A0+t*u-n*v; cw = R(0, W), R(L, W)
    g = Frame(k, R(L, W), -t, B0+.6); HH = []                                                      # к двору: не видно, окна по шагу
    for u in np.arange(2.2, L-9, 2.6): HH.append(sash(g, u, 4.0, 1.0, 1.75)); HH.append(sash(g, u, .75, 1.0, 1.6))
    arc2 = arch(L-7.7, -1.6, 4.95, 4.2, 1.75, 20); HH = [h for h in HH if not h.intersects(arc2.buffer(.3))]+[arc2]
    g.wall('plaster', box(0, -1.2, L, E-.6), WR, HH, step=1.2); g.box('plaster', 0, L, E-1.0, E-.6, 0, .25, WR, step=3)
    g = Frame(k, R(L, 0), -n, B0); HH = [sash(g, u, 4.6, 1.0, 1.8, BR) for u in (3.2, 6.4, 10.0, 13.2)]; g.wall('plaster', box(0, -2, W, E), '#d3d2ce', HH, step=1.2); g.box('plaster', 0, W, E-.4, E, 0, .3, WR, step=3)
    z = B0+E+.05; roof(k, (R(-2, 0), R(50, 0), R(50, W), R(-2, W)), z, 4.0, .45, MT, (0, 0)); roof(k, (R(50, 0), R(L, 0), R(L, W), R(50, W)), z, 4.0, .45, RD, (0, 1), 'metal')
    for u, v in ((13, 5), (20, 11), (33, 5.5), (40, 11.5), (46, 5)): q = Frame(k, R(u, v), t, B0); chim(q, 0, 0, E+1.6, E+4.4, .6)
    # красный сарай у правого угла и низкая пристройка с воротами
    q = Frame(k, R(L, .3), t, B0); q.box('boardsv', .1, 3.4, -.6, 2.35, -4.5, .0, '#8c3f22', back=True); q.quad('metalred', (-.1, 2.35, .45), (3.7, 2.35, .45), (3.3, 3.5, -1.2), (.3, 3.5, -1.2), '#6e4a3c', dirt=0); q.quad('metalred', (3.7, 2.35, .45), (3.7, 2.35, -4.5), (3.3, 3.5, -4), (3.3, 3.5, -1.2), '#6e4a3c', dirt=0)
    q = Frame(k, R(L, 6.5), t, B0+.2); hh = [leaf(q, 6.3, .0, 2.3, 2.6, '#8c3f22')]; q.wall('plaster', box(0, -1.2, 11.2, 4.0), '#dddad2', hh, step=1.2); q2 = Frame(k, R(L+11.2, 6.5), -n, B0+.2); q2.wall('plaster', box(0, -1.2, 9.5, 4.0), '#dddad2', step=1.5); q3 = Frame(k, R(L+11.2, 16), -t, B0+.2); q3.wall('plaster', box(0, -1.2, 11.2, 4.0), '#dddad2', step=1.5)
    roof(k, (R(L, 6.5), R(L+11.2, 6.5), R(L+11.2, 16), R(L, 16)), B0+4.2, 2.2, .4, RD, (0, 1), 'metal')
    # --- церковь Алексея: куб 12 м, крутая ржавая крыша, восьмерик с главкой; u по северо-западной стене от лестничного угла вправо
    N, Z = P2((-265.75, 6.5), (-276.05, -.4)); tc = (Z-N)/np.hypot(*(Z-N)); nc = np.array([tc[1], -tc[0]]); nc = nc if nc @ np.array([-.55, .83]) > 0 else -nc; C0_ = 60.6; f = Frame(k, N, tc, C0_); S = 12.4; H = []; T = f.o+tc*S/2-nc*S/2
    for u in (2.35, 5.35, 8.45):
        w, h, y = 1.2, 3.0, 5.18; H.append(window(f, u, y, w, h, w/2, 3, (.18, .34, .5, .67, .84), frame='#b9b2a4', depth=.35, sill=None, reveal=WL, dark=1)); f.sweep('peel', [(0, .1), (.05, .12), (.05, .26), (0, .28)], arc_path(u, y-.2, w, h+.2, w/2, 16), WL)
        for s in (-1, 1): f.sweep('peel', [(0, -.06), (.05, -.05), (.05, .05), (0, .06)], [(u+s*(.86+.12*math.sin(a*2.2)), y-.3+3.3*a/math.pi) for a in np.linspace(0, math.pi, 13)], WL)
        f.bevel('peel', box(u-.28, y+h+.32, u+.28, y+h+.85), 0, .1, .03, WL); f.bevel('peel', Polygon([(u-.8, y-.25), (u+.8, y-.25), (u+.55, y-.5), (u, y-.62), (u-.55, y-.5)]), 0, .06, .02, WL)
        H.append(window(f, u-.1, .42, .95, 1.55, 0, 2, (.33,), frame='#5c4a3c', depth=.3, sill=None, reveal='#a05a40', dark=3))
    f.wall('peel', box(0, 2.45, S, 9.7), WL, H, step=.6); f.wall('peel2', box(0, -2.5, S, 2.45), '#dfd4bd', H, step=.6)
    def crown(g, x0, x1, y=9.5):
        g.wall('peel', box(x0, y, x1, y+1.0), WL, z=.05, step=1); g.mould('peel', [(.05, y-.02), (.12, y+.02), (.12, y+.1), (.05, y+.14)], x0, x1, WL); row(g, x0, x1, y+.42, .13, .17, .14, .16, WL, 'peel', .05); g.mould('peel', [(.05, y+.66), (.2, y+.72), (.22, y+.84), (.36, y+.96), (.4, y+1.08), (0, y+1.1)], x0, x1, WL)
    crown(f, 0, S); [f.box('peel', x0, x1, 3.0, 9.5, 0, .1, WL, step=1) for x0, x1 in ((0, .28), (10.35, 10.75), (12.0, S))]; f.mould('peel', [(0, 2.45), (.1, 2.5), (.1, 2.62), (.04, 2.66), (.04, 2.86), (.12, 2.92), (.14, 3.04), (0, 3.08)], 0, S, WL); f.box('zinc', .3, .4, .2, 9.4, .1, .2, '#7b4a3e')
    cor = [N, N+tc*S, N+tc*S-nc*S, N-nc*S]
    for a, b in ((cor[1], cor[2]), (cor[2], cor[3]), (cor[3], cor[0])): g = Frame(k, a, b-a, C0_); g.wall('peel', box(0, -2.5, S, 9.7), WL, [window(g, u, 5.18, 1.2, 3.0, .6, 3, (.34, .67), frame='#b9b2a4', depth=.35, sill=None, reveal=WL, dark=1) for u in (2.6, 9.7)], step=1.2); crown(g, 0, S)
    f = Frame(k, T, tc, C0_); r8 = 2.45; y0, y1 = 10.62, 16.3; o = S/2+.5; c8 = [np.array([r8*1.05*math.cos(a), r8*1.05*math.sin(a)]) for a in np.radians(np.arange(8)*45+22.5)]; w4 = [np.array(p) for p in ((o, o), (-o, o), (-o, -o), (o, -o))]
    for i in range(4):                                                                          # скаты от карниза к восьмерику
        a, b = w4[i], w4[(i+1) % 4]; p, q, s_ = c8[(2*i+1) % 8], c8[(2*i+2) % 8], c8[(2*i) % 8]
        for F in ([(*a, y0), (*b, y0), (*q, y1), (*p, y1)], [(*a, y0), (*p, y1), (*s_, y1)]):
            v = [np.array([x, y, z]) for x, z, y in F]; m = np.cross(v[1]-v[0], v[2]-v[0]); m /= np.linalg.norm(m)
            if m[1] < 0: v = v[::-1]; m = -m
            x_ = np.cross([0, 1., 0], m); x_ /= np.linalg.norm(x_)+1e-9; y_ = np.cross(m, x_); f.raw('metal', [tuple(q_) for q_ in v], [tuple(m)]*len(v), [[0, j, j+1] for j in range(1, len(v)-1)], '#744a3e', uv=[(float(q_ @ x_), float(q_ @ y_)) for q_ in v], dirt=0)
    octo(f, 2.55, 15.9, 18.2, '#a89683', 'peel2'); octo(f, 2.62, 18.2, 18.35, '#b7ab98', 'peel', r1=2.4)
    for i in range(8):                                                                          # грань восьмерика с арочным проёмом
        a = math.radians(i*45); m = np.array(tc)*math.cos(a)+np.array(nc)*math.sin(a); tt = np.array([-m[1], m[0]]); r = 2.4; s = 2*r*math.sin(math.radians(22.5)); ap = r*math.cos(math.radians(22.5)); g = Frame(k, T+m*ap-tt*s/2, tt, C0_); g = g if g.n @ m > 0 else Frame(k, T+m*ap+tt*s/2, -tt, C0_)
        q = window(g, s/2, 18.45, 1.05, 2.5, .52, 2, (.25, .45, .65, .85), frame='#5e564a', depth=.3, sill=None, reveal=WL, dark=1); g.wall('peel', box(0, 18.3, s, 21.5), WL, [q], step=.6); [g.box('peel', x0, x1, 18.35, 21.4, 0, .1, WL) for x0, x1 in ((0, .16), (s-.16, s))]
        g.mould('peel', [(0, 21.3), (.1, 21.35), (.12, 21.5), (.3, 21.65), (.34, 21.85), (.5, 21.95), (.52, 22.05), (0, 22.1)], -.12, s+.12, WL)
    octo(f, 2.95, 22.05, 23.2, '#5d5650', 'metal', r1=1.05); f.lathe('peel', [(1.05, 23.1), (1.08, 23.25), (.95, 23.35), (.92, 24.8), (1.1, 24.95), (1.28, 25.15)], 0, 0, WL, 16)
    f.lathe('metal', [(1.36, 25.15), (1.34, 25.3), (1.0, 25.75), (.5, 26.0), (.3, 26.15), (.3, 26.35)], 0, 0, '#4d4a48', 16); f.lathe('metal', [(.3, 26.35), (.62, 26.65), (.68, 26.95), (.55, 27.3), (.25, 27.7), (.1, 28.05), (.04, 28.4)], 0, 0, '#5b5f45', 16); f.tube('iron', [(0, 28.3, 0), (0, 30.1, 0)], .035, '#3c3a36', 5); f.box('iron', -.42, .42, 29.35, 29.43, -.03, .03, '#3c3a36', back=True); f.box('iron', -.2, .2, 29.75, 29.81, -.03, .03, '#3c3a36', back=True)
    # низкая западная пристройка церкви: кирпич из-под побелки, крыша на один скат
    g = Frame(k, N+tc*S, tc, C0_); g.wall('peel2', box(0, -3, 3.3, 8.8).difference(Polygon([(0, 9.6), (3.3, 8.8), (3.4, 9.9), (0, 9.9)])), '#d8c4a8', step=.7); g2 = Frame(k, N+tc*(S+3.3), -nc, C0_); g2.wall('peel2', box(0, -3.6, 11.5, 8.8), '#d8c4a8', [window(g2, u, 4.8, .95, 1.8, .2, 2, (.33,), frame='#6b4524', depth=.3, sill=None, reveal=WL) for u in (3.5, 8)], step=1.2)
    p = [N+tc*(S-.1)+nc*.4, N+tc*(S+3.8)+nc*.4, N+tc*(S+3.8)-nc*11.8, N+tc*(S-.1)-nc*11.8]; v = [np.array([*p[0], C0_+10.2]), np.array([*p[1], C0_+8.85]), np.array([*p[2], C0_+8.85]), np.array([*p[3], C0_+10.2])]; m = np.cross(v[1]-v[0], v[2]-v[0]); m /= np.linalg.norm(m); v, m = (v, m) if m[2] > 0 else (v[::-1], -m); raw(k, 'metalred', v, m, '#a58a78', [(0, 0), (0, 4), (12, 4), (12, 0)])
    # --- белый дом с шиферной крышей у церкви, к набережной
    W0, S0, E0 = P2((-284.0, -14.5), (-279.0, -21.2), (-266.4, -12.2)); q = W0-S0; N0 = E0+q; D0 = 59.6; f = Frame(k, S0, E0-S0, D0); LD = float(np.hypot(*(E0-S0))); H = [window(f, u, y, .9, h, 0, 2, (.33,), frame=c_, depth=.22, sill=None, reveal=WR) for u, y, h, c_ in ((9.95, 3.85, 1.85, '#8c4a28'), (12.1, 3.75, 1.85, '#a8782c'), (14.2, 4.1, 1.45, '#8c4a28'), (3.5, 3.85, 1.8, '#8c4a28'), (6.6, 3.85, 1.8, '#8c4a28'))]
    H = [h for h in H if h.bounds[2] < LD-.2]; H.append(leaf(f, 8.6, -.4, 1.2, 1.9, '#4a3a30')); f.wall('plaster', box(0, -3.5, LD, 6.4), '#ebe9e3', H, step=1)
    WD = float(np.hypot(*q)); g = Frame(k, W0, S0-W0, D0); g.wall('plaster', Polygon([(0, -4), (WD, -4), (WD, 6.4), (WD/2, 8.6), (0, 6.4)]), '#ebe9e3', [window(g, u, 3.9, .9, 1.7, 0, 2, (.33,), frame='#8c4a28', depth=.22, sill=None, reveal=WR) for u in (2.4, 5.9)], step=1); g = Frame(k, N0, W0-N0, D0); g.wall('plaster', box(0, -3.5, LD, 6.4), '#dfdcd2', [window(g, u, 3.9, .9, 1.7, 0, 2, (.33,), frame='#8c4a28', depth=.22, sill=None, reveal=WR) for u in (4, 8, 12)], step=1.2)
    roof(k, (S0, E0, N0, W0), D0+6.45, 2.25, .45, '#8f8d86', (0, 0), 'slate')
    q = f; q.quad('metalred', (3.2, 2.55, 3.6), (LD+1.0, 2.55, 3.6), (LD+1.0, 3.85, 0), (3.2, 3.85, 0), '#7d4a3a', dirt=0); q.quad('metalred', (3.2, 2.5, 3.6), (3.2, 3.8, 0), (LD+1, 3.8, 0), (LD+1, 2.5, 3.6), '#4a3a34', dirt=0); g = f.sub(dz=3.1); g.wall('plaster', box(3.6, -2.5, LD-1.5, 2.7), '#e2dfd6', [leaf(g, 6.2, -.5, 1.1, 2.0, '#4a3328')], step=1); g.box('boardsv', LD-1.5, LD+.9, -2.5, 2.6, -3.0, .05, '#7a3a28', back=True)
    for x in (8.3, 10.6): g.box('wood', x-.07, x+.07, -1.5, 1.6, .9, 1.04, '#4a4038', back=True)
    g.quad('metalred', (8.0, 1.6, 1.3), (9.45, 1.6, 1.3), (9.45, 2.15, 0), (8.0, 1.6, 0), '#8c5a40', dirt=0) if False else g.quad('metalred', (7.9, 1.6, 1.3), (11.0, 1.6, 1.3), (10.6, 2.4, -.1), (8.3, 2.4, -.1), '#8c5a40', dirt=0)
    # --- корпус к соборам, u от Советского к церкви, две части разной высоты
    G0 = 60.75; a, m_, b = P2((-211.75, 49.75), (-253.95, 16.35), (-265.6, 7.0)); tb = (m_-a)/np.hypot(*(m_-a)); nb = np.array([tb[1], -tb[0]]); nb = nb if nb[1] > 0 else -nb; f = Frame(k, a, tb, G0); LB = float(np.hypot(*(m_-a))); E = 8.7; H = []
    for u in (3, 5.5, 8, 10.5, 13, 15.5, 18, 20.5, 23, 25.2, 27.4, 29.3, 31.4, 34, 36.5, 39, 41.5, 44, 46.5, 49, 51.5): H.append(window(f, u, 5.65, 1.0, 1.7, 0, 2, (.33,), frame='#7a6a56', depth=.3, sill=None, reveal='#c99a80'))
    for u in (6, 12, 18, 24, 28.3, 30.8, 35.2, 37.5, 42): g = window(f, u, .1, 1.15, 1.95, .16, 2, (.38, .7), frame='#eceae4', depth=.25, sill=None, reveal=WL); H.append(g)
    H += [window(f, 48.6, -.1, .95, 1.4, 0, 2, (.33,), frame='#b9b2a4', depth=.25, sill=None, reveal=WL), leaf(f, 50.7, -.3, .95, 1.6, '#5d5a52')]
    f.wall('peel', box(0, 2.6, LB, E-.6), WL, H, step=.6); f.wall('peel', box(0, -2.2, LB, 2.6), '#e9e0cc', H, step=.6); f.mould('peel', [(0, 3.55), (.1, 3.6), (.1, 3.72), (.05, 3.78), (.05, 3.9), (.12, 3.96), (.14, 4.08), (0, 4.12)], 0, LB, '#dccfb2'); f.mould('peel', [(0, E-.75), (.08, E-.7), (.08, E-.5), (.2, E-.4), (.2, E-.22), (.36, E-.08), (.38, E), (0, E+.02)], 0, LB, '#dccfb2'); f.wall('peel', box(0, E-.62, LB, E), '#dccfb2', step=1)
    for u in (.5, 10.2, 22.4, 32.6, 43, LB-.4): f.box('peel', u-.4, u+.4, -.5, E-.7, 0, .09, WL, step=1)
    for u in (16, 27.0, 36.4, 47): f.box('zinc', u-.06, u+.06, 1.9, E-.4, .08, .2, '#6b332a')
    f1 = Frame(k, m_-nb*1.0, b-m_, G0); L1 = float(np.hypot(*(b-m_))); H = [window(f1, u, 5.6, 1.0, 1.75, 0, 2, (.33,), frame='#7a4e2e', depth=.25, sill=None, reveal=WL) for u in (4.85, 7.4, 9.9)]; x = 2.25; d = box(x-.6, 5.05, x+.6, 7.35); H.append(d); f1.edges('peel', d, -.25, 0, WL, inward=True); f1.prism('boards', box(x-.6, 5.05, x+.6, 6.6), -.25, -.18, '#b9b3a4'); f1.box('trim', x-.6, x+.6, 6.58, 6.68, -.2, -.1, '#7a4e2e'); f1.face('glass', box(x-.55, 6.68, x+.55, 7.3), -.18, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]]))
    H += [window(f1, 2.5, .15, .95, 1.62, 0, 2, (.33,), frame='#e4e2dc', depth=.12, sill=None, reveal=WL)]
    if L1 > 13.5: H.append(window(f1, L1-1.5, 5.1, 1.2, 3.0, .6, 3, (.34, .67), frame='#8a7a66', depth=.3, sill=None, reveal='#b0785c'))
    f1.wall('peel', box(-1.0, 3.6, L1+.3, E-.02), WL, H, step=.6); f1.wall('peel2', box(-1.0, -2.2, L1+.3, 3.6), '#e4d8c2', H, step=.6); f1.box('concrete', .85, 3.7, 4.85, 5.0, 0, 1.0, '#5b534a', back=True)
    for q in np.arange(.9, 3.7, .14): f1.tube('iron', [(q, 5.0, .96), (q, 5.95, .96)], .01, '#2f3330', 4)
    f1.tube('iron', [(.88, 5.95, 0), (.88, 5.95, .96), (3.67, 5.95, .96), (3.67, 5.95, 0)], .02, '#2f3330', 5)
    WB = 13.2; Q = lambda u, v: a+tb*u-nb*v; g = Frame(k, Q(LB+12, WB), -tb, G0+.4); HH = [sash(g, u, y, 1.0, h) for u in np.arange(2.2, LB+10, 2.7) for y, h in ((.6, 1.6), (5.2, 1.7))]; g.wall('plaster', box(0, -2, LB+12, E-.4), WR, HH, step=1.4)
    z = G0+E+.05; roof(k, (a, m_, m_-nb*WB, a-nb*WB), z, 3.9, .45, MT, (0, 0)); roof(k, (m_-nb*1.0, b-nb*.1, b-nb*(WB-1), m_-nb*WB), z, 3.4, .4, MT, (0, 0)); g = Frame(k, m_, -nb, G0); g.wall('peel', Polygon([(0, 0), (WB, 0), (WB, E), (WB/2, E+3.9), (0, E)]), WL, step=1.2)
    for u, v in ((12, 4), (25, 9), (36, 4), (45, 9)): q = Frame(k, Q(u, v), tb, G0); chim(q, 0, 0, E+1.6, E+4.6, .6)
    q = Frame(k, Q(LB+4, 4), tb, G0); q.box('zinc', -.35, .35, E+1.2, E+2.9, -.35, .35, '#aab1b4', back=True); q = Frame(k, Q(LB+1.5, 4.6), tb, G0); q.box('zinc', -.3, .3, E+1.4, E+2.3, -.3, .3, '#5a5d5f', back=True)
    # --- торец к Советскому: белый, два этажа, за берёзами видно немного
    T0, T1 = P2((-191.9, 27.5), (-211.75, 49.75)); LT = float(np.hypot(*(T1-T0))); f = Frame(k, T0, T1-T0, G0+.7); nt = f.n; H = [leaf(f, 21.2, -.2, 1.3, 2.4, '#5d5a52')]
    for u in np.arange(2.0, LT-1, 2.75):
        H.append(sash(f, u, 5.0, 1.0, 1.7))
        if abs(u-21.2) > 1.6: H.append(sash(f, u, .7, 1.0, 1.55))
    f.wall('plaster', box(0, -2, LT, E-.7), '#e9e8e4', H, step=1); f.mould('plaster', [(0, 3.4), (.1, 3.45), (.12, 3.65), (0, 3.72)], 0, LT, WR); f.box('plaster', 0, LT, E-1.1, E-.7, 0, .3, WR, step=3)
    WT = 16.2; c1, c2 = T1-nt*WT, T0-nt*WT
    for p, q in ((c2, T0), (c1, c2)): g = Frame(k, p, q-p, G0+.7); l = float(np.hypot(*(q-p))); HH = [sash(g, u, y, 1.0, 1.65) for u in np.arange(2.2, l-1, 2.9) for y in (.7, 5.0)]; g.wall('plaster', box(0, -2, l, E-.7), '#e9e8e4', HH, step=1.4)
    roof(k, (T0, T1, c1, c2), z, 4.1, .45, MT, (1, 1))


b64.abs = True


WC, DK, GO = '#f1efe8', '#5a6067', '#ffffff'


def drum(k, T, d, Z, ap, y0, y1, fn=None, mat='plasterw', col=WC, step=.9):
    """Восьмигранный ярус: ось грани d, ap до середины грани. fn(рамка грани, ширина, номер) рисует украшения и отдаёт проёмы."""
    s = 2*ap*math.tan(math.pi/8); d = np.array(d, float)/np.hypot(*d); p = np.array([d[1], -d[0]])
    for i in range(8):
        a = math.radians(i*45); m = d*math.cos(a)+p*math.sin(a); t = np.array([-m[1], m[0]]); g = Frame(k, np.array(T)+m*ap-t*s/2, t, Z); H = (fn(g, s, i) if fn else None) or []; g.wall(mat, box(0, y0, s, y1), col, H, step=step)
    return s


def cone(k, T, d, Z, R, col, mat='metal'):
    """Восьмигранная кровля или шатёр: R = [(до середины грани, высота), ...] снизу вверх."""
    d = np.array(d, float)/np.hypot(*d); f = Frame(k, T, d, Z); c = 1/math.cos(math.pi/8)
    for (r0, y0), (r1, y1) in zip(R[:-1], R[1:]): octo(f, r0*c, y0, y1, col, mat, r1=r1*c)


def belt(g, s, y, col=WC, o=.12, h=.3, mat='plasterw'):
    e = o*.42; g.mould(mat, [(0, y), (o*.6, y+h*.2), (o*.6, y+h*.45), (o, y+h*.7), (o, y+h), (0, y+h*1.05)], -e, s+e, col)


def golden(k, T, Z, y, r, h, cross):
    """Золочёная глава: шейка-колокол, шар, луковка, крест."""
    f = Frame(k, T, (1, 0), Z); f.lathe('gold', [(r*1.25, y), (r*1.3, y+h*.06), (r*.8, y+h*.18), (r*.55, y+h*.3), (r*.5, y+h*.36), (r*.85, y+h*.44), (r*1.02, y+h*.54), (r*.9, y+h*.66), (r*.5, y+h*.76), (r*.42, y+h*.8), (r*.5, y+h*.86), (r*.2, y+h*.95), (r*.05, y+h*1.02)], 0, 0, GO, 16)
    a = y+h; f.tube('gold', [(0, a-.1, 0), (0, a+cross, 0)], .05, GO, 5); [f.box('gold', -w, w, a+cross*q, a+cross*q+.09, -.04, .04, GO, back=True) for w, q in ((cross*.27, .62), (cross*.13, .82))]


def awin(f, x, y, w, h, frame='#7d3524', case=WC, z=.1, mat='plasterw', dark=None, rows=(.3, .5, .7), imp=True, cols=2):
    """Высокое арочное окно в полуколонках с аркой, как на тёплой церкви."""
    g = window(f, x, y, w, h, w/2, cols, rows, frame=frame, depth=.3, sill=None, reveal=case, dark=dark, fan=True)
    f.sweep(mat, [(0, .14), (z, .14), (z, .2), (z*1.6, .24), (z*1.6, .4), (0, .44)][::-1], arc_path(x, y+h-w*.75, w, w*.75, w/2, 18)[1:-1][::-1], case)
    if imp:
        for s in (-1, 1): c = x+s*(w/2+.29); f.bevel(mat, box(c-.17, y-.02, c+.17, y+h-w/2-.02), 0, z, .02, case); f.box(mat, c-.22, c+.22, y+h-w/2-.05, y+h-w/2+.1, 0, z*1.9, case)
    return g


def b62(k):
    """Успенский собор: холодный храм с пятиглавием, тёплая церковь, звонница и колокольня. Контуры по спутнику z=20 (46.29870,60.76085), высоты решены по панорамам 2025: 46.297512,60.761359; 46.299445,60.761053; 46.299648,60.760954; 46.298556,60.760573."""
    A, B, C, D = P2((-295.6, 65.9), (-270.2, 79.5), (-259.6, 62.8), (-284.0, 48.2)); ax = (B-A)/np.hypot(*(B-A)); Z = 61.3; W = 'plasterw'; E = 14.4
    # --- холодный храм: куб с пилястрами, два ряда окон
    for i, (a, b) in enumerate(((B, A), (A, D), (D, C), (C, B))):
        L = float(np.hypot(*(b-a))); f = Frame(k, a, b-a, Z); H = []; u0 = (3.4, 9.5, 14.5, 19.5, 25.7) if i in (0, 2) else (3.6, 10.9, 18.2)
        for u in u0:
            if u > L-1.5: continue
            H.append(awin(f, u, 5.3, 1.45, 3.75, '#8d8b84', z=.12, rows=(.25, .42, .59, .76))); g = window(f, u, 1.6, 1.4, 2.8, .7, 2, (.35, .6, .8), frame='#8d8b84', depth=.3, sill=None, reveal=WC); H.append(g); f.sweep(W, [(0, .12), (.09, .12), (.09, .3), (0, .34)][::-1], arc_path(u, 1.6, 1.4, 2.8, .7, 14)[::-1], WC)
        f.wall(W, box(0, .8, L, E-1.6), WC, H, step=1.0); f.wall('peel', box(0, -1.5, L, .8), '#d9d5ca', z=.12, step=1.2)
        for x in (.6, 6.3, 12.1, 17.0, 22.5, L-.6) if L > 25 else (.6, 7.2, 14.6, L-.6): f.bevel(W, box(x-.55, .8, x+.55, E-1.75), 0, .22, .04, WC); f.box(W, x-.65, x+.65, E-2.3, E-1.7, 0, .32, WC); f.box(W, x-.65, x+.65, 4.55, 4.95, 0, .3, WC)
        belt(f, L, 4.6, h=.35, o=.16); f.wall(W, box(0, E-1.65, L, E-.4), WC, z=.12, step=1.5); belt(f, L, E-1.7, o=.26, h=.25); f.mould(W, [(.12, E-.6), (.3, E-.55), (.34, E-.35), (.6, E-.15), (.66, E+.05), (0, E+.08)], -.6, L+.6, WC); f.box('metal', -.6, L+.6, E+.06, E+.13, -.2, .78, '#6b7075', step=4)
    roof(k, (A, B, C, D), Z+E+.1, 4.6, .7, DK, (1, 1), 'metal')
    cen, hs = (-277.3, 63.6), ((-270.7, 74.6), (-264.2, 63.2), (-290.3, 64.6), (-283.0, 52.6))
    def big(g, s, i): belt(g, s, 17.4, o=.25); belt(g, s, 28.0, o=.16); belt(g, s, 28.7, o=.42, h=.45); [g.bevel(W, box(x0, 17.8, x1, 28.0), 0, .12, .03, WC) for x0, x1 in ((0, .5), (s-.5, s))]; q = window(g, s/2, 22.3, 2.0, 4.5, 0, 4, (.17, .34, .5, .67, .84), frame='#6b3024', depth=.3, sill=None, reveal=WC, dark=1); g.bevel(W, box(s/2-1.35, 22.0, s/2+1.35, 27.1).difference(q), 0, .1, .03, WC); return [q]
    drum(k, cen, ax, Z, 5.75, 15.5, 29.0, big); cone(k, cen, ax, Z, [(6.3, 29.15), (6.0, 30.0), (4.9, 31.4), (3.2, 32.4), (1.7, 32.9)], DK)
    lan = lambda y0, y1, w: lambda g, s, i: ([g.bevel(W, box(x0, y0, x1, y1), 0, .07, .02, WC) for x0, x1 in ((0, .14), (s-.14, s))], [belt(g, s, y1, o=.2, h=.25)], [window(g, s/2, y0+.5, w, y1-y0-1, w/2, 1, (.5,), frame='#8d8b84', depth=.15, sill=None, reveal=WC, dark=1)])[2]
    drum(k, cen, ax, Z, 1.6, 32.7, 36.0, lan(32.9, 35.7, .62)); golden(k, cen, Z, 36.0, 1.55, 6.8, 3.6)
    for c in hs:
        def cor(g, s, i): belt(g, s, 16.6, o=.14); belt(g, s, 20.9, o=.3, h=.4); [g.bevel(W, box(x0, 16.9, x1, 20.9), 0, .08, .02, WC) for x0, x1 in ((0, .25), (s-.25, s))]; q = window(g, s/2, 17.8, .95, 2.4, 0, 2, (.33, .66), frame='#7a6a5a', depth=.2, sill=None, reveal=WC, dark=1); return [q] if i % 2 == 0 else [g.bevel(W, box(s/2-.55, 17.6, s/2+.55, 20.4), 0, .07, .02, WC)] and []
        drum(k, c, ax, Z, 2.65, 14.5, 21.3, cor); cone(k, c, ax, Z, [(3.05, 21.35), (2.8, 21.8), (1.9, 22.5), (.95, 22.8)], DK); drum(k, c, ax, Z, .85, 22.6, 25.8, lambda g, s, i: [belt(g, s, 25.5, o=.16, h=.25)] and []); golden(k, c, Z, 25.8, .95, 4.7, 2.1)
    # алтари: три полукруга к проспекту
    ap = lambda c, r, h, col='#565c63': (lambda f: (f.lathe(W, [(r, -1), (r, .6), (r-.1, .7), (r-.1, h-.7), (r, h-.6), (r+.05, h-.35), (r+.3, h-.1), (r+.32, h)], 0, 0, WC, 26), f.lathe('metal', [(r+.4, h), (r*.93, h+r*.22), (r*.7, h+r*.44), (r*.4, h+r*.57), (0, h+r*.62)], 0, 0, col, 26)))(Frame(k, c, ax, Z)); dn = np.array([ax[1], -ax[0]])
    for v, r in ((4.2, 3.6), (10.6, 4.3), (16.6, 3.4)): c = B+dn*v+ax*(.9 if r < 4 else 1.6); ap(c, r, 6.9)
    for v, r, off in ((4.2, 3.6, .9), (10.6, 4.3, 1.6)):
        for q in (-.6, .35): m = ax*math.cos(q)-dn*math.sin(q); m = m/np.hypot(*m); t = np.array([-m[1], m[0]]); g = Frame(k, B+dn*v+ax*off+m*(r-.12), t, Z); w = window(g, 0, 1.75, 1.25, 2.9, .62, 2, (.2, .4, .6, .8), frame='#5d6a66', depth=.05, sill=None, reveal=WC, dark=1); g.bevel(W, arch(0, 1.45, 1.95, 3.55, .95).difference(w), -.1, .22, .04, WC)
    # паперти у западной и северной стен
    for a, b, w, h in ((A, D, 6.8, 4.6), (B, A, 5.6, 4.2)):
        t = (b-a)/np.hypot(*(b-a)); m = np.array([t[1], -t[0]]); c = a+t*(11 if w > 6 else 16.5); q = [c-t*w/2, c-t*w/2+m*3.9, c+t*w/2+m*3.9, c+t*w/2]
        for p, r in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3])): l = float(np.hypot(*(r-p))); g = Frame(k, p, r-p, Z); o = arch(l/2, 0, 2.2, 3.2, 1.1) if l > 4.5 else None; g.wall(W, box(0, -1, l, h), WC, [o] if o else [], step=1); o and g.prism('boards', o, -.25, -.2, '#5a4030'); o and g.edges(W, o, -.25, 0, WC, inward=True); belt(g, l, h-.3, o=.22)
        roof(k, (q[1], q[2], q[3], q[0]), Z+h, 1.9, .4, DK, (1, 1))
    # --- тёплая церковь вдоль проезда, u от западного угла
    S0, S1 = P2((-274.6, 32.7), (-241.4, 51.5)); t = (S1-S0)/np.hypot(*(S1-S0)); n = np.array([t[1], -t[0]]); f = Frame(k, S0, t, Z); e = 10.8; L = 33.8; WD = 18.2; H = []; R = '#7d3524'
    for u in (3.65, 18.4, 32.0): H.append(awin(f, u, 5.35, 1.25, 2.95, R))
    for c in (11.3, 25.6):
        for du in (-2.0, 0, 2.0): H.append(awin(f, c+du, 5.35, 1.25, 2.95 if du else 3.5, R, rows=(.28, .46, .64, .82)))
    f.bevel(W, arch(3.5, .75, 1.75, 2.55, .2).difference(arch(3.5, .9, 1.35, 2.2, .15)), 0, .05, .02, WC); f.face(W, arch(3.5, .9, 1.35, 2.2, .15), .005, WC)
    for u in (8.9, 18.4, 23.6, 25.6, 27.6, 32.0): H.append(window(f, u, .72, 1.5 if u < 9 else .95, 2.35, .12, 2, (.28, .52, .76), frame=R, depth=.3, sill=None, reveal=WC))
    d = box(10.4, -.2, 12.3, 2.9); H.append(d); f.edges(W, d, -.35, 0, WC, inward=True); f.prism('boards', d, -.36, -.3, '#4a2a22'); f.box('sign', 10.45, 12.25, 2.1, 2.85, -.3, -.25, '#a5262a'); f.text('sign', 'ЦЕРКОВНАЯ ЛАВКА', 11.35, 2.36, .22, -.24, '#efe6d0', 'serif', maxw=1.6)
    f.wall('brickw', box(0, .3, L, e-1.2), WC, H, step=.9); f.wall('peel', box(0, -1.2, L, .3), '#ddd8cb', [d], z=.1, step=1.2)
    for x0, x1 in ((0, .9), (5.7, 7.0), (15.4, 16.6), (17.0, 17.4), (20.2, 21.2), (30.0, 31.0), (L-.7, L)): f.box(W, x0, x1, .3, 4.2, 0, .16, WC, step=1); f.box(W, x0, x1, 5.35, e-1.3, 0, .14, WC, step=1)
    f.mould(W, [(0, 4.18), (.1, 4.22), (.1, 4.34), (.05, 4.4), (0, 4.42)], 0, L, WC); f.mould(W, [(0, 4.72), (.1, 4.78), (.14, 4.95), (.34, 5.1), (.4, 5.22), (0, 5.26)], 0, L, WC); f.quad('metalred', (0, 5.24, .46), (L, 5.24, .46), (L, 5.36, 0), (0, 5.36, 0), '#6b3a2e', dirt=0)
    f.wall(W, box(0, e-1.22, L, e), WC, z=.04, step=1.5); f.mould(W, [(.04, e-1.25), (.14, e-1.2), (.14, e-1.02), (.04, e-.98)], 0, L, WC); f.mould(W, [(.04, e-.6), (.2, e-.55), (.24, e-.35), (.46, e-.15), (.5, e+.02), (0, e+.05)], 0, L, WC); f.box('metalred', 0, L, e+.04, e+.1, -.1, .56, '#6b3a2e', step=4)
    for c in (11.3, 25.6):                                                                      # фронтоны над тройными окнами
        w, h = 5.3, 2.5; f.prism(W, Polygon([(c-w, e+.08), (c+w, e+.08), (c, e+h)]), -.6, .06, WC); f.prism(W, Polygon([(c-w+1.6, e+.4), (c+w-1.6, e+.4), (c, e+h-.75)]), .06, .1, '#e4e1d8'); f.sweep(W, [(.0, -.05), (.3, -.02), (.34, -.2), (.5, -.3), (.52, -.45), (0, -.5)], [(c-w-.2, e+.05), (c, e+h+.05), (c+w+.2, e+.05)], WC)
        V_ = lambda x, y, z: np.array([*(S0+t*x+n*z), Z+y])
        for s in (-1, 1): q = [V_(c+s*(w+.4), e+.06, .6), V_(c, e+h+.12, .6), V_(c, e+h+.12, -9), V_(c+s*(w+.4), e+.06, -1.2)]; m = np.cross(q[1]-q[0], q[2]-q[0]); m /= np.linalg.norm(m); q, m = (q, m) if m[2] > 0 else (q[::-1], -m); raw(k, 'metal', q, m, '#c4c8c8', [(0, 0), (6, 0), (6, 9), (0, 9)])
    for x in (.35, 17.15, L-.15): f.box('zinc', x-.07, x+.07, .3, e-.2, .18, .32, '#7d3a2c')
    # крыльцо церковной лавки: четыре столба, арки, бочка с главкой
    pw = 2.7; q = Frame(k, S0+t*11.35+n*3.1, t, Z); O = arch(0, -.3, 2.9, 4.2, 1.45, 18); face = Polygon([(-2.35, -.3), (2.35, -.3), (2.35, 4.35), *[(2.35*math.cos(a), 4.35+1.75*math.sin(a)) for a in np.linspace(0, math.pi, 17)[1:-1]], (-2.35, 4.35)]).buffer(0)
    for g in (q, Frame(k, S0+t*(11.35+2.35)+n*.75, -n if False else -n*-1*-1, Z), Frame(k, S0+t*(11.35-2.35)+n*.75, n, Z)):
        g = g if g is q else g; g.wall(W, face, WC, [O], step=.8); g.edges(W, O, -.7, 0, WC, inward=True); g.sweep(W, [(0, 0), (.08, 0), (.08, .3), (0, .3)], arc_path(0, 2.45, 2.9, 1.45, 1.45, 18)[1:-1], WC); g.sweep('metalred', [(-.3, .02), (.25, .02), (.25, -.18), (.2, -.2)], [(2.5*math.cos(a), 4.35+1.87*math.sin(a)) for a in np.linspace(math.pi, 0, 17)], '#7d3a2c', caps=False); [g.quad('metalred', (2.45*math.cos(a1), 4.35+1.85*math.sin(a1), .2), (2.45*math.cos(a0), 4.35+1.85*math.sin(a0), .2), (2.45*math.cos(a0), 4.35+1.85*math.sin(a0), -2.4 if g is not q else -3.1), (2.45*math.cos(a1), 4.35+1.85*math.sin(a1), -2.4 if g is not q else -3.1), '#7d3a2c', dirt=0) for a0, a1 in zip(np.linspace(0, math.pi, 17)[:-1], np.linspace(0, math.pi, 17)[1:])]
        for s in (-1, 1): g.box(W, s*1.9-.5, s*1.9+.5, 2.35, 2.6, 0, .12, WC); g.box(W, s*1.9-.5, s*1.9+.5, 3.6, 3.85, 0, .14, WC)
    c = S0+t*11.35+n*.8; cone(k, c, t, Z, [(1.9, 5.5), (1.1, 6.4), (.6, 7.0)], '#7d3a2c', 'metalred'); cone(k, c, t, Z, [(.55, 6.9), (.55, 7.9), (.75, 7.95), (.62, 8.2)], '#7d3a2c', 'metalred'); Frame(k, c, t, Z).lathe('metalred', [(.42, 8.2), (.62, 8.45), (.6, 8.7), (.3, 9.0), (.12, 9.3), (.04, 10.1)], 0, 0, '#7d3a2c', 14)
    # западный торец и скруглённый восточный конец с окнами
    g = Frame(k, S0-n*WD, n, Z); HH = [awin(g, u, 5.35, 1.25, 2.95, R) for u in (3, 6.6, 11.6, 15.2)]+[window(g, u, .72, 1.2, 2.35, .12, 2, (.28, .52, .76), frame=R, depth=.3, sill=None, reveal=WC) for u in (6.6, 11.6)]; g.wall('brickw', box(0, -1.2, WD, e), WC, HH, step=1.1); belt(g, WD, 4.8, o=.3, h=.45); belt(g, WD, e-.4, o=.45, h=.45)
    rx = 5.6; cE = S0+t*L-n*rx; an = np.linspace(-math.pi/2, math.pi/2, 13); PT = [cE+t*4.7*math.cos(a)+n*rx*-math.sin(a)*-1 for a in an][::-1]
    for i, (a, b) in enumerate(zip(PT[:-1], PT[1:])):
        l = float(np.hypot(*(b-a))); g = Frame(k, a, b-a, Z); HH = [awin(g, l/2, 5.35, .95, 2.95, R, z=.06, imp=False), window(g, l/2, .72, .95, 2.35, .12, 2, (.28, .52, .76), frame=R, depth=.25, sill=None, reveal=WC)] if i in (2, 8) else []
        g.wall('brickw', box(0, -1.2, l, e), WC, HH, step=1.1); g.mould(W, [(0, 4.18), (.1, 4.22), (.1, 4.34), (0, 4.42)], -.02, l+.02, WC); g.mould(W, [(0, 4.72), (.14, 4.95), (.34, 5.1), (.4, 5.22), (0, 5.26)], -.06, l+.06, WC); g.quad('metalred', (-.06, 5.24, .46), (l+.06, 5.24, .46), (l, 5.36, 0), (0, 5.36, 0), '#6b3a2e', dirt=0); g.mould(W, [(.04, e-.6), (.2, e-.55), (.24, e-.35), (.46, e-.15), (.5, e+.02), (0, e+.05)], -.08, l+.08, WC)
        v = [np.array([*(p+(p-cE)/np.hypot(*(p-cE))*.55), Z+e+.06]) for p in (a, b)]+[np.array([*(cE-t*1.5), Z+13.6])]; m = np.cross(v[1]-v[0], v[2]-v[0]); m /= np.linalg.norm(m); raw(k, 'metal', v if m[2] > 0 else v[::-1], m if m[2] > 0 else -m, '#c4c8c8', [(0, 0), (l, 0), (l/2, 7)])
        if i in (1, 10): g.box('zinc', .1, .24, .3, e-.2, .1, .24, '#7d3a2c')
    g = Frame(k, PT[-1], (S0+t*L-n*WD)-PT[-1], Z); l = float(np.hypot(*((S0+t*L-n*WD)-PT[-1]))); g.wall('brickw', box(0, -1.2, l, e), WC, step=1.5)
    roof(k, (S0, S0+t*(L+.1), S0+t*(L+.1)-n*11.2, S0-n*11.2), Z+e+.06, 2.85, .55, '#c4c8c8', (1, 0)); roof(k, (S0-n*8.5, S0+t*L-n*8.5, S0+t*L-n*WD, S0-n*WD), Z+e+.06, 2.2, .3, '#b9b3a6', (1, 1))
    c = S0+t*24.5-n*8.4; f2 = Frame(k, (-255.6, 54.6), t, Z); drum(k, (-255.6, 54.6), t, Z, 1.65, 12.5, 17.4, None, 'metal', '#4d4a48'); f2.lathe('gold', [(2.05, 17.4), (2.1, 17.6), (1.9, 18.6), (1.3, 19.7), (.6, 20.4), (.25, 20.8), (.3, 21.1), (.1, 21.4), (.04, 22.4)], 0, 0, GO, 8)
    for u, v in ((5, 7), (21, 4), (34.5, 6)): chim(Frame(k, S0+t*u-n*v, t, Z), 0, 0, e+1.2, e+3.4, .55)
    # --- колокольня: четверик с глухими арками, восьмерик в три яруса, часы, шпиль
    b1, b2, b3, b4 = P2((-237.0, 79.3), (-229.1, 69.75), (-239.4, 61.5), (-247.3, 71.1)); cc = (b1+b2+b3+b4)/4; b1, b2, b3, b4 = [p+(cc-p)/np.hypot(*(cc-p))*.7 for p in (b1, b2, b3, b4)]; G = 61.25; eb = 8.55; fd = b1-b2; fd /= np.hypot(*fd); fn_ = np.array([fd[1], -fd[0]])
    for j, (a, b) in enumerate(((b2, b1), (b3, b2), (b1, b4), (b4, b3))):
        l = float(np.hypot(*(b-a))); g = Frame(k, a, b-a, G); H = []; X = np.array((2.35, 6.05, 9.8))*l/12.2 if j != 1 else np.array((1.95, 6.1, 10.2))*l/12.2
        for q, x in enumerate(X):
            o = arch(x, -.1, 2.75, 3.75, 1.37, 18); H.append(o); g.edges('peel', o, -.55, 0, WC, inward=True); g.face('peel2', o, -.55, '#d8cbb8'); g.sweep('peel', [(0, 0), (.14, 0), (.14, .22), (.08, .26), (.08, .36), (0, .38)], arc_path(x, 2.2, 2.75, 1.45, 1.37, 18)[1:-1], WC)
            w = arch(x, 5.6, .62, 1.45, .3); H.append(w); g.edges('peel', w, -.5, 0, WC, inward=True); g.face('dark', w, -.5, '#3a3c3e'); g.box('peel', x-.5, x+.5, 7.35, 7.45, 0, .06, WC); [g.box('peel', x+s*.5-.05, x+s*.5+.05, 5.5, 7.4, 0, .05, WC) for s in (-1, 1)]
        if j == 1: g.prism('iron', arch(X[2], .8, 2.6, 2.75, 1.3).difference(unary_union([box(X[2]-1.3+i*.26+.05, .8, X[2]-1.3+i*.26+.22, 3.7) for i in range(10)])), -.3, -.26, '#4a4a48')
        g.wall(W, box(0, 2.0, l, eb), WC, H, step=.7); g.wall('peel', box(0, -1.4, l, 2.0), WC, H, step=.7); [g.box('peel', x-.62, x+.62, 1.95, 2.15, 0, .14, WC) for x in (.45, (X[0]+X[1])/2, (X[1]+X[2])/2, l-.45)]
        g.mould('peel', [(0, 5.25), (.08, 5.3), (.1, 5.42), (0, 5.46)], 0, l, WC); g.mould('peel', [(0, 4.2), (.08, 4.25), (.1, 4.36), (0, 4.4)], 0, l, WC); [g.prism('peel', box(x-.32, 4.5, x+.32, 5.18).difference(box(x-.2, 4.62, x+.2, 5.06)), 0, .08, WC) for x in np.arange(.5, l-.2, .82)]
        g.mould('peel', [(0, eb-.45), (.1, eb-.4), (.14, eb-.2), (.3, eb-.05), (.32, eb), (0, eb+.02)], 0, l, WC); g.box('metalred', -.4, l+.4, eb, eb+.08, -.2, .55, '#6b3a2e', step=3)
        j == 0 and g.box('sign', .3, .95, 3.0, 3.55, .02, .06, '#a9aaa8'); j == 0 and g.box('zinc', -.02, .1, .2, eb-.2, .1, .22, '#6b3a2e')
    c4 = [np.array([*(p+(p-cc)/np.hypot(*(p-cc))*.75), G+eb+.06]) for p in (b1, b2, b3, b4)]
    for a, b in zip(c4, c4[1:]+c4[:1]): i0, i1 = [np.array([*(cc+(p[:2]-cc)*.55), G+10.9]) for p in (a, b)]; v = [a, b, i1, i0]; m = np.cross(v[1]-v[0], v[2]-v[0]); m /= np.linalg.norm(m); raw(k, 'metal', v if m[2] > 0 else v[::-1], m if m[2] > 0 else -m, '#7a4a3e', [(0, 0), (13, 0), (10, 5), (3, 5)])
    bt = np.array((-237.7, 70.3)); M = 'peel'
    def t1(g, s, i): belt(g, s, 15.2, o=.16, mat=M); belt(g, s, 15.7, o=.14, h=.2, mat=M); [g.prism(M, box(x-.33, 15.95, x+.33, 16.55).difference(box(x-.2, 16.06, x+.2, 16.44)), 0, .08, WC) for x in np.arange(.55, s, .92)]; belt(g, s, 16.65, o=.18, mat=M); return []
    drum(k, bt, fn_, G, 4.7, 8.6, 17.0, t1, W)
    def t2(g, s, i):
        [g.lathe(M, [(.2, 16.95), (.2, 17.2), (.13, 17.3), (.17, 18.4), (.13, 19.6), (.2, 19.7), (.24, 20.0), (.2, 20.1)], x, .12, WC, 10, half=True) for x in (.35, s-.35)]; g.sweep(M, [(0, 0), (.2, 0), (.2, .16), (.1, .22), (.1, .4), (0, .42)], arc_path(s/2, 20.1, s-1.1, 1.35, 1.35, 18)[1:-1], WC); belt(g, s, 20.0, o=.12, h=.16, mat=M)
        g.prism(M, box(0, 20.1, s, 22.3).difference(arch(s/2, 19.0, s-.45, 2.9, 1.6, 18)), 0, .1, WC); H = []
        if i % 2 == 1: q = arch(s/2, 17.55, .62, 1.1, .2); g.edges(M, q, -.45, 0, WC, inward=True); g.face('dark', q, -.45, '#3a3c3e'); g.prism(M, arch(s/2, 17.4, .95, 1.4, .3).difference(q), 0, .06, WC); H = [q]
        belt(g, s, 22.4, o=.3, h=.45, mat=M); [g.prism(M, box(x-.5, 23.05, x+.5, 24.0).difference(box(x-.4, 23.15, x+.4, 23.9)), 0, .05, WC) for x in (s*.3, s*.7)]; belt(g, s, 24.3, o=.3, h=.35, mat=M); return H
    drum(k, bt, fn_, G, 4.62, 17.0, 24.6, t2, W)
    def t3(g, s, i):
        q = arch(s/2, 24.9, 1.75, 3.9, .87, 18); g.edges(M, q, -.8, 0, WC, inward=True); g.sweep(M, [(0, 0), (.08, 0), (.08, .2), (0, .22)], arc_path(s/2, 27.6, 1.75, 1.2, .87, 18)[1:-1], WC); [g.box(M, x-.3, x+.3, 27.5, 27.75, 0, .1, WC) for x in (.45, s-.45)]
        for x in np.arange(s/2-.8, s/2+.85, .16): g.tube('iron', [(x, 24.95, -.15), (x, 25.85, -.15)], .012, '#2c2f33', 4)
        g.tube('iron', [(s/2-.87, 25.85, -.15), (s/2+.87, 25.85, -.15)], .025, '#2c2f33', 5); belt(g, s, 29.1, o=.14, mat=M); row(g, 0, s, 29.35, .12, .16, .12, .14, WC, M); belt(g, s, 29.6, o=.42, h=.4, mat=M); return [q]
    drum(k, bt, fn_, G, 4.5, 24.6, 30.0, t3, W); cone(k, bt, fn_, G, [(3.6, 24.95), (.05, 24.96)], '#6a5a4a'); Frame(k, bt, fn_, G).lathe('iron', [(.75, 26.2), (.62, 26.5), (.48, 27.2), (.2, 27.5), (0, 27.55)], 0, 0, '#4f4a38', 14)
    cone(k, bt, fn_, G, [(5.35, 30.02), (5.1, 30.3), (3.6, 31.3), (3.0, 31.9)], '#4a4e54'); cone(k, bt, fn_, G, [(5.35, 30.02), (4.4, 30.0)], '#4a4038')
    def t4(g, s, i):
        belt(g, s, 31.8, o=.14, mat=W); belt(g, s, 35.4, o=.34, h=.45); [g.bevel(W, box(x0, 32.1, x1, 35.4), 0, .08, .02, WC) for x0, x1 in ((0, .25), (s-.25, s))]
        if i % 2 == 0: g.prism('dark', ellipse(s/2, 33.6, .92, .92, 28), 0, .1, '#23394f'); g.sweep('gold', [(.1, -.03), (.16, 0), (.1, .05)][::-1], [(s/2+.9*math.cos(a), 33.6+.9*math.sin(a)) for a in np.linspace(2*math.pi, 0, 29)[:-1]], GO, closed=True, caps=False); [g.prism('gold', Polygon([(s/2+r0*math.cos(a)-w*math.sin(a), 33.6+r0*math.sin(a)+w*math.cos(a)), (s/2+r1*math.cos(a)-w*math.sin(a), 33.6+r1*math.sin(a)+w*math.cos(a)), (s/2+r1*math.cos(a)+w*math.sin(a), 33.6+r1*math.sin(a)-w*math.cos(a)), (s/2+r0*math.cos(a)+w*math.sin(a), 33.6+r0*math.sin(a)-w*math.cos(a))]).buffer(0), .1, .12, GO) for a, r0, r1, w in [(math.radians(30*j), .66, .82, .022) for j in range(12)]+[(math.radians(140), 0, .5, .035), (math.radians(80), 0, .7, .025)]]
        return []
    drum(k, bt, fn_, G, 2.85, 31.0, 35.9, t4); cone(k, bt, fn_, G, [(3.3, 35.92), (3.1, 36.1), (1.9, 36.8), (1.3, 37.0)], '#4a4e54'); drum(k, bt, fn_, G, 1.15, 36.8, 39.2, lambda g, s, i: [belt(g, s, 38.7, o=.3, h=.45)] and []); cone(k, bt, fn_, G, [(1.5, 39.2), (1.0, 39.5), (.75, 40.2), (.42, 43.5), (.2, 47.0), (.06, 49.2)], '#33363b')
    f3 = Frame(k, bt, fn_, G); f3.lathe('gold', [(.06, 49.0), (.34, 49.3), (.4, 49.6), (.28, 49.95), (.05, 50.2)], 0, 0, GO, 12); f3.tube('gold', [(0, 50.1, 0), (0, 52.4, 0)], .05, GO, 5); [f3.box('gold', -w, w, y, y+.08, -.04, .04, GO, back=True) for w, y in ((.6, 51.5), (.3, 51.95))]
    # --- звонница: четверик с арками звона, шатровая крыша с главкой
    z1, z2, z3, z4 = P2((-243.6, 71.6), (-252.2, 65.1), (-246.7, 57.6), (-238.1, 64.1)); zv = (z1+z2+z3+z4)/4; ez = 26.6
    for j, (a, b) in enumerate(((z3, z4), (z2, z3), (z1, z2), (z4, z1))):
        l = float(np.hypot(*(b-a))); g = Frame(k, a, b-a, G); H = []; o = arch(l*.42, 20.6, 3.6 if l > 10 else 2.8, 4.3, 1.8 if l > 10 else 1.4, 18); H.append(o); g.edges(M, o, -.9, 0, WC, inward=True); g.sweep(M, [(0, 0), (.1, 0), (.1, .22), (0, .24)], arc_path(l*.42, 23.0, 3.6 if l > 10 else 2.8, 1.9, 1.8 if l > 10 else 1.4, 18)[1:-1], WC)
        for x in (l*.2, l*.5, l*.78): w = box(x-.42, 15.3, x+.42, 17.0); H.append(w); g.edges(M, w, -.25, 0, WC, inward=True); g.face('peel2', w, -.25, '#cbb8a4'); g.prism(M, box(x-.62, 15.1, x+.62, 17.2).difference(w), 0, .06, WC)
        for x in (l*.3, l*.7): w = box(x-.5, 11.4, x+.5, 13.0); H.append(w); g.edges(M, w, -.25, 0, WC, inward=True); g.face('peel2', w, -.25, '#cbb8a4'); g.prism(M, box(x-.72, 11.2, x+.72, 13.2).difference(w), 0, .06, WC)
        g.wall(W, box(0, -1.2, l, ez), WC, H, step=.8); belt(g, l, 13.6, o=.18, mat=M); belt(g, l, 14.3, o=.14, h=.2, mat=M); belt(g, l, 19.3, o=.2, mat=M); [g.prism(M, box(x-.33, 18.3, x+.33, 18.95).difference(box(x-.2, 18.42, x+.2, 18.83)), 0, .08, WC) for x in np.arange(.55, l-.2, .95)]; belt(g, l, ez-.5, o=.4, h=.45, mat=M)
        [g.tube('iron', [(l*.42-1.7+q*.2, 20.65, -.2), (l*.42-1.7+q*.2, 21.6, -.2)], .012, '#2c2f33', 4) for q in range(18)] if l > 10 else None; g.tube('iron', [(l*.42-1.8, 21.6, -.2), (l*.42+1.8, 21.6, -.2)], .025, '#2c2f33', 5) if l > 10 else None
        j == 0 and g.box('zinc', l*.68, l*.68+.13, 9.5, 21.5, .1, .22, '#6b3a2e')
        v = [np.array([*(p+(p-zv)/np.hypot(*(p-zv))*.75), G+ez+.05]) for p in (a, b)]; mid = [np.array([*(zv+(p[:2]-zv)*.45), G+31.0]) for p in v]; top = [np.array([*(zv+(p[:2]-zv)*.05), G+32.6]) for p in v]
        for q in ([v[0], v[1], mid[1], mid[0]], [mid[0], mid[1], top[1], top[0]]): m = np.cross(q[1]-q[0], q[2]-q[0]); m /= np.linalg.norm(m); raw(k, 'metal', q if m[2] > 0 else q[::-1], m if m[2] > 0 else -m, '#565b61', [(0, 0), (11, 0), (8, 6), (3, 6)])
    drum(k, zv, t, G, .5, 32.2, 33.8, None, W); golden(k, zv, G, 33.8, .6, 2.2, 1.6); fl = Frame(k, zv, t, G); fl.prism('boards', box(-4, 0, 4, .1), -4, 4, '#6a5a4a') if False else None; raw(k, 'boards', [np.array([*p, G+20.55]) for p in ((z1, z2, z3, z4) if Polygon([z1, z2, z3, z4]).exterior.is_ccw else (z4, z3, z2, z1))], np.array([0, 0, 1.]), '#6a5a4a', [(0, 0), (11, 0), (11, 9), (0, 9)])


b62.abs = True


def slope(k, P, col, mat='metal', dn=False):
    """Скат: плоский многоугольник из точек мира (x, y, z), лицом вверх."""
    p = [np.array(q, float) for q in P]; n = np.cross(p[1]-p[0], p[2]-p[0]); n /= np.linalg.norm(n)
    if (n[2] < 0) != dn: p, n = p[::-1], -n
    x = np.cross([0, 0, 1.], n); x /= np.linalg.norm(x)+1e-9; y = np.cross(n, x); raw(k, mat, p, n, col, [(float((q-p[0])@x), float((q-p[0])@y)) for q in p])


def banner_win(f, x, y, w, h, top=.33, case='#a9afb4', cw=.13, cols=2):
    """Окно-обманка заброшенного дома: печатное полотно в крашеном наличнике (голубой верх, серые шторы)."""
    g = box(x-w/2, y, x+w/2, y+h); f.edges('paint', g, -.06, 0, '#8d938f', inward=True); f.prism('paint', box(x-w/2, y, x+w/2, y+h*(1-top)), -.07, -.06, '#a3aab0'); f.prism('paint', box(x-w/2, y+h*(1-top), x+w/2, y+h), -.07, -.06, '#4f8ba3')
    fr = '#70747f'
    for q in [i/cols for i in range(cols+1)]: c = x-w/2+w*q; f.box('paint', max(c-.03, x-w/2), min(c+.03, x+w/2), y, y+h*(1-top), -.06, -.03, fr)
    for q in (0, .1, 1-top, 1-.03/h): f.box('paint', x-w/2, x+w/2, y+h*q, y+h*q+.045, -.06, -.03, fr)
    for c in (x-w/2+.02, x+w/2-.02): f.box('paint', c-.025, c+.025, y, y+h, -.06, -.03, fr)
    f.bevel('boards', box(x-w/2-cw, y-cw, x+w/2+cw, y+h+cw).difference(g), 0, .05, .012, case); f.box('boards', x-w/2-cw-.04, x+w/2+cw+.04, y+h+cw, y+h+cw+.05, 0, .1, case); return g


def brow(f, x0, x1, y, o, col, dark, step=.62, cl=0., cr=0.):
    """Дощатый карниз с кронштейнами под свесом: y = верх стены, o = вынос, cl и cr = сколько пройти за углы."""
    f.wall('boards', box(x0, y-.42, x1, y-.12), dark, z=.03, step=2); f.mould('boards', [(.03, y-.14), (.1, y-.1), (.12, y), (.03, y+.02)], x0-.04, x1+.04, dark)
    f.box('boards', x0-cl, x1+cr, y+.02, y+.1, 0, o, col, step=3); f.box('boards', x0-cl, x1+cr, y+.04, y+.24, o-.05, o, col, step=3)
    n = max(2, int((x1-x0)/step))
    for i in range(n+1): c = x0+(x1-x0)*i/n; f.box('boards', c-.06, c+.06, y-.12, y+.03, 0, o-.1, col)


def b61(k):
    """Советский 61/10, дом Ш. А. Пец: деревянный, полуподвал и бельэтаж, сквозной мезонин с фронтонами на обе стороны, за ним низкое крыло во двор.
    Углы и окна решены вместе по семи панорамам 2025 (46.295210,60.763297; 46.295610,60.763481; 46.295407,60.762996; 46.294979,60.763187 и др.), крыша по спутнику."""
    O = np.array([-443.19, 321.72]); th = math.radians(45.69); T = np.array([math.sin(th), math.cos(th)]); N_ = np.array([math.cos(th), -math.sin(th)]); Z = 60.62; P = lambda u, v: O+N_*u+T*v; V = lambda u, v, y: np.array([*P(u, v), Z+y])
    LV, LF, DE, H, ML, MR, MD = 22.58, 16.61, 5.16, 5.5, 4.44, 12.2, 16.0; GN, GD, CR, RF = '#9ba78a', '#4f6b50', '#c2b195', '#8a6a5c'; o = .65
    XF = (1.62, 3.83, 6.12, 8.36, 10.63, 12.9, 15.05); XV = (1.93, 4.33, 6.67, 8.73, 10.85, 13.0, 15.2, 17.86, 20.49)
    def side(f, L, U, blind=(), up=(), y0=-.9):
        q = [banner_win(f, u, .3, .9, .82, .0, cw=.12, case='#8f8a78') for u in U]+[banner_win(f, u, 2.85, .98, 1.75) for u in U if u not in blind]
        f.wall('boards', box(0, .0, L, H), GN, q, step=.7); f.wall('brickr', box(0, y0, L, -.05), '#a08474', z=-.05, step=1.5); f.box('boards', -.03, L+.03, -.06, .04, 0, .1, '#8b8470', step=2)
        for x0, x1 in ((0, .16), (L-.16, L)): f.box('boards', x0, x1, .04, H-.4, 0, .035, GN, step=1.5)
        for u in blind: f.bevel('boards', box(u-.62, 2.72, u+.62, 4.75).difference(box(u-.52, 2.82, u+.52, 4.65)), 0, .035, .01, GN)
        f.wall('boards', box(0, 1.78, L, 1.84), '#7f8c68', z=.02, step=2)
    ff = Frame(k, P(0, 0), N_, Z); fv = Frame(k, P(0, LV), -T, Z); fs = Frame(k, P(LF, 0), T, Z); fn = Frame(k, P(DE, LV), -N_, Z)
    # главный фасад вместе с мезонином: стена общая, без перерыва
    q = [banner_win(ff, u, .3, .9, .82, 0, cw=.12, case='#8f8a78') for u in XF]+[banner_win(ff, u, 2.85, .98, 1.75) for u in XF]; qm = [banner_win(ff, u, 6.62, .95, 1.2) for u in (6.05, 8.33, 10.6)]
    ff.wall('boards', box(0, 0, LF, H).union(box(ML, H, MR, 8.3)), GN, q+qm, step=.7); ff.wall('brickr', box(0, -.9, LF, -.05), '#a08474', z=-.05, step=1.5); ff.box('boards', -.03, LF+.03, -.06, .04, 0, .1, '#8b8470', step=2); ff.wall('boards', box(0, 1.78, LF, 1.84), '#7f8c68', z=.02, step=2)
    for x0, x1 in ((0, .16), (LF-.16, LF)): ff.box('boards', x0, x1, .04, H-.4, 0, .035, GN, step=1.5)
    ff.box('paint', 15.83, 16.17, 2.48, 3.15, 0, .03, '#e6e8e8'); ff.box('paint', 15.85, 16.15, 3.0, 3.1, .03, .035, '#b84a4a'); ff.box('zinc', 15.85, 16.4, 1.98, 2.3, 0, .03, '#8b9088'); ff.box('paint', .25, .62, 2.5, 2.85, 0, .03, '#e9ebee'); ff.text('sign', '61', .43, 2.56, .2, .035, '#24407a', maxw=.3)
    side(fv, LV, XV, (XV[3],)); side(fs, MD, (2.05, 4.6, 7.2, 9.8, 12.4)); side(fn, DE, (2.45,)); fv.box('paint', 21.85, 22.22, 2.96, 3.38, 0, .03, '#d8cfae'); fv.box('paint', 21.66, 22.46, 2.46, 2.62, 0, .03, '#c4ccd0')
    b1 = Frame(k, P(DE, MD), T, Z); b1.wall('boards', box(0, -.9, LV-MD, H), GN, step=1.2); b2 = Frame(k, P(LF, MD), -N_, Z); b2.wall('boards', box(0, -.9, LF-DE, H).union(box(LF-MR, H, LF-ML, 8.3)), GN, [banner_win(b2, u, 6.62, .95, 1.2) for u in (LF-6.05, LF-8.33, LF-10.6)], step=1.2)
    m1 = Frame(k, P(ML, MD), -T, Z); m2 = Frame(k, P(MR, 0), T, Z); [g.wall('boards', box(0, 5.9, MD, 8.3), GN, step=1.2) for g in (m1, m2)]
    for g, L in ((fv, LV), (fs, MD), (fn, DE)): brow(g, 0, L, H, o, CR, GD, cl=o, cr=o)
    brow(ff, 0, ML, H, o, CR, GD, cl=o); brow(ff, MR, LF, H, o, CR, GD, cr=o); [brow(g, 0, MD, 8.2, .7, CR, GD, cl=.7, cr=.7) for g in (m1, m2)]
    # нижняя крыша: скаты вокруг мезонина
    e, t = H+.24, 7.8; c = ML+o-o
    slope(k, [V(-o, -o, e), V(ML, -o, e), V(ML, ML, t)], RF); slope(k, [V(-o, -o, e), V(ML, ML, t), V(ML, MD, t), V(3.6, LV-2.6, 7.35), V(-o, LV-2.6, e)][:3]+[V(ML, MD, t), V(-o, MD, e)], RF)
    ra, rb = (4.44, MD, 7.8), (3.7, LV-3.3, 7.45); slope(k, [V(-o, MD, e), V(*ra), V(*rb)], RF); slope(k, [V(-o, MD, e), V(*rb), V(-o, LV+o, e)], RF); slope(k, [V(-o, LV+o, e), V(*rb), V(DE+o, LV+o, e)], RF); slope(k, [V(DE+o, LV+o, e), V(*rb), V(*ra)], '#9a8578'); slope(k, [V(DE+o, LV+o, e), V(*ra), V(DE+o, MD, e)], '#9a8578')
    m = LF-MR; slope(k, [V(LF+o, -o, e), V(MR, -o, e), V(MR, m, t)], RF); slope(k, [V(LF+o, -o, e), V(MR, m, t), V(MR, MD, t), V(LF+o, MD, e)], '#7a5e52'); b2.wall('boards', Polygon([(-o, H), (LF-MR, H), (LF-MR, t), (-o, e)]), GN, step=1.5)
    # мезонин: двускатная крыша, фронтоны с полукруглым окном, полка-карниз под фронтоном
    c, w, o2, hr = (ML+MR)/2, (MR-ML)/2, .75, 11.15; ye = 8.44
    for s in (-1, 1): slope(k, [V(c+s*(w+o2), -.85, ye), V(c, -.85, hr), V(c, MD+.75, hr), V(c+s*(w+o2), MD+.75, ye)], RF if s < 0 else '#a07c70'); slope(k, [V(c+s*(w+o2), -.85, ye-.05), V(c, -.85, hr-.05), V(c, MD+.75, hr-.05), V(c+s*(w+o2), MD+.75, ye-.05)], '#8d7d68', 'boards', True)
    for g, cc in ((ff, c), (b2, LF-c)):
        a = arch(cc, 9.2, 1.05, .62, .5, 14); g.wall('boards', Polygon([(cc-w-.05, 8.3), (cc+w+.05, 8.3), (cc, 8.3+(w+.05)*.585)]), GN, [a], step=.7); g.edges('boards', a, -.25, 0, GN, inward=True); g.prism('dark', a, -.27, -.25, '#1d1c1a'); g.bevel('boards', arch(cc, 9.12, 1.3, .82, .62, 14).difference(a), 0, .05, .01, GN); [g.box('wood', cc+x-.025, cc+x+.025, 9.2, 9.75, -.2, -.15, '#3b4a3a') for x in (-.2, .2)]
        brow(g, cc-w, cc+w, 8.2, .6, CR, GD, cl=.7, cr=.7); g.quad('metal', (cc-w-.75, 8.42, .66), (cc+w+.75, 8.42, .66), (cc+w+.75, 8.62, 0), (cc-w-.75, 8.62, 0), RF, dirt=0)
        for s in (-1, 1): p0, p1 = (cc+s*(w+o2), ye-.02), (cc, hr-.02); g.prism('boards', Polygon([p0, p1, (p1[0], p1[1]-.26), (p0[0], p0[1]-.2)]).buffer(0), .74, .84, CR); g.quad('boards', *((( p0[0], p0[1]-.12, .84), (p1[0], p1[1]-.12, .84), (p1[0], p1[1]-.12, 0), (p0[0], p0[1]-.12, 0)) if s > 0 else ((p1[0], p1[1]-.12, .84), (p0[0], p0[1]-.12, .84), (p0[0], p0[1]-.12, 0), (p1[0], p1[1]-.12, 0))), CR, dirt=0)
    # слуховое окно на улицу Виноградова, трубы, белая заплата
    d = fv.sub(dx=15.25, dz=-1.75); d.wall('boards', Polygon([(-.72, 6.4), (.72, 6.4), (.72, 7.55), (0, 8.1), (-.72, 7.55)]), '#7c4038', [a := arch(0, 6.85, .92, .68, .46, 12)], step=1); d.prism('dark', a, -.2, -.18, '#2a2420'); [d.box('wood', x-.02, x+.02, 6.85, 7.5, -.12, -.08, '#7c4038') for x in (-.18, .18)]; [d.box('boards', x0, x1, 6.3, 7.55, -2.0, 0, '#7c4038', back=True) for x0, x1 in ((-.72, -.68), (.68, .72))]
    for s in (-1, 1): r = [(s*.95, 7.42, .22), (0, 8.2, .22), (0, 8.2, -2.4), (s*.95, 7.42, -2.4)]; d.quad('metal', *(r if s > 0 else r[::-1]), '#74443c', dirt=0); d.quad('metal', *(r[::-1] if s > 0 else r), '#5b3630', dirt=0)
    fv.quad('metal', (16.1, 6.27, -.6), (17.6, 6.0, .0), (17.6, 6.5, -1.2), (16.1, 6.75, -1.75), '#eef0f0', dirt=0)
    for u, v, y0, y1, s in ((2.7, 17.0, 6.6, 8.6, .75), (3.6, 11.7, 7.2, 9.2, .65), (5.9, 13.6, 9.0, 11.1, .65), (6.3, 6.2, 9.4, 11.3, .55), (12.9, 14.2, 7.2, 9.4, .6)): h = Frame(k, P(u, v), N_, Z); h.box('brickr', -s/2, s/2, y0, y1-.25, -s/2, s/2, '#d2b8a8', back=True); h.box('plaster', -s/2-.06, s/2+.06, y1-.25, y1, -s/2-.06, s/2+.06, '#c9b8a8', back=True)
    h = Frame(k, P(7.2, 4.4), N_, Z); h.tube('iron', [(0, 9.8, 0), (0, 13.0, 0)], .025, '#55504a', 5); h.tube('iron', [(-.9, 12.7, 0), (.9, 12.7, 0)], .015, '#55504a', 4)
    # низкое ветхое крыло во двор
    A, B, C, D = P(9.0, MD), P(9.0, 24.2), P(16.2, 24.2), P(16.2, MD); hw = 4.1
    for a_, b_, U in ((B, A, (2.2, 5.6)), (C, B, (1.7, 5.0)), (D, C, (2.5, 5.5))):
        g = Frame(k, a_, b_-a_, Z+.3); l = float(np.hypot(*(b_-a_))); qq = [box(u-.42, 2.1, u+.42, 3.1) for u in U]; g.wall('boards', box(0, -.8, l, hw), '#7f9075', qq, step=.9); [(g.prism('boardsv', w_, -.08, -.02, '#5a3a30'), g.bevel('boards', w_.buffer(.1, join_style=2).difference(w_), 0, .04, .01, '#6d7a63')) for w_ in qq]
    y = hw+.35; r1, r2 = V(12.6, MD, 6.7), V(12.6, 21.8, 6.5); a_, b_, c_, d_ = V(8.4, MD, y), V(8.4, 24.8, y), V(16.8, 24.8, y), V(16.8, MD, y)
    slope(k, [a_, b_, r2, r1], '#8a7468'); slope(k, [c_, d_, r1, r2], '#7c675c'); slope(k, [b_, c_, r2], '#8f7a68'); [slope(k, l, '#6d6256', 'boards', True) for l in ([a_-[0, 0, .05], b_-[0, 0, .05], c_-[0, 0, .05], d_-[0, 0, .05]],)]
    p = lambda u, v: V(u, v, y+(u-8.4)*(6.7-y)/4.2+.05); slope(k, [p(8.35, 18.6), p(8.35, 23.2), p(10.9, 22.6), p(10.9, 18.6)], '#e8ecee'); g = Frame(k, P(16.2, 24.2), T, Z); g.prism('boards', Polygon([(0, -.8), (1.9, -.8), (1.9, .6), (0, 3.4)]), -.05, .0, '#7f9075'); slope(k, [V(16.7, 24.2, 3.6), V(16.7, 26.3, .75), V(9.2, 26.3, .75), V(9.2, 24.2, 3.6)], '#74695c', 'boards') if False else None


b61.abs = True


def b63(k):
    """Советский 63А, магазин «Дом цветов»: низкий белёный, зелёный крутой скат к улице, пологая светлая крыша назад, входной короб из белого пластика.
    Место решено по трём панорамам 2025 (46.295611,60.762904; 46.295407,60.762996) и спутнику."""
    A, B = P2((-422.63, 303.41), (-410.52, 291.77)); t = (B-A)/np.hypot(*(B-A)); L = float(np.hypot(*(B-A))); Z = 60.95; f = Frame(k, A, t, Z); D = 8.4; WW, GR = '#efe6df', '#30594a'; n = f.n; H = []; hw = 3.7
    def win(g, u):
        a = arch(u, 1.27, 1.0, 1.42, .1, 8); window(g, u, 1.27, 1.0, 1.42, .1, 2, (.7,), frame='#f3f3f0', depth=.2, sill=None, reveal=WW, dark=1)
        for i in range(1, 5): g.box('paint', u-.5+i*.2-.012, u-.5+i*.2+.012, 1.27, 2.62, -.06, -.04, '#f6f6f4')
        for y in (1.55, 1.85, 2.15, 2.45): g.box('paint', u-.48, u+.48, y-.012, y+.012, -.06, -.04, '#f6f6f4')
        g.box('zinc', u-.58, u+.58, 1.16, 1.24, 0, .1, '#8f9290'); g.box('plaster', u-.55, u+.55, .9, 1.0, 0, .07, WW); [g.box('plaster', u+s*.5-.12, u+s*.5+.12, .98, 1.1, 0, .07, WW) for s in (-1, 1)]; g.box('plaster', u-.58, u+.58, 2.86, 2.98, 0, .07, WW); return a
    U = (1.48, 3.14, 4.85, 11.8, 13.62, 15.4); H = [win(f, u) for u in U]; f.wall('plaster', box(0, .25, L, hw), WW, H, step=.8); f.wall('plaster', box(0, -.8, L, .25), '#e3cfc4', z=.05, step=1.5)
    for u, s in zip(U, ('ГОРШКИ, КАШПО', 'КОМНАТНЫЕ ЦВЕТЫ', 'ГРУНТЫ, УДОБРЕНИЯ', 'ШАРЫ, ОТКРЫТКИ', 'ПОДАРКИ, СУВЕНИРЫ', 'БУКЕТЫ, КОМПОЗИЦИИ')): f.box('sign', u-.78, u+.78, 3.18, 3.6, .02, .06, '#26402c'); f.text('sign', s, u, 3.28, .24, .07, '#cfd3a4', maxw=1.45)
    # входной короб
    x0, x1, z1, y0 = 6.5, 9.65, 1.25, -.1; g = f.sub(dz=z1); PV = '#f4f4f2'; c = (x0+x1)/2
    ho = [box(x0+.62, 2.42, x0+1.02, 2.95), box(x0+1.15, 2.42, x1-1.05, 2.95), box(x1-.93, 2.42, x1-.6, 2.95), box(x0+.62, .95, x0+1.02, 2.3), box(x0+1.27, .95, x1-1.2, 2.2), box(x1-.93, .95, x1-.6, 2.3)]
    g.wall('trim', box(x0, y0, x1, 3.12), PV, ho, step=1); [(g.prism('trim', w, -.06, -.04, '#59656a'), g.face('glass', w, -.035, (1, 1, 1), uv=lambda q: np.column_stack([.3+0*q[:, 0], .3+0*q[:, 1]])), g.edges('trim', w, -.05, 0, PV, inward=True)) for w in ho]; g.box('trim', x0+1.14, x0+1.2, y0+.05, 2.36, 0, .04, '#dfe1e0'); g.box('trim', x1-1.12, x1-1.06, y0+.05, 2.36, 0, .04, '#dfe1e0'); g.box('trim', x0+1.2, x1-1.12, 2.3, 2.36, 0, .04, '#dfe1e0'); g.tube('trim', [(x0+1.32, .95, .02), (x0+1.32, .95, .1), (x0+1.32, 1.3, .1), (x0+1.32, 1.3, .02)], .02, PV, 6)
    f.box('trim', x0, x0+.05, y0, 3.1, 0, z1, PV, back=True); f.box('trim', x1-.05, x1, y0, 3.1, 0, z1, PV, back=True); f.box('trim', x0, x1, 3.05, 3.15, 0, z1+.05, PV); f.box('concrete', x0-.1, x1+.1, -.6, y0, 0, z1+.15, '#b8a392', back=True)
    s = f.sub(dz=1.36); s.box('sign', 6.15, 9.95, 3.08, 3.76, -.04, .02, '#2f6b43'); s.text('sign', 'ДОМ', 7.4, 3.2, .42, .03, '#ffffff', maxw=1.3); s.text('sign', 'Цветов', 8.95, 3.25, .36, .03, '#c8423c', 'serif', maxw=1.7)
    # крыша: крутой скат металлочерепицей к улице с вальмочками, пологий светлый назад
    Q = lambda u, d, y: np.array([*(A+t*u+n*d), Z+y]); e, r = 3.52, 5.85; a0, b0, a1, b1 = Q(-.75, .8, e), Q(L+.6, .8, e), Q(.55, -.75, r), Q(L+.2, -.75, r)
    slope(k, [a0, b0, b1, a1], GR, 'prof'); slope(k, [a0, a1, Q(-.75, -2.6, e)], GR, 'prof'); slope(k, [b0, b1, Q(L+.6, -2.2, e)], GR, 'prof'); slope(k, [a1, b1, Q(L+.5, -D-.5, 3.75), Q(-.5, -D-.5, 3.75)], '#b9c6cc', 'metal')
    for i in range(1, 7): q = i/7; f.tube('zinc', [(-.75+1.3*q, e+(r-e)*q+.03, .8-1.55*q), (L+.6-.4*q, e+(r-e)*q+.03, .8-1.55*q)], .018, '#155a3e', 4)
    f.tube('zinc', [(.55, r+.02, -.75), (L+.2, r+.02, -.75)], .06, '#8a4a3a', 6); slope(k, [a0, b0, Q(L+.6, 0, e+.03), Q(-.75, 0, e+.03)], '#3d5a4c', 'boards', True); f.box('zinc', -.75, L+.6, e-.06, e+.03, .78, .82, GR, step=4)
    for (a, b, u0) in ((B, B-n*D, 0), (B-n*D, A-n*D, 0), (A-n*D, A, 0)):
        g = Frame(k, a, b-a, Z); l = float(np.hypot(*(b-a))); ww = [win(g, u) for u in ((2.0, 5.0) if l < 10 else (2.5, 6, 11, 14.5))] if a is not A else []; up = Polygon([(0, 0), (l, 0), (l, 3.7), (0, 3.7)]); g.wall('plaster', box(0, .25, l, 3.75), WW, ww, step=1.2); g.wall('plaster', box(0, -.8, l, .25), '#e3cfc4', z=.04, step=2)
    for a, s in ((A, -1), (B, 1)):                                                             # треугольники боков под пологим скатом
        u = 0 if s < 0 else L; slope_ = [Q(u, -.75, r-.1), Q(u, 0, 3.7), Q(u, -D, 3.7)]; m = np.array([*(t*s), 0.]); v = slope_ if np.dot(np.cross(slope_[1]-slope_[0], slope_[2]-slope_[0]), m) > 0 else slope_[::-1]; raw(k, 'boards', v, m, '#d8d4cc', [(0, 0), (1, 2), (8, 2)])


b63.abs = True


def b6v(k):
    """Виноградова 6: бревенчатый двухъярусный торец, низкая дощатая пристройка с облезшей краской, кирпичный брандмауэр, сзади серая двухэтажная часть.
    Решено по четырём видам 2025 (46.295041,60.762206; 46.295235,60.762319; 46.294882,60.762105) и спутнику. На карте контур вдвое длиннее, чем дом."""
    A, B = P2((-442.85, 215.23), (-452.22, 205.23)); t = (B-A)/np.hypot(*(B-A)); Z = 60.68; f = Frame(k, A, t, Z); n = f.n; L = 13.7; M = 3.86; Q = lambda u, d, y: np.array([*(A+t*u-n*d), Z+y]); LG, BD, OR, WF_ = '#8a7a6a', '#6e6963', '#a8714a', '#e9ebe9'; D = 6.8
    def win(g, x, y, w, h, s=.42, c=.15):
        q = box(x-w/2, y, x+w/2, y+h); window(g, x, y, w, h, 0, 1, (), frame='#f4f5f4', depth=.1, sill=None, reveal='#d8dad8'); g.box('trim', x-w/2+w*s-.05, x-w/2+w*s+.05, y, y+h, -.08, -.02, '#f4f5f4')
        g.bevel('trim', box(x-w/2-c, y-c, x+w/2+c, y+h+c).difference(q), 0, .05, .012, WF_); g.box('zinc', x-w/2-c, x+w/2+c, y-c-.05, y-c+.02, 0, .12, '#cfd2d0'); return q
    # сруб в два яруса
    q0 = win(f, 1.97, .8, 1.5, 1.5); f.wall('logs', box(0, -.2, M, 3.1), LG, [q0], step=.7); q1 = win(f, 2.05, 3.95, 1.3, 1.3); f.wall('boardsv', box(0, 3.1, M, 5.45), BD, [q1], step=.8); f.wall('boards', Polygon([(-.3, 5.42), (M+.3, 5.42), (M/2, 6.75)]), '#b9b3a2', step=.7); f.box('boards', -.1, M+.1, 3.04, 3.14, 0, .12, '#7a6a58'); f.box('boards', -.1, M+.1, 5.36, 5.48, 0, .12, '#77706a'); f.wall('brickr', box(0, -.9, M, -.2), '#9a6a58', z=-.03)
    f.box('sign', .12, .72, 2.05, 2.22, .02, .05, '#2f62a8'); f.text('sign', 'ул. Виноградова 6', .42, 2.1, .06, .055, '#f2f5fa', maxw=.52)
    for x in (.0, M): f.box('wood', x-.1, x+.1, -.2, 3.05, -.1, .1, '#6f5f50', step=.4)
    g = Frame(k, A-n*D, n, Z); qs = [win(g, 2.2, .8, 1.1, 1.3), win(g, 4.8, .8, 1.1, 1.3)]; g.wall('logs', box(0, -.2, D, 3.1), LG, qs, step=.8); g.wall('boardsv', box(0, 3.1, D, 5.45), OR, step=1); g.wall('brickr', box(0, -.9, D, -.2), '#9a6a58', z=-.03)
    g = Frame(k, A+t*M, -n, Z); g.wall('boardsv', box(0, 2.9, D, 5.45), OR, step=.8); g.box('zinc', -.1, 4.0, 3.0, 3.06, 0, .2, '#a9b0b4') if False else None
    c, hr, o = M/2, 6.8, .45
    for s in (-1, 1): e = [Q(c+s*(M/2+o), -.45, 5.32), Q(c, -.45, hr), Q(c, D, hr), Q(c+s*(M/2+o), D, 5.32)]; slope(k, e, '#aab4b8', 'prof'); slope(k, [p-[0, 0, .05] for p in e], '#8f8778', 'boards', True); f.prism('boards', Polygon([(c+s*(M/2+o), 5.3), (c, hr-.02), (c, hr-.2), (c+s*(M/2+o), 5.12)]).buffer(0), .4, .46, '#a9a398')
    for u0, u1, d0, d1, y0, y1 in ((M-.6, M+3.0, 5.2, 9.0, 4.2, 5.35),):                          # второй мезонин дальше от улицы, рыжая доска
        g = Frame(k, Q(u0, d0, 0)[:2], t, Z); g.wall('boardsv', Polygon([(0, 3.4), (u1-u0, 3.4), (u1-u0, 4.95), (0, 5.6)]), OR, step=1); slope(k, [Q(u0-.3, d0-.4, 5.75), Q(u1+.4, d0-.4, 4.95), Q(u1+.4, d1, 4.95), Q(u0-.3, d1, 5.75)], '#aab4b8', 'prof'); g = Frame(k, Q(u1, d0, 0)[:2], -n, Z); g.wall('boardsv', box(0, 3.0, d1-d0, 4.95), OR, step=1.5)
    # низкая пристройка: доска с остатками краски, снизу серая
    PE = 13.08; q = [win(f, u, .95, 1.5, 1.35) for u in (5.1, 8.32, 11.5)]; f.wall('boards', box(M, 1.35, PE, 3.05), '#cba892', q, step=.7); f.wall('boards', box(M, -.6, PE, 1.35), '#a09488', q, step=.7); f.box('boards', M, PE, 2.98, 3.16, 0, .06, '#9a4a34', step=2); f.box('boards', M, M+.14, -.3, 3.0, 0, .05, '#c8a888'); f.box('boards', PE-.12, PE, -.3, 3.0, 0, .05, '#b99a82')
    hb = [Q(M-.05, -.45, 3.2), Q(PE+.05, -.45, 3.2), Q(PE+.05, 3.4, 5.02), Q(M-.05, 3.4, 5.02)]; slope(k, hb, '#c4cdd2', 'prof'); slope(k, [p-[0, 0, .05] for p in hb], '#cfc6b4', 'boards', True); f.box('boards', M-.05, PE+.05, 3.04, 3.2, .42, .47, '#d9d4c8', step=3); slope(k, [Q(M, D+.3, 3.1), Q(PE+.05, D+.3, 3.1), Q(PE+.05, 3.4, 5.02), Q(M, 3.4, 5.02)], '#b4bec4', 'prof')
    slope(k, [Q(M-.05, -.5, 3.3), Q(M+.5, -.5, 3.27), Q(M+.5, 3.3, 5.05), Q(M-.05, 3.3, 5.25)], '#b9c1c5', 'metal'); g = Frame(k, Q(M, D, 0)[:2]+t*(PE-M), -t, Z); g.wall('boards', box(0, -.6, PE-M, 3.1), '#a09488', step=1.5)
    # брандмауэр
    g = Frame(k, B, -n, Z); w = Polygon([(0, -.8), (D, -.8), (D, 3.2), (3.4, 5.1), (0, 3.35)]); g.wall('brickr', w, '#bd8470', step=.6); f.box('brickr', PE, L, -.8, 3.3, -.3, .02, '#b47c68', step=.5); g2 = Frame(k, B-t*.62, -n, Z); [k_ for k_ in ()]
    g.sweep('zinc', [(.06, -.02), (.06, .1), (-.66, .1), (-.66, -.02)], [(-.12, 3.27), (3.4, 5.12), (D+.12, 3.2)], '#a8b4bc')
    # серая часть сзади
    u1, d0, d1, dr = 12.7, 4.6, 10.6, 9.1; g = Frame(k, Q(u1, d0, 0)[:2], -n, Z); y = lambda d: 4.95+(d-4.2)*(5.95-4.95)/(dr-4.2); GY = '#b5b2a8'; q = [win(g, 7.55-d0, 3.4, .95, 1.05, .5, .06), win(g, 7.4-d0, .95, .55, .9, .5, .06)]
    g.wall('plaster', Polygon([(0, -.6), (d1-d0, -.6), (d1-d0, 4.35), (dr-d0, 5.9), (0, y(d0)-.05)]), GY, q, step=.8)
    for yy in (1.2, 2.45, 3.7): g.box('trim', 0, d1-d0, yy, yy+.02, 0, .008, '#9a978d')
    LB = 9.2; g = Frame(k, Q(u1, d1, 0)[:2], -t, Z); g.wall('plaster', box(0, -.6, LB, 4.35), GY, [win(g, u, y_, 1.0, 1.1, .5, .06) for u in (2.5, 6.2) for y_ in (.95, 3.0)], step=1.2); g = Frame(k, Q(u1-LB, d1, 0)[:2], n, Z); g.wall('plaster', Polygon([(0, -.6), (d1-d0, -.6), (d1-d0, 4.9), (d1-dr, 5.9), (0, 4.35)]), GY, step=1.2)
    slope(k, [Q(u1+.4, 4.0, y(4.0)), Q(u1+.4, dr, 6.0), Q(u1-LB, dr, 6.0), Q(u1-LB, 4.0, y(4.0))], '#b9c3c8', 'prof'); r = [Q(u1+.4, dr, 6.0), Q(u1+.4, d1+.5, 4.0), Q(u1-LB, d1+.5, 4.0), Q(u1-LB, dr, 6.0)]; slope(k, r, '#b0bac0', 'prof'); slope(k, [p-[0, 0, .06] for p in r], '#7a4a36', 'boards', True); g = Frame(k, Q(u1+.4, d0, 0)[:2], -n, Z); g.prism('boards', Polygon([(dr-d0, 6.0), (d1+.5-d0, 4.0), (d1+.5-d0, 3.8), (dr-d0, 5.8), (0, y(d0)-.2), (0, y(d0))]).buffer(0), -.03, .02, '#8a5a44')
    g = Frame(k, Q(u1+1.5, 8.7, 0)[:2], -n, Z); g.wall('plaster', box(0, -.6, 2.6, 2.4), GY, [win(g, .75, .95, .5, 1.1, .5, .05), d_ := box(1.55, .0, 2.35, 2.0)], step=.8); g.prism('boardsv', d_, -.06, 0, '#7a4a30'); g = Frame(k, Q(u1, 8.7, 0)[:2], t, Z); g.wall('plaster', box(0, -.6, 1.5, 2.4), GY, step=1); g = Frame(k, Q(u1+1.5, 11.3, 0)[:2], -t, Z); g.wall('plaster', box(0, -.6, 1.5, 2.4), GY, step=1); slope(k, [Q(u1, 8.4, 2.75), Q(u1+1.8, 8.4, 2.42), Q(u1+1.8, 11.6, 2.42), Q(u1, 11.6, 2.75)], '#6b4a3c', 'metal')
    g = Frame(k, Q(6.3, 4.5, 0)[:2], t, Z); g.box('brickw', -.32, .32, 4.0, 5.9, -.32, .32, '#d6cbbb', back=True); g.box('brickr', -.36, .36, 5.9, 6.25, -.36, .36, '#b08a78', back=True)


b6v.abs = True


def b4v(k):
    """Виноградова 4: бирюзовый деревянный дом с мезонином под фронтоном, резными наличниками и крыльцом на точёных столбах.
    Решено по четырём видам 2025 (46.294713,60.761992; 46.294882,60.762105; 46.294550,60.761877; 46.295041,60.762206) и спутнику."""
    A = np.array([-453.59, 189.94]); th = math.radians(215.9); t = np.array([math.sin(th), math.cos(th)]); Z = 61.22; f = Frame(k, A, t, Z); n = f.n; L, D, H = 26.88, 13.8, 7.35; Q = lambda u, d, y: np.array([*(A+t*u-n*d), Z+y]); W, TR, RF = '#bfd0cc', '#e2ddcb', '#c3ccd0'; U = (1.95, 5.5, 9.1, 12.32, 16.3, 20.3, 24.3); GL = '#e9e9e4'
    def win(g, x, y, w=1.2, h=1.85, leaf_=0):
        q = window(g, x, y, w, h, 0, 2, (.36,), frame=GL if leaf_ else '#8b8478', depth=.1, sill=None, reveal=TR, dark=1); hw = w/2
        for s in (-1, 1): g.bevel('trim', Polygon([(x+s*hw, y-.12), (x+s*(hw+.2), y-.12), (x+s*(hw+.2), y-.3), (x+s*(hw+.13), y-.42), (x+s*(hw+.06), y-.3), (x+s*hw, y-.2)]).buffer(0).union(box(min(x+s*hw, x+s*(hw+.2)), y-.12, max(x+s*hw, x+s*(hw+.2)), y+h)), 0, .05, .012, TR)
        g.bevel('trim', box(x-hw-.2, y+h, x+hw+.2, y+h+.2), 0, .06, .012, TR); g.box('trim', x-hw-.27, x+hw+.27, y+h+.2, y+h+.26, 0, .13, TR); g.prism('trim', Polygon([(x-.3, y+h+.26), (x+.3, y+h+.26), (x, y+h+.36)]), 0, .05, TR); g.box('trim', x-hw, x+hw, y-.12, y, 0, .07, TR); return q
    def side(g, l, q, garland=True):
        g.wall('boards', box(0, .1, l, H), W, q, step=.7); g.wall('concrete', box(0, -1.2, l, .1), '#5a5754', z=-.08, step=2); g.box('boards', -.03, l+.03, .02, .14, 0, .09, '#7d8f8c', step=2)
        g.box('boards', 0, l, H-.02, H+.38, 0, .04, TR, step=2); g.mould('boards', [(.04, H-.06), (.1, H), (.1, H+.08), (.04, H+.1)], 0, l, TR); g.box('boards', -.6, l+.6, H+.36, H+.42, 0, .6, '#d9d4c4', step=3); g.box('boards', -.6, l+.6, H+.38, H+.52, .56, .61, '#d3cdbb', step=3)
        for x0, x1 in ((0, .32), (l-.32, l)):
            g.box('boards', x0, x1, .14, H, 0, .05, TR, step=1.5); c = (x0+x1)/2
            for y in (2.0, 5.6): g.bevel('trim', Polygon([(c-.1, y), (c, y-.55), (c+.1, y), (c, y+.55)]), .05, .075, .012, W)
        if garland: g.tube('wire', [(x, 3.95-.08*abs(math.sin(x*1.1)), .1) for x in np.arange(.3, l-.2, .5)], .012, '#6b6f6e', 4)
    q = [win(f, u, 4.87) for u in U]+[win(f, u, 1.36, 1.25, 1.8, 1) for i, u in enumerate(U) if i != 3]; dr = box(11.62, .3, 12.98, 2.72); side(f, L, q+[dr])
    f.edges('trim', dr, -.12, 0, TR, inward=True); f.prism('boardsv', dr, -.16, -.1, '#8c4b2c'); f.box('boardsv', 12.28, 12.32, .3, 2.6, -.1, -.07, '#6b3620')
    for c in (11.95, 12.65):
        for y in (.5, 1.25, 1.95): f.bevel('boardsv', box(c-.24, y, c+.24, y+.58), -.1, -.07, .02, '#97532f')
    f.box('trim', 11.48, 11.62, .3, 2.86, 0, .05, TR); f.box('trim', 12.98, 13.12, .3, 2.86, 0, .05, TR); f.box('trim', 11.48, 13.12, 2.72, 2.88, 0, .05, TR)
    f.box('sign', 9.42, 10.28, 2.3, 2.85, .02, .05, '#cdbf8e'); [f.text('sign', s_, 9.85, y, .08, .055, '#3a3426', maxw=.76) for s_, y in (('ОАО «ВЕЛИКОУСТЮГСКИЙ', 2.66), ('ЛЕСОПЕРЕРАБАТЫВАЮЩИЙ', 2.53), ('КОМБИНАТ»', 2.4))]; f.box('trim', 18.34, 18.46, .1, H, .08, .19, '#b4c0c2')
    # торец к дому 6 и остальные стены
    g = Frame(k, A-n*D, n, Z); q = [win(g, u, y, 1.2, h, i) for u in (3.45, 7.25, 10.9) for i, (y, h) in enumerate(((4.87, 1.85), (1.36, 1.8)))]; side(g, D, q); g.tube('zinc', [(6.1, 2.0, .3), (6.1, 6.9, .3), (6.1, 7.5, .78), (6.1, 10.3, .78)], .12, '#a7adb0', 10); g.lathe('zinc', [(.12, 0), (.2, .04), (.02, .2)], 6.1, .78, '#a7adb0', 10, y=10.4); g.box('iron', 5.6, 6.8, 1.88, 1.96, 0, .8, '#5f6466', back=True); ac(g, 7.75, 5.0); g.tube('trim', [(.6, 3.9, .14), (D-.1, 3.9, .14), (D-.1, .3, .14)], .035, '#c9a63c', 6); g.text('sign', '4', D-1.1, 3.05, .3, .05, '#3f6d86', maxw=.3)
    g = Frame(k, A+t*L, -n, Z); q = [win(g, u, y, 1.2, h, i) for u in (2.9, 6.55, 10.35) for i, (y, h) in enumerate(((4.87, 1.85), (1.36, 1.8)))]; side(g, D, q, False); ac(g, 1.2, 5.6); g = Frame(k, A+t*L-n*D, -t, Z); q = [win(g, u, y, 1.2, h, i) for u in U for i, (y, h) in enumerate(((4.87, 1.85), (1.36, 1.8)))]; side(g, L, q, False)
    roof(k, (A, A+t*L, A+t*L-n*D, A-n*D), Z+H+.5, 3.45, .62, RF, (1, 1), 'metal')
    # мезонин над серединой главного фасада: полукруглое окно веером, фронтон с полкой
    x0, x1, c, dm = 9.98, 14.9, 12.42, .75; g = f.sub(dz=-dm); a = arch(c, 8.72, 1.95, .98, .92, 20); g.wall('boards', Polygon([(x0, 7.9), (x1, 7.9), (x1, 9.95), (x0, 9.95)]), W, [a], step=.7); window(g, c, 8.72, 1.95, .98, .92, 2, (), frame=TR, depth=.12, sill=None, reveal=TR, dark=1, fan=True)
    for q_ in (.35, .7, math.pi-.7, math.pi-.35): g.tube('trim', [(c+.36*math.cos(q_), 8.74+.36*math.sin(q_), -.08), (c+.95*math.cos(q_), 8.74+.9*math.sin(q_), -.08)], .028, TR, 5)
    g.sweep('trim', [(0, 0), (.06, 0), (.06, .13), (0, .13)][::-1], arc_path(c, 8.72, 1.95, .98, .92, 20)[::-1], TR); g.box('trim', c-1.15, c+1.15, 8.6, 8.72, 0, .07, TR)
    for xa, xb in ((x0, x0+.12), (x1-.12, x1)): g.box('boards', xa, xb, 7.9, 9.95, 0, .04, TR)
    for s, x in ((-1, x0), (1, x1)): h = Frame(k, *((A+t*x0-n*7.4)[:2], n) if s < 0 else ((A+t*x1-n*dm)[:2], -n), Z); h.wall('boards', box(0, 7.9, 7.4-dm, 9.95), W, step=1.5)
    o, hw, ya, ye = .42, (x1-x0)/2, 11.62, 9.92; g.box('boards', x0-o, x1+o, 9.78, 9.95, 0, .42, '#d9d4c4', step=2); g.quad('metal', (x0-o, 9.97, .44), (x1+o, 9.97, .44), (x1+o, 10.22, 0), (x0-o, 10.22, 0), RF, dirt=0); g.wall('boards', Polygon([(x0+.1, 10.1), (x1-.1, 10.1), (c, 11.5)]), W, step=.7)
    for s in (-1, 1):
        r = [Q(c+s*(hw+o), dm-.45, ye), Q(c, dm-.45, ya), Q(c, 7.6, ya), Q(c+s*(hw+o), 7.6, ye)]; slope(k, r, RF); slope(k, [p-[0, 0, .05] for p in r], '#d9d4c4', 'boards', True); g.prism('boards', Polygon([(c+s*(hw+o), ye), (c, ya), (c, ya-.2), (c+s*(hw+o), ye-.16)]).buffer(0), .4, .47, TR)
    for x, d, y in ((c, 1.2, 11.5), (18.3, 5.0, 10.6)): h = Frame(k, Q(x, d, 0)[:2], t, Z); h.tube('iron', [(0, y, 0), (0, y+1.9, 0)], .022, '#4a4d4f', 5); [h.tube('iron', [(0, y+.8, 0), (s*.6, y-.1, .2)], .01, '#4a4d4f', 4) for s in (-1, 1)]
    h = Frame(k, Q(2.0, 7.6, 0)[:2], n, Z); h.wall('boards', Polygon([(-1.5, 8.6), (1.5, 8.6), (1.5, 9.2), (0, 9.95), (-1.5, 9.2)]), W, step=1); h.box('trim', -.5, .5, 8.75, 9.35, 0, .05, TR); [h.box('boards', -.44, .44, y, y+.05, .05, .08, '#8f9a98') for y in np.arange(8.8, 9.3, .1)]
    for s in (-1, 1): r = [Q(1.7, 7.6-s*1.8, 9.1), Q(1.7, 7.6, 10.02), Q(5.2, 7.6, 10.02), Q(5.2, 7.6-s*1.8, 9.1)]; slope(k, r, RF)
    # сухой ствол берёзы со спиленным верхом за проездом (46.294882,60.762105, азимут 115)
    h = Frame(k, (-428.3, 183.8), t, Z); h.lathe('concrete', [(.95, -.6), (.75, .2), (.6, 1.2), (.52, 4.5), (.5, 6.6), (.42, 7.6), (.05, 7.7)], 0, 0, '#b89d7e', 12); h.tube('concrete', [(.1, 6.4, 0), (.45, 7.2, .1), (.75, 7.75, .15)], [.3, .27, .22], '#b89d7e', 9)
    # крыльцо
    p0, p1, z1, yf, c = 10.45, 13.9, 2.1, .3, 12.2; P = f; P.box('boards', p0, p1, yf-.06, yf, 0, z1, '#9a5a44', back=True)
    for a_, b_ in ((p0, 11.35), (13.0, p1)): P.box('boardsv', a_, b_, -.7, yf-.06, 0, z1, '#8d3f2e', back=True); P.box('trim', a_, b_, yf+.95, yf+1.02, z1-.1, z1-.02, TR); P.box('trim', a_, b_, yf+.06, yf+.12, z1-.1, z1-.02, TR); [baluster(P, x, yf+.12, .83, z1-.06, '#d7e2e2', 'trim') for x in np.arange(a_+.14, b_-.08, .13)]
    for x in (p0+.06, p1-.06): P.box('trim', x-.04, x+.04, yf+.95, yf+1.02, .1, z1, TR, back=True); [P.box('trim', x-.025, x+.025, yf, yf+.95, z, z+.05, '#d7e2e2', back=True) for z in np.arange(.2, z1-.1, .14)]
    for i in range(4): P.box('boards', 11.35, 13.0, -.7, yf-.06-.17*(i+1)+.17, 0, z1-.55+.26*i, '#96503e', back=True)
    for x in (p0+.08, 11.4, 12.95, p1-.08): P.lathe('trim', [(.085, yf), (.085, yf+1.0), (.05, yf+1.05), (.09, yf+1.25), (.055, yf+1.45), (.1, yf+1.65), (.055, yf+1.85), (.09, yf+2.05), (.055, yf+2.25), (.09, yf+2.5), (.09, 3.35)], x, z1-.1, TR, 10)
    for x in (p0+.08, p1-.08): P.lathe('trim', [(.08, yf), (.08, 3.35)], x, .15, TR, 8)
    P.box('trim', p0-.05, p1+.05, 3.2, 3.42, z1-.2, z1, TR, back=True); P.box('trim', p0, p0+.12, 3.2, 3.42, 0, z1, TR, back=True); P.box('trim', p1-.12, p1, 3.2, 3.42, 0, z1, TR, back=True); g = P.sub(dz=z1); xe, yt = 2.2, 4.72; g.wall('boardsv', Polygon([(c-xe+.15, 3.42), (c+xe-.15, 3.42), (c, yt-.1)]), W, step=.8)
    for s in (-1, 1): r = [Q(c+s*xe, -z1-.3, 3.42), Q(c, -z1-.3, yt), Q(c, .05, yt), Q(c+s*xe, .05, 3.42)]; slope(k, r, RF); slope(k, [p-[0, 0, .05] for p in r], '#d9d4c4', 'boards', True); g.prism('boards', Polygon([(c+s*xe, 3.44), (c, yt+.02), (c, yt-.14), (c+s*xe, 3.3)]).buffer(0), .26, .32, '#d8c9a8')
    for a_ in range(6): q_ = a_*math.pi/3+math.pi/6; g.tube('wire', [(c, 3.95, .03), (c+.36*math.cos(q_), 3.95+.36*math.sin(q_), .03)], .012, '#8d9a9c', 4)
    P.box('boards', 10.25, 14.1, -.6, .16, z1, 4.6, '#b07468', back=True); P.box('boards', 10.25, 14.1, -.6, -.16, 4.6, 8.0, '#b07468', back=True)


b4v.abs = True
