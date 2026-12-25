"""Что наша модель показала бы с этой точки: числа вместо наложения, для браузера без скриптов.
  vidno.py "lon,lat,азимут,наклон,угол" [кадр=1536x768] [30] [все]   дома слева направо: стена, края E, низ L, карниз H в пикселях кадра; «все» ещё и записанные окна
  vidno.py сверху:lon,lat [кадр=1536x768] контуры домов модели в пикселях снимка сверху (l=sat, z=20): сверить с картинкой, лишние и сдвинутые видно сразу; место из адреса на x=978, слева панель поиска
Адрес для браузера печатает первой строкой. Размер кадра это окно браузера, панорама во весь экран; угол по высоте у Яндекса всегда 60, по ширине считается из размера окна."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import json, math, sys, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src', _ROOT+'/game/src/tools']


def wide(W, H, v=60.): return 2*math.degrees(math.atan(math.tan(math.radians(v/2))*W/H))


def url(v):
    q = lambda k, w: f'panorama%5B{k}%5D='+str(w).replace(',', '%2C')
    return f'https://yandex.ru/maps/10854/velikiy-ustug/?l=stv%2Csta&ll={v[0]:.6f}%2C{v[1]:.6f}&'+'&'.join([q('direction', f'{v[2]:g},{v[3]:g}'), q('full', 'true'), q('point', f'{v[0]:.6f},{v[1]:.6f}'), q('span', '117.2,60')])+'&z=17'


class Cam:
    """Проекция точки x,y,z в пиксель кадра W x H. cam: поправка места в метрах."""
    def __init__(s, v, W, H, Z, cam=(0, 0), hc=2.5, dz=0):
        s.W, s.H = W, H; s.C = np.array([(v[0]-46.3034)*54514.63+cam[0], (v[1]-60.7603)*111425.064+cam[1]]); s.gz = lambda x, y: float(Z[int(round(y))+3072, int(round(x))+3584]); s.Cz = s.gz(*s.C)+hc+dz
        A, P = math.radians(v[2]), math.radians(v[3]); s.f = W/2/math.tan(math.radians(v[4]/2)); s.F = np.array([math.sin(A)*math.cos(P), math.cos(A)*math.cos(P), math.sin(P)]); s.R = np.array([math.cos(A), -math.sin(A), 0]); s.U = np.cross(s.R, s.F)
    def px(s, x, y, z):
        d = np.array([x-s.C[0], y-s.C[1], z-s.Cz]); k = float(d@s.F); return (s.W/2+s.f*float(d@s.R)/k, s.H/2-s.f*float(d@s.U)/k) if k > .5 else None


def top(a):
    from kadry import City
    fr = next((q for q in a if q.startswith('кадр=')), 'кадр=1536x768'); W, H = map(int, fr[5:].split('x')); lon, lat = map(float, a[0][7:].split(',')[:2]); S = 54514.63*360/(256*2**20); cx = (W+420)/2; X, Y = (lon-46.3034)*54514.63-.5, (lat-60.7603)*111425.064+1.5; c = City(); print(f'https://yandex.ru/maps/10854/velikiy-ustug/?l=sat&ll={lon:.6f}%2C{lat:.6f}&z=20')
    for b in sorted(c.around(X, Y, math.hypot(W, H)/2*S+15), key=lambda b: b['p'][0][0]):
        g = Polygon(b['p']); g = g.simplify(.3); P = [(cx+(x-X)/S, H/2-(y-Y)/S) for x, y in list(g.exterior.coords)[:-1]]; m = np.mean(P, 0)
        if -40 < m[0] < W+40 and -40 < m[1] < H+40: print(f"@{b['i']} №{b['n']} {b['t']} центр {m[0]:.0f},{m[1]:.0f}  {g.area:.0f} м2  "+';'.join(f'{x:.0f},{y:.0f}' for x, y in P))


def main(a):
    if a[0].startswith('сверху:'): return top(a)
    from kadry import City
    fr = next((q for q in a if q.startswith('кадр=')), 'кадр=1536x768'); W, H = map(int, fr[5:].split('x')); every = 'все' in a; R = next((float(q) for q in a[1:] if q.replace('.', '').isdigit()), 60); v = [float(q) for q in a[0].split(',')]; v += [3.] if len(v) < 4 else []; v += [wide(W, H)] if len(v) < 5 else []
    import views; J = views.load(); k = f'{v[0]:.6f},{v[1]:.6f}'; cam = next((e['cam'] for w, e in J.items() if w.startswith(k) and e.get('cam')), (0, 0)); c = City(); K = Cam(v, W, H, c.Z, cam); print(url(v)); print(f'точка {v[0]:.6f},{v[1]:.6f},{v[2]:g},{v[3]:g},{v[4]:.1f} кадр={W}x{H}'+(f' камера по журналу сдвинута на {cam}' if any(cam) else '')); O = []; B = c.around(*K.C, R)
    G = {b['i']: Polygon(b['p']) for b in B}; hid = lambda p, i: any(g.crosses(LineString([K.C, p])) or g.contains(LineString([K.C, p])) for j, g in G.items() if j != i)
    for b in B:
        P = b['p']; walls = []
        for p, q in zip(P, P[1:]+P[:1]):
            L = math.dist(p, q)
            if L < 1.5: continue
            n = ((q[1]-p[1])/L, -(q[0]-p[0])/L)
            if (p[0]-K.C[0])*n[0]+(p[1]-K.C[1])*n[1] >= 0: continue
            T = [];
            for s in np.linspace(0, 1, 21):
                x, y = p[0]+(q[0]-p[0])*s, p[1]+(q[1]-p[1])*s; g = K.px(x, y, K.gz(x+n[0]*.6, y+n[1]*.6)); h = K.px(x, y, b['z']+b['h'])
                if g and h and -40 < g[0] < W+40: T.append((g[0], g[1], h[1], s, x+n[0]*.2, y+n[1]*.2))
            if len(T) < 3: continue
            T.sort(); e0, e1, m = T[0], T[-1], T[len(T)//2]
            if e1[0]-e0[0] < 20 or all(hid((t[4], t[5]), b['i']) for t in (T[len(T)//4], m, T[3*len(T)//4])): continue
            walls.append((e0[0], f"  E{round(e0[0]) if e0[3] in (0, 1) else ''},{round(e1[0]) if e1[3] in (0, 1) else ''}/{round(math.degrees(math.atan2(*n)) % 360)} L{m[0]:.0f},{m[1]:.0f} H{m[0]:.0f},{m[2]:.0f} стена {L:.1f} м в {math.dist((m[4], m[5]), K.C):.0f} м"))
        if not walls: continue
        walls.sort(); O.append((walls[0][0], f"@{b['i']} №{b['n']} {b['t']}", walls, b))
    for _, t, w, b in sorted(O, key=lambda o: o[0]):
        print(t); [print(q[1]) for q in w]
        if every:
            for o in c.FJ.get(b['i'], {}).get('o', []):
                A = math.radians(o['a']); u = (math.cos(A), -math.sin(A)); q = [K.px(o['X']+s*u[0]*o['w']/2, o['Y']+s*u[1]*o['w']/2, b['z']+z) for s, z in ((-1, o['y']+o['h']), (1, o['y']))]
                if all(q) and (o['X']-K.C[0])*math.sin(A)+(o['Y']-K.C[1])*math.cos(A) < 0 and -20 < q[0][0] < W+20: x = sorted((q[0][0], q[1][0])); print(f"    {o['k']} {x[0]:.0f},{q[0][1]:.0f},{x[1]:.0f},{q[1][1]:.0f}  {o['w']}x{o['h']} низ {o['y']} [{o['v']}]")


if __name__ == '__main__': main(sys.argv[1:])
