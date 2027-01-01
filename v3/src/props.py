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
                A, B = P[j], P[(j+1) % 3]; nn = (A+B)/2; nn = nn/np.linalg.norm(nn); z = len(V); V += [o+A-ax*l, o+B-ax*l, o+B+ax*l, o+A+ax*l]; N += [nn]*4; I += [(z, z+1, z+2), (z, z+2, z+3)]; C += [np.array(bark if j == 1 and r.random() < .75 else c)*g]*4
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


    # --- изгородь, забор волной, железные гаражи, баки
    def hedge(s, P, w=1.7, h=1.25, seed=21, cols=('#46561d', '#3a4b19', '#526425', '#2f3f16', '#5f6d2a'), n=430):
        """Стриженая живая изгородь по ломаной P: тёмное ядро и плотный слой мелких листьев по бокам и верху."""
        r = np.random.default_rng(seed); P = np.array(P, float); D_ = np.diff(P, axis=0); l = np.hypot(*D_.T); cu = np.concatenate([[0], np.cumsum(l)]); L_ = cu[-1]; f = s.fr(*P[0], 90.); z0 = float(s.H(*P[0]))
        at = lambda a: (lambda i: (P[i]+D_[i]/l[i]*(a-cu[i]), D_[i]/l[i]))(int(np.clip(np.searchsorted(cu, a, 'right')-1, 0, len(l)-1))); m = max(3, int(L_/.8)); V, N, I, C = [], [], [], []; prof = [(-.5, 0), (-.5, .72), (-.36, .95), (0, 1.), (.36, .95), (.5, .72), (.5, 0)]
        for i in range(m+1):
            p, d = at(L_*i/m); q = np.array((d[1], -d[0])); g = float(s.H(*p))-z0; wob = 1+.07*math.sin(i*1.7)+.05*math.sin(i*2.9+1); e = .55 if i in (0, m) else 1.
            for a, b in prof: x = p+q*a*(w-.16)*wob*e-P[0]; V.append((x[0], g+b*(h-.08)*(wob*.5+.5)*(.8 if e < 1 else 1), -x[1])); nn = np.array((q[0]*a*2, .15+max(0, b-.5)*2, -q[1]*a*2)); N.append(nn/np.linalg.norm(nn)); C.append(np.array(hexc('#121a06'))*(.45+.55*b))
        k = len(prof)
        for i in range(m):
            for j in range(k-1): a, b, c, e = i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1; I += [(a, b, c), (a, c, e), (a, c, b), (a, e, c)]
        G = [tuple(np.array(hexc(c))*(.76, .92, .44)) for c in cols]; per = h*2+w
        for sd in (0, 1):                                                                      # торцы
            p, d = at(0 if sd == 0 else L_); d = -d if sd == 0 else d; q = np.array((d[1], -d[0])); g = float(s.H(*p))-z0
            for i in range(int(w*h*n*1.2)): a, b = r.uniform(-.46, .46), r.uniform(.03, .97); e = r.uniform(-.02, .1)+.22*(1-abs(a)*1.6)*(1-b*.4); x = p+q*a*w*.9+d*e-P[0]; nn = np.array((d[0], .35, -d[1]))+r.normal(0, .45, 3); nn /= np.linalg.norm(nn); a1 = np.cross(nn, r.normal(size=3)); a1 /= np.linalg.norm(a1); a2 = np.cross(nn, a1); sz = r.uniform(.034, .062); c0 = np.array((x[0], g+b*h, -x[1])); z = len(V); V += [c0-a1*sz, c0+a2*sz*.62, c0+a1*sz, c0-a2*sz*.62]; N += [nn]*4; C += [np.array(G[int(r.integers(len(G)))])*r.uniform(.6, 1.12)*(.55+.45*b)]*4; I += [(z, z+1, z+2), (z, z+2, z+3)]
        for i in range(int(L_*per*n)):
            p, d = at(r.uniform(0, L_)); q = np.array((d[1], -d[0])); u = r.uniform(0, per); wob = 1+.07*math.sin(p[0]*2.1)+.05*math.sin(p[1]*3.3)
            if u < h: a, b, o = -.5, u/h, (-1, .25)
            elif u > h+w: a, b, o = .5, (u-h-w)/h, (1, .25)
            else: a, b, o = (u-h)/w-.5, 1., ((u-h)/w-.5, 1.)
            if abs(a) == .5 and b > .8: a *= .8
            e = r.uniform(-.05, .09); x = p+q*(a*w*wob+o[0]*e)-P[0]; g = float(s.H(*p))-z0; c0 = np.array((x[0], g+b*h*(wob*.4+.6)+o[1]*e, -x[1])); nn = np.array((q[0]*o[0], o[1]+.3, -q[1]*o[0]))+r.normal(0, .45, 3); nn /= np.linalg.norm(nn); a1 = np.cross(nn, r.normal(size=3)); a1 /= np.linalg.norm(a1); a2 = np.cross(nn, a1); sz = r.uniform(.034, .062); z = len(V); V += [c0-a1*sz, c0+a2*sz*.62, c0+a1*sz, c0-a2*sz*.62]; N += [nn]*4; C += [np.array(G[int(r.integers(len(G)))])*r.uniform(.6, 1.12)*(.55+.45*b)]*4; I += [(z, z+1, z+2), (z, z+2, z+3)]
        f.raw('cloth', V, N, I, np.array(C), dirt=0.)

    def volna(s, A, B, us, h=1.5, up=.27, post=1.68, cols=('#7d4a2c', '#714226', '#875231', '#764529'), pc='#5e3a2e', edge='#b9b7ae', seed=31, gap=.07, w=.105):
        """Дощатый забор пролётами с верхом волной между столбами в точках us (метры от A); лицо вправо от направления A-B."""
        r = np.random.default_rng(seed); A, B = np.array(A, float), np.array(B, float); d = (B-A)/np.hypot(*(B-A)); az = math.degrees(math.atan2(*d))
        for u in us: p = A+d*u; f = s.fr(*p, az); f.box('boards', -.075, .075, -.3, post-.08, -.09, .06, pc, back=True); [f.quad('boards', a, b, c, c, pc) for a, b, c in (((-.1, post-.08, .085), (.1, post-.08, .085), (0, post+.03, -.015)), ((.1, post-.08, .085), (.1, post-.08, -.115), (0, post+.03, -.015)), ((.1, post-.08, -.115), (-.1, post-.08, -.115), (0, post+.03, -.015)), ((-.1, post-.08, -.115), (-.1, post-.08, .085), (0, post+.03, -.015)))]
        for a, b in zip(us, us[1:]):
            l = b-a-.15; n = max(3, int(round(l/w))); p0 = A+d*(a+.075); z0 = float(s.H(*(A+d*(a+b)/2))); f = s.fr(*p0, az, z0-float(s.H(*p0))); y = lambda x: h+up*(.5-.5*math.cos(2*math.pi*np.clip(x/l, 0, 1))); [f.box('boards', .0, l, q, q+.09, -.06, -.02, '#6a3a28', back=True) for q in (.35, 1.2)]
            for i in range(n): x0, x1 = l*i/n+.003, l*(i+1)/n-.003; g_ = Polygon([(x0, gap), (x1, gap), (x1, y(x1)), (x0, y(x0))]); c = np.array(hexc(cols[int(r.integers(len(cols)))]))*r.uniform(.88, 1.1); f.prism('boardsv', g_, -.02, .005, tuple(c))
            for i in range(n): x0, x1 = l*i/n+.003, l*(i+1)/n-.003; f.quad('boardsv', (x1, gap, -.02), (x0, gap, -.02), (x0, y(x0), -.02), (x1, y(x1), -.02), '#74452f')
            f.tube('zinc', [(x, y(x)+.012, -.008) for x in np.linspace(0, l, max(8, int(l/.18)))], .017, edge, 4)

    def garazh(s, A, B, dep, h=2.25, up=.4, wall='#4a2a22', roof='#5a4034', gate=None, seed=41, win=None, rust=None, o=.14, base=True, flat=False):
        """Железный гараж: A и B углы стены с воротами слева направо, если стоять перед ними; dep в глубину. Стены из листов с рёбрами, ворота в две створки, двускатная крыша."""
        A, B = np.array(A, float), np.array(B, float); w = float(np.hypot(*(B-A))); az = math.degrees(math.atan2(*(B-A))); c = [A, B]; f0 = s.fr(*A, az); C_ = [A, B, B-f0.n*dep, A-f0.n*dep]; z = min(float(s.H(*p)) for p in C_); f = s.fr(*A, az, max(z, float(s.H(*((A+B)/2)))-.1)-float(s.H(*A))); Zb = f.base; t, n = f.t, f.n; gate = gate or wall; Q = lambda u, d, y: np.array([*(A+t*u+n*d), Zb+y]); m = w/2; hh = lambda u: h+(0 if flat else up*(1-abs(u-m)/m))
        from houses4 import both; r = np.random.default_rng(seed); rc = np.array(hexc(rust or '#5a3626')); wc = np.array(hexc(wall))
        def leaf(g, x0, x1, y1f, col, nrib=.85):
            g.prism('metal', Polygon([(x0, -.4), (x1, -.4), (x1, y1f(x1))]+([(m, y1f(m))] if x0 < m < x1 and not flat else [])+[(x0, y1f(x0))]), -.02, 0, col); k_ = max(1, int(round((x1-x0)/nrib))); [g.box('metal', x0+(x1-x0)*i/k_-.012, x0+(x1-x0)*i/k_+.012, -.1, y1f(min(max(x0+(x1-x0)*i/k_, x0), x1))-.02, 0, .018, tuple(np.array(hexc(col))*.82)) for i in range(k_+1)]
            for i in range(int((x1-x0)*1.5)): x, y0, l_ = r.uniform(x0+.1, x1-.15), r.uniform(.0, 1.7), r.uniform(.15, .6); g.box('metal', x, x+r.uniform(.03, .12), y0, y0+l_, 0, .003, tuple(rc*r.uniform(.7, 1.1)*.5+np.array(hexc(col))*.5))
        leaf(f, 0, w, hh, wall); gw = min(w-.5, 2.7); g0 = m-gw/2; gh = min(h-.12, 2.1)
        for i in (0, 1): x0, x1 = g0+gw*i/2+.012, g0+gw*(i+1)/2-.012; f.box('metal', x0, x1, .04, gh, 0, .03, gate); [f.box('metal', a, b, c_, d_, .03, .05, tuple(np.array(hexc(gate))*.85)) for a, b, c_, d_ in ((x0, x1, .04, .1), (x0, x1, gh-.06, gh), (x0, x0+.06, .04, gh), (x1-.06, x1, .04, gh))]; e = x0 if i == 0 else x1; [f.box('metal', e-.1, e+.1, y, y+.05, .05, .07, tuple(np.array(hexc(gate))*.6)) for y in (.4, gh-.45)]
        f.box('metal', m-.09, m+.09, .98, 1.14, .05, .09, '#3a3634')
        for a, b, fc in ((B, B-n*dep, 1), (B-n*dep, A-n*dep, 0), (A-n*dep, A, 2)):
            g = Frame(s.k, a, (b-a)/np.hypot(*(b-a)), Zb, dirt=False); l_ = float(np.hypot(*(b-a))); leaf(g, 0, l_, (lambda u: h) if fc else hh, wall)
            if win and fc == win[0]: x0, x1, y0, y1 = win[1:]; g.box('metal', x0-.05, x1+.05, y0-.05, y1+.05, 0, .03, '#3a2620'); g.face('dark', box(x0, y0, x1, y1), .032, '#23201c'); [g.box('trim', x-.012, x+.012, y0, y1, .032, .045, '#b9a98a') for x in np.linspace(x0, x1, 5)[1:-1]]; [g.box('trim', x0, x1, y-.012, y+.012, .032, .045, '#b9a98a') for y in np.linspace(y0, y1, 4)[1:-1]]
        if base: [Frame(s.k, a, (b-a)/np.hypot(*(b-a)), Zb, dirt=False).box('concrete', 0, float(np.hypot(*(b-a))), -.5, .06, -.02, .04, '#77736a') for a, b in ((B, B-n*dep), (B-n*dep, A-n*dep), (A-n*dep, A))]
        if flat: both(s.k, [Q(-o, o, h+.02), Q(w+o, o, h+.02+up*.2), Q(w+o, -dep-o, h+.02+up*.2), Q(-o, -dep-o, h+.02)], roof, 'metal', '#4a4640')
        else: q = up/m; both(s.k, [Q(-o, o, h-o*q+.02), Q(m, o, h+up+.03), Q(m, -dep-o, h+up+.03), Q(-o, -dep-o, h-o*q+.02)], roof, 'metal', '#4a4640'); both(s.k, [Q(w+o, o, h-o*q+.02), Q(w+o, -dep-o, h-o*q+.02), Q(m, -dep-o, h+up+.03), Q(m, o, h+up+.03)], tuple(np.array(hexc(roof))*1.18), 'metal', '#4a4640')
        return f

    def bak(s, x, y, az, c='#3f7a52', dz=0.):
        """Мусорный контейнер на 0,8 м3: корыто на колёсах, рёбра, рукоятки."""
        f = s.fr(x, y, az, dz); D_ = '#2c5a3b'; b0, b1 = (.50, .38), (.68, .52); q = [(sx*b0[0], .18, sz*b0[1]) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; Q = [(sx*b1[0], 1.12, sz*b1[1]) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        for i in range(4): j = (i+1) % 4; f.quad('metal', q[i], q[j], Q[j], Q[i], c); f.quad('metal', q[j], q[i], Q[i], Q[j], D_)
        f.quad('metal', q[3], q[2], q[1], q[0], D_); f.quad('metal', *[(a, b+.03, e) for a, b, e in q], '#2a2c28')
        for i in range(4): j = (i+1) % 4; f.tube('metal', [Q[i], Q[j]], .035, D_, 5); P0, P1 = np.array(q[i]), np.array(Q[i]); f.tube('metal', [q[i], Q[i]], .03, c, 4)
        for sx in (-1, 1): [f.lathe('dark', [(.0, -.03), (.09, -.03), (.09, .03), (0, .03)], sx*.4, sz*.3, '#1a1a1a', 8, y=.09) for sz in (-1, 1)]; f.tube('metal', [(sx*.72, 1.0, -.2), (sx*.80, 1.0, -.2), (sx*.80, 1.0, .2), (sx*.72, 1.0, .2)], .018, '#2a2c28', 4)


    def gorbyl(s, x, y, az, L, W, h, n, seed=61, cols=('#94704a', '#83603c', '#a8835a', '#75553a', '#634a34', '#8f7350')):
        """Штабель горбыля и реек навалом: длинные тонкие доски вразброс вдоль азимута az, L на W метров, высотой h."""
        r = np.random.default_rng(seed); f = s.fr(x, y, az); s.heap(x, y, L*.40, W*.36, h*.72, az, 'boards', '#43301f', seed, .2, .8); P = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float)*.5; FQ = ((3, 2, 6, 7), (4, 5, 1, 0), (0, 3, 7, 4), (1, 5, 6, 2), (4, 7, 6, 5), (0, 1, 2, 3)); V, N, I, C = [], [], [], []
        for i in range(n):
            q = i/n; a, b = r.normal(0, .23)*L*(1.15-.5*q), r.normal(0, .22)*W*(1.2-.6*q); k_ = max(0., 1-(a/(L*.55))**2-(b/(W*.55))**2); hh = h*k_**.55; y0 = .03+hh*(.35+.65*q); l = r.uniform(1.2, 3.1); w, d = r.uniform(.05, .15), r.uniform(.012, .03); yaw = r.normal(0, .42)+(1.3 if r.random() < .16 else 0); pit = r.normal(0, .10)-.25*(a/L)*(1-q)*np.cos(yaw); rol = r.normal(0, .5)
            ca, sa, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pit), math.sin(pit), math.cos(rol), math.sin(rol); X = np.array((ca*cp, sp, sa*cp)); Z_ = np.array((-sa, 0, ca)); Y = np.cross(Z_, X); Y, Z_ = Y*cr+Z_*sr, Z_*cr-Y*sr; c0 = np.array((a, max(y0, abs(sp)*l*.5+.03), b)); v = c0+(P*[l, d, w])@np.array([X, Y, Z_]); c = np.array(hexc(cols[int(r.integers(len(cols)))]))*r.uniform(.8, 1.12)
            for j in FQ:
                nn = np.cross(v[j[1]]-v[j[0]], v[j[3]]-v[j[0]]); nn /= np.linalg.norm(nn)+1e-9; z = len(V); V += [v[m_] for m_ in j]; N += [nn]*4; C += [c]*4; I += [(z, z+1, z+2), (z, z+2, z+3), (z, z+2, z+1), (z, z+3, z+2)]
        f.raw('boards', V, N, I, np.array(C), dirt=0.)

    def romb(s, A, B, us, h=1.55, c='#7b7a73', seed=71, handle=None):
        """Старые дощатые ворота между столбами: стоячие доски, верхняя планка, ромб с сердечником в середине каждого полотна us=((u0, u1), ...)."""
        r = np.random.default_rng(seed); A, B = np.array(A, float), np.array(B, float); d = (B-A)/np.hypot(*(B-A)); az = math.degrees(math.atan2(*d)); f = s.fr(*A, az); cc = np.array(hexc(c))
        for a, b in us:
            n = max(3, int((b-a)/.13)); p = A+d*(a+b)/2; dz = float(s.H(*p)-s.H(*A)); 
            for i in range(n): x0, x1 = a+(b-a)*i/n+.004, a+(b-a)*(i+1)/n-.004; f.box('boardsv', x0, x1, .08+dz, h+dz+r.uniform(-.015, .015), -.03, .0, tuple(cc*r.uniform(.8, 1.12)), back=True)
            f.box('boards', a, b, h+dz-.02, h+dz+.05, -.05, .03, tuple(cc*1.05), back=True); m, y, w, e = (a+b)/2, h*.52+dz, min(.36, (b-a)*.4), .035; R = lambda k_: Polygon([(m-w*k_, y), (m, y-w*1.12*k_), (m+w*k_, y), (m, y+w*1.12*k_)]); f.prism('boards', R(1.).difference(R(.86)), .0, e, tuple(cc*1.12)); f.prism('boards', R(.24), .0, e, tuple(cc*.8))
        if handle: f.box('metal', handle-.05, handle+.05, .85, 1.0, 0, .04, '#6b3a24')

    def arkgar(s, A, B, dep, h=1.42, up=.36, c='#6f7a70', roof='#7c7f76', seed=81):
        """Низкий железный гараж с выгнутой крышей: ворота в две створки, ржавчина и зелёный потёк."""
        A, B = np.array(A, float), np.array(B, float); w = float(np.hypot(*(B-A))); az = math.degrees(math.atan2(*(B-A))); f = s.fr(*A, az); r = np.random.default_rng(seed); X = np.linspace(0, w, 11); y = lambda x: h+up*(1-(2*x/w-1)**2)**.8 if 0 < x < w else h; cc = np.array(hexc(c))
        f.prism('trim', Polygon([(0, -.3), (w, -.3)]+[(x, y(x)) for x in X[::-1]]), -.03, 0, c); f.box('trim', 0, w, h-.03, h+.02, 0, .035, tuple(cc*.82)); [f.box('trim', a, b, .03, h-.05, 0, .025, tuple(cc*q_)) for a, b, q_ in ((.06, w/2-.01, 1.05), (w/2+.01, w-.06, .97))]; f.box('trim', .06, w-.06, .5, .53, .025, .035, tuple(cc*.85)); f.box('trim', w/2-.02, w/2+.1, .72, .86, .03, .07, '#5f4a38')
        for i in range(26): a, b, l_ = r.uniform(.08, w-.35), r.uniform(.1, h+.05), r.uniform(.08, .4); f.box('trim', a, a+l_, b, b+r.uniform(.03, .1), .025, .028, tuple(np.array(hexc(('#8a6a40', '#5f7a4c', '#9aa39d', '#7a5a3a')[int(r.integers(4))]))*.5+cc*.5))
        for a, b in zip(X, X[1:]): f.quad('trim', (a, y(a)+.01, .08), (b, y(b)+.01, .08), (b, y(b)+.01, -dep), (a, y(a)+.01, -dep), roof); f.quad('trim', (b, y(b)-.01, .08), (a, y(a)-.01, .08), (a, y(a)-.01, -dep), (b, y(b)-.01, -dep), '#4a4640')
        for x, sg in ((0, 1), (w, -1)): f.quad('trim', *((x, -.3, -dep), (x, -.3, 0), (x, h, 0), (x, h, -dep))[::sg], c)
        f.quad('trim', (w, -.3, -dep), (0, -.3, -dep), (0, h, -dep), (w, h, -dep), c); f.tube('trim', [(x, y(x), .085) for x in X], .02, tuple(cc*.8), 5)


    # --- улица: ограды у перехода, знаки, разметка
    def rail(s, P, h=1.07, c='#626a71', flip=False):
        """Пешеходная ограда у перехода: столбы в точках P, две трубы, посредине пролёта три стойки, по бокам от них короткие перекладины."""
        P = [np.array(p, float) for p in P]
        for p in P: f = s.fr(*p); f.box('trim', -.035, .035, -.2, h+.03, -.035, .035, c, back=True); f.box('trim', -.04, .04, h+.03, h+.05, -.04, .04, '#5f666d', back=True)
        for a, b in zip(P, P[1:]):
            l = float(np.hypot(*(b-a))); az = math.degrees(math.atan2(*(b-a))); za, zb = float(s.H(*a)), float(s.H(*b)); f = s.fr(*a, az); y = lambda x, v: v+(zb-za)*x/l; T = lambda x0, v0, x1, v1, r=.02: f.tube('trim', [(x0, y(x0, v0), 0), (x1, y(x1, v1), 0)], r, c, 5)
            T(0, h-.04, l, h-.04, .024); T(0, .2, l, .2, .02); m, d = l/2, min(.28, l*.12); [T(x, .2, x, h-.04, .014) for x in (m-d, m, m+d)]; T(0, .55 if not flip else .5, m-d, .55 if not flip else .5, .013); T(m+d, .5 if not flip else .55, l, .5 if not flip else .55, .013)

    def otboy(s, P, c='#7f868b', step=2.0):
        """Дорожное барьерное ограждение: волнистая балка на столбиках вдоль ломаной P, у первого конца уходит в землю."""
        P = np.array(P, float); D_ = np.diff(P, axis=0); l = np.hypot(*D_.T); cu = np.concatenate([[0], np.cumsum(l)]); at = lambda a: (lambda i: (P[i]+D_[i]/l[i]*(a-cu[i]), D_[i]/l[i]))(int(np.clip(np.searchsorted(cu, a, 'right')-1, 0, len(l)-1))); S_ = np.arange(0, cu[-1]-.2, step); S_ = np.append(S_, cu[-1]); hh = lambda a: .72*min(1., .06+a/3.6)
        for a, b in zip(S_, S_[1:]):
            p, q = at(a)[0], at(b)[0]; L_ = float(np.hypot(*(q-p))); f = s.fr(*p, math.degrees(math.atan2(*(q-p)))); dz = float(s.H(*q)-s.H(*p)); pr = [(-.155, 0), (-.1, .04), (-.05, .04), (0, 0), (.05, .04), (.1, .04), (.155, 0)]
            for (v0, z0), (v1, z1) in zip(pr, pr[1:]): f.quad('trim', (0, hh(a)+v0-.1, z0), (L_, hh(b)+v0-.1+dz, z0), (L_, hh(b)+v1-.1+dz, z1), (0, hh(a)+v1-.1, z1), c); f.quad('trim', (L_, hh(b)+v0-.1+dz, z0-.004), (0, hh(a)+v0-.1, z0-.004), (0, hh(a)+v1-.1, z1-.004), (L_, hh(b)+v1-.1+dz, z1-.004), '#6d7479')
            if a > .5: f.box('trim', -.05, .05, -.3, hh(a)+.03, -.16, -.02, '#6d7479', back=True)

    def zebra(s, P, n, w=.40, lift=.022):
        """Переход: P четыре угла полосы (у одного края дороги внутренний и дальний, у другого дальний и внутренний), n полос вдоль дороги."""
        A, B, C_, D_ = (np.array(p, float) for p in P); L_ = float(np.hypot(*(D_-A)))
        for i in range(n):
            t0, t1 = (i*(L_-w)/(n-1))/L_, (i*(L_-w)/(n-1)+w)/L_; q = [A+(D_-A)*t0, B+(C_-B)*t0, B+(C_-B)*t1, A+(D_-A)*t1]; s.mark(q, lift)
    def mark(s, q, lift=.022, c='#c9c8c0', nseg=4):
        """Полоса краски по земле: q четыре угла, вдоль первой стороны дробится, чтобы лежать на рельефе."""
        q = [np.array(p, float) for p in q]; f = s.fr(*q[0], 90.); z0 = float(s.H(*q[0])); X = lambda p: (p[0]-q[0][0], float(s.H(*p))-z0+lift, -(p[1]-q[0][1]))
        for i in range(nseg): a, b = i/nseg, (i+1)/nseg; R_ = [q[0]+(q[1]-q[0])*a, q[0]+(q[1]-q[0])*b, q[3]+(q[2]-q[3])*b, q[3]+(q[2]-q[3])*a]; V = [X(p) for p in R_]; nn = np.cross(np.subtract(V[1], V[0]), np.subtract(V[3], V[0])); V = V if nn[1] > 0 else V[::-1]; f.quad('kraska', *V, c)

    def znak(s, x, y, az, kind, h, size=.7, post=True, c='#8b9196', two=None, dz=.0):
        """Дорожный знак лицом по азимуту az (куда смотрит), h высота низа щитка: perehod, pesh (5.19 на жёлто-зелёном), glavn, bugor, lim20, truck, nostop, plita (табличка)."""
        f = s.fr(x, y, az-90.); W, K, R, B, Y = '#e9ebea', '#1c1d1f', '#c2272b', '#1f4fa3', '#c8d62b'; z = .05+dz; S_ = size
        if post: [f.tube('trim', [(u, -.3, 0), (u, h+S_*(1.0 if kind != 'plita' else .5), 0)], .03, c, 7) for u in ((0,) if not two else (-two/2, two/2))]
        rr = lambda x0, y0, x1, y1, r: box(x0+r, y0+r, x1-r, y1-r).buffer(r, quad_segs=3); E_ = lambda cx, cy, r, n=28: ellipse(cx, cy, r, r, n); cy = h+S_/2; g = f
        def pl(G, col, d, back=False): g.prism('sign', G, z if not back else z-.012, z+d, col)
        def man(cx, cy, k):
            return shapely.union_all([E_(cx+.02*k, cy+.335*k, .05*k, 12), LineString([(cx, cy+.25*k), (cx-.03*k, cy+.02*k)]).buffer(.052*k), LineString([(cx-.03*k, cy+.02*k), (cx+.10*k, cy-.14*k), (cx+.13*k, cy-.30*k)]).buffer(.032*k), LineString([(cx-.03*k, cy+.02*k), (cx-.07*k, cy-.14*k), (cx-.17*k, cy-.28*k)]).buffer(.032*k), LineString([(cx+.01*k, cy+.22*k), (cx+.13*k, cy+.10*k), (cx+.19*k, cy+.06*k)]).buffer(.022*k), LineString([(cx, cy+.22*k), (cx-.12*k, cy+.10*k), (cx-.13*k, cy+.0*k)]).buffer(.022*k)])
        if kind in ('perehod', 'pesh'):
            if kind == 'pesh': pl(rr(-S_*.64, h-S_*.14, S_*.64, h+S_*1.14, .04), Y, .004, True)
            pl(rr(-S_/2, h, S_/2, h+S_, .04), W, .007); pl(rr(-S_/2+.015, h+.015, S_/2-.015, h+S_-.015, .035), B, .009); T_ = Polygon([(-S_*.40, h+S_*.15), (S_*.40, h+S_*.15), (0, h+S_*.87)]); pl(T_, W, .012); pl(man(0, h+S_*.44, S_*.80), K, .015); [pl(Polygon([(u*S_, h+S_*.16), ((u+.075)*S_, h+S_*.16), ((u+.06)*S_, h+S_*.22), ((u+.015)*S_, h+S_*.22)]), K, .015) for u in (-.30, -.14, .06, .22)]
        elif kind == 'glavn': q = lambda k: Polygon([(0, cy-S_*.707*k), (S_*.707*k, cy), (0, cy+S_*.707*k), (-S_*.707*k, cy)]); pl(q(1.), W, .004, True); pl(q(.94), K, .006); pl(q(.90), W, .008); pl(q(.62), '#e2b21d', .010)
        elif kind == 'bugor': q = lambda k: Polygon([(-S_*.58*k, cy-S_*.333*k), (S_*.58*k, cy-S_*.333*k), (0, cy+S_*.667*k)]).buffer(.03); pl(q(1.), R, .004, True); pl(q(.78), W, .007); pl(Polygon([(-.20, cy-S_*.20), *[(.13*math.cos(a), cy-S_*.20+.10*math.sin(a)) for a in np.linspace(math.pi, 0, 9)], (.20, cy-S_*.20)]), K, .010)
        elif kind == 'ustupi': q = lambda k: Polygon([(-S_*.58*k, cy+S_*.333*k), (0, cy-S_*.667*k), (S_*.58*k, cy+S_*.333*k)]).buffer(.03); pl(q(1.), R, .004, True); pl(q(.74), W, .007)
        elif kind in ('lim20', 'lim40'): pl(E_(0, cy, S_/2), R, .004, True); pl(E_(0, cy, S_*.41), W, .007); g.text('sign', kind[3:], 0, cy-S_*.19, S_*.38, z+.010, K, maxw=S_*.6)
        elif kind == 'truck': pl(E_(0, cy, S_/2), R, .004, True); pl(E_(0, cy, S_*.41), W, .007); pl(shapely.union_all([box(-.19*S_/.7, cy-.07, .07*S_/.7, cy+.09), box(.08*S_/.7, cy-.07, .19*S_/.7, cy+.04), E_(-.10, cy-.085, .035, 10), E_(.12, cy-.085, .035, 10)]), K, .010)
        elif kind == 'nostop': pl(E_(0, cy, S_/2), R, .004, True); pl(E_(0, cy, S_*.41), B, .007); [pl(LineString([(-S_*.29, cy-sg*S_*.29), (S_*.29, cy+sg*S_*.29)]).buffer(S_*.045), R, .010) for sg in (1, -1)]
        elif kind == 'bugorb': pl(rr(-S_/2, h, S_/2, h+S_, .04), W, .007); pl(rr(-S_/2+.015, h+.015, S_/2-.015, h+S_-.015, .035), B, .009); pl(Polygon([(-S_*.36, h+S_*.2), (S_*.36, h+S_*.2), (0, h+S_*.8)]), W, .012); pl(Polygon([(-.13, h+S_*.27), (.13, h+S_*.27), (.06, h+S_*.36), (-.06, h+S_*.36)]), K, .015)
        elif kind == 'deti': pl(rr(-S_*.64, h-S_*.14, S_*.64, h+S_*1.14, .04), Y, .004, True); q = lambda k: Polygon([(-S_*.52*k, cy-S_*.30*k), (S_*.52*k, cy-S_*.30*k), (0, cy+S_*.60*k)]).buffer(.02); pl(q(1.), R, .007); pl(q(.76), W, .010); pl(affinity.scale(man(-.06, cy-S_*.06, .36), .9, .9), K, .013); pl(affinity.scale(man(.09, cy-S_*.08, .30), .9, .9), K, .013)
        elif kind == 'plita13': pl(rr(-S_/2, h, S_/2, h+S_, .03), W, .006, True); pl(shapely.union_all([box(-S_*.46, cy-.012, S_*.46, cy+.012), box(-.012, h+S_*.05, .012, h+S_*.95)]), K, .008); pl(LineString([(0, h+S_*.06), (0, cy-.1), (.03, cy-.03), (.1, cy), (S_*.46, cy)]).buffer(.035, cap_style=2), K, .010)
        elif kind == 'bus': pl(rr(-S_/2, h, S_/2, h+S_*1.5, .04), W, .004); pl(rr(-S_/2+.015, h+.015, S_/2-.015, h+S_*1.5-.015, .035), '#2a62c8', .006); pl(rr(-S_*.34, h+S_*.5, S_*.34, h+S_*1.26, .02), W, .009); pl(shapely.union_all([rr(-S_*.29, h+S_*.72, S_*.29, h+S_*1.02, .03), E_(-S_*.17, h+S_*.72, S_*.06, 12), E_(S_*.17, h+S_*.72, S_*.06, 12)]), K, .012); [pl(box(S_*(-.25+.14*i), h+S_*.86, S_*(-.15+.14*i), h+S_*.97), W, .014) for i in range(4)]
        elif kind == 'plita': pl(rr(-S_/2, h, S_/2, h+S_*.5, .03), W, .006, True)
        back = {'perehod': rr(-S_/2, h, S_/2, h+S_, .04), 'pesh': rr(-S_*.64, h-S_*.14, S_*.64, h+S_*1.14, .04), 'plita': rr(-S_/2, h, S_/2, h+S_*.5, .03), 'plita13': rr(-S_/2, h, S_/2, h+S_, .03), 'bus': rr(-S_/2, h, S_/2, h+S_*1.5, .04), 'bugorb': rr(-S_/2, h, S_/2, h+S_, .04), 'deti': rr(-S_*.64, h-S_*.14, S_*.64, h+S_*1.14, .04), 'glavn': Polygon([(0, cy-S_*.707), (S_*.707, cy), (0, cy+S_*.707), (-S_*.707, cy)]), 'ustupi': Polygon([(-S_*.6, cy+S_*.36), (0, cy-S_*.7), (S_*.6, cy+S_*.36)]), 'bugor': Polygon([(-S_*.6, cy-S_*.36), (S_*.6, cy-S_*.36), (0, cy+S_*.7)])}.get(kind, E_(0, cy, S_/2)); s.fr(x, y, az+90.).prism('trim', affinity.scale(back, -1, 1, origin=(0, 0)), -z+.012, -z+.016, '#666b6e')

    def kovka(s, A, B, h=1.5, c='#1d6a42', g='#a8996f', romb=1, panels=1):
        """Зелёная железная ограда дома 29: столбы, две трубы сверху с кольцами между ними, прутья и кремовые вложенные ромбы."""
        A, B = np.array(A, float), np.array(B, float)
        for k_ in range(panels):
            a, b = A+(B-A)*k_/panels, A+(B-A)*(k_+1)/panels; l = float(np.hypot(*(b-a))); f = s.fr(*a, math.degrees(math.atan2(*(b-a)))); dz = float(s.H(*b)-s.H(*a)); y = lambda x, v: v+dz*x/l; T = lambda x0, v0, x1, v1, r, q=c, z=0.: f.tube('trim', [(x0, y(x0, v0), z), (x1, y(x1, v1), z)], r, q, 4)
            f.box('trim', -.045, .045, -.3, h+.12, -.045, .045, c, back=True); k_ == panels-1 and s.fr(*b, math.degrees(math.atan2(*(b-a)))).box('trim', -.045, .045, -.3, h+.12, -.045, .045, c, back=True)
            T(.1, h, l-.1, h, .02); T(.1, h-.22, l-.1, h-.22, .016); T(.1, .15, l-.1, .15, .018); T(.1, .15, .1, h, .018); T(l-.1, .15, l-.1, h, .018); n = max(3, int((l-.3)/.145)); [T(.1+(l-.2)*i/n, .15, .1+(l-.2)*i/n, h-.22, .007) for i in range(1, n)]
            m_ = max(2, int((l-.3)/.24)); [f.tube('trim', [(.15+(l-.3)*(i+.5)/m_+.095*math.cos(q), y(.15+(l-.3)*(i+.5)/m_, h-.11+.095*math.sin(q)), 0) for q in np.linspace(0, 2*math.pi, 11)], .007, c, 3) for i in range(m_)]
            cx, cy, hw, hh_ = l/2, .68, l*.42 if romb == 1 else min(.34, l*.4), .46
            for q in (1., .52): [T(cx+sx*hw*q, cy, cx, cy+sy*hh_*q, .017, g, .03) for sx in (-1, 1) for sy in (-1, 1)]

    def cvety(s, P, n, c='#dcdcd4', h=(.12, .3), sz=.022, seed=31):
        """Мелкие цветы в траве: n головок внутри многоугольника P, высота от h[0] до h[1]."""
        r = np.random.default_rng(seed); G = Polygon(P); x0, y0, x1, y1 = G.bounds; cc = np.array(hexc(c)); V, N, I, C = [], [], [], []; o = np.array(P[0], float); f = s.fr(*o, 90.); z0 = float(s.H(*o))
        while len(V) < n*4:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if not shapely.contains_xy(G, x, y): continue
            u, v, e = x-o[0], float(s.H(x, y))-z0+r.uniform(*h), -(y-o[1]); q = sz*r.uniform(.7, 1.3); t_ = r.uniform(-.35, .35, 2); k = len(V); V += [(u-q, v-q*t_[0], e-q), (u-q, v-q*t_[1], e+q), (u+q, v+q*t_[0], e+q), (u+q, v+q*t_[1], e-q)]; N += [(0, 1, 0)]*4; C += [cc*r.uniform(.85, 1.1)]*4; I += [(k, k+1, k+2), (k, k+2, k+3), (k, k+2, k+1), (k, k+3, k+2)]
        f.raw('trim', V, N, I, np.array(C), dirt=0.)

    def urna(s, x, y, c='#1f7a45'):
        """Круглая зелёная урна на кронштейне."""
        f = s.fr(x, y); f.lathe('metal', [(.02, .22), (.22, .22), (.27, .30), (.28, .62), (.25, .74), (.22, .74), (.22, .30)], 0, 0, c, 16)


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


