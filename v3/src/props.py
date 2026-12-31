"""Мелочи дворов и обочин по точкам полного круга: клумбы из шин, качели, кучи песка и кирпича, колонка, скамейки, брёвна. Места в метрах модели, высота берётся с земли, картинки не нужны.
Каждая точка: функция с перечнем вещей, внизу список PL. Собирает game/src/detail.py, одну точку быстро пересчитывает tools/odin.py."""
from kit import *

LF = ('#3f5a24', '#4c6a2a', '#5b7a33', '#37501f')


def dim(c, k=.68): return '#%02x%02x%02x' % tuple(int(int(c[i:i+2], 16)*k) for i in (1, 3, 5))          # на солнце краска светлее снимка: берём темнее


class Yard:
    def __init__(s, k, H, seed=1): s.k, s.H, s.r = k, H, np.random.default_rng(seed)

    def fr(s, x, y, az=0., dz=0.):
        """Рамка в точке: x вдоль азимута az, y вверх, z вправо от него."""
        a = math.radians(az); f = Frame(s.k, (x, y), (math.sin(a), math.cos(a)), float(s.H(x, y))+dz, dirt=False); return f

    # --- растения
    def leaves(s, x, y, r, h, n, w, cols=LF, dz=0., up=.55):
        """Куст из выгнутых листьев: хоста, пион, трава в клумбе. r вылет, h высота, w ширина листа."""
        f = s.fr(x, y, 0, dz); L, N, I, C = [], [], [], []; o = 0
        for i in range(n):
            a = 2.4*i+s.r.uniform(-.4, .4); q = math.sqrt((i+.5)/n); R, Hh = r*q*s.r.uniform(.8, 1.1), h*(1-.55*q*q)*s.r.uniform(.8, 1.1); d, p = np.array((math.sin(a), math.cos(a))), np.array((math.cos(a), -math.sin(a))); c = np.array(hexc(cols[int(s.r.integers(len(cols)))]))*s.r.uniform(.8, 1.15)
            for t, ww, z in ((.12, .25, .0), (.5, 1., .8), (.8, .85, 1.), (1.12, .05, .72)):
                for sg in (-1, 1): b = d*R*t+p*sg*ww*w/2; L.append((b[0], Hh*z, b[1])); n_ = np.array((d[0]*.35, up+.3, d[1]*.35))+np.array((p[0], 0, p[1]))*sg*.25; N.append(n_/np.linalg.norm(n_)); C.append(c*(.34+.24*z))
            for j in range(3): q0 = o+2*j; I += [(q0, q0+1, q0+3), (q0, q0+3, q0+2), (q0, q0+3, q0+1), (q0, q0+2, q0+3)]
            o += 8
        f.raw('cloth', L, N, I, np.array(C), dirt=0.)

    def flowers(s, x, y, r, h, n, cols, dz=0., size=.05, green=LF):
        """Цветы: зелень и цветные головки над ней."""
        s.leaves(x, y, r, h*.8, max(10, n//2), .07, green, dz); f = s.fr(x, y, 0, dz)
        for i in range(n):
            a, q = s.r.uniform(0, 6.283), math.sqrt(s.r.random())*r; u, v, z = q*math.sin(a), q*math.cos(a), h*s.r.uniform(.75, 1.05); c = cols[int(s.r.integers(len(cols)))]; b = size*s.r.uniform(.7, 1.2); f.tube('cloth', [(u*.7, 0, v*.7), (u, z, v)], .006, '#4a5f2c', 3); f.lathe('cloth', [(0, -b*.5), (b*.8, -b*.2), (b, b*.15), (b*.5, b*.45), (0, b*.5)], u, v, c, 6, y=z)

    # --- шины
    def tyre(s, x, y, c='#2a2a2b', R=.31, w=.2, dz=0., soil=True, plant=None):
        """Шина лёжа, внутри земля и, если нужно, растение: 'хоста', 'цветы#rrggbb,...' ."""
        c = dim(c); f = s.fr(x, y, 0, dz); ri = R*.58; p = [(ri, .03), (R*.8, 0), (R*.97, w*.18), (R, w*.5), (R*.97, w*.82), (R*.8, w), (ri*1.05, w*.94), (ri, w*.8), (ri*1.15, w*.5)]; f.lathe('dark', p, 0, 0, c, 18)
        if soil: f.lathe('soil', [(ri*1.2, 0), (0, .03)][::1], 0, 0, '#ffffff', 12, y=w*.62)
        if plant == 'хоста': s.leaves(x, y, R*1.25, .34, 26, .17, dz=dz+w*.6)
        elif plant: s.flowers(x, y, R*.85, .3, 12, plant.split(','), dz+w*.6)

    def arch(s, x, y, az, c='#2b2b2c', R=.3, w=.17):
        """Шина, вкопанная наполовину: дуга вдоль азимута az."""
        c = dim(c); f = s.fr(x, y, az); a = np.linspace(-.12, math.pi+.12, 15); q = [(R*math.cos(t), R*math.sin(t)) for t in a]; i = [(R*.62*math.cos(t), R*.62*math.sin(t)) for t in a[::-1]]; f.prism('dark', Polygon(q+i), -w/2, w/2, c); g = s.fr(x, y, az+180); g.face('dark', Polygon(q+i), w/2, c)

    # --- кучи
    def heap(s, x, y, a, b, h, az=0., mat='sandp', col='#c9b79a', seed=3, rough=.12, pw=1.25):
        """Куча: полуоси a вдоль азимута и b поперёк, высота h; край ложится на землю."""
        r = np.random.default_rng(seed); nr, na = 9, 28; an = np.linspace(0, 2*math.pi, na+1); ph = r.uniform(0, 6.283, 5); wob = 1+rough*(np.sin(an*2+ph[0])+.6*np.sin(an*3+ph[1])+.4*np.sin(an*5+ph[2]))*.6; t = math.radians(az); T, V = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t))); P, U = [], []
        for i in range(nr+1):
            q = i/nr
            for j in range(na+1):
                p = np.array((x, y))+T*a*q*wob[j]*math.cos(an[j])+V*b*q*wob[j]*math.sin(an[j]); hh = h*max(0, (1-q**pw))*(1+rough*(math.sin(3*an[j]+ph[3]+4*q)+.5*math.sin(7*an[j]+ph[4]-9*q))*min(q*3, 1)); P.append((*p, float(s.H(*p))+hh-.04*q)); U.append((p[0]/1., p[1]/1.))
        P = np.array(P); I = np.array([(i*(na+1)+j, (i+1)*(na+1)+j, (i+1)*(na+1)+j+1, i*(na+1)+j+1) for i in range(nr) for j in range(na)]); F = np.concatenate([I[:, [0, 2, 1]], I[:, [0, 3, 2]]]); n = np.zeros_like(P); c = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]])
        if c[:, 2].sum() < 0: F = F[:, ::-1]; c = -c
        [np.add.at(n, F[:, k], c) for k in range(3)]; n[::na+1] += n[na::na+1]; n[na::na+1] = n[::na+1]; n[:na+1] = n[:na+1].sum(0); n /= np.linalg.norm(n, axis=1)[:, None]+1e-9; s.k.add(mat, P, n, U, F, hexc(col), 0.)

    def rubble(s, x, y, a, b, h, az, n, size=(.25, .12, .065), mat='brickp', cols=('#a4553c', '#8f4a36', '#b56a4c', '#7c4333'), seed=5, core='#7c5a48'):
        """Куча кирпича или чурок: ядро и отдельные куски сверху под разными углами."""
        r = np.random.default_rng(seed); s.heap(x, y, a*.9, b*.9, h*.82, az, 'soil', core, seed); t = math.radians(az)
        for i in range(n):
            u, q = r.uniform(0, 6.283), math.sqrt(r.random()); p = (x+a*q*math.cos(u)*math.sin(t)+b*q*math.sin(u)*math.cos(t), y+a*q*math.cos(u)*math.cos(t)-b*q*math.sin(u)*math.sin(t)); f = s.fr(*p, r.uniform(0, 360), h*.82*(1-q**1.25)+r.uniform(-.02, .05)); L, W, T = size[0]*r.uniform(.8, 1.15)/2, size[1]/2, size[2]
            if r.random() < .3: W, T = T/2, size[1]
            f.box(mat, -L, L, -.02, T, -W, W, cols[int(r.integers(len(cols)))], back=True)

    def drova(s, x, y, a, b, h, az, n, L=.42, w=.15, seed=5, cols=('#c79f63', '#b98d52', '#d3b07a', '#a9804c', '#bf9a66')):
        """Куча колотых дров: клинья с корой, лежат как упали, под любыми углами."""
        r = np.random.default_rng(seed); s.heap(x, y, a*.86, b*.86, h*.84, az, 'soil', '#6e5637', seed); f = s.fr(x, y, 0); t = math.radians(az); V, N, I, C = [], [], [], []; bark, end = hexc('#5f4836'), hexc('#d9bd8c')
        for i in range(n):
            u, q = r.uniform(0, 6.283), math.sqrt(r.random()); X, Y = a*q*math.cos(u), b*q*math.sin(u); px, py = X*math.sin(t)+Y*math.cos(t), X*math.cos(t)-Y*math.sin(t); hz = h*.86*(1-q**1.35)+r.uniform(-.02, .09); l, k = L*r.uniform(.85, 1.12)/2, w*r.uniform(.65, 1.2)
            ya, pi, ro = r.uniform(0, 6.283), r.normal(0, .30)+(.35*q if r.random() < .5 else 0), r.uniform(0, 6.283); ax = np.array((math.cos(ya)*math.cos(pi), math.sin(pi), math.sin(ya)*math.cos(pi))); b1 = np.cross(ax, (0, 1, 0)); b1 /= np.linalg.norm(b1); b2 = np.cross(ax, b1); e1, e2 = b1*math.cos(ro)+b2*math.sin(ro), b2*math.cos(ro)-b1*math.sin(ro)
            P = [e1*k*.62+e2*k*.0, -e1*k*.3+e2*k*.48, -e1*k*.3-e2*k*.48]; o = np.array((px, hz+.02, py)); c = hexc(cols[int(r.integers(len(cols)))]); g = r.uniform(.78, 1.08)
            for j in range(3):
                A, B = P[j], P[(j+1) % 3]; nn = (A+B)/2; nn = nn/np.linalg.norm(nn); z = len(V); V += [o+A-ax*l, o+B-ax*l, o+B+ax*l, o+A+ax*l]; N += [nn]*4; I += [(z, z+1, z+2), (z, z+2, z+3), (z, z+2, z+1), (z, z+3, z+2)]; C += [np.array(bark if j == 1 and r.random() < .75 else c)*g]*4
            for sg in (-1, 1): z = len(V); V += [o+p_+ax*l*sg for p_ in P]; N += [ax*sg]*3; I += [(z, z+1, z+2), (z, z+2, z+1)]; C += [np.array(end)*g]*3
        f.raw('logs', V, N, I, np.array(C), dirt=0.)

    def logs(s, x, y, az, L, rows, r0=.12, c='#6a5745', jitter=.03, seed=7):
        """Брёвна штабелем: rows, например (4, 3, 2)."""
        r = np.random.default_rng(seed); f = s.fr(x, y, az)
        for j, n in enumerate(rows):
            for i in range(n): z = (i-(n-1)/2)*r0*2.02+r.uniform(-jitter, jitter)*.3; h = r0+j*r0*1.75; e = r.uniform(-jitter, jitter)*4; q = r0*r.uniform(.8, 1.05); f.tube('logs', [(-L/2+e, h, z), (L/2+e, h, z)], q, c, 9); [f.sub(sg*(L/2)+e, h, z).k.add('sign', f.W([(sg*L/2+e+sg*.003, h+q*math.sin(b), z+q*math.cos(b)) for b in np.linspace(0, 6.283, 9)]), f.D([], [(sg, 0, 0)]*9), [(0, 0)]*9, [(0, m, m+1) if sg < 0 else (0, m+1, m) for m in range(1, 8)], hexc('#a58a63'), 0.) for sg in (-1, 1)]

    def boards(s, x, y, az, L, W, n, c='#8d7c66', seed=9, h=.045):
        """Доски, сложенные стопкой, чуть вразнобой."""
        r = np.random.default_rng(seed); f = s.fr(x, y, az)
        for i in range(n):
            y0 = (i//max(1, int(W/.16)))*h; z = (i % max(1, int(W/.16)))*.16-W/2+r.uniform(-.02, .02); e = r.uniform(-.15, .15); q = np.array(hexc(c))*r.uniform(.8, 1.15); f.box('boards', -L/2+e, L/2+e, y0+.02, y0+h+.02, z, z+.15, tuple(q), back=True)

    # --- железобетон, лавки, колонка
    def slab(s, x, y, az, L, W, h=.16, c='#b9b3a6', dz=0.): s.fr(x, y, az, dz).box('concrete', -L/2, L/2, -.1, h, -W/2, W/2, c, back=True)

    def bench(s, x, y, az, L=1.5, c='#8a6b48', back_=False):
        f = s.fr(x, y, az); [f.box('boards', -L/2, L/2, .42, .46, z, z+.15, c, back=True) for z in (-.17, .01)]; [f.box('boards', u-.05, u+.05, -.1, .42, -.15, .13, c, back=True) for u in (-L/2+.2, L/2-.2)]
        if back_: [f.box('boards', -L/2, L/2, h, h+.12, -.24, -.2, c, back=True) for h in (.62, .8)]; [f.box('boards', u-.03, u+.03, .4, .94, -.21, -.17, c, back=True) for u in (-L/2+.2, L/2-.2)]

    def pump(s, x, y, az, c='#3f5f8c'):
        """Уличная колонка на бетонной плите."""
        s.slab(x, y, az, 1.3, 1.3, .1); f = s.fr(x, y, az, .1); f.lathe('metal', [(.13, 0), (.13, .06), (.085, .09), (.085, .78), (.115, .8), (.115, .95), (.07, 1.05), (0, 1.07)], 0, 0, c, 12); f.tube('metal', [(0, .82, .06), (0, .84, .2), (0, .74, .26)], .028, c, 7); f.tube('metal', [(0, .98, 0), (0, 1.02, -.28), (0, .92, -.44)], .016, c, 6)

    def post(s, x, y, h, r=.05, mat='metal', c='#6d7376'): s.fr(x, y).lathe(mat, [(r, -.2), (r, h), (0, h+.01)], 0, 0, c, 8)

    def bar(s, P, r=.024, c='#3a5f9e', mat='metal', seg=6):
        """Трубы по точкам мира (x, y, высота над землёй первой точки)."""
        x0, y0 = P[0][:2]; f = s.fr(x0, y0, 90); f.tube(mat, [(x-x0, z, -(y-y0)) for x, y, z in P], r, c, seg)


    # --- целиком
    def slide(s, x, y, az, L=3.15, h=1.5, c='#5d4636'):
        """Детская башенка с горкой: скат по азимуту az с плоским концом, лестница с поручнем вправо от ската, сзади перила крестом, слева сплошные рейки."""
        f = s.fr(x, y, az); a, w, t = .5, .63, h+1.05; b = lambda *q, col=c: f.box('boards', *q, col, back=True); D, M = '#4a372a', '#8b7a66'
        [b(u-.045, u+.045, -.2, t, z-.045, z+.045) for u in (-a, a) for z in (-w, w)]; b(-a-.06, a+.06, h-.18, h-.04, w-.02, w+.03, col=D); b(-a-.06, a+.06, h-.18, h-.04, -w-.03, -w+.02, col=D); b(-a-.03, -a+.02, h-.18, h-.04, -w, w, col=D); b(-a-.05, a+.05, h-.04, h, -w-.05, w+.05, col=M)
        b(-a-.07, a+.07, t-.03, t+.03, -w-.07, -w+.05); b(-a-.07, -a+.05, t-.03, t+.03, -w-.07, w+.07)
        for q in range(9): u = -a+.06+q*.11; b(u-.045, u+.045, h, t-.03, -w-.02, -w+.01, col=(c, '#644c3b', '#554032')[q % 3])
        P = lambda u, v, z: (u, v, z); n = lambda z0, z1, v0, v1: f.tube('boards', [(-a, v0, z0), (-a, v1, z1)], .035, c, 4); n(-w, w, h+.08, t-.1); n(w, -w, h+.08, t-.1); [b(-a-.02, -a+.02, h, t, z-.03, z+.03) for z in (-.28, .28)]
        e, g = a+L, a+L+.85; W = w*.82                                                                                       # скат из досок, борта, плоский конец
        for k in range(4): z0, z1 = -W+2*W*k/4+.006, -W+2*W*(k+1)/4-.006; q = (M, '#94836e', '#82725f', '#8f7e69')[k]; f.quad('boards', P(e, .26, z1), P(e, .26, z0), P(a, h, z0), P(a, h, z1), q); f.quad('boards', P(g, .06, z1), P(g, .06, z0), P(e, .26, z0), P(e, .26, z1), q)
        f.quad('boards', P(a, h-.04, W), P(a, h-.04, -W), P(e, .2, -W), P(e, .2, W), D)
        for z in (-W-.03, W+.03): [f.tube('boards', [(a, h+.03+o, z), (e, .29+o, z)], .035, c, 4) for o in (0, .06)]
        for u in (a+.95, a+2.0): [b(u-.04, u+.04, -.2, h*(1-(u-a)/L)+.1, z-.04, z+.04) for z in (-W, W)]
        r = 1.45                                                                                                            # лестница вправо
        for u in (-a+.12, a-.12): f.tube('boards', [(u, h-.05, w), (u, 0, w+r)], .05, c, 4)
        for k in range(6): q = (k+.6)/6; b(-a+.12, a-.12, h*(1-q)-.02, h*(1-q)+.02, w+r*q-.1, w+r*q+.09, col=M)
        f.tube('boards', [(-a+.05, t-.25, w), (-a+.05, .75, w+r*.98)], .035, c, 4); b(-a+.02, -a+.08, 0, .8, w+r*.95-.03, w+r*.95+.03)


def p0(y):
    """Перекрёсток Красной и Коммунальной, 46.285031,60.769978 (2025-08): шины-клумбы у забора дома 11, поленницы россыпью, бетонные колеи у синих ворот."""
    y.tyre(-1011.1, 1087.1, '#3a3d40', .36, .22, soil=False); y.tyre(-1007.9, 1084.4, '#33363a', .4, .24, soil=False); y.heap(-1012.6, 1096.0, 2.2, .7, .22, 135, 'soil', '#8f735c', 8); y.heap(-1007.6, 1092.1, 2.0, .7, .2, 128, 'soil', '#8f735c', 9)
    y.drova(-979.6, 1097.6, 3.4, 1.7, 1.3, 38, 420, seed=11); y.drova(-969.0, 1056.9, 2.75, 2.35, 1.35, 130, 430, seed=12)
    for x, z, r, h in ((-1000.0, 1070.2, .5, .5), (-1004.9, 1068.9, .55, .5), (-1006.5, 1068.4, .5, .5), (-1009.6, 1064.9, .55, .55)): y.leaves(x, z, r, h, 34, .17)
    f = y.fr(-987.1, 1108.6, 45); f.box('metal', -.7, .7, 0, 1.75, -.6, .6, '#2f5fae', back=True); [f.quad('metal', (-.85, 1.7, sg*.75), (.85, 1.7, sg*.75), (.85, 2.15, 0), (-.85, 2.15, 0), '#3a6fc0') if sg > 0 else f.quad('metal', (.85, 1.7, -.75), (-.85, 1.7, -.75), (-.85, 2.15, 0), (.85, 2.15, 0), '#3a6fc0') for sg in (1, -1)]
    f = y.fr(-1012.2, 1073.8); f.lathe('concrete', [(.3, -.05), (.32, .1), (.24, .22), (0, .28)], 0, 0, '#b5a184', 10)


def p1(y):
    """Красная 9 и Коммунальная 37, 46.284700,60.770150 (2025-08): детская площадка из шин и досок у забора девятого дома, песок у калитки, клумбы."""
    y.slide(-1029.07, 1107.1, 312)
    BL, YL = '#24479c', '#d6b31f'; K = [(-1027.91, 1110.75), (-1027.43, 1110.11), (-1026.34, 1109.65), (-1026.41, 1110.52), (-1027.2, 1111.3), (-1025.4, 1112.0)]                                       # спортивный комплекс: синие стойки, жёлтые перекладины, кольца
    for p in K: y.bar([(*p, -.1), (*p, 1.95)], .03, BL)
    for p, q in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (3, 5)): y.bar([(*K[p], 1.93), (*K[q], 1.93)], .03, YL)
    for p, q in ((0, 1), (2, 3)): [y.bar([(*K[p], h), (*K[q], h)], .014, YL) for h in (.35, .65, .95, 1.25, 1.55)]
    a, b = np.array(K[1]), np.array(K[2]); m, d = (a+b)/2, (b-a)/np.hypot(*(b-a))
    for h, col, R in ((1.25, '#c0392b', .47), (.52, '#3f9a55', .45)): y.bar([(*(m+d*R*math.cos(q)), h+R*math.sin(q)) for q in np.linspace(0, 2*math.pi, 21)], .018, col)
    y.bar([(*m, 1.72), (*m, 1.93)], .008, '#8a8d8f'); y.bar([(*m, .97), (*m, .8)], .008, '#8a8d8f'); q = np.array(K[0]); [y.bar([(*(q+(-.05, -.02)), 2.05+h), (*(q+(-.55, .25)), 2.05+h)], .012, '#b8322a') for h in (0, .07, .14)]
    y.bar([(-1029.6, 1112.0, .36), (-1026.0, 1109.55, .34)], .05, '#8d8474'); [y.bar([(*p, -.1), (*p, .34)], .05, '#6f6557') for p in ((-1029.4, 1111.85), (-1026.3, 1109.75))]; y.boards(-1034.0+1.5, 1107.6, 40, 1.4, .12, 1, '#a5a08f')
    for (x, z), az, col, R in (((-1026.95, 1105.12), 51, '#2f7a5a', .42), ((-1026.15, 1105.62), 56, '#a5352a', .43), ((-1029.87, 1110.4), 60, '#2f5f50', .42), ((-1028.3, 1112.7), 60, '#8a2f2a', .42)): y.arch(x, z, az, col, R, .22)
    y.tyre(-1027.68, 1104.95, '#2b2d30', .34, .2); y.leaves(-1027.68, 1104.95, .36, .42, 30, .09, ('#a8a832', '#b9b53a', '#8f9a2c'), dz=.1); y.tyre(-1025.48, 1105.94, '#c4bd9c', .4, .24); y.leaves(-1025.48, 1105.94, .42, .5, 34, .15, ('#4a5f2c', '#3f5426', '#5a7036'), dz=.12)
    HO = ('#4a6a2c', '#5d8038', '#88a35c', '#3b5822')
    y.tyre(-1025.26, 1106.95, '#2a4f9c', .36, .22, plant='#e8e4d0,#e6dca0'); y.tyre(-1024.9, 1107.54, '#a5402f', .3, .16, plant='#c04a2f,#d9703a'); y.tyre(-1024.28, 1107.43, '#2a4f9c', .36, .22); y.leaves(-1024.28, 1107.43, .3, .5, 20, .1, ('#5a2a30', '#6f3a3a', '#4a5a30'), dz=.12)
    for x, z, cs, pl in ((-1023.63, 1107.83, ('#2f4f8f', '#a5352c', '#3a8f4c'), '#d9562a,#c0402a'), (-1021.58, 1105.14, ('#c9b75a', '#3a8f4c'), '#c9402f,#c94a2f'), (-1022.17, 1104.61, ('#2f4f8f', '#a04436'), '#e0dccb,#b9c98a')):
        for i, c in enumerate(cs): y.tyre(x, z, c, .38-.02*i, .22, dz=.22*i, soil=i == len(cs)-1, plant=pl if i == len(cs)-1 else None)
        y.leaves(x, z, .32, .3, 18, .1, ('#4a6a2c', '#3f5a26'), dz=.22*len(cs)-.08)
    for x, z, c in ((-1022.62, 1103.85, '#c9b75a'), (-1023.12, 1103.35, '#2a4f9c'), (-1023.52, 1102.93, '#c9b75a')): y.tyre(x, z, c, .37, .22); y.leaves(x, z, .5, .42, 44, .17, HO, dz=.12)
    for x, z in ((-1023.95, 1102.55), (-1024.4, 1102.2), (-1024.85, 1101.8)): y.leaves(x, z, .5, .44, 46, .17, HO); y.flowers(x, z, .3, .7, 4, ('#b9a5c9', '#d5cbdc'), 0, .03)
    for x, z in ((-1026.41, 1116.6), (-1024.77, 1116.3)): y.arch(x, z, 48, '#dcdedb', .33, .16)
    f = y.fr(-1013.5, 1098.55, 131.5); f.box('bricky', 0, 2.7, -.1, .32, -.12, .12, '#d6c49a', back=True)
    y.heap(-1020.35, 1102.0, 2.6, 1.7, .62, 128, 'sandp', '#8f7454', 4, .1, 2.1); y.bench(-1023.3, 1110.5, 137, 1.6, '#3a62a8'); y.boards(-1017.0, 1100.6, 132, 2.1, .7, 9, '#8d8a84')
    for x, z in ((-1019.6, 1108.2), (-1020.6, 1109.2), (-1022.2, 1110.9)): y.flowers(x, z, .4, .55, 16, ('#d9d4c0', '#c9557a', '#d9a23a', '#a86ab0'))
    y.slab(-1012.6, 1099.0, 132, 1.6, .5, .05); [y.slab(u, v, az, 2.6, .5, .05, '#8a5f48') for u, v, az in ((-1027.0, 1089.9, 45), (-1028.2, 1091.1, 45))]; y.slab(-1028.6, 1089.7, 135, 2.9, .5, .07, '#8a5f48')


