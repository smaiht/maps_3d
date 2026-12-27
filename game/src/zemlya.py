"""Поправка рельефа по панорамам. Спутниковая съёмка высот завышает землю в рядах домов до метра: дома стоят плотно, голой земли между ними не видно.
Обмер (tools/fas.py) по нижней кромке стены видит настоящую землю у дома и пишет в data/zemlya.json, на сколько исходный рельеф там выше. relief.py опускает по этим точкам дворы, дороги не трогает."""
import json, os
import numpy as np
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'zemlya.json'); U = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../work/g/w/zemlya.npy'); S = 24.; L = .4; R = 60.      # ширина и осторожность подобраны проверкой: каждый дом предсказан по соседям, ошибка земли падает с 0,65 до 0,50 м


def points():
    """Дом -> x, y, на сколько рельеф выше настоящей земли."""
    d = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
    P = np.array([[v['x'], v['y'], np.clip(v['dz'], -.8, .8)] for v in d.values() if np.ptp(list(v['v'].values()) or [0]) < .5], float).reshape(-1, 3)      # замеры одного дома с двух точек спорят: не верим
    ok = [not (m := (np.hypot(*(P[:, :2]-p[:2]).T) < 40) & (np.arange(len(P)) != k)).any() or abs(np.median(P[m, 2])-p[2]) < .8 for k, p in enumerate(P)]; return P[np.array(ok, bool)] if len(P) else P      # спорит с соседями: тоже


def wrong(more=()):
    """Места, где панорама нашла землю ниже съёмки больше чем на 0,8 м."""
    d = json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
    return [(v['x'], v['y']) for v in d.values() if v['dz'] > .8]+list(more)


def used():
    """Точки, по которым построен нынешний relief.npy."""
    return np.load(U) if os.path.exists(U) else np.zeros((0, 3))


def field(x, y, P=None):
    """Поправка в точках: соседние дома усредняются, дальше 60 м сходит на нет."""
    P = used() if P is None else P; x, y = np.asarray(x, float), np.asarray(y, float); a, b = np.zeros(x.shape), np.full(x.shape, L)
    for px, py, dz in P:
        d2 = (x-px)**2+(y-py)**2; w = np.where(d2 < R*R, np.exp(-d2/(2*S*S))-np.exp(-R*R/(2*S*S)), 0.); a += w*dz; b += w
    return a/b


def apply(Z, x0, y0, near):
    """near(x, y) -> высота ближайшей дороги и расстояние до её края. Двор у дороги не проваливается ниже её кромки и не встаёт над ней стеной."""
    P = points(); np.save(U, P)
    if not len(P): return 0
    m = np.zeros(Z.shape, bool)
    for px, py, _ in P: j, i = int(px-x0), int(py-y0); m[max(0, i-61):i+62, max(0, j-61):j+62] = True
    iy, ix = np.nonzero(m); x, y = ix+x0, iy+y0; c = np.zeros(len(ix))
    for a in range(0, len(ix), 200000): c[a:a+200000] = field(x[a:a+200000], y[a:a+200000], P)
    hr, e = near(x, y); z = Z[iy, ix].astype(float); k = np.clip((e-.2)/1.2, 0, 1); q = z-c*k; r = e < 40
    q = np.where(r, np.clip(q, np.minimum(z, hr-.05-.10*np.maximum(e, 0)), np.maximum(z, hr+.15+.25*np.maximum(e, 0))), q); Z[iy, ix] = np.where(e <= 0, z, q); return len(P)