def p7(y):
    """Красная 17, 19, 21, 22, 18 и 23, 46.285980,60.769570 и 46.286424,60.769367 (2025-08): железные гаражи вдоль проезда к 18, забор 22 волной с воротами, стриженая изгородь, баки в загородке, шкаф связи у столба, красный ящик, гараж с конторой в конце проезда у 17."""
    F0, F1 = (-908.29, 978.28), (-935.79, 1002.94); y.volna(F0, F1, (14.15, 16.95, 19.75, 22.86, 25.91, 29.18, 30.45, 34.34, 37.17)); y.volna((-935.98, 1003.1), (-938.99, 1000.1), (.08, 2.1, 4.2)); d = np.array((-.7443, .6678))
    for u, h_ in ((35.7, 1.5), (36.62, 1.42), (36.95, 1.44)): p = np.array(F0)+d*u; f = y.fr(*p, 312.15); f.box('sign', -.09, .09, h_-.24, h_, .005, .016, '#d9c22a')
    y.hedge(((-926.5, 1002.7), (-921.0, 996.9), (-914.9, 989.3)), 1.9, 1.28)
    f = y.fr(-942.6, 995.0, 312.15); f.box('brickp', 0, 1.6, -.3, 1.95, -1.2, 1.2, '#b3ada0', back=True); f.box('boards', -.02, 1.62, 1.95, 2.35, -1.22, 1.22, '#b08a4a', back=True); f.quad('metal', (-.25, 2.36, 1.5), (1.85, 2.36, 1.5), (1.85, 2.62, -1.5), (-.25, 2.62, -1.5), '#6d4a3a'); f.quad('metal', (1.85, 2.34, 1.5), (-.25, 2.34, 1.5), (-.25, 2.6, -1.5), (1.85, 2.6, -1.5), '#6d4a3a')
    # гаражи: бурый у 22, рыжий у проезда, ряд вдоль проезда к 18 и ряд напротив
    y.garazh((-939.25, 998.82), (-942.02, 1001.3), 5.3, 2.2, .72, '#70483e', '#7b5b4c', '#6b4238', win=(2, 3.75, 4.35, .95, 1.75))
    y.garazh((-950.35, 1006.1), (-948.0, 1009.25), 4.75, 2.26, .43, '#8f4a30', '#75594a', '#96502f'); y.slab(-948.0, 1006.9, 36.7, 3.6, 1.7, .05, '#a99f8c')
    N = np.array((-963.3, 1022.75)); s_ = np.array((-.5636, -.826))
    for a, w, dep, h, up, wl, rf, gt, fl in ((0, 2.65, 6.0, 2.35, .3, '#6d7476', '#7f8688', '#7a8284', True), (2.85, 2.9, 5.8, 2.3, .35, '#73817f', '#84898a', '#7f8d8b', False)): p = N+s_*a; y.garazh(p, p+s_*w, dep, h, up, wl, rf, gt, seed=int(50+a), flat=fl, rust='#7a5236')
    y.garazh((-966.61, 1016.29), (-968.37, 1014.46), 5.3, 2.25, .3, '#6e3a2b', '#7b7066', '#74402f', seed=56); y.garazh((-968.45, 1014.1), (-970.13, 1012.36), 5.2, 2.25, .35, '#80513b', '#8a6b5a', '#875640', seed=59); [y.fr(a_, b_, 0).lathe('trim', [(0, .0), (.02, 0), (.02, .3), (.07, .34), (.07, .42), (0, .47)], 0, 0, '#e6e6df', 7) for a_, b_ in ((-970.3, 1011.9), (-969.9, 1011.4), (-969.5, 1011.0), (-969.1, 1010.5), (-968.3, 1009.6), (-967.4, 1008.8))]
    M = np.array((-969.3, 1027.9)); s_ = np.array((-.60, -.80))
    for a, w, dep, h, up, wl, rf, gt in ((0, 3.0, 5.6, 2.3, .4, '#4f3b34', '#6f5c50', '#8d9391'), (3.25, 2.7, 5.5, 2.35, .5, '#7d4632', '#7d675a', '#979d9b'), (6.9, 2.75, 5.5, 2.25, .4, '#7a4030', '#8d5f56', '#824633')): p = M+s_*a; y.garazh(p+s_*w, p, dep, h, up, wl, rf, gt, seed=int(70+a), rust='#6a4a34')
    for A_, B_, dep, h, up, wl, rf, gt, fl in (((-977.3, 1017.07), (-975.4, 1019.39), 6.0, 2.35, .45, '#7a3a26', '#6b4b44', '#6d3322', False), ((-980.1, 1013.55), (-977.37, 1016.12), 6.1, 2.5, .25, '#858b88', '#a9aaa5', '#7d8482', True), ((-982.71, 1010.88), (-980.25, 1013.4), 6.0, 2.4, .25, '#7d4530', '#a5603c', '#77412c', True)): y.garazh(A_, B_, dep, h, up, wl, rf, gt, seed=int(-A_[0]), flat=fl)
    # баки
    az = 134.; y.bak(-949.35, 1023.75, az); y.bak(-948.2, 1022.6, az); f = y.fr(-948.77, 1023.17, az); [f.box('prof', -1.75, 1.75, .02, 1.25, zz, zz+.03, c, back=True) for zz, c in ((-.85, '#5f6664'),) if f.n[1] > 0] or f.box('prof', -1.75, 1.75, .02, 1.25, .85, .88, '#5f6664', back=True); [f.box('prof', x-.015, x+.015, .02, 1.25, -.85, .85, '#1f4436', back=True) for x in (-1.75, 1.75)]; [f.box('metal', x-.03, x+.03, -.2, 1.3, zz-.03, zz+.03, '#2b2f2e', back=True) for x in (-1.75, 1.75) for zz in (-.85, .85)]
    # шкаф связи, красный ящик на стойке, столбик у изгороди
    f = y.fr(-933.35, 1007.22, 277); f.box('trim', -.42, .42, -.3, .62, -.2, .2, '#747b7f', back=True); f.box('concrete', -.38, .38, .62, .7, -.17, .17, '#8b8c88', back=True); f.box('trim', -.4, .4, .7, 1.52, -.18, .18, '#7a8185', back=True); f.box('trim', -.42, .42, 1.52, 1.62, -.2, .2, '#868c8f', back=True); f.quad('trim', (-.42, 1.62, .2), (.42, 1.62, .2), (.42, 1.7, 0), (-.42, 1.7, 0), '#aeb4b6'); f.quad('trim', (.42, 1.62, -.2), (-.42, 1.62, -.2), (-.42, 1.7, 0), (.42, 1.7, 0), '#aeb4b6')
    f = y.fr(-932.86, 1006.68, 35); f.lathe('metal', [(.05, -.1), (.05, .82)], 0, 0, '#7a2a1c', 8); f.box('metal', -.17, .17, .8, .98, -.12, .12, '#7d2b1d', back=True); [f.quad('metal', (-.2, .97, sg*.15), (.2, .97, sg*.15), (.2, 1.1, 0), (-.2, 1.1, 0), '#8a3324') if sg > 0 else f.quad('metal', (.2, .97, -.15), (-.2, .97, -.15), (-.2, 1.1, 0), (.2, 1.1, 0), '#8a3324') for sg in (1, -1)]
    y.post(-923.9, 1000.4, .62, .05, 'metal', '#6d4a3a')
    # гараж с конторой в конце проезда: кремовая штукатурка, рыжий верх, стеклянная дверь и бурые ворота
    A, B = np.array((-922.66, 1063.94)), np.array((-918.64, 1060.47)); w = float(np.hypot(*(B-A))); g = y.fr(*A, math.degrees(math.atan2(*(B-A)))); Zb = g.base; t, n = g.t, g.n; D_ = 11.0; Q = lambda u, d_, h: np.array([*(A+t*u+n*d_), Zb+h]); CR, OR, BN = '#a89c84', '#8f5a34', '#3b2a24'
    g.wall('plaster', box(0, -.4, w, 3.15), CR, [box(.85, .05, 1.8, 2.75), box(2.0, .05, 4.7, 2.75)], step=.8); g.box('metal', .85, 1.8, .05, 2.75, -.12, -.06, BN); g.face('glassl', box(.97, .25, 1.68, 2.6), -.055, '#4d5a5f'); g.box('metal', .85, 1.8, 1.25, 1.33, -.06, -.04, BN); g.box('metal', 2.0, 4.7, .05, 2.75, -.12, -.06, BN); [g.box('metal', 2.0, 4.7, q, q+.02, -.06, -.05, '#2a1d19') for q in (.6, 1.15, 1.7, 2.25)]; g.wall('boards', box(0, 3.15, w, 4.2), OR, [], step=.8); g.box('trim', 0, w, 3.05, 3.17, 0, .04, '#8d7f68', step=2)
    for a, b, l_ in ((B, B-n*D_, D_), (B-n*D_, A-n*D_, w), (A-n*D_, A, D_)): h_ = Frame(y.k, a, (b-a)/l_, Zb); h_.wall('plaster', box(0, -.4, l_, 4.2 if l_ == D_ else 3.6), CR, [], step=1.2)
    from houses4 import both; both(y.k, [Q(-.3, .35, 4.35), Q(w+.3, .35, 4.35), Q(w+.3, -D_-.3, 3.7), Q(-.3, -D_-.3, 3.7)], '#c5c9c9', 'prof', '#8a8478'); y.slab(*(A+t*w/2+n*2.1), math.degrees(math.atan2(*t)), w, 4.1, .05, '#b3a892')