def p2(y):
    """Красная 10 и 9, 46.284350,60.770280 (2025-08): куча песка, битый кирпич и доски у нового гаража, цветники в шинах, пеньки, плиты."""
    y.heap(-1044.3, 1107.2, 2.6, 1.8, .74, 125, 'sandp', '#8d6946', 5); y.rubble(-1046.7, 1106.4, 1.1, .6, .42, 135, 60, seed=6); y.boards(-1047.3, 1105.6, 100, 1.5, .7, 7, '#b0aca2', h=.03); y.boards(-1044.5, 1107.4, 65, 3.4, .3, 4, '#c3beb2', h=.03)
    y.slab(-1049.25, 1107.65, 134.5, 3.1, 1.5, .09, '#a9a294'); y.boards(-1050.2, 1109.4, 128, 1.9, .95, 6, '#8d8474', h=.04); y.boards(-1052.0, 1111.0, 136, 2.0, .7, 5, '#8d8474', h=.05); y.boards(-1053.3, 1112.0, 135, 2.0, .7, 5, '#9a917f', h=.05); y.boards(-1056.5, 1114.9, 130, 1.5, .6, 4, '#7d7362'); y.slab(-1048.2, 1106.4, 30, .7, .5, .38, '#aaa79f')
    y.tyre(-1055.8, 1120.8, '#3b3d3e', .42, .24, soil=False); y.tyre(-1055.0, 1118.3, '#d5d8d5', .34, .22, plant='#a5b08a,#8f9c78'); y.tyre(-1063.0, 1124.6, '#d5d8d5', .36, .24, plant='#d9b52a,#e0c23a'); y.tyre(-1061.6, 1123.7, '#d5d8d5', .34, .22, plant='#d9b52a,#c96a3a')
    y.boards(-1060.6, 1120.6, 128, 3.3, .32, 4, '#a8997f', h=.06); y.rubble(-1036.1, 1121.6, .3, .3, .12, 0, 4, (.3, .1, .1), 'logs', ('#a58a63',)); y.post(-1040.8, 1125.2, .5, .13, 'logs', '#c9c5b8'); f = y.fr(-1045.6, 1129.75, 131); sg = 1 if f.n @ np.array((-.2, -14.)) > 0 else -1; f.box('metal', -.14, .14, 1.1, 1.36, *((.03, .13) if sg > 0 else (-.13, -.03)), '#2a4a8a', back=True)
    y.tyre(-1036.1, 1121.75, '#2f3133', .37, .28); y.fr(-1036.1, 1121.75, 0, .26).lathe('trim', [(.22, 0), (.27, .16), (.23, .16)], 0, 0, '#b5562f', 12); y.leaves(-1036.1, 1121.75, .3, .3, 22, .1, dz=.4); y.tyre(-1033.2, 1119.6, '#2f3133', .37, .28); y.fr(-1033.2, 1119.6, 0, .26).lathe('trim', [(.22, 0), (.27, .16), (.23, .16)], 0, 0, '#b5562f', 12); y.leaves(-1033.2, 1119.6, .34, .5, 26, .14, dz=.4)
    y.slab(-1050.7, 1133.7, 130, 1.5, .5, .3, '#a9a59b'); [y.flowers(x, z, .45, .8, 18, ('#c9a52a', '#d9b52a', '#8a5a2a')) for x, z in ((-1062.9, 1125.4), (-1063.5, 1124.4), (-1049.2, 1131.9), (-1048.3, 1131.1))]


