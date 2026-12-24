"""Продолжение проспекта к собору, x от -14 до -232: дорога, газоны, ограды, скамейки, клумба, зелень."""
from kit import *
CEN = [(-12, 9), (-34, 9.5), (-51, 10), (-84, 11), (-112, 12), (-167, 13), (-227, 15), (-234, 15.3)]; HALF = 3.75
cz = lambda x: float(np.interp(-x, [-a for a, _ in CEN], [b for _, b in CEN]))
road = unary_union([LineString(CEN[1:]).buffer(HALF, cap_style=2, join_style=1), Polygon([(-13, 4.3), (-36, cz(-36)-HALF), (-36, cz(-36)+HALF), (-13, 13.7)])])
drives = [LineString([(-51, 9), (-51, -3)]).buffer(1.35, cap_style=2), box(-59.4, -17.5, -43.6, -2.2), LineString([(-112, 11), (-112, -24)]).buffer(1.75, cap_style=2), LineString([(-170.2, 13), (-170.6, -62)]).buffer(2.7, cap_style=2)]
strip = lambda x0, x1, a, b, n=24: Polygon([(x, a(x)) for x in np.linspace(x0, x1, n)]+[(x, b(x)) for x in np.linspace(x1, x0, n)])
lo, hi = (lambda x: cz(x)-HALF-.32), (lambda x: cz(x)+HALF+.32)
walk = unary_union([box(-234, -3, -12, 21), box(-234, 13, -120, 24), box(-126, 13, -55, 36), box(-57, 13, -25, 58), box(-61, -20, -42, 2), box(-141, -3, -113, 3), box(-116, -26, -108, 3), box(-175, -62, -166, 3), box(-215, -6, -170, 21)])
PATH68 = box(-91.3, 16, -86.3, 30)
bed = strip(-92, -75, lambda x: cz(x)-HALF-1.95, lambda x: cz(x)-HALF-.45, 10)
C_ = lambda v: (lambda x: v)
lawns = [strip(-109, -53.5, C_(4.35), lo), strip(-166.5, -115, C_(6.1), lo), strip(-232, -174.5, C_(6.6), lo),                       # у бордюра, нечётная сторона
         box(-139.6, -2.05, -115.2, 1.0), box(-109.3, 1.2, -88.6, 2.0), box(-146.4, -14, -139.4, 1.6), box(-214, -3, -174.4, 3.6),                      # палисадники
         strip(-85.5, -58.5, hi, C_(17.0)), strip(-123, -92.3, hi, C_(17.35)), strip(-232, -123, hi, lambda x: hi(x)+2.4),                            # у бордюра, чётная сторона
         box(-125.5, 20.5, -92.3, 34.9), box(-85.3, 20.5, -59.5, 33.1), box(-79.3, 20.5, -60, 33.4), box(-50.3, 20.3, -43, 30), box(-34, 20.5, -29.5, 32)]
grass = unary_union(lawns).difference(PATH68).difference(bed.buffer(.12)).difference(unary_union([road, *drives]).buffer(.3))
POLES = [(-212, 9.6), (-186, 8.75), (-160, 7.9), (-135, 7.4), (-106.5, 6.9), (-80, 6.0), (-56.3, 4.9)]
LAMPS = [(-38, 17.6), (-62.5, 17.6), (-80.5, 17.6), (-97.5, 17.7), (-115, 17.8)]