def p9(y):
    """Красная 23, 24, 25 и 27, 46.286814,60.769189 и 46.287240,60.768980 (2025-08): штабель горбыля у дома 25, бетонная плита, ворота 27 с ромбами на красных столбах, низкий железный гараж, гнилой сарай за забором, беседка и столбики вдоль дорожки у 24, куча песка и люки."""
    y.gorbyl(-887.6, 979.6, 131, 6.6, 4.0, 2.2, 680); y.gorbyl(-887.0, 976.3, 128, 5.6, 2.2, .5, 110, 62); y.slab(-893.7, 987.5, 131, 3.0, 1.75, .2, '#7f7b70')
    P0, P1 = (-871.7, 970.2), (-868.38, 967.27); d = np.array((.7497, -.6617)); az = 131.4; y.romb(P0, P1, ((.1, 1.6), (1.62, 3.1)), 1.5); y.romb((-869.25, 968.04), P1, ((.12, .98),), 1.48, '#827f76', 72, .2)
    for a in (0, 3.22, 4.3): q = np.array(P0)+d*a; f = y.fr(*q, az); f.box('metal', -.085, .085, -.2, 1.6, -.1, .07, '#70412f', back=True); [f.quad('metal', *p_, '#7d4a38') for p_ in (((-.11, 1.6, .1), (.11, 1.6, .1), (0, 1.72, -.015), (0, 1.72, -.015)), ((.11, 1.6, .1), (.11, 1.6, -.13), (0, 1.72, -.015), (0, 1.72, -.015)), ((.11, 1.6, -.13), (-.11, 1.6, -.13), (0, 1.72, -.015), (0, 1.72, -.015)), ((-.11, 1.6, -.13), (-.11, 1.6, .1), (0, 1.72, -.015), (0, 1.72, -.015)))]
    q = np.array(P0)+d*4.4; y.romb(q, q+d*.6, (), 1.5); f = y.fr(*q, az); [f.box('boardsv', .13*i, .13*i+.12, .05, 1.52, -.03, 0, '#77766f', back=True) for i in range(4)]
    y.arkgar((-874.0, 972.25), (-872.32, 970.77), 2.9)
    # гнилой сарай за красным забором: провалившаяся драночная кровля, за ним второй пониже
    f = y.fr(-876.35, 974.4, 129.5); w, D_ = 3.6, 4.9; [f.box('boardsv', a, b, -.2, 1.5, c, d_, '#5a5148', back=True) for a, b, c, d_ in ((0, w, -.3, -.25), (0, .05, -D_, -.3), (w-.05, w, -D_, -.3), (0, w, -D_, -D_+.05))]; r = np.random.default_rng(91); zc = lambda x, d_: 1.72+.42*min(1, -d_/2.6)*(1-.25*(x/w))-.28*math.exp(-((x-2.6)**2+(d_+1.6)**2)/1.1)-(.42*max(0, (-d_-2.6)/2.6))
    for j in range(13):
        d0, d1 = .35-j*.43, .35-(j+1)*.43-.12
        x = -.35
        while x < w+.3: b_ = min(x+r.uniform(.10, .24), w+.35); c = ('#4f4942', '#5c554d', '#433e38', '#665d53')[int(r.integers(4))]; z0, z1 = zc(x, d0)+r.uniform(-.03, .03), zc(x, d1)+.03+r.uniform(-.02, .05); f.quad('boards', (x, z0, d0), (b_-.012, z0, d0), (b_-.012, z1, d1), (x, z1, d1), c); f.quad('boards', (b_-.012, z0-.015, d0), (x, z0-.015, d0), (x, z1-.015, d1), (b_-.012, z1-.015, d1), '#3f3a34'); x = b_
    [f.tube('boards', [(a, zc(a, b)+.08, b), (a+c, zc(a+c, b+e)+.16, b+e)], .035, '#8b8073', 4) for a, b, c, e in ((.3, -.2, 1.9, -1.3), (1.4, -.5, 1.6, -1.9), (.8, -1.8, 2.3, .5), (2.1, -2.2, .9, 1.5), (.2, -3.0, 2.6, -.4))]
    f = y.fr(-871.9, 977.0, 129.5); f.box('boardsv', -1.4, 1.4, -.2, 1.75, -2.4, .3, '#5f564c', back=True); f.quad('slate', (-1.65, 1.8, .6), (1.65, 1.8, .6), (1.65, 2.05, -2.7), (-1.65, 2.05, -2.7), '#77736c'); f.quad('boards', (1.65, 1.78, .6), (-1.65, 1.78, .6), (-1.65, 2.03, -2.7), (1.65, 2.03, -2.7), '#3f3a34'); [f.box('dark', a, a+.35, 1.1, 1.35, .3, .31, '#1f1c19') for a in (-.9, .5)]
    # беседка в огороде 24: четырёхскатная красная крыша на охристых стенках с решёткой
    f = y.fr(-909.4, 947.7, 131.); a, h, q = 1.95, 1.68, 2.35; [f.box('boards', x_-.05, x_+.05, -.2, h, z_-.05, z_+.05, '#a8925a', back=True) for x_ in (-a, a) for z_ in (-a, a)]; A_ = [(-q, h, q), (q, h, q), (q, h, -q), (-q, h, -q)]; [f.quad('metal', A_[i], A_[(i+1) % 4], (0, h+1.6, 0), (0, h+1.6, 0), ('#a04a3a', '#8f4032', '#8a3d30', '#99463a')[i]) for i in range(4)]; f.quad('boards', *A_[::-1], '#8a7a50')
    for g in (y.fr(-909.4, 947.7, 131.), y.fr(-909.4, 947.7, 41.), y.fr(-909.4, 947.7, 221.)): [g.box('boards', u0, u1, -.1, 1.65, a-.03, a, '#b09a5c', back=True) for u0, u1 in ((-a, -.6), (.6, a))]; g.box('boards', -.6, .6, 1.5, 1.65, a-.03, a, '#b09a5c', back=True); g.box('boards', -.5, .5, -.1, .75, a-.03, a, '#b09a5c', back=True); [g.tube('boards', [(-.5+.2*i, .75, a-.015), (min(.5, -.5+.2*i+1.1), .75+min(1.1, 1-.2*i), a-.015)], .014, '#c9b67a', 3) for i in range(5)]; [g.tube('boards', [(.5-.2*i, .75, a-.015), (max(-.5, .5-.2*i-1.1), .75+min(1.1, 1-.2*i), a-.015)], .014, '#c9b67a', 3) for i in range(5)]
    # столбики у дорожки, люки, куча песка
    for a, b, h_, l_ in ((-888.75, 968.2, .5, .03),): f = y.fr(a, b, 40); f.tube('concrete', [(0, -.2, 0), (l_, h_*.45, 0)], .045, '#4a4a48', 7); f.tube('concrete', [(l_, h_*.45, 0), (l_*2.2, h_, 0)], .046, '#d9d9d2', 7)
    for a, b in ((-911.1, 984.9), (-930.2, 1001.9)): y.fr(a, b).lathe('concrete', [(.02, .075), (.36, .075), (.42, .03), (.42, -.05)], 0, 0, '#5f5c55', 16)
    # рубленый сарай в огороде 24: сруб, правая часть серая с дверным проёмом, бурая железная крыша с оцинкованным коньком, дощатый щипец, сзади низкий белый навес
    f = y.fr(-919.39, 959.74, 309.6); L_, D_, E_, R_ = 4.1, 4.0, 1.5, 3.2; lg, gl = '#4a4038', '#7f7a6c'; f.box('logs', 0, 2.1, -.5, E_, -.16, 0, lg, back=True); f.box('logs', 2.1, L_, -.5, E_, -.16, 0, gl, back=True); f.box('dark', 2.72, 3.5, -.4, 1.22, 0, .01, '#15161b'); [f.box('boards', a, b, c, d, 0, .03, '#6d695d') for a, b, c, d in ((2.62, 2.72, -.4, 1.32), (3.5, 3.6, -.4, 1.32), (2.62, 3.6, 1.22, 1.32))]
    f.box('logs', 0, L_, -.5, E_, -D_, -D_+.16, lg, back=True); [f.box('logs', a, b, -.5, E_, -D_, 0, lg, back=True) for a, b in ((0, .16), (L_-.16, L_))]
    for x_, sg in ((0., -1), (L_, 1)): A_ = [(x_, E_, 0), (x_, E_, -D_), (x_, R_-.1, -D_/2), (x_, R_-.1, -D_/2)]; f.quad('boards', *(A_ if sg > 0 else A_[::-1]), '#5b5347'); f.quad('boards', *(A_[::-1] if sg > 0 else A_), '#3c362e')
    for zA, zB in ((.35, -D_/2), (-D_-.35, -D_/2)):
        h0 = E_-.05; q = [(-.35, h0, zA), (L_+.35, h0, zA), (L_+.35, R_, zB), (-.35, R_, zB)]; q = q if zA > zB else q[::-1]; f.quad('trim', *q, '#6e4636' if zA > zB else '#64402f'); f.quad('boards', *[(a, b-.05, c) for a, b, c in q[::-1]], '#4a4136')
    r = np.random.default_rng(24)
    for i in range(16): a, v = r.uniform(-.3, L_-.3), r.uniform(.03, .8); w_, k_ = r.uniform(.3, .75), .17; P_ = lambda u, s_: (u, E_-.05+(R_-E_+.05)*s_+.012, .35+(-D_/2-.35)*s_); f.quad('trim', P_(a, v), P_(a+w_, v), P_(a+w_, min(1, v+k_)), P_(a, min(1, v+k_)), ('#7d4b37', '#5a3a30', '#744a3c', '#4c3a33')[int(r.integers(4))])
    f.box('trim', -.35, L_+.35, R_-.04, R_+.05, -D_/2-.1, -D_/2+.1, '#a9a7a0', back=True); g = y.fr(-919.39, 959.74, 39.6); g.box('boards', -D_-.3, .3, E_-.12, E_+.06, .0, .32, '#8b8474'); g.box('glassl', -2.25, -1.35, .2, 1.05, 0, .02, '#6f7a7c'); [g.box('trim', a, b, c, d, 0, .05, '#7a4527') for a, b, c, d in ((-1.35, -1.2, .1, 1.1), (-2.4, -2.25, .1, 1.1), (-2.5, -1.1, 1.05, 1.25))]
    f.quad('trim', (L_+.3, E_-.1, -D_-.2), (-.3, E_-.1, -D_-.2), (-.3, .95, -D_-1.7), (L_+.3, .95, -D_-1.7), '#b9bcba'); [f.tube('boards', [(-.5-c, -.4, -a), (-.12, 1.3, -a-d)], .022, '#a08c6c', 4) for a, c, d in ((2.6, .5, .2), (3.0, .6, -.3))]
    # ромашки у ворот 25, бархатцы и зонтичные в огороде 24
    y.cvety(((-886.8, 980.0), (-882.8, 977.0), (-881.1, 975.4), (-883.7, 973.5), (-887.0, 976.0)), 1100, sz=.013); y.cvety(((-885.0, 974.5), (-880.2, 970.2), (-881.2, 969.4), (-885.8, 973.6)), 90, sz=.013); y.cvety(((-912.2, 956.2), (-909.2, 953.4), (-908.2, 954.5), (-911.3, 957.4)), 260, '#c47a1c', (.25, .5), .035, 32); y.cvety(((-917.6, 959.9), (-915.2, 957.8), (-914.5, 958.7), (-916.9, 960.9)), 160, '#c9841e', (.25, .5), .035, 33)
    y.cvety(((-917.6, 986.6), (-906.5, 976.4), (-897.9, 969.3), (-888.9, 960.9), (-888.5, 961.3), (-897.5, 969.7), (-906.1, 976.9), (-917.2, 987.0)), 200, '#b9a53a', (.06, .2), .013, 34)
    y.heap(-915.9, 989.0, 1.35, 1.0, .62, 45, 'sandp', '#a68b66', 92)
    y.hedge(((-875.2, 954.9), (-871.7, 951.6), (-870.4, 949.4)), 1.6, 1.12, 93)