def p3(y):
    """Красная 5 и 8, 46.283900,60.770420 (2025-08): колонка на плите, цветник флоксов, валун, груда досок и шин у прицепа, бревно вдоль дороги, качели у дома 3."""
    y.pump(-1059.4, 1135.7, 135, '#6d4f3c'); y.slab(-1061.4, 1133.4, 135, 1.0, 1.0, .05); y.tyre(-1055.7, 1120.7, '#3b3d3e', .4, .22, soil=False) if False else None
    for x, z, r, h in ((-1066.5, 1146.1, .45, 1.15), (-1057.3, 1139.2, .5, 1.1)): y.flowers(x, z, r, h, 26, ('#b58ab5', '#a56f9f', '#c9a5c4'), 0, .09)
    f = y.fr(-1064.2, 1144.6); f.lathe('concrete', [(.34, -.05), (.36, .1), (.28, .24), (.12, .32), (0, .33)], 0, 0, '#b08a68', 12); y.slab(-1061.9, 1143.7, 35, 1.7, 1.2, .05, '#a3907c')
    y.rubble(-1077.4, 1134.9, 1.0, .8, .42, 45, 40, seed=15); y.boards(-1077.2, 1135.0, 135, 2.8, 1.1, 15, '#8d8a7e', 21, .05)
    for x, z, h in ((-1076.9, 1136.0, 0), (-1076.8, 1136.5, .02), (-1077.3, 1137.1, 0), (-1076.9, 1136.7, .2), (-1076.6, 1137.1, .1)): y.tyre(x, z, '#2b2d2e', .33, .2, h, soil=False)
    y.logs(-1076.0, 1137.15, 115, 2.4, (1,), .16, '#7d7058'); y.tyre(-1073.1, 1146.0, '#26282a', .66, .36, soil=False); y.tyre(-1073.0, 1146.1, '#26282a', .66, .36, .35, soil=False); y.tyre(-1071.9, 1154.3, '#26282a', .33, .2, soil=False)
    TL = '#2f8a8a'; A, B = (-1072.9, 1129.25), (-1073.75, 1130.15); [y.bar([(*q, -.1), (*q, 1.5)], .045, TL) for q in (A, B)]; m = lambda t, h: (A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t, h)                    # калитка дома 8 с дугой и завитками
    for r_ in (0, .12): y.bar([m(.5-.5*math.cos(q)*(1-r_), 1.5+(.5-r_)*math.sin(q)) for q in np.linspace(0, math.pi, 13)], .014, TL)
    y.bar([m(0, 1.66), m(1, 1.66)], .012, TL)
    for t in (.3, .5, .7): y.bar([m(t+.07*math.cos(q)*(1-q/9), 1.8+.07*math.sin(q)*(1-q/9)) for q in np.linspace(0, 7.5, 12)], .007, TL)
    f = y.fr(*A, math.degrees(math.atan2(B[0]-A[0], B[1]-A[1]))); L = math.hypot(B[0]-A[0], B[1]-A[1]); g = f if f.n @ (np.array((-1069.7, 1136.4))-A) > 0 else y.fr(*B, math.degrees(math.atan2(A[0]-B[0], A[1]-B[1]))); g.box('trim', .05, L-.05, .08, 1.46, -.02, .02, '#16382e', back=True); g.box('metal', L*.42, L*.62, 1.0, 1.24, .02, .12, '#2f5fa8', back=True); g.box('metal', L*.38, L*.66, 1.24, 1.29, .0, .15, '#23262a', back=True)
    y.slab(-1072.7, 1130.3, 47, 1.1, 1.1, .05, '#a8a294'); f = y.fr(-1072.25, 1129.35); f.lathe('trim', [(.3, 0), (.36, .12), (.36, .24), (.31, .36), (.27, .36), (.27, .3)], 0, 0, '#c5dcd6', 14); f.lathe('soil', [(.27, 0), (0, .03)], 0, 0, '#ffffff', 10, y=.3); y.flowers(-1072.25, 1129.35, .3, .26, 26, ('#d9862a', '#e0a52a', '#d9662a'), .3, .045)
    f = y.fr(-1061.4, 1145.25, 137); [f.box('trim', -.5, .5, .1, 1.79, -.02, .02, '#3a3f44', back=True), f.box('metal', -.02, .22, 1.3, 1.52, .02, .12, '#2f6fc0', back=True) if f.n @ np.array((-8.3, -8.8)) > 0 else f.box('metal', -.22, .02, 1.3, 1.52, -.12, -.02, '#2f6fc0', back=True)]
    for x, z, h in ((-1093.4, 1153.9, .3),): y.fr(x, z).lathe('logs', [(.17, -.05), (.17, h), (0, h+.01)], 0, 0, '#5d5347', 9)
    y.boards(-1087.4, 1162.6, 128, 3.2, .7, 9, '#7d7362'); [(y.fr(x, z).lathe('trim', [(.17, 0), (.17, .03), (.09, .04), (.02, .46), (0, .46)], 0, 0, '#c2482a', 10), y.fr(x, z).lathe('trim', [(.075, .16), (.05, .3)], 0, 0, '#dcdedb', 10)) for x, z in ((-1076.7, 1150.7), (-1075.4, 1153.6))]

    c = '#5a3a30'; [y.bar([(*p, 0), (*q, 2.1)], .05, c) for p, q in (((-1077.8, 1164.9), (-1077.4, 1164.3)), ((-1077.0, 1163.7), (-1077.4, 1164.3)), ((-1075.8, 1163.6), (-1075.4, 1163.0)), ((-1075.0, 1162.4), (-1075.4, 1163.0)))]; y.bar([(-1077.4, 1164.3, 2.1), (-1075.4, 1163.0, 2.1)], .05, c)



