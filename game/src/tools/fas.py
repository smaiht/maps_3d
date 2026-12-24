"""Обмер по панораме: что отмечено на экране, переводится в метры на стене и на земле.
  fas.py game/data/obmer/УЛИЦА.txt [?]     основной способ: файл улицы, строки те же, см. функцию book. Можно пересчитать заново в любой момент
  fas.py "lon,lat,азимут,наклон[,угол=117.2]" ЭЛЕМЕНТ ...          размер картинки 2000 x 705 (панель панорамы), пиксели x вправо, y вниз
Дом:   @ID                 дальше речь об этом доме (номер OSM)
       E60,1450            левый и правый край фасада на экране: поправка положения (по желанию); E,500 или E60, если виден один край; E,500/315 стена, глядящая на азимут 315
       t#ffffff=МАКСИ^.3:x0,y0,x1,y1   надпись в этих пределах, пробел пишется _
       X12:165,545;917,535   новый контур: фасад по земле слева направо и глубина 12 м. Если карта врёт. X26:m225.2,-91;233,-98.8 то же в метрах, если низ стены закрыт (угол надёжнее искать лучами с двух точек). Нет дома на карте: @-1, @-2...
       C1865               разрезать контур поперёк стены на этом x, дальше части зовутся ID/1, ID/2 (с запада на восток)
       H900,75             пиксель карниза -> высота стены
       w255,370,345,475    проём x0,y0,x1,y1; +440+575 повторить с центром на этих x. Виды: w окно, W витрина, a окно с аркой, n узкое, e пустой проём стройки, d дверь, D двойная дверь, G ворота, R перила балкона (^вынос), M домик на крыше,
                           A аттик дугой, V аттик треугольником (b для прямого), I шпиль или флагшток (^отступ от стены), U барабан с куполом (^отступ внутрь), P крыльцо: рамка от верха площадки до земли, ^вынос площадки, ступени сами
       d#5b3a28:x0,y0,...  цвет; b#ffffff^.2:x0,y0,x1,y1  накладка (вывеска, пилястра, пояс, козырёк), ^вынос в метрах
Земля: Tbirch,14:240,550   ствол у земли, высота; + так же. Виды: linden birch spruce shrub poplar pine willow rowan
       Ziron#222222,1.1:500,490;700,490    забор по точкам у земли: iron prof boards picket mesh wall
       Sasphalt:x,y;x,y;x,y   покрытие площадки многоугольником: asphalt gravel dirt concrete paving
       Obeton:285,622      столб у земли: beton или wood
       Qasphalt,9          полоса покрытия шириной 9 м по оси ближайшей улицы
       K                   в пределах видимости стереть условные деревья, заборы, сараи и поленницы (до 35 м, K50 до 50 м); K:x,y;x,y;x,y то же внутри многоугольника, для вида с воздуха
Повторный запуск с той же точки заменяет прежние записи этой точки. hc=2.5 высота камеры, снято=2025-08 дата панорамы для журнала. ? в конце: только показать."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, math, pickle, re, numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src', _ROOT+'/game/src/tools']
import bldg as BG
W_, H_ = 2000., 705.; D = _ROOT+'/work/g/w/'; FA, GR = _ROOT+'/game/data/facades.json', _ROOT+'/game/data/ground.json'
load = lambda f: json.load(open(f, encoding='utf8')) if _os.path.exists(f) else {}
def body_of(g):
    """Тот же контур, по которому дом строит bldg.build."""
    p = Polygon(max(BG.bc.polys(g), key=lambda q: q.area).exterior); p = p.simplify(.12) if p.simplify(.12).is_valid else p; _, _, L, W = BG.bc.mrr(p); return p.minimum_rotated_rectangle if p.area/max(L*W, 1e-6) > .88 else p


CACHE = {}
def main(a=None):
    a = list(a or sys.argv[1:])
    if a[0].endswith('.txt'): return book(a)
    dry = a[-1] == '?'; a = a[:-1] if dry else a; v = [float(q) for q in a[0].split(',')]; lon, lat, az, pt = v[:4]; span = v[4] if len(v) > 4 else 117.2; hc = 2.5
    shot = ''
    for q in list(a):
        if q.startswith('hc='): hc = float(q[3:]); a.remove(q)
        elif q.startswith('снято='): shot = q[6:]; a.remove(q)
    if not CACHE: CACHE.update(N=BG.net(D), Z=np.load(D+'relief.npy', mmap_mode='r'))
    N, Z = CACHE['N'], CACHE['Z']; gz = lambda x, y: float(Z[int(round(y))+3072, int(round(x))+3584]); B = {b['id']: b for b in N['B']}
    C = np.array([(lon-46.3034)*54514.63, (lat-60.7603)*111425.064]); Cz = gz(*C)+hc; f = W_/2/math.tan(math.radians(span/2)); A, P = math.radians(az), math.radians(pt); F = np.array([math.sin(A)*math.cos(P), math.cos(A)*math.cos(P), math.sin(P)]); R = np.array([math.cos(A), -math.sin(A), 0]); U = np.cross(R, F); key = f'{lon:.6f},{lat:.6f},{az:.0f}'
    ray = lambda x, y: F+R*(x-W_/2)/f+U*(H_/2-y)/f
    def ground(x, y):
        d = ray(x, y); z = gz(*C); q = C
        for _ in range(8):
            if d[2] > -1e-3: raise SystemExit(f'точка {x},{y} выше горизонта, на земле её нет')
            q = C+d[:2]*(z-Cz)/d[2]; z = gz(*q)
        return q
    PF = _ROOT+'/game/data/parts.json'; PJ = load(PF); FJ, GJ = load(FA), load(GR); cur = None; E = None; new = {}; gnew = []; say = []
    def wall(x, y):
        """Ближайшая стена дома, в которую смотрит пиксель. -> стена, сдвиг вдоль неё, высота над полом."""
        d = ray(x, y); best = None; near_ = None
        if E is not None and E[3] and E[3][0]-3 <= x <= E[3][1]+3 and float(d[:2]@E[2].n) < -1e-6:          # между краями фасада это точно он
            w = E[2]; s = float((w.o-C)@w.n)/float(d[:2]@w.n); return w, float((C+d[:2]*s-w.o)@w.t), Cz+d[2]*s-b['z']
        for w in walls:
            dn = float(d[:2]@w.n)
            if dn > -1e-6: continue
            s = float((w.o-C)@w.n)/dn; u = float((C+d[:2]*s-w.o)@w.t); out = max(0, -u, u-w.L)
            if s > 0 and (near_ is None or out < near_[0]): near_ = (out, w, u, Cz+d[2]*s-b['z'])
            if s > 0 and out < (12 if E is not None and w is E[2] else 2.5) and (best is None or out*40+s < best[0]): best = (out*40+s, w, u, Cz+d[2]*s-b['z'])
        if best is None:
            if near_ is None: raise SystemExit(f'дом {cur} не смотрит на камеру, пиксель {x},{y}')
            t_ = f'  ВНИМАНИЕ {cur}: пиксель {x:.0f},{y:.0f} мимо стены на {near_[0]:.1f} м, нужен край фасада E'; t_ in say or say.append(t_); best = near_
        return best[1:]
    def along(w, x, y): d = ray(x, y); s = float((w.o-C)@w.n)/min(float(d[:2]@w.n), -1e-3); return float((C+d[:2]*s-w.o)@w.t)
    def fix(w, u): return u if E is None else (u-E[0])/(E[1]-E[0])*w.L if E[2] is w else u
    for it in a[1:]:
        if it[0] == '@':
            cur = it[1:]; i_, _, k_ = cur.partition('/'); b = B.get(int(i_)); new.setdefault(cur, dict(o=[])); E = None; walls = []
            if b is None: continue                                                          # дома нет на карте: дальше должен идти X
            g = body_of(BG.split(b['g'], PJ[i_])[int(k_)-1] if k_ else b['g']); walls = BG.walls_of(Polygon(BG.bc.ccw(BG.bc.ring(g.exterior.coords)))); E = None; new.setdefault(cur, dict(o=[])); continue
        if it[0] == 'X':                                                                    # новый контур: линия фасада по земле и глубина
            q, pp = it[1:].split(':'); p0, p1 = (np.array([float(q) for q in s_.lstrip('m').split(',')]) if pp[0] == 'm' else ground(*map(float, s_.split(','))) for s_ in pp.split(';')); t_ = (p1-p0)/np.hypot(*(p1-p0)); n_ = np.array([t_[1], -t_[0]])*float(q); P4 = [[round(float(c), 2) for c in s_] for s_ in (p0, p1, p1-n_, p0-n_)]; OF = _ROOT+'/game/data/outlines.json'; OJ = load(OF); OJ[cur] = dict(p=P4, v=key); h_ = [gz(*s_) for s_ in P4]; b = B.get(int(cur)) or dict(id=int(cur), t={'building': 'yes'}, z=min(h_)+min(.62*(max(h_)-min(h_)), 1.9)+.3, lo=min(h_)); b['g'] = Polygon(P4)
            if int(cur) not in B: N['B'].append(b)
            g = body_of(b['g']); walls = BG.walls_of(Polygon(BG.bc.ccw(BG.bc.ring(g.exterior.coords)))); say.append(f'  {cur} новый контур {np.hypot(*(p1-p0)):.1f} x {float(q):.1f} м, до фасада {np.hypot(*((p0+p1)/2-C)):.1f} м'); dry or json.dump(OJ, open(OF, 'w', encoding='utf8'), indent=0); continue
        if it[0] == 'C':                                                                    # разрез контура поперёк стены в этом месте
            w, u, _ = wall(float(it[1:]), 300); q = w.o+w.t*u; PJ.setdefault(cur, []).append([[round(float(c), 2) for c in q], [round(float(c), 2) for c in q-w.n*10]]); say.append(f'  {cur} разрез на {u:.1f} м стены, части: '+', '.join(f'{cur}/{k+1} {p.area:.0f} м2' for k, p in enumerate(BG.split(b['g'], PJ[cur])))); dry or json.dump(PJ, open(PF, 'w', encoding='utf8'), indent=0); continue
        if it[:2] == 'K:': gnew.append(dict(k='clear', p=[[round(float(c), 1) for c in ground(*map(float, q.split(',')))] for q in it[2:].split(';')])); continue
        if it[0] == 'K': cap = float(it[1:] or 35); gnew.append(dict(k='clear', p=[[round(float(q), 1) for q in p] for p in sector(C, az, span, cap, N)])); continue
        m = re.match(r'^([A-Za-z]+)(#[0-9a-fA-F]{6})?(?:=([^:^]+))?(?:\^([\d.]+))?(?:,([\d.]+))?:?(.*)$', it); k, col, txt, dep, hh, rest = m.groups()
        if hh and k[0] not in 'TZSQO' or k in ('E', 'H') or not col and not dep and not txt and k[0] not in 'TZSQO': rest = it[len(k):].lstrip(':')
        if k == 'E':
            rest, _, side = rest.partition('/'); walls_ = walls; walls = [q for q in walls if not side or abs((math.degrees(math.atan2(q.n[0], q.n[1]))-float(side)+180) % 360-180) < 40]; x0, x1 = (float(q) if q else None for q in rest.split(',')); one = x0 is None or x1 is None; w = max(walls, key=lambda q: q.L) if side else wall(x1-60 if x0 is None else x0+60 if x1 is None else (x0+x1)/2, 300)[0]; walls = walls_; d0, d1 = ray(x1 if x0 is None else x0, 300), ray(x0 if x1 is None else x1, 300); uu = [float((C+d[:2]*(float((w.o-C)@w.n)/float(d[:2]@w.n))-w.o)@w.t) for d in (d0, d1)]; uu = [uu[1]-w.L, uu[1]] if x0 is None else [uu[0], uu[0]+w.L] if x1 is None else uu; E = (*uu, w, None if one else (x0, x1)); say.append(f'  {cur} край фасада: по контуру 0..{w.L:.1f}, на экране {uu[0]:.1f}..{uu[1]:.1f}'); continue
        if k == 'H': w, u, z = wall(*map(float, rest.split(','))); new[cur]['H'] = round(z, 2); say.append(f'  {cur} карниз {z:.2f} м'); continue
        if k[0] == 'Q':                                                                     # полоса покрытия по оси ближайшей улицы
            W = [w for w in N['W'] if w['drive']]; j = min(range(len(W)), key=lambda j: LineString(N['X'][W[j]['i']]).distance(Point(*C))); g = LineString(N['X'][W[j]['i']]).buffer(float(hh)/2, cap_style=2).simplify(.1); gnew.append(dict(k='area', t=k[1:], p=[[round(float(c), 1) for c in q] for q in g.exterior.coords])); say.append(f"  полоса {k[1:]} {hh} м: {W[j]['name']} {g.area:.0f} м2"); continue
        if k[0] == 'O': X = ground(*map(float, rest.split(','))); gnew.append(dict(k='pole', t=k[1:] or 'beton', p=[round(float(c), 1) for c in X])); say.append(f'  столб {X[0]:.0f},{X[1]:.0f}'); continue
        if k[0] in 'TZS':
            if k[0] == 'T':
                p0, *more = rest.split('+'); x, y = map(float, p0.split(',')); pts = [(x, y)]+[tuple(map(float, q.split(','))) if ',' in q else (float(q), y) for q in more]
                for q in pts: X = ground(*q); gnew.append(dict(k='tree', t=k[1:], h=float(hh or 10), p=[round(float(c), 1) for c in X])); say.append(f'  дерево {k[1:]} {X[0]:.0f},{X[1]:.0f} в {np.hypot(*(X-C)):.0f} м')
            elif k[0] == 'S': X = [ground(*map(float, q.split(','))) for q in rest.split(';')]; gnew.append(dict(k='area', t=k[1:], p=[[round(float(c), 1) for c in q] for q in X])); say.append(f'  площадка {k[1:]} {Polygon(X).area:.0f} м2')
            else: X = [ground(*map(float, q.split(','))) for q in rest.split(';')]; gnew.append(dict(k='fence', t=k[1:], c=col or '#555555', h=float(hh or 1.2), p=[[round(float(c), 1) for c in q] for q in X])); say.append(f'  забор {k[1:]} длина {sum(np.hypot(*(X[i+1]-X[i])) for i in range(len(X)-1)):.1f} м')
            continue
        p0, *more = rest.split('+'); x0, y0, x1, y1 = map(float, p0.split(',')); xs = [(x0+x1)/2]+[float(q) for q in more]; w0 = None
        for j, xc in enumerate(xs):
            if j == 0: w = wall(xc, (y0+y1)/2)[0]; ua, ub = fix(w, along(w, x0, (y0+y1)/2)), fix(w, along(w, x1, (y0+y1)/2)); ww = abs(ub-ua); uc = (ua+ub)/2; zt, zb = wall((x0+x1)/2, y0)[2], wall((x0+x1)/2, y1)[2]
            else: w, uc, _ = wall(xc, (y0+y1)/2); uc = fix(w, uc)
            uc = float(np.clip(uc, min(ww/2, w.L/2), max(w.L-ww/2, w.L/2))); q = w.o+w.t*uc; o = dict(k=k, X=round(float(q[0]), 2), Y=round(float(q[1]), 2), a=round(math.degrees(math.atan2(w.n[0], w.n[1])) % 360), y=round(zb, 2), w=round(ww, 2), h=round(zt-zb, 2), v=key)
            if col: o['c'] = col
            if dep: o['d'] = float(dep)
            if txt: o['s'] = txt.replace('_', ' ')
            new[cur]['o'].append(o)
        say.append(f'  {cur} {k} x{len(xs)}: {ww:.2f} x {zt-zb:.2f} м, низ {zb:.2f}, вдоль стены {uc:.1f} из {w.L:.1f}')
    for i, q in new.items(): e = FJ.setdefault(i, dict(o=[])); e['o'] = [o for o in e['o'] if o.get('v') != key]+q['o']; e.update({k: q[k] for k in q if k != 'o'})
    if gnew: GJ[key] = gnew
    print(f'точка {C[0]:.0f},{C[1]:.0f}'); print('\n'.join(say))
    if not dry: import views; views.log(lon, lat, az, pt, shot, new); json.dump(FJ, open(FA, 'w', encoding='utf8'), ensure_ascii=False, indent=0); json.dump(GJ, open(GR, 'w', encoding='utf8'), ensure_ascii=False, indent=0) if gnew else None


def book(a):
    """Файл улицы: 'точка lon,lat,аз,накл снято=...' начинает вид, дальше строками его элементы, 'дом ID|...' как в sv.py, // заметка."""
    V, SV_ = [], []
    for l in open(a[0], encoding='utf8'):
        l = l.split('//')[0].strip()
        if not l: continue
        if l.startswith('точка '): V.append(l.split()[1:])
        elif l.startswith('дом '): SV_.append('id:'+l[4:].strip())
        else: V[-1] += l.split()
    for v in V: main(v+a[1:])
    if SV_ and a[-1] != '?': import subprocess; subprocess.run([sys.executable, _ROOT+'/game/src/tools/sv.py', *SV_], check=True)


def sector(C, az, span, cap, N):
    """Видимая земля: веер лучей от камеры до первого дома."""
    G = [b['g'] for b in N['B']]; T = shapely.STRtree(G); out = [C]
    for d in np.linspace(-span/2, span/2, 25):
        t = math.radians(az+d); e = C+np.array([math.sin(t), math.cos(t)])*cap; l = LineString([C, e]); j = T.query(l, predicate='intersects'); r = min([l.intersection(G[k]).distance(Point(*C)) for k in j], default=cap); out.append(C+np.array([math.sin(t), math.cos(t)])*r)
    return out


if __name__ == '__main__': main()