def p12(y):
    """Перекрёсток Красной и Неводчикова, 46.287700,60.768800 (2025-08) и спутник: пешеходные ограды, отбойник, зелёная ограда 29 с ромбами, сараи за ней, знаки, переходы, осевые, два старых деревянных столба."""
    y.rail(((-857.6, 935.24), (-855.48, 935.01), (-853.5, 934.3), (-851.78, 932.78), (-850.05, 931.3), (-848.2, 929.55))); y.rail(((-841.13, 955.58), (-842.43, 953.49), (-843.29, 951.11), (-844.12, 948.75))); y.rail(((-844.0, 948.6), (-843.0, 946.0), (-841.95, 943.68), (-840.78, 941.34), (-839.45, 939.60), (-837.94, 937.64), (-836.40, 935.75), (-835.02, 933.81))); y.rail(((-829.72, 928.97), (-828.42, 927.49), (-826.95, 926.0), (-825.37, 924.52), (-823.9, 923.0), (-822.6, 921.7))); y.rail(((-819.12, 917.66), (-817.47, 916.03), (-815.82, 914.34), (-813.93, 912.82), (-812.39, 910.97), (-810.35, 909.32), (-808.58, 907.56), (-806.67, 905.91), (-804.56, 904.01), (-803.33, 902.40), (-801.13, 900.43)))
    y.rail(((-840.0, 922.57), (-838.43, 921.15), (-836.8, 919.6), (-835.2, 918.1), (-833.5, 916.5), (-831.9, 915.1), (-830.5, 913.9))); y.otboy(((-840.4, 956.3), (-838.2, 958.9), (-834.2, 963.5), (-828.5, 969.6), (-822.0, 976.2), (-814.0, 984.4)))
    K_ = ((-840.1, 948.45), (-839.1, 945.25), (-837.7, 942.5), (-836.0, 940.0), (-834.1, 937.65), (-832.3, 935.4)); [y.kovka(a, b, 1.5) for a, b in zip(K_, K_[1:])]; y.kovka(K_[-1], (-831.25, 934.1), 1.42, romb=2); y.kovka((-831.2, 934.05), (-830.15, 932.75), 1.42, romb=2); y.kovka((-830.15, 932.75), (-827.7, 930.2), 1.5); [y.fr(*q, 130.).box('metal', -.08, .08, -.3, 1.72, -.08, .08, '#2f8a55', back=True) for q in (K_[-1], (-830.15, 932.75))]
    # 29 за углом дома: калитка лучами, дальше та же ограда вдоль тротуара, во дворе веранда с решёткой, кусты под окнами
    K2 = ((-818.35, 922.6), (-817.74, 920.6), (-815.8, 918.8), (-813.66, 917.0), (-811.37, 915.1), (-809.2, 913.16), (-806.4, 911.5), (-805.1, 911.1)); [y.kovka(a, b, 1.42, romb=2 if i == 0 else 1) for i, (a, b) in enumerate(zip(K2, K2[1:]))]; [y.fr(*q, 130.).box('trim', -.06, .06, -.3, 1.62, -.06, .06, '#1d6a42', back=True) for q in K2]
    def verand(x, z_, az, w, d, h0=2.35, h1=2.75):                                                            # навес на синих стойках: низ зашит бурой доской, выше косая решётка, сверху доска
        f = y.fr(x, z_, az); BR_, BL_, LA = '#7a4a2e', '#2f4f74', '#7d5a38'
        for g, l_, hs in ((f, w, (h0, h0)), (y.fr(*(np.array((x, z_))+np.array((math.sin(math.radians(az)), math.cos(math.radians(az))))*w), az-90), d, (h0, h1)), (y.fr(*(np.array((x, z_))+np.array((-math.cos(math.radians(az)), math.sin(math.radians(az))))*d), az-90+180), d, (h1, h0))):
            g.wall('boardsv', box(0, -.2, l_, .85), BR_, [], step=.8); g.quad('boardsv', (0, 1.85, 0), (l_, 1.85, 0), (l_, hs[1], 0), (0, hs[0], 0), BR_); g.quad('boardsv', (l_, 1.85, -.02), (0, 1.85, -.02), (0, hs[0], -.02), (l_, hs[1], -.02), BR_)
            n = int(l_/.2); [g.tube('trim', [(max(0, min(l_, l_*i/n+a)), .85+max(0, -(l_*i/n+a)) if s > 0 else .85, 0), (max(0, min(l_, l_*i/n+a+s)), 1.85, 0)], .012, LA, 3) for i in range(n) for s, a in ((1., -.5), (-1., .5)) if 0 <= l_*i/n+a <= l_ and 0 <= l_*i/n+a+s <= l_]; [g.box('trim', a-.05, a+.05, -.2, max(hs), -.05, .05, BL_, back=True) for a in (0, l_/2, l_)]
        q = [(-.4, h0-.02, .45), (w+.4, h0-.02, .45), (w+.4, h1+.1, -d-.4), (-.4, h1+.1, -d-.4)]; f.quad('metal', *q, '#4b5a66'); f.quad('boards', *[(u, v-.06, e) for u, v, e in q[::-1]], '#5a4a3c'); f.box('trim', -.4, w+.4, h0-.14, h0, .42, .46, BL_)
    verand(-804.95, 917.3, 141.5, 4.8, 3.0)
    [y.fr(*a, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))).box('concrete', 0, math.hypot(b[0]-a[0], b[1]-a[1]), -.2, .13, -.09, .09, '#8f8b81', back=True) for a, b in (((-840.3, 937.3), (-838.1, 935.3)), ((-837.9, 935.1), (-835.5, 933.2)))]                                    # бортовой камень
    y.urna(-840.3, 956.9)
    # переходы, шашки неровности, треугольники, осевые
    W_ = '#bdbcb4'; y.zebra(((-864.76, 935.17), (-862.03, 938.06), (-866.86, 943.31), (-870.12, 940.48)), 8); y.zebra(((-828.62, 913.61), (-825.77, 910.87), (-820.94, 915.92), (-823.80, 918.62)), 9)
    for Q_ in (((-829.83, 914.89), (-829.21, 914.24), (-824.82, 918.99), (-825.44, 919.65)), ((-824.89, 910.43), (-824.24, 909.78), (-818.50, 915.62), (-819.12, 916.28))):                                           # шашки искусственной неровности по обе стороны перехода, по спутнику
        a, b, c, d = (np.array(q) for q in Q_); n = 20
        for i in range(n): k = .5*(i % 2); y.mark([a+(d-a)*i/n+(b-a)*k, a+(d-a)*i/n+(b-a)*(k+.5), a+(d-a)*(i+1)/n+(b-a)*(k+.5), a+(d-a)*(i+1)/n+(b-a)*k], c=W_, nseg=1)
    for L_ in (((-867.45, 937.72), (-873.92, 930.85), (-880.69, 923.88)), ((-846.3, 935.7), (-840.0, 929.9), (-834.76, 924.95), (-829.0, 919.45)), ((-822.5, 913.6), (-811.47, 903.2), (-803.35, 895.81)), ((-848.08, 957.30), (-839.74, 965.93), (-829.5, 976.6), (-820.0, 986.4))):
        for a, b in zip(L_, L_[1:]): a, b = np.array(a), np.array(b); d = (b-a)/np.hypot(*(b-a)); q = np.array((d[1], -d[0]))*.06; y.mark([a-q, b-q, b+q, a+q], c=W_, nseg=max(2, int(np.hypot(*(b-a))/1.5)))
    # знаки: азимут, куда смотрит лицо
    y.znak(-864.58, 931.75, 40, 'pesh', 2.77, .72); y.znak(-867.0, 927.3, 222, 'pesh', 2.9, .72); y.znak(-867.0, 927.3, 222, 'plita', 1.95, .7, post=False); y.znak(-867.05, 946.91, 128, 'pesh', 2.63, .72)
    y.znak(-850.8, 930.2, 306, 'lim20', 2.13, .66); y.znak(-850.8, 930.2, 306, 'bugor', 2.69, .78, post=False); y.znak(-838.08, 936.08, 157, 'glavn', 3.25, .68); y.znak(-838.08, 936.08, 157, 'plita13', 2.5, .66, post=False)
    y.znak(-868.3, 948.5, 306, 'ustupi', 3.45, .8, post=False, dz=.13); y.znak(-868.3, 948.5, 306, 'plita', 2.85, .62, post=False, dz=.13); y.znak(-868.3, 948.5, 306, 'plita', 2.5, .62, post=False, dz=.13)
    y.znak(-836.25, 918.3, 306, 'nostop', 2.74, .76, post=False, dz=.14); y.znak(-836.25, 918.3, 306, 'truck', 3.55, .76, post=False, dz=.14); y.znak(-833.07, 914.5, 306, 'bugorb', 2.45, .88); y.znak(-829.0, 911.0, 306, 'pesh', 1.85, .74); y.znak(-829.0, 911.0, 306, 'deti', 2.85, .74, post=False); y.znak(-819.1, 918.0, 306, 'pesh', 2.5, .7); y.znak(-819.1, 918.0, 150, 'pesh', 2.5, .7, post=False); y.znak(-819.1, 918.0, 150, 'deti', 3.4, .74, post=False); y.znak(-815.6, 914.5, 128, 'bugorb', 2.75, .72)
    # старые деревянные столбы на железобетонных пасынках
    for x, z_, az, lx, h_ in ((-840.65, 949.2, 38, .048, 9.2), (-864.5, 930.25, 320, .16, 8.6)):
        f = y.fr(x, z_, az); f.tube('trim', [(0, .2, 0), (-lx*h_*.5, h_*.5, 0), (-lx*h_, h_, 0)], .125, '#5f564b', 9); f.box('concrete', .09, .27, -.3, 1.4, -.1, .1, '#a19d92', back=True); [f.tube('metal', [(-.16-lx*v, v, -.14), (.3-lx*v, v, -.14), (.3-lx*v, v, .14), (-.16-lx*v, v, .14), (-.16-lx*v, v, -.14)], .012, '#4b4038', 4) for v in (.55, 1.15)]
    # замшелые сараи за забором 29
    def sar(x, z_, az, w, d, h0, h1, rc, wc):
        f = y.fr(x, z_, az); r = np.random.default_rng(int(abs(x)*7)); [f.box('boardsv', a, b, -.3, h_, c_, e, wc, back=True) for a, b, c_, e, h_ in ((0, w, -.04, 0, h0), (0, w, -d, -d+.04, h1))]
        for x0 in (0, w): f.quad('boardsv', *(((x0, -.3, -d), (x0, -.3, 0), (x0, h0, 0), (x0, h1, -d)) if x0 == 0 else ((x0, -.3, 0), (x0, -.3, -d), (x0, h1, -d), (x0, h0, 0))), wc); 
        n = int((w+.7)/.3)
        for i in range(n): a, b = -.35+(w+.7)*i/n, -.35+(w+.7)*(i+1)/n-.01; j = r.uniform(-.02, .02); cc = tuple(np.array(hexc(rc))*r.uniform(.75, 1.2)); q = [(a, h0-.1+j, .45), (b, h0-.1+j, .45), (b, h1+.06+j, -d-.3), (a, h1+.06+j, -d-.3)]; f.quad('boards', *q, cc); f.quad('boards', *[(u, v-.05, e) for u, v, e in q[::-1]], '#3a342d')
    sar(-837.5, 952.0, 187, 6.8, 3.6, 2.05, 2.5, '#40392c', '#352f29'); sar(-832.1, 957.6, 236, 5.6, 4.2, 2.2, 3.1, '#3b3529', '#302a25')


