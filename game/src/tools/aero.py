"""Дома на воздушной панораме: aero.py lon,lat,азимут,наклон [мин.площадь]   азимут и наклон как в адресе Яндекса. Печатает: y x номер адрес площадь.
Поправки снимков в data/air.json: hc высота камеры, da к азимуту, dp к наклону. Новый снимок откалибровать: aero.py ТОЧКА "x,y@X,Y[,h]" ... (пиксель снимка 2000 x 705 и угол дома в метрах, h высота над землёй), минимум 4 угла"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, math, numpy as np
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src']
import bldg as BG
D = _ROOT+'/work/g/w/'; AIR = _ROOT+'/game/data/air.json'; J = json.load(open(AIR, encoding='utf8')) if _os.path.exists(AIR) else {}
N = BG.net(D); Z = np.load(D+'relief.npy', mmap_mode='r'); gz = lambda x, y: float(Z[int(round(y))+3072, int(round(x))+3584])
lon, lat, az, pt = map(float, sys.argv[1].split(',')); C = np.array([(lon-46.3034)*54514.63, (lat-60.7603)*111425.064]); key = f'{lon:.6f},{lat:.6f}'


def proj(p, hc, da, dp):
    A, P = math.radians(az+da), math.radians(pt+dp); F = np.array([math.sin(A)*math.cos(P), math.cos(A)*math.cos(P), math.sin(P)]); R = np.array([math.cos(A), -math.sin(A), 0]); U = np.cross(R, F); f = 1000/math.tan(math.radians(58.6)); v = np.array([p[0]-C[0], p[1]-C[1], p[2]-gz(*C)-hc]); w = v@F
    return (1000+f*(v@R)/w, 352.5-f*(v@U)/w) if w > 1 else (-9e3, -9e3)


if any('@' in a for a in sys.argv[2:]):
    from scipy.optimize import least_squares
    K = [([float(q) for q in a.split('@')[0].split(',')], [float(q) for q in a.split('@')[1].split(',')]) for a in sys.argv[2:] if '@' in a]; res = lambda q: np.array([v for (u, w), p in K for v in np.subtract(proj((p[0], p[1], gz(p[0], p[1])+(p[2] if len(p) > 2 else 0)), *q), (u, w))]); s = least_squares(res, [120, 0, 0]); e = float(np.sqrt((s.fun**2).mean())); print('hc da dp', np.round(s.x, 2), 'ошибка px', round(e, 1), np.round(s.fun)); J[key] = dict(hc=round(s.x[0], 2), da=round(s.x[1], 2), dp=round(s.x[2], 2), err=round(e, 1)); json.dump(J, open(AIR, 'w', encoding='utf8'), indent=0)
q = J.get(key) or dict(hc=125, da=0, dp=0); print('поправки', q if key in J else 'НЕТ, снимок не откалиброван'); print(f"для fas: точка {key},{(az+q['da']) % 360:.2f},{pt+q['dp']:.2f} hc={q['hc']}"); amin = next((float(a) for a in sys.argv[2:] if '@' not in a), 90); L = []
for b in N['B']:
    c = b['g'].centroid; u, v = proj((c.x, c.y, gz(c.x, c.y)), q['hc'], q['da'], q['dp'])
    if 0 < u < 2000 and 0 < v < 705 and b['g'].area > amin and math.hypot(c.x-C[0], c.y-C[1]) < 420: L.append((round(v), round(u), b['id'], b['t'].get('addr:street', '-'), b['t'].get('addr:housenumber', ''), round(b['g'].area)))
for r in sorted(L): print(*r)
