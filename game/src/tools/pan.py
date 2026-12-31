"""Привязка точки панорамы по ВСЕМУ кругу сразу: у всех кадров точки одно место, высота и завал, азимуты кадров в виджете точные. Надёжнее, чем каждый кадр отдельно (bun.py).
  from pan import *
  S1 = sat(46.2845, 60.77015)                      # снимок z=21 из виджета: S1(px,py) -> x,y в метрах
  p1 = Pan(46.284700, 60.770150).fit([(130, px, py, X, Y, Z|None), ...])     # кадр, пиксель, точка мира (углы домов со спутника или из готовых домов), Z над морем или None
  p1.wall((A, B), 210, ('окно', x0,y0,x1,y1), ('карниз', x, y))              # A, B углы стены слева направо с улицы: u от A, высота над морем
  p1.gnd(300, px, py[, z])                         # точка на земле (по рельефу) -> x, y, z;  p1.at(210, px, py, X, Y) -> высота на вертикали над X, Y
  tri((p1, 210, px, py), (p2, 125, px, py), ...)   # точка по лучам с разных мест
  p1.save()                                        # решённое место в game/data/kamery.json: дальше ./u krug "46.284700,60.770150" сам встаёт точно туда; load(lon, lat) берёт обратно
  Кадр с приближением: пиксель перевести в обычный: 768+(x-768)/1.636**n (n щелчков «+»)."""
import os, sys, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kamera import rays, F
from scipy.optimize import least_squares
_R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); LON, LAT, KX, KY = 46.3034, 60.7603, 54514.63, 111425.064; _Z = None


def rel(x, y):
    global _Z
    if _Z is None: _Z = np.load(_R+'/work/g/w/relief.npy', mmap_mode='r')
    a, b = x+3584, y+3072; i, j = int(a), int(b); u, v = a-i, b-j; return float((_Z[j, i]*(1-u)+_Z[j, i+1]*u)*(1-v)+(_Z[j+1, i]*(1-u)+_Z[j+1, i+1]*u)*v)


def xy(lon, lat): return np.array([(lon-LON)*KX, (lat-LAT)*KY])
def ll(x, y): return f'{x/KX+LON:.6f},{y/KY+LAT:.6f}'
def sat(lon, lat, m=.03656): c = xy(lon, lat); return lambda *p: np.array([(c[0]+(x-768)*m, c[1]-(y-384)*m) for x, y in zip(p[::2], p[1::2])]).round(2).squeeze()


class Pan:
    def __init__(s, lon, lat, h=2.5, pitch=3.): c = xy(lon, lat) if abs(lon-LON) < .2 else np.array([lon, lat]); s.c, s.p, s.ll = c, pitch, (lon, lat); s.q = np.array([*c, rel(*c)+h, 0., 0., 0.])           # x, y, высота над морем, поправка азимута, завал к востоку и к северу (градусы)
    def ray(s, v, px, py, q=None):
        q = s.q if q is None else q; az, p = v if isinstance(v, tuple) else (v, s.p); d = rays(px, py, az+q[3], p); a, b = math.radians(q[4]), math.radians(q[5]); return np.stack([d[..., 0]+a*d[..., 2], d[..., 1]+b*d[..., 2], d[..., 2]-a*d[..., 0]-b*d[..., 1]], -1)
    def fit(s, P, tie=(3., 3., .3, .6, .7, .7), show=True):
        q0 = s.q.copy(); T = np.array(tie)
        def r(q):
            R = list((q-q0)/T)
            for v, px, py, X, Y, Z, *_ in P:
                d = s.ray(v, px, py, q); w = np.array([X-q[0], Y-q[1]]); L = np.hypot(*w); h = np.hypot(d[0], d[1]); c = (d[0]*w[1]-d[1]*w[0])/h/L; R.append((c if d[0]*w[0]+d[1]*w[1] > 0 else 1.)*F/4)
                if Z is not None: R.append((math.atan2(d[2], h)-math.atan2(Z-q[2], L))*F/4)
            return np.array(R)
        best = min((least_squares(r, q0+[dx, dy, 0, 0, 0, 0], loss='soft_l1') for dx in (-2, 0, 2) for dy in (-2, 0, 2)), key=lambda o: o.cost); s.q = best.x; e = r(s.q)[6:]*4; i = 0
        if show:
            print('место', s.q[:3].round(2), ll(*s.q[:2]), 'сдвиг', (s.q[:2]-q0[:2]).round(2), 'глаз над землёй', round(s.q[2]-rel(*s.q[:2]), 2), 'азимут, завал', s.q[3:].round(2))
            for v, px, py, X, Y, Z, *n in P: k = 1+(Z is not None); print('  ', n[0] if n else (v, px, py), 'ост px', e[i:i+k].round(0)); i += k
        return s
    def save(s):
        f = _R+'/game/data/kamery.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J['%.6f,%.6f' % s.ll] = [round(float(v), 3) for v in s.q]; open(f, 'w').write('{\n'+',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in sorted(J.items()))+'\n}\n'); return s
    def at(s, v, px, py, X, Y): d = s.ray(v, px, py); L = np.hypot(X-s.q[0], Y-s.q[1]); return round(float(s.q[2]+d[2]/np.hypot(d[0], d[1])*L), 2)
    def on(s, W, v, px, py):
        A, B = (np.asarray(p, float) for p in W); t = (B-A)/np.hypot(*(B-A)); d = s.ray(v, px, py); k, u = np.linalg.solve([[d[0], -t[0]], [d[1], -t[1]]], A-s.q[:2]); return float(u), float(s.q[2]+d[2]*k), float(k*np.hypot(d[0], d[1]))
    def wall(s, W, v, *B, Z=0.):
        for n, *b in B:
            if len(b) == 2: u, h, L = s.on(W, v, *b); print(f'  {n}: u {u:.2f} h {h-Z:.2f}  ({L:.0f} м)')
            else: q = [s.on(W, v, x, y) for x, y in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3]))]; print(f'  {n}: u {(q[0][0]+q[3][0])/2:.2f}..{(q[1][0]+q[2][0])/2:.2f}  h {(q[2][1]+q[3][1])/2-Z:.2f}..{(q[0][1]+q[1][1])/2-Z:.2f}')
    def gnd(s, v, px, py, z=None):
        d = s.ray(v, px, py); L = 5.
        for _ in range(40): X = s.q[:2]+d[:2]/np.hypot(*d[:2])*L; g = rel(*X) if z is None else z; L = .5*L+.5*min(max((g-s.q[2])/d[2]*np.hypot(*d[:2]), .5), 300) if d[2] < -.002 else 300
        return np.array([*X, g]).round(2)


def load(lon, lat, pitch=3.):
    p = Pan(lon, lat, pitch=pitch); p.q = np.array(json.load(open(_R+'/game/data/kamery.json'))['%.6f,%.6f' % (lon, lat)]); return p


def tri(*O):
    M, b, D = np.zeros((3, 3)), np.zeros(3), []
    for p, v, px, py in O: d = p.ray(v, px, py); d = d/np.linalg.norm(d); P = np.eye(3)-np.outer(d, d); M += P; b += P@p.q[:3]; D.append((d, p.q[:3]))
    X = np.linalg.solve(M, b); print('точка', X.round(2), 'ошибка', max(np.linalg.norm(np.cross(X-p, d)) for d, p in D).round(2)); return X