def p4(y):
    """Красная 4 и 3, 46.283500,60.770600 (2025-08): подкос столба, брёвна и рейки у куста, шина в траве, доски у забора, столб у ворот."""
    X, b = (-1100.9, 1156.7), (-1098.5, 1154.7); y.bar([(*b, -.2), (X[0]*.96+b[0]*.04, X[1]*.96+b[1]*.04, 5.4)], .13, '#8d877c', 'concrete', 8); y.fr(X[0], X[1], 95).box('trim', .1, .42, 5.6, 6.1, .12, .3, '#d5d8d6', back=True)
    y.logs(-1089.7, 1163.4, 58, 2.5, (2, 1), .11, '#6a5644'); y.boards(-1091.0, 1161.8, 92, 2.0, .7, 12, '#a08a62', 5, .06); y.boards(-1091.2, 1161.4, 84, 1.8, .6, 8, '#8a7f6c', 6, .05)
    y.arch(-1089.7, 1151.1, 20, '#3a3c3d', .42, .26); y.slab(-1096.2, 1152.9, 40, .9, .35, .06, '#d5d2cb')
    y.post(-1077.8, 1158.4, 1.75, .07, 'boards', '#4a2f25'); y.post(-1077.0, 1158.6, 1.5, .022, 'boards', '#8d7c66'); f = y.fr(-1077.0, 1158.6, 350); f.box('sign', -.24, .24, 1.2, 1.72, -.012, .012, '#e6e9ea', back=True); [y.fr(-1077.0, 1158.6, a).text('sign', '3', 0, 1.33, .3, .016, '#2b3038', 'serif', maxw=.3) for a in (350, 170)]; y.boards(-1070.8, 1158.2, 131, 3.8, .9, 10, '#a08a62', 7, .05)