def fence91(f, x0, x1, z):
    """Белые кирпичные столбики и белая кованая решётка перед домом 91."""
    W = '#eeece4'; f.box('concrete', x0, x1, 0, .42, z-.14, z+.14, '#cfcabd', back=True, step=2); n = 8; s = (x1-x0)/n
    for i in range(n+1):
        x = x0+s*i; f.box('brickw', x-.24, x+.24, 0, 1.95, z-.24, z+.24, W, back=True); f.box('concrete', x-.31, x+.31, 1.95, 2.03, z-.31, z+.31, '#d9d5c9', back=True)
        for a, b in (((-.31, .31), (.31, .31)), ((.31, .31), (.31, -.31)), ((.31, -.31), (-.31, -.31)), ((-.31, -.31), (-.31, .31))): m = np.cross((b[0]-a[0], 0, b[1]-a[1]), (-a[0], .2, -a[1])); m = m/np.linalg.norm(m)*(1 if m[1] > 0 else -1); f.raw('concrete', [(x+a[0], 2.03, z+a[1]), (x+b[0], 2.03, z+b[1]), (x, 2.23, z)], [m]*3, [[0, 1, 2]], '#e3dfd4')
        if i == n: break
        a, b = x+.24, x+s-.24; L = b-a; top = lambda q: 1.55+.22*math.sin(math.pi*(q-a)/L)
        for y in (.55, 1.28): f.tube('zinc', [(a, y, z), (b, y, z)], .014, W, 5)
        f.tube('zinc', [(q, top(q), z) for q in np.linspace(a, b, 9)], .016, W, 5); m_ = int(L/.14)
        for j in range(1, m_): q = a+L*j/m_; f.tube('zinc', [(q, .45, z), (q, top(q), z)], .009, W, 4)
        c = (a+b)/2
        for sd in (-1, 1): f.tube('zinc', [(c+sd*(.12+(.34-.03*t)*abs(math.cos(t*.7))), .92+(.3-.022*t)*math.sin(t*.7), z+.012) for t in range(9)], .011, W, 4)
        f.tube('zinc', [(c+.16*math.cos(t), .92+.22*math.sin(t), z+.014) for t in np.linspace(0, 2*math.pi, 13)], .011, W, 4)


def lowfence(f, x0, x1, z, col='#6a4436'):
    n = max(1, round((x1-x0)/2.1)); s = (x1-x0)/n
    for i in range(n+1): f.box('iron', x0+s*i-.025, x0+s*i+.025, 0, .92, z-.025, z+.025, col, back=True)
    for y in (.16, .78): f.box('iron', x0, x1, y, y+.03, z-.015, z+.015, col, back=True, step=9)
    for x in np.arange(x0+.13, x1, .13): f.tube('iron', [(x, .16, z), (x, .8, z)], .007, col, 4)


def bench(f, x, z, az=0., col='#8a5a38'):
    n = f.n*math.cos(az)+f.t*math.sin(az); t = np.array([-n[1], n[0]]) if np.cross(np.append(n, 0), np.append(f.t, 0))[2]*0 == 0 else f.t; g = Frame(f.k, f.o+f.t*x+f.n*z, f.t*math.cos(az)-f.n*math.sin(az), SBY)
    for i in range(4): g.box('wood2', -.85, .85, .43, .465, -.2+i*.11, -.105+i*.11, col, back=True)
    for i in range(3): g.box('wood2', -.85, .85, .56+i*.125, .655+i*.125, -.29-.018*i, -.262-.018*i, col, back=True)
    for s in (-.65, .65): g.tube('iron', [(s, 0, .2), (s, .42, .17), (s, .42, -.2), (s, .95, -.32)], .02, '#1d1f22', 6); g.tube('iron', [(s, 0, -.3), (s, .42, -.18)], .02, '#1d1f22', 6); g.tube('iron', [(s, .42, .17), (s, .64, .15), (s, .66, -.22)], .014, '#1d1f22', 5)


def urn(f, x, z):
    g = Frame(f.k, f.o+f.t*x+f.n*z, f.t, SBY); g.lathe('iron', [(.13, .12), (.17, .62), (.185, .63), (.185, .66), (.15, .66), (.12, .3), (0, .3)], 0, 0, '#26282b', 14); [g.tube('iron', [(s, 0, 0), (s, .7, 0)], .015, '#1d1f22', 5) for s in (-.21, .21)]; g.tube('iron', [(-.21, .45, 0), (.21, .45, 0)], .012, '#1d1f22', 5)


SBY = .12


