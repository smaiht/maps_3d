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