def p5(y):
    """Красная 2, 1А и 1Б, 46.283130,60.770764 (2025-08): цветник у красного дома, золотые шары у забора, лужа на битом асфальте, люк, новый сруб навеса за забором."""
    OR = ('#d9632a', '#e07a2a', '#c9402f'); PK = ('#c9628a', '#b5507a', '#d9a0bd'); YE = ('#e0b52a', '#d9a21f')
    y.flowers(-1124.2, 1173.2, .55, .75, 16, OR); y.flowers(-1123.7, 1174.0, .5, .55, 14, PK); y.flowers(-1124.6, 1175.0, .6, .5, 18, YE); y.flowers(-1125.9, 1176.4, .7, .6, 22, YE, size=.06); y.flowers(-1125.0, 1177.0, .5, .45, 12, PK); y.flowers(-1127.2, 1178.0, .5, .5, 10, OR)
    for u, v in ((-1136.3, 1180.4), (-1135.6, 1179.6), (-1137.0, 1181.1)): y.flowers(u, v, .5, 1.35, 16, ('#e6b81f', '#d9a81a'), size=.09)
    y.slab(-1114.4, 1185.8, 35, .8, .6, .06, '#8d8272')
    W = '#c9a566'; A = np.array((-1146.6, 1186.0)); t, n = np.array((.70, -.71)), np.array((-.71, -.70))
    for a in (0, 2.0, 4.0, 6.0):
        for c in (0, 2.8): p = A+t*a+n*c; y.bar([(*p, -.1), (*p, 2.5)], .075, W)
    for c in (0, 2.8): p, q = A+n*c-t*.3, A+n*c+t*6.3; y.bar([(*p, 2.55), (*q, 2.55)], .08, W)
    for a in np.arange(0, 6.2, .75): p, q = A+t*a-n*.4, A+t*a+n*3.3; y.bar([(*p, 2.7), (*q, 2.6)], .05, '#b8955c')
    y.fr(*(A+t*3+n*1.4), math.degrees(math.atan2(t[0], t[1]))).box('boards', -3.3, 3.3, 2.74, 2.79, -1.8, 1.8, W, back=True); y.bar([(*(A+n*.0), .4), (*(A+t*1.4), 2.4)], .05, W)


PL = {'p0': (p0, (-1000., 1080.)), 'p1': (p1, (-1024., 1106.)), 'p2': (p2, (-1050., 1114.)), 'p3': (p3, (-1068., 1142.)), 'p4': (p4, (-1090., 1158.)), 'p5': (p5, (-1126., 1180.))}