def p13(y):
    """Остановка у Красной 28 и двор за зелёным забором, 46.288510,60.768439 и 46.287998,60.768634 (2025): павильон из профлиста, знак, урна, чёрно-белый бортик, сарайчик, ограда дома 20."""
    U, V, O = np.array((.7408, -.6717)), np.array((-.6717, -.7408)), np.array((-825.6, 930.32)); P = lambda u, d: O+U*u+V*d; az = 132.2
    # павильон: зад и бок к юго-востоку зашиты профлистом, крыша сводом, по переднему краю синяя
    f = y.fr(*P(23.25, 16.05), az); L, D = 3.8, 1.35; ST, WL = '#5f625f', '#8f8870'
    for x, z in ((0, 0), (L, 0), (0, D), (L/2, D), (L, D)): f.box('trim', x-.03, x+.03, -.25, 2.25, z-.03, z+.03, ST, back=True)
    def prof(g, x0, x1, y0, y1, c=WL, cb='#77725f'):                                                                              # гофра вертикальная
        n = max(4, int((x1-x0)/.13)); [g.quad('trim', (a, y0, e0), (b, y0, e1), (b, y1, e1), (a, y1, e0), tuple(np.array(hexc(c))*(1.04 if i % 2 else .93))) for i in range(n) for a, b, e0, e1 in ((x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n, .018*(i % 2), .018*((i+1) % 2)),)]; [g.quad('trim', (b, y0, e1-.006), (a, y0, e0-.006), (a, y1, e0-.006), (b, y1, e1-.006), cb) for i in range(n) for a, b, e0, e1 in ((x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n, .018*(i % 2), .018*((i+1) % 2)),)]
    q0 = lambda x, z: P(23.25+x, 16.05+z); g = y.fr(*q0(0, D-.03), az); prof(g, .02, L-.02, .5, 1.95); g.box('trim', 0, L, 1.93, 1.99, -.03, .03, '#8a8c86', back=True); h = y.fr(*q0(L-.02, D), az-90-180+360-90+90); h = y.fr(*q0(L-.02, 0), az+90); prof(h, .02, D-.02, .5, 1.95, WL, '#2350b4'); h.box('trim', 0, D, 1.93, 1.99, -.03, .03, '#8a8c86', back=True)
    f.tube('trim', [(.02, .55, .1), (.02, 1.75, D-.05)], .025, '#4d3a30', 5); [f.box('trim', a, b, v, v+.05, z-.02, z+.02, ST, back=True) for a, b, v, z in ((0, L, .0, 0), (0, L, .02, D))]; [f.box('trim', x-.02, x+.02, v, v+.05, 0, D, ST, back=True) for x, v in ((0, .02), (L, .02), (0, 1.93))]
    f.box('boards', .05, L-.05, .5, .55, D-.5, D-.08, '#4f4a44', back=True); f.box('concrete', -.05, L+.05, -.12, .015, -.05, D+.1, '#5e5c57', back=True)
    A = [(-.3, 2.2), (-.1, 2.36), (.15, 2.5), (.45, 2.58), (.75, 2.57), (1.05, 2.47), (1.3, 2.32), (1.5, 2.16)]; CC = ('#3f6fb0', '#c9d0d6', '#aebccb', '#d3d8dc', '#b9c4cf', '#ccd2d6', '#a8b0b6')
    for (z0, v0), (z1, v1), c in zip(A, A[1:], CC): f.quad('trim', (-.2, v0, z0), (-.2, v1, z1), (L+.2, v1, z1), (L+.2, v0, z0), c) if 0 else f.quad('trim', (L+.2, v0, z0), (L+.2, v1, z1), (-.2, v1, z1), (-.2, v0, z0), c); f.quad('trim', (-.2, v0-.012, z0), (-.2, v1-.012, z1), (L+.2, v1-.012, z1), (L+.2, v0-.012, z0), '#8b8a82')
    X = q0(-.05, -.05); y.znak(*X, 318, 'bus', 2.3, .6, c='#7d7f7c'); y.znak(*X, 138, 'bus', 2.3, .6, post=False); u = y.fr(*q0(-.3, .1), az); u.box('trim', -.3, .22, .22, .72, -.18, .2, '#8f979b', back=True); u.box('dark', -.27, .19, .6, .725, -.15, .17, '#2a2c2c', back=True); [u.box('trim', x-.02, x+.02, -.1, .25, -.02, .02, ST, back=True) for x in (-.2, .12)]; u.box('sign', .05, .12, .0, .5, .2, .22, '#8f979b')
    # бортик остановки, крашенный через метр, и лавка за павильоном
    a, b = P(19.8, 15.3), P(31.8, 15.3); n = 11; d = (b-a)/n
    for i in range(n): p = a+d*i; y.fr(*p, math.degrees(math.atan2(*d))).box('concrete', .01, float(np.hypot(*d))-.01, -.2, .15, -.08, .08, '#d5d4cd' if i % 2 and i > 3 else '#4a4a48' if i > 3 else '#8f8b81', back=True)
    l = y.fr(*P(31.6, 17.0), az); l.box('boards', 0, 1.5, .42, .47, -.18, .18, '#4d4943', back=True); [l.box('trim', x-.03, x+.03, -.1, .42, -.15, .15, '#5f625f', back=True) for x in (.2, 1.3)]
    # стена склада 31А: красный кирпич с лопатками и поясом, сверху серый профлист, к саду такой же забор; напротив вторая остановка
    X0, X1 = 28.1, 67.0; BR_, BD_ = '#87503f', '#6f4033'
    for i in range(8):
        a, b = X0+(X1-X0)*i/8, X0+(X1-X0)*(i+1)/8; w = y.fr(*P(a, .2), az); l = b-a; h0 = 2.3; w.wall('bricky', box(0, -.6, l, h0), BR_, [], step=.8); w.box('bricky', 0, l, -.6, .22, 0, .05, BD_, step=1); w.box('bricky', 0, l, 2.06, h0, 0, .06, BR_, step=1); [w.box('bricky', x, x+.42, .2, h0, 0, .1, BR_, step=1) for x in (.0, l-.42)]; w.box('zinc', 0, l, h0, h0+.04, -.3, .1, '#9aa1a4', back=True)
        prof(y.fr(*P(a, .05), az), 0, min(l, 63.4-a), h0, 3.72, '#9fa6a8'); y.fr(*P(b, -.15), az+180).wall('bricky', box(0, -.6, l, h0), BR_, [], step=1)
    for i in range(4): prof(y.fr(*P(X0, .2-3.2*i), az-90), 0, 3.2, 0, 2.4, '#9fa6a8')
    g2 = y.fr(*P(44.85, .8), az); [g2.box('trim', x-.03, x+.03, -.2, 2.2, z-.03, z+.03, ST, back=True) for x in (0, 3.6) for z in (0, 1.3)]; prof(y.fr(*P(44.85, .8), az), 0, 3.6, .4, 1.95, '#b9b6a6'); prof(y.fr(*P(44.85, .8), az+90), 0, 1.3, .4, 1.95, '#b9b6a6'); g2.quad('trim', (3.8, 2.5, -.2), (-.2, 2.5, -.2), (-.2, 2.25, 1.7), (3.8, 2.25, 1.7), '#3a5f9c'); g2.quad('trim', (-.2, 2.48, -.2), (3.8, 2.48, -.2), (3.8, 2.23, 1.7), (-.2, 2.23, 1.7), '#8b8a82'); g2.box('boards', .2, 3.4, .45, .5, .1, .45, '#6a5a48', back=True); y.znak(*P(48.75, 2.2), 318, 'bus', 2.3, .6, c='#7d7f7c'); y.znak(*P(48.75, 2.2), 138, 'bus', 2.3, .6, post=False)
    a, b = P(41.3, 4.68), P(52.8, 4.7); n = 11; d = (b-a)/n
    for i in range(n): p = a+d*i; y.fr(*p, math.degrees(math.atan2(*d))).box('concrete', .01, float(np.hypot(*d))-.01, -.2, .14, -.08, .08, '#d5d4cd' if i % 2 else '#4a4a48', back=True)
    y.znak(*P(33.5, 4.9), 138, 'bugor', 2.6, .8); y.znak(*P(33.5, 4.9), 138, 'lim20', 2.0, .7, post=False)      # у конца ограды, видны только изнанки
    y.znak(-808.3, 893.4, 306, 'nostop', 2.35, .68, post=False, dz=.14); y.znak(-808.3, 893.4, 306, 'lim40', 1.6, .68, post=False, dz=.14)
    y.fr(*P(55.3, 7.48)).lathe('metal', [(.0, .035), (.36, .035), (.42, .0)], 0, 0, '#5a5650', 20); C3 = [tuple(P(u_, 4.66)) for u_ in (55.6, 58.2, 60.7, 63.2, 65.8)]; [y.fr(*a, math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))).box('concrete', .01, math.hypot(b[0]-a[0], b[1]-a[1])-.03, -.25, .12, -.08, .08, '#97938a', back=True) for a, b in zip(C3, C3[1:])]
    C_ = ((-820.2, 916.6), (-818.2, 914.4), (-816.0, 912.5), (-813.9, 910.4), (-811.6, 908.3), (-809.4, 906.4), (-806.8, 904.4), (-804.2, 902.7))
    for a, b in zip(C_, C_[1:]): d = np.subtract(b, a); y.fr(*a, math.degrees(math.atan2(*d))).box('concrete', .01, float(np.hypot(*d))-.02, -.25, .13, -.08, .08, '#8f8b81', back=True)                # старый бортик вдоль сада 29
    # сарайчик за забором: низкий, бурый, серый шифер двумя скатами
    s = y.fr(*P(-7.4, 22.0), az); w, dp, e, r, B, R = 3.8, 4.4, 1.2, 1.88, '#4d3128', '#8d8a80'; G = Polygon([(0, -.4), (w, -.4), (w, e), (w/2, r), (0, e)])
    y.fr(*P(-7.4+w, 22.0), az+180).wall('boards', Polygon([(w-a_, b_) for a_, b_ in G.exterior.coords]), B, [], step=.6); y.fr(*P(-7.4, 22.0+dp), az).wall('boards', G, B, [], step=.6); y.fr(*P(-7.4, 22.0), az+90).wall('boards', box(0, -.4, dp, e), B, [], step=.6); y.fr(*P(-7.4+w, 22.0+dp), az-90).wall('boards', box(0, -.4, dp, e), B, [], step=.6)
    k_ = (r-e)/(w/2); o = .28
    for a_, b_ in ((-o, w/2), (w+o, w/2)):
        ya, yb = e-k_*o, r; c = [(a_, ya+.05, -.25), (b_, yb+.05, -.25), (b_, yb+.05, dp+.25), (a_, ya+.05, dp+.25)]; c = c if a_ > b_ else c[::-1]; s.quad('slate', *c, R); s.quad('boards', *[(u_, v_-.04, z_) for u_, v_, z_ in c[::-1]], '#40352e')
    # ограда дома 20: бетонный низ, серо-голубой профлист, чёрные стойки
    A_, B_ = np.array((-849.5, 905.5)), np.array((-866.5, 911.9)); n = 8; L_ = float(np.hypot(*(B_-A_))); az2 = math.degrees(math.atan2(*(B_-A_)))
    for i in range(n): p = A_+(B_-A_)*i/n; t = y.fr(*p, az2); w_ = L_/n; t.box('concrete', 0, w_, -.5, .75, -.06, .06, '#8b8980', back=True); t.box('trim', 0, w_, .78, 1.75, -.02, .02, '#8ea3b0', back=True); [t.box('trim', w_*j/12, w_*j/12+.03, .78, 1.75, -.035, .035, '#7f95a2', back=True) for j in range(12)]; t.box('trim', -.03, .03, -.2, 1.8, -.08, .08, '#26282a', back=True)