def props(f):
    g = Frame(f.k, f.o, f.t, SBY); fence91(g, -139.3, -115.6, 1.25); g.quad  # ограда дома 91
    q = Frame(f.k, f.o+f.t*-139.3+f.n*1.25, -f.n, SBY); lowfence(Frame(f.k, f.o+f.t*-139.3+f.n*1.0, -f.n, SBY), 0, 3.0, 0, '#e8e6de')
    lowfence(g, -124.8, -91.5, 20.6); lowfence(g, -86.1, -60.2, 20.6)
    for x, z, a in ((-94.5, 19.7, math.pi), (-83, 19.7, math.pi), (-70, 19.7, math.pi), (-108, 19.7, math.pi), (-53, 26.2, math.pi/2), (-37, 19.6, math.pi), (-64, 4.0, 0), (-104, 3.9, 0)): bench(f, x, z, a)
    for x, z in ((-96, 19.8), (-81.4, 19.8), (-68.4, 19.8), (-52.6, 19.6), (-38.6, 19.8), (-65.6, 4.0), (-105.7, 3.9), (-73, 1.9)): urn(f, x, z)
    # дорожка к школе: бордюр
    for x in (-91.3, -86.3): g.box('concrete', x-.06, x+.06, 0, .06, 17.4, 29.5, '#d6d2c8', back=True, step=1.5)


def veg(tr, B, g, r):
    A = lambda x, z, h, v: tr.append((x, z, h*r.uniform(.93, 1.07), r.uniform(0, 6.28), v))
    for x, z, h, v in ((-113.3, -6.5, 7, 0), (-109.9, -9, 9, 1), (-143, -4.5, 11, 1), (-142.5, -11, 9, 0), (-144.8, -9.5, 12, 1),                    # рябина и берёзы в промежутках
                       (-179, 1.0, 11, 2), (-185.5, .2, 13, 2), (-191.5, 1.0, 12, 2), (-198, .4, 13, 2), (-205, 1.2, 11, 2),                         # ели у дома 87
                       (-122.8, 31, 11, 1), (-125, 25, 12, 0), (-58.4, 30.5, 10, 0), (-57.9, 25, 9, 1), (-127, 40, 13, 0),                          # по краям школы
                       (-24, 21, 8, 0), (-27, 30, 9, 0), (-24.5, 38, 10, 0), (-47.5, 26, 3.2, 3), (-45, 22.5, 2.4, 3), (-32, 23.5, 2.6, 3), (-31.5, 28, 3, 3),
                       (-45, -21, 9, 1), (-41, -30, 10, 0), (-86, -8, 9, 0), (-85.5, -16, 11, 1), (-116, -30, 12, 0), (-131, -28, 13, 0), (-145, -24, 11, 1), (-100, -24, 12, 0), (-93, -20, 10, 1), (-72, -30, 11, 0), (-160, -44, 12, 1), (-138, -40, 13, 1), (-31, -76, 11, 0), (-44, -88, 12, 1)): A(x, z, h, v)
    for x in (-184, -190, -196, -202, -208): A(x, 2.6, 1.6, 3)
    for i, x in enumerate(np.arange(-131, -232, -8.7)): A(x, hi(x)+1.2, 14 if i % 2 else 12.5, 1 if i % 3 else 0)                                      # ряд берёз на чётной стороне
    for i, x in enumerate(np.arange(-129, -232, -9.5)): A(x+2, 26.5+r.uniform(-1.5, 2.5), 13.5, 0 if i % 2 else 1)
    for i, x in enumerate(np.arange(-178, -232, -11)): A(x, 7.6, 12, 1 if i % 2 else 0)
    # рыжая клумба у бордюра напротив 95 и 93
    for x, z in g(-91.8, -75.2, 5.0, 7.0, .26):
        if bed.buffer(-.1).contains(shapely.Point(x, z)): e = z-(cz(x)-HALF-1.2); B(x, z, .28, 0 if abs(e) < .42 else 2)
    L = grass.buffer(-.12); shapely.prepare(L)
    for x, z in g(-150, -30, -13.5, 34.9, .38):
        if (z < 17.4 or z > 20.4) and L.contains(shapely.Point(x, z)): B(x, z, .10, 4)
    for x in np.arange(-108.6, -89, .3): B(x, 1.45+r.uniform(-.1, .4), .19, 4)                                                                 # бурьян у завалинки дома 93
    for x in np.arange(-139, -116, .55): B(x, -.6+r.uniform(-.9, .9), .3, int(r.integers(1, 5)))