def p14(y):
    """Точка 46.288895,60.768263 (2025-08): двор Красной 28 с сараями, поленницей и колодой, тополь со спиленной верхушкой у 36. Места крыш по спутнику z=21, высоты по лучам панорамы."""
    from houses4 import both; k = y.k; SP = lambda a, b: (-811.178+(a-768)*.03656, 883.601-(b-384)*.03656)
    def shed(C, Z_, wall, rc, mat='prof', ov=(.22, .22), cols=None, uk='#4f463c', dr=None):
        """Сарай по четырём углам крыши (по часовой сверху) и их высоте над морем: стены чуть внутрь, одна стена может быть другого цвета."""
        C = [np.array(SP(*c)) for c in C]; c0 = sum(C)/4; both(k, [(*c, z) for c, z in zip(C, Z_)], rc, mat, uk, .05); W = [c0+(c-c0)*(1-ov[0]/np.linalg.norm(c-c0)*1.3) for c in C]
        for i in range(4):
            a, b = W[i], W[(i+1) % 4]; d = b-a; n = np.array((d[1], -d[0])); a, b, za, zb = (a, b, Z_[i], Z_[(i+1) % 4]) if n @ (a-c0) > 0 else (b, a, Z_[(i+1) % 4], Z_[i]); d = b-a; l = float(np.hypot(*d)); g = Frame(k, tuple(a), tuple(d/l), 0., dirt=False); z0 = min(float(y.H(*a)), float(y.H(*b)))-.3; w = (cols or {}).get(i, wall); q = [box(l*dr[1]-.45, z0+.3, l*dr[1]+.45, min(za, zb)-.2)] if dr and dr[0] == i else []
            g.wall('boardsv', Polygon([(0, z0), (l, z0), (l, zb-.07), (0, za-.07)]), w, q, step=.7); [g.face('dark', h, -.05, '#1b1815') for h in q]; [g.box('boards', x-.05, x+.05, z0, za+(zb-za)*x/l-.06, 0, .03, dim(w, .8)) for x in (.05, l-.05)]
    ST, SL = '#8d9ba4', '#a39f94'                                                                                                       # железо и старый шифер
    shed([(752, 275), (803, 318), (722, 405), (670, 362)], (62.1, 61.72, 61.58, 61.9), '#5d5145', ST, cols={1: '#5d4330', 2: '#55412f'}, dr=(1, .36)); shed([(678, 222), (735, 278), (627, 405), (556, 345)], (62.2, 61.76, 61.6, 62.0), '#544a40', SL, 'slate'); shed([(556, 348), (620, 410), (540, 500), (470, 432)], (62.12, 61.64, 61.6, 62.05), '#54473b', ST); shed([(470, 432), (540, 500), (490, 558), (425, 490)], (62.0, 61.6, 61.55, 61.95), '#54473b', SL, 'slate')
    shed([(640, 425), (682, 480), (548, 626), (490, 565)], (62.2, 61.8, 61.7, 62.1), '#6b4a34', ST, cols={1: '#6a5540'}, dr=(1, .25)); a = SP(572, 440); y.bar([(*a, 1.6), (a[0]-.25, a[1]+.1, 3.6)], .07, '#3d3530', 'metal', 8)
    y.drova(*SP(590, 196), 1.85, 1.6, 1.15, 50, 210, L=.5, w=.17, cols=('#8c7a62', '#a08a6c', '#7a6a56', '#b39a76', '#93805f')); f = y.fr(*SP(726, 226)); f.lathe('boardsv', [(.0, 1.0), (.42, .98), (.46, .6), (.5, .1), (.5, -.2)], 0, 0, '#5d5142', 14); f.lathe('logs', [(.0, 1.02), (.4, 1.0)], 0, 0, '#8d7c64', 14); [y.bar([(*SP(742+6*i, 238+3*i), .2), (*SP(738+9*i, 232-i), 1.9)], .035, '#a28a66', 'trim', 4) for i in range(5)]
    for i, (sx, sy, az) in enumerate(((790, 352, 20), (812, 360, 75), (776, 372, 140), (826, 372, 48), (800, 384, 100))): y.fr(*SP(sx, sy), az, .12+.1*(i % 3)).box('boards', -.9, .9, 0, .05, -.14, .14, ('#6f6454', '#5c5144', '#857762')[i % 3], back=True)
    # осевая по спутнику: длинные штрихи через 4,17 м; у перехода знак «дети» на асфальте
    DL = lambda u: float(np.interp(u, (39.6, 48.8, 57.1, 69.6, 77.9, 86.3, 92), (10.62, 10.84, 10.95, 11.08, 11.28, 11.46, 11.6))); W_ = '#bdbcb4'; U_, V_, O_ = np.array((.7408, -.6717)), np.array((-.6717, -.7408)), np.array((-825.6, 930.32)); P = lambda u, d: O_+U_*u+V_*d
    for i in range(12): u = 40.42+4.17*i; y.mark([P(u, DL(u)-.06), P(u+3.27, DL(u+3.27)-.06), P(u+3.27, DL(u+3.27)+.06), P(u, DL(u)+.06)], c=W_, nseg=2)
    T3 = [P(16.29, 7.98), P(19.51, 7.17), P(19.61, 8.91)]; cT = sum(T3)/3
    for a, b in zip(T3, T3[1:]+T3[:1]): a1, b1 = cT+(a-cT)*.8, cT+(b-cT)*.8; y.mark([a, b, b1, a1], c=W_, nseg=2)
    for s_ in (-.28, .28): y.mark([P(18.0, 8.03+s_-.1), P(19.1, 8.03+s_-.1), P(19.1, 8.03+s_+.1), P(18.0, 8.03+s_+.1)], c=W_, nseg=1)
    # тополь: два толстых ствола, высокий спилен и раздваивается, на них молодая поросль
    U_, V_, O_ = np.array((.7408, -.6717)), np.array((-.6717, -.7408)), np.array((-825.6, 930.32)); P = lambda u, d: O_+U_*u+V_*d
    y.bar([(*P(64.0, 22.4), -.3), (*P(63.9, 22.5), 2.6), (*P(63.55, 22.7), 5.4), (*P(63.2, 22.8), 6.6)], .36, '#5b5044', 'boardsv', 10); y.bar([(*P(63.2, 22.8), 6.5), (*P(62.75, 22.9), 7.2)], .2, '#5b5044', 'boardsv', 8); y.bar([(*P(63.2, 22.8), 6.5), (*P(63.5, 22.7), 7.3)], .17, '#5b5044', 'boardsv', 8); y.bar([(*P(66.2, 22.9), -.3), (*P(66.0, 22.8), 1.4), (*P(65.85, 22.8), 3.1)], .55, '#82766a', 'boardsv', 12)


PL = {'p0': (p0, (-1000., 1080.)), 'p1': (p1, (-1024., 1106.)), 'p2': (p2, (-1050., 1114.)), 'p3': (p3, (-1068., 1142.)), 'p4': (p4, (-1090., 1158.)), 'p5': (p5, (-1126., 1180.)), 'p7': (p7, (-945., 1012.)), 'p9': (p9, (-888., 975.)), 'p12': (p12, (-848., 936.)), 'p13': (p13, (-838., 908.)), 'p14': (p14, (-812., 885.))}
