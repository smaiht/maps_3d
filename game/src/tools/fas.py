"""Обмер по панораме: что отмечено на экране, переводится в метры на стене и на земле.
  fas.py game/data/obmer/УЛИЦА.txt [?]     основной способ: файл улицы, строки те же, см. функцию book. Можно пересчитать заново в любой момент
  fas.py "lon,lat,азимут,наклон[,угол=117.2]" ЭЛЕМЕНТ ...          размер картинки 2000 x 705 (панель панорамы), пиксели x вправо, y вниз
Дом:   @ID                 дальше речь об этом доме (номер OSM)
       E60,1450            левый и правый край фасада на экране: поправка положения (по желанию); E,500 или E60, если виден один край; E,500/315 стена, глядящая на азимут 315 (315! точно этот, до 5 градусов: для скошенных углов; 315~ когда таких стен несколько, как у дома углом: берётся та, чьи края ближе к отмеченным)
       t#ffffff=МАКСИ^.3:x0,y0,x1,y1   надпись в этих пределах, пробел пишется _
       X12:165,545;917,535   новый контур: фасад по земле слева направо и глубина 12 м. Если карта врёт. X26:m225.2,-91;233,-98.8 то же в метрах, если низ стены закрыт (угол надёжнее искать лучами с двух точек). Нет дома на карте: @-1, @-2...
       L1000,552           низ стены у земли: наклон вида для этого дома подгоняется так, чтобы пиксель попал на землю. Писать после E, до H и окон: камеры завалены до 5 градусов, без L высоты врут до метра
       L890,88=14.6        то же по известной высоте над полом (карниз, измеренный с другой точки), если низа не видно
       w:/301,.4,.9,.8,1.4 то же без пикселей, для бока, видного вскользь: стена на азимут 301, доля вдоль стены слева направо (если смотреть на неё), ширина, низ над полом, высота в метрах; у M низ считается от карниза; /321~,... та стена, что задана последним E
       W^1.1:...  bb^1.1:... e^1.2:...   балкон: остеклённый короб на выносе, ограждение под ним на том же выносе (пиксели по передней плоскости, у надписи t с выносом больше 0,3 тоже); e с глубиной это открытая лоджия
       C1865               разрезать контур поперёк стены на этом x, дальше части зовутся ID/1, ID/2 (с запада на восток)
       H900,75             пиксель карниза -> высота стены; H=9.9 сразу в метрах, если стены с улицы не видно
       Hs900,75            то же по краю крыши над этой стеной (свес ниже стены и ближе к камере, поправка по ov и pitch из строки 'дом'); Hk1172,30 по вершине щипца. Под свесом с широким карнизом H легко занизить на метр
       w255,370,345,475    проём x0,y0,x1,y1; +440+575 повторить с центром на этих x. Виды: w окно, W витрина, a окно с аркой, n узкое, e пустой проём стройки, d дверь, D двойная дверь, G ворота, R перила балкона (^вынос), M домик на крыше, мезонин (M#цвет=3^8: три окна, глубина 8 м; M=3-: стоит за свесом, карниз под ним не прерван),
                           A аттик дугой, V аттик треугольником (b для прямого), I шпиль или флагшток (^отступ от стены), U барабан с куполом (^отступ внутрь; U#барабан=7c2434 цвет купола), s отлив, скатный козырёк под фронтоном: рамка от стены до нижнего края, ^вынос; s#цвет=о^1: козырёк или маркиза четвертью купола; P крыльцо: рамка от верха площадки до земли, ^вынос площадки, ступени сами; P#цвет=п^1.8:... площадка за сплошным парапетом, ступени с обоих концов, рамка по передней плоскости
                           M=3a: окна домика с аркой. В строке 'дом': rust=c8a850 цвет швов руста на низе (нужны w1,h1), karn=1 щит и полка над окнами верхнего этажа (karn=2 полка на кронштейнах над арками), av=.16 обводка арок, kb=3.4 высота пояса между этажами, chk=2c4f9e/eef0f0/6f7f96 крыша ромбами этих цветов, mg=.42 крутизна домиков на крыше
       d#5b3a28:x0,y0,...  цвет; b#ffffff^.2:x0,y0,x1,y1  накладка (вывеска, пилястра, пояс, козырёк), ^вынос в метрах
Земля: Tbirch,14:240,550   ствол у земли, высота; + так же. Виды: linden birch spruce shrub poplar pine willow rowan weed (бурьян, куртина травы 2 м в ширину)
       Ziron#222222,1.1:500,490;700,490    забор по точкам у земли: iron prof boards picket mesh wall pillar (белые каменные столбы с решёткой, цвет столба) post (столбы из красного кирпича, между ними профлист этого цвета; posty из жёлтого, postw белые) beton (заводской: бетонные плиты этого цвета на кирпичном цоколе, красные столбы через 7,8 м)
       Sasphalt:x,y;x,y;x,y   покрытие площадки многоугольником: asphalt gravel dirt concrete paving grass (трава поверх условного тротуара; записывать раньше дорожек)
       Obeton:285,622      столб у земли: beton или wood
       Qasphalt,9          полоса покрытия шириной 9 м по оси ближайшей улицы
       Bshed#7a7a78,2.2:x,y;x,y;x,y   постройка во дворе по трём углам подряд, цвет крыши, высота; + ещё такая же. Виды: shed (двускатная железная) slate (шифер) flat (плоская)
                           box (контейнер, гараж, киоск: стены цвета крыши) wood (поленница) bed (грядки) glass (теплица) stop (автобусная остановка: первые две точки вдоль задней стенки, цвет крыши)
       K                   в пределах видимости стереть условные деревья, заборы, сараи и поленницы (до 35 м, K50 до 50 м); K:x,y;x,y;x,y то же внутри многоугольника, для вида с воздуха; K!:x,y;... внутри не действуют и записи всех прежних точек (деревья, заборы, столбы, сараи): место обмерено заново точнее
Сверху: 'точка сверху:lon,lat,20,dx,dy' это снимок Яндекса l=sat, z=20, панель свёрнута, картинка 2000 x 991, dx,dy сдвиг снимка от карты в метрах. Работают T Z S O K: X и
          С кадр=1536x768 (виджет без панели поиска) dx = 210 точек снимка: 15.355 при z=20 и 7.678 при z=21.
       Y.45:x,y;x,y;x,y    новый контур дома любой формы, обведён по краю крыши, стена на 0,45 м внутри (свес); Y: без отступа; Y!.5: не выпрямлять в прямоугольник (скруглённый угол);  @ID N  дома больше нет, на карте остался;  @ID F.9 пол на 0,9 м выше, чем вышло по рельефу (писать раньше окон);  C:x,y;x,y  разрез по двум точкам.  Высота дерева без числа берётся со спутниковой съёмки высот. Наложить модель на снимок: ./u over
          Масштаб 0 ('точка сверху:lon,lat,0'): вместо пикселей сразу метры модели, как их печатает tools/pan.py. Так записан obmer/tochki.txt
Google: 'точка google:lon,lat,аз,накл,угол' это Просмотр улиц Google, картинка 2000 x 991 (./u google пишет строку сам). Остальное как у обычной точки
Камера   сдвиг=авто в строке 'точка': панорама записана не там, где стояла машина (обычно до 3 м); место находится само по краям фасадов E, если контуры верны (взяты сверху).
         сдвиг=-2.4,-1.1 то же руками, метры на восток и на север. Кадр vid тоже сдвинется
кадр=1536x768   размер окна браузера, в котором отмечены пиксели, если панорама открыта во весь экран (облачный браузер, ./u vidno); угол в точке писать обязательно. Без него прежний кадр 2000 x 705. Работает и для 'сверху:' (панель поиска не сворачивать: адрес показывает место на x=978 из 1536)
лупа=460,80,2     дальше в этом виде пиксели отмечены на увеличенном куске: левый верхний угол куска в кадре и во сколько раз увеличен. лупа=0 снова весь кадр
Повторный запуск с той же точки заменяет прежние записи этой точки. hc=2.5 высота камеры, снято=2025-08 дата панорамы для журнала. ? в конце: только показать."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, math, pickle, re, numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src', _ROOT+'/game/src/tools']
import bldg as BG, zemlya
SURV = {}                                                                                   # уклон и свес крыш домов: из строк 'дом' этого файла и survey.json
W_, H_ = 2000., 705.; D = _ROOT+'/work/g/w/'; FA, GR = _ROOT+'/game/data/facades.json', _ROOT+'/game/data/ground.json'
load = lambda f: json.load(open(f, encoding='utf8')) if _os.path.exists(f) else {}
def save(o, f):                                                                              # целиком и сразу: сосед, читающий файл в это время, не увидит половину
    q = f'{f}.{_os.getpid()}.tmp'
    with open(q, 'w', encoding='utf8') as h: json.dump(o, h, ensure_ascii=False, indent=0)
    _os.replace(q, f)
def body_of(g, poly=0):
    """Тот же контур, по которому дом строит bldg.build."""
    p = Polygon(max(BG.bc.polys(g), key=lambda q: q.area).exterior); p = p.simplify(.12) if p.simplify(.12).is_valid else p; _, _, L, W = BG.bc.mrr(p); return p.minimum_rotated_rectangle if p.area/max(L*W, 1e-6) > .88 and not poly else p


CACHE = {}; TOP = (-.5, 1.5)                                                                # общий сдвиг детального снимка Яндекса (z=20) от карты: в центре около 0, к северо-западу и юго-востоку 1,5-2 м
def crown(X):
    """Высота дерева по спутниковой съёмке высот: самая высокая точка кроны рядом."""
    if 'g2' not in CACHE: q = np.load(_ROOT+'/work/g/g2.npz'); CACHE['g2'] = (np.where(q['w'] > .02, q['S']-q['Z'], 0).astype('f4'), float(q['x0']), float(q['y0']))
    H, x0, y0 = CACHE['g2']; i, j = int(round((X[1]-y0)/2)), int(round((X[0]-x0)/2)); h = float(H[max(i-1, 0):i+2, max(j-1, 0):j+2].max(initial=0)); return round(min(max(h*1.05, 4), 26), 1) if h > 2.5 else 6.


def camera(P, C, az, f):
    """Где на деле стояла камера: по углам домов P (x, y, пиксель), верным на снимке сверху. Место из адреса держит решение с допуском 3 м, угол 0.3 градуса."""
    q = np.array(C, float)
    for _ in range(12):
        J, r = [], []
        for x, y, px in P: d = np.array([x, y])-q; b = math.degrees(math.atan2(d[0], d[1])); t = az+math.degrees(math.atan((px-W_/2)/f)); r.append(((t-b+180) % 360-180)/.3); J.append(np.degrees([-d[1], d[0]])/(d@d)/.3)
        J += [[1/3, 0], [0, 1/3]]; r += list((C-q)/3); s = np.linalg.lstsq(np.array(J), np.array(r), rcond=None)[0]; q = q+s
        if np.hypot(*s) < 1e-3: break
    return q-C, max(abs(v)*.3 for v in r[:-2])


def key_of(p):
    """Имя вида в facades.json и ground.json по строке точки."""
    v = [float(q) for q in p.split(':')[-1].split(',')]
    if p.startswith('сверху:'): return f'сверху {v[0]:.6f},{v[1]:.6f}'
    return ('google ' if p.startswith('google:') else '')+f'{v[0]:.6f},{v[1]:.6f},{v[2]:.0f}'+(f'/{v[4]:.0f}' if len(v) > 4 and v[4] < 110 else '')


def lens(it, x0, y0, k):
    """Элемент, отмеченный на увеличенном куске кадра, в пиксели всего кадра. Кусок начинается в x0,y0 и увеличен в k раз."""
    X, Y = (lambda x: f'{x0+float(x)/k:.1f}'), (lambda y: f'{y0+float(y)/k:.1f}')
    def pairs(q): v = q.split(','); return ','.join((X if i % 2 == 0 else Y)(c) for i, c in enumerate(v))
    if it[0] in '@NKQ' and ':' not in it or it[:2] == 'H=' or re.fullmatch(r'F-?[\d.]+', it): return it
    if it[0] == 'E': r, _, side = it[1:].partition('/'); return 'E'+','.join(X(q) if q else '' for q in r.split(','))+('/'+side if side else '')
    if it[0] in 'LH' and re.match(r'[LH]-?[\d.]+,', it): r, _, h = it[1:].partition('='); return it[0]+pairs(r)+('='+h if h else '')
    m = re.match(r'^(.*:)(.*)$', it) or re.match(r'^([A-Za-z]+)(.*)$', it); pre, r = m.groups()
    if r[:1] in ('m', '/'): return it
    return pre+'+'.join(';'.join(pairs(p) for p in q.split(';')) for q in r.split('+'))


def main(a=None, collect=False):
    a = list(a or sys.argv[1:])
    if a[0].endswith('.txt'): return book(a)
    global W_, H_; gg = a[0].startswith('google:'); fr = [q for q in a if q.startswith('кадр=')][:1]; a = [q for q in a if not q.startswith('кадр=')]
    def frame(): global W_, H_; W_, H_ = map(float, fr[0][5:].split('x')) if fr else (2000., 991. if gg else 705.)
    frame(); a = [a[0][7:] if gg else a[0], *a[1:]]
    soft = 'мягко' in a; a = [q for q in a if q != 'мягко']; auto = 'сдвиг=авто' in a; note = None
    if auto:
        a.remove('сдвиг=авто'); v = [float(q) for q in a[0].split(',')]; P = main([('google:' if gg else '')+a[0], *fr, *a[1:]], collect=True); frame(); C = np.array([(v[0]-46.3034)*54514.63, (v[1]-60.7603)*111425.064])
        if len(P) > 1: s, e = camera(P, C, v[2], W_/2/math.tan(math.radians((v[4] if len(v) > 4 else 117.2)/2))); a.insert(1, f'сдвиг={s[0]:.2f},{s[1]:.2f}'); note = f'  камера сдвинута на {s[0]:.1f},{s[1]:.1f} м по {len(P)} углам, расхождение до {e:.1f} град'
        else: note = '  сдвиг=авто: нужно два края фасада, видно '+str(len(P))
    dry = a[-1] == '?'; a = a[:-1] if dry else a; top = a[0].startswith('сверху:'); v = [float(q) for q in a[0].split(':')[-1].split(',')]; hc = 2.5
    if top: lon, lat = v[:2]; zm, dx, dy = (v[2:]+[20, *TOP][len(v)-2:])[:3]; az, pt, span = 0, -90, 117.2      # снимок сверху: lon,lat центра, масштаб z, сдвиг снимка от карты в метрах
    else: lon, lat, az, pt = v[:4]; span = v[4] if len(v) > 4 else 117.2
    shot = ''; cam = [0, 0]
    for q in list(a):
        if q.startswith('hc='): hc = float(q[3:]); a.remove(q)
        elif q.startswith('снято='): shot = q[6:]; a.remove(q)
        elif q.startswith('сдвиг='): cam = [float(c) for c in q[6:].split(',')]; a.remove(q)                # камера на деле стоит на столько метров восточнее и севернее
    if 'N' not in CACHE: CACHE.update(N=BG.net(D), Z=np.load(D+'relief.npy', mmap_mode='r'))
    N, Z = CACHE['N'], CACHE['Z']; gz = lambda x, y: float(Z[int(round(y))+3072, int(round(x))+3584]); B = {b['id']: b for b in N['B']}
    C = np.array([(lon-46.3034)*54514.63+cam[0], (lat-60.7603)*111425.064+cam[1]]); Cz = gz(*C)+hc; f = W_/2/math.tan(math.radians(span/2)); A, P = math.radians(az), math.radians(pt); F = np.array([math.sin(A)*math.cos(P), math.cos(A)*math.cos(P), math.sin(P)]); R = np.array([math.cos(A), -math.sin(A), 0]); U = np.cross(R, F); key = key_of(('сверху:' if top else 'google:' if gg else '')+a[0].split(':')[-1])
    ray = lambda x, y: F+R*(x-W_/2)/f+U*(H_/2-y)/f
    def ground(x, y):
        if top and not zm: return np.array([float(x), float(y)])                              # масштаб 0: числа в файле уже метры модели
        if top: s = 54514.63*360/(256*2**zm)*(1 if fr else 1677/W_); return C+np.array([dx+(x-(W_+420)/2 if fr else x-W_/2)*s, dy-(y-(H_/2 if fr else 495.5))*s])      # экран 1677 x 831, картинка 2000 x 991; с кадр= середина снимка не посередине окна: слева панель поиска 420
        d = ray(x, y); z = gz(*C); q = C
        for _ in range(8):
            if d[2] > -1e-3: raise SystemExit(f'точка {x},{y} выше горизонта, на земле её нет')
            q = C+d[:2]*(z-Cz)/d[2]; z = gz(*q)
        return q
    PF = _ROOT+'/game/data/parts.json'; PJ = load(PF); FJ, GJ = load(FA), load(GR); cur = None; E = None; new = {}; gnew = []; say = [note] if note else []; PTS = []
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
    def along(w, x, y): d = ray(x, y); s = float((w.o-C)@w.n+OFF[0])/min(float(d[:2]@w.n), -1e-3); return float((C+d[:2]*s-w.o)@w.t)
    OFF = [0.]                                                                              # вынос балкона: пиксели на его передней плоскости, а не на стене
    def front(w, x, y): d = ray(x, y); s = float((w.o-C)@w.n+OFF[0])/min(float(d[:2]@w.n), -1e-3); return Cz+d[2]*s-b['z']
    def fix(w, u): return u if E is None else (u-E[0])/(E[1]-E[0])*w.L if E[2] is w else u
    TODO, P0, LE, Cz0, C0 = a[1:], P, None, Cz, C; ZEM = []
    def tilt(p):
        nonlocal F, U; F = np.array([math.sin(A)*math.cos(p), math.cos(A)*math.cos(p), math.sin(p)]); U = np.cross(R, F)
    def moved(cur, b, P4):                                                                 # занятый номер в другом месте города: не затирать чужой дом
        if b and (d_ := b['g'].centroid.distance(Polygon(P4).centroid)) > 40: raise SystemExit(f'НОМЕР ЗАНЯТ: дом {cur} уже стоит в {d_:.0f} м отсюда, контур не записан. Свободный номер: {min(int(k) for k in load(_ROOT+"/game/data/outlines.json") if k.lstrip("-").isdigit())-1}')
    for n_it, it in enumerate(TODO):
        if collect and it[0] not in '@E': continue
        if it[0] == 'L' and re.match(r'L-?[\d.]+,', it):
            q, _, h_ = it[1:].partition('='); x, y = map(float, q.split(',')); p_ = P; e0_ = None
            for _ in range(12):
                w, u, z = wall(x, y); q_ = w.o+w.t*float(np.clip(u, 0, w.L))+w.n*.6; e_ = (float(h_) if h_ else gz(*q_)-b['z'])-z; e0_ = e_ if e0_ is None else e0_
                if abs(e_) < .005: break
                tilt(p_+1e-3); dz_ = (wall(x, y)[2]-z)/1e-3
                if soft:                                                                    # ошибку делим по вероятности: высота камеры 0.5 м (бугры рельефа под машиной), наклон 1.2 град, расстояние до стены 2 м (0.4, если место уже найдено по краям)
                    r_ = ray(x, y); g_ = float(r_[2]/max(-float(r_[:2]@w.n), 1e-3)); sd = .4 if cam != [0, 0] else 2.; l_ = e_/((dz_*.021)**2+.5**2+(g_*sd)**2+1e-9); p_ += float(np.clip(dz_*.021**2*l_, -.06, .06)); Cz += .5**2*l_; C = C+w.n*float(np.clip(g_*sd**2*l_, -1.5, 1.5))
                else: p_ += float(np.clip(e_/dz_, -.06, .06))
                tilt(p_)
            say.append(f'  {cur} наклон вида {math.degrees(p_-P):+.1f} град, камера выше на {Cz-Cz0:+.2f}, ближе на {-float((C-C0)@w.n):+.1f} м, {"карниз" if h_ else "земля"} {z:.2f}'+('' if h_ else f', рельеф у стены выше увиденного на {e0_:+.2f} в {float(np.hypot(*(w.o+w.t*float(np.clip(u, 0, w.L))-C0))):.0f} м, место {q_[0]:.1f},{q_[1]:.1f}')); d_ = float(np.hypot(*(w.o+w.t*float(np.clip(u, 0, w.L))-C0))); h_ or d_ > 18 or ZEM.append((cur.split('/')[0], round(float(q_[0]), 1), round(float(q_[1]), 1), round(float(np.clip(e0_+zemlya.field(q_[0], q_[1]), -1., 1.7)), 2))); LE and TODO.insert(n_it+1, LE); continue
        if it[0] == '@':
            tilt(P); LE = None; Cz, C = Cz0, C0
            cur = it[1:]; i_, _, k_ = cur.partition('/'); b = B.get(int(i_)); new.setdefault(cur, dict(o=[])); E = None; walls = []
            if b is None: continue                                                          # дома нет на карте: дальше должен идти X
            g = body_of(BG.split(b['g'], PJ[i_])[int(k_)-1] if k_ else b['g'], b.get('poly')); walls = BG.walls_of(Polygon(BG.bc.ccw(BG.bc.ring(g.exterior.coords)))); E = None; new.setdefault(cur, dict(o=[])); continue
        if it[0] == 'X':                                                                    # новый контур: линия фасада по земле и глубина
            q, pp = it[1:].split(':'); p0, p1 = (np.array([float(q) for q in s_.lstrip('m').split(',')]) if pp[0] == 'm' else ground(*map(float, s_.split(','))) for s_ in pp.split(';')); t_ = (p1-p0)/np.hypot(*(p1-p0)); n_ = np.array([t_[1], -t_[0]])*float(q); P4 = [[round(float(c), 2) for c in s_] for s_ in (p0, p1, p1-n_, p0-n_)]; OF = _ROOT+'/game/data/outlines.json'; OJ = load(OF); moved(cur, b, P4); OJ[cur] = dict(p=P4, v=key); h_ = [gz(*s_) for s_ in P4]; b = B.get(int(cur)) or dict(id=int(cur), t={'building': 'yes'}, z=min(h_)+min(.62*(max(h_)-min(h_)), 1.9)+.3, lo=min(h_)); b['g'] = Polygon(P4)
            if int(cur) not in B: N['B'].append(b)
            g = body_of(b['g']); walls = BG.walls_of(Polygon(BG.bc.ccw(BG.bc.ring(g.exterior.coords)))); say.append(f'  {cur} новый контур {np.hypot(*(p1-p0)):.1f} x {float(q):.1f} м, до фасада {np.hypot(*((p0+p1)/2-C)):.1f} м'); dry or save(OJ, OF); continue
        if it[:2] == 'H=': new[cur]['H'] = float(it[2:]); say.append(f'  {cur} карниз {it[2:]} м, задан'); continue      # H=9.9: высота стены в метрах, если дом с улицы не виден
        if it == 'N': OF = _ROOT+'/game/data/outlines.json'; OJ = load(OF); OJ[cur] = dict(gone=1, v=key); say.append(f'  {cur} дома больше нет'); dry or save(OJ, OF); continue
        if it[0] == 'F' and re.fullmatch(r'F-?[\d.]+', it): OF = _ROOT+'/game/data/outlines.json'; OJ = load(OF); o_ = OJ.setdefault(cur, {}); b['z'] += float(it[1:])-o_.get('dz', 0); o_['dz'] = float(it[1:]); say.append(f'  {cur} пол выше рельефа на {it[1:]} м'); dry or save(OJ, OF); continue
        if it[0] == 'Y':                                                                    # новый контур любой формы по точкам; прежние разрезы дома снимаются, нужны новые C
            if PJ.pop(cur, None) is not None and not dry: save(PJ, PF)
            ov_, _, q_ = it[1:].partition(':'); it = 'Y:'+q_; poly_ = ov_[:1] == '!'; ov_ = ov_.lstrip('!')
            P4 = [[round(float(c), 2) for c in (map(float, q.lstrip('m').split(',')) if it[2] == 'm' else ground(*map(float, q.split(','))))] for q in it[2:].split(';')]; P4 = [[round(float(c), 2) for c in q] for q in Polygon(P4).buffer(-abs(float(ov_)), join_style=2).exterior.coords[:-1]] if ov_ else P4; OF = _ROOT+'/game/data/outlines.json'; OJ = load(OF); moved(cur, b, P4); OJ[cur] = {**({'dz': OJ[cur]['dz']} if 'dz' in OJ.get(cur, {}) else {}), 'p': P4, 'v': key, **({'poly': 1} if poly_ else {})}; say.append(f'  {cur} новый контур {Polygon(P4).area:.0f} м2, было {b["g"].area if b else 0:.0f}'); dry or save(OJ, OF); continue
        if it[:2] == 'C:': PJ.setdefault(cur, []).append([[round(float(c), 2) for c in ground(*map(float, q.split(',')))] for q in it[2:].split(';')]); say.append(f'  {cur} разрез, части: '+', '.join(f'{p.area:.0f} м2' for p in BG.split(b['g'], PJ[cur]))); dry or save(PJ, PF); continue
        if it[0] == 'C':                                                                    # разрез контура поперёк стены в этом месте
            w, u, _ = wall(float(it[1:]), 300); q = w.o+w.t*u; PJ.setdefault(cur, []).append([[round(float(c), 2) for c in q], [round(float(c), 2) for c in q-w.n*10]]); say.append(f'  {cur} разрез на {u:.1f} м стены, части: '+', '.join(f'{cur}/{k+1} {p.area:.0f} м2' for k, p in enumerate(BG.split(b['g'], PJ[cur])))); dry or save(PJ, PF); continue
        if it[:3] == 'K!:': gnew.append(dict(k='clear', all=1, p=[[round(float(c), 1) for c in ground(*map(float, q.split(',')))] for q in it[3:].split(';')])); continue
        if it[:2] == 'K:': gnew.append(dict(k='clear', p=[[round(float(c), 1) for c in ground(*map(float, q.split(',')))] for q in it[2:].split(';')])); continue
        if it[0] == 'K': cap = float(it[1:] or 35); gnew.append(dict(k='clear', p=[[round(float(q), 1) for q in p] for p in sector(C, az, span, cap, N)])); continue
        m = re.match(r'^([A-Za-z]+)(#[0-9a-fA-F]{6})?(?:=([^:^]+))?(?:\^([\d.]+))?(?:,([\d.]+))?:?(.*)$', it); k, col, txt, dep, hh, rest = m.groups()
        if hh and k[0] not in 'TZSQOB' or k in ('E', 'H') or not col and not dep and not txt and k[0] not in 'TZSQOB': rest = it[len(k):].lstrip(':')
        if k == 'E':
            LE = it; rest, _, side = rest.partition('/'); walls_ = walls; tol = 5 if side[-1:] == '!' else 40; nst = side[-1:] == '~'; side = side.rstrip('!~'); walls = [q for q in walls if not side or abs((math.degrees(math.atan2(q.n[0], q.n[1]))-float(side)+180) % 360-180) < tol]; x0, x1 = (float(q) if q else None for q in rest.split(',')); one = x0 is None or x1 is None; scr = lambda q: W_/2+f*float(np.array([*(q-C), 0])@R)/max(float(np.array([*(q-C), 0])@F), .1); mis = lambda q: sum(min(abs(scr(e)-x_), 3e3) for e, x_ in ((q.o, x0), (q.o+q.t*q.L, x1)) if x_ is not None); w = min((q for q in walls if float((q.o-C)@q.n) < 0), key=mis) if nst else max(walls, key=lambda q: q.L) if side else wall(x1-60 if x0 is None else x0+60 if x1 is None else (x0+x1)/2, 300)[0]; walls = walls_; d0, d1 = ray(x1 if x0 is None else x0, 300), ray(x0 if x1 is None else x1, 300); uu = [float((C+d[:2]*(float((w.o-C)@w.n)/float(d[:2]@w.n))-w.o)@w.t) for d in (d0, d1)]; uu = [uu[1]-w.L, uu[1]] if x0 is None else [uu[0], uu[0]+w.L] if x1 is None else uu; E = (*uu, w, None if one else (x0, x1)); PTS += ([(*w.o, float(rest.split(',')[0]))] if rest.split(',')[0] else [])+([(*(w.o+w.t*w.L), float(rest.split(',')[1]))] if rest.split(',')[1] else []); l_ = f'  {cur} край фасада: по контуру 0..{w.L:.1f}, на экране {uu[0]:.1f}..{uu[1]:.1f}'; l_ in say[-6:] or say.append(l_); r_ = abs(uu[1]-uu[0])/max(w.L, .1); one or collect or .85 < r_ < 1.18 or say.append(f'  РАЗМЕР {cur}: стена на кадре {abs(uu[1]-uu[0]):.1f} м, по контуру {w.L:.1f}: контур, свес или край E неверны'); continue
        if k == 'H': w, u, z = wall(*map(float, rest.split(','))); new[cur]['H'] = round(z, 2); say.append(f'  {cur} карниз {z:.2f} м'); continue
        if k in ('Hs', 'Hk'):                                                                 # высота стены через свес: Hs край крыши на стене под скатом, Hk вершина щипца; крыша стоит на ov перед стеной
            x, y = map(float, rest.split(',')); w = E[2] if E is not None else wall(x, y)[0]; q = SURV.get(cur, {}); ov_, pi_ = float(q.get('ov', .45)), float(q.get('pitch', .6)); OFF[0] = ov_; z = front(w, x, y); OFF[0] = 0.; z += ov_*pi_ if k == 'Hs' else -w.L/2*pi_; new[cur]['H'] = round(z, 2); say.append(f'  {cur} стена до крыши {z:.2f} м, по {"свесу" if k == "Hs" else "коньку"}'); continue
        if k[0] == 'Q':                                                                     # полоса покрытия по оси ближайшей улицы
            W = [w for w in N['W'] if w['drive']]; j = min(range(len(W)), key=lambda j: LineString(N['X'][W[j]['i']]).distance(Point(*C))); g = LineString(N['X'][W[j]['i']]).buffer(float(hh)/2, cap_style=2).simplify(.1); gnew.append(dict(k='area', t=k[1:], p=[[round(float(c), 1) for c in q] for q in g.exterior.coords])); say.append(f"  полоса {k[1:]} {hh} м: {W[j]['name']} {g.area:.0f} м2"); continue
        if k[0] == 'O': X = ground(*map(float, rest.split(','))); gnew.append(dict(k='pole', t=k[1:] or 'beton', p=[round(float(c), 1) for c in X])); say.append(f'  столб {X[0]:.0f},{X[1]:.0f}'); continue
        if k[0] == 'B':                                                                     # сарай, поленница, грядка, теплица по трём углам подряд
            for q in rest.split('+'): a_, b_, c_ = (ground(*map(float, s_.split(','))) for s_ in q.split(';')); L, W = np.hypot(*(b_-a_)), np.hypot(*(c_-b_)); t_ = b_-a_ if L >= W else c_-b_; m_ = (a_+c_)/2; t_ = -t_ if k == 'Bstop' and t_[0]*(c_-b_)[1]-t_[1]*(c_-b_)[0] < 0 else t_; gnew.append(dict(k='shed', t=k[1:], c=col, h=float(hh or 2.2), x=round(float(m_[0]), 1), y=round(float(m_[1]), 1), a=round(math.atan2(t_[1], t_[0]), 3), L=round(float(max(L, W)), 1), W=round(float(min(L, W)), 1))); say.append(f'  {k[1:]} {max(L, W):.1f} x {min(L, W):.1f} м')
            continue
        if k[0] in 'TZS':
            if k[0] == 'T':
                p0, *more = rest.split('+'); x, y = map(float, p0.split(',')); pts = [(x, y)]+[tuple(map(float, q.split(','))) if ',' in q else (float(q), y) for q in more]
                for q in pts: X = ground(*q); gnew.append(dict(k='tree', t=k[1:], h=float(hh or (max(crown(X), dict(birch=16, linden=13, spruce=14, poplar=18, pine=16, willow=9, rowan=6).get(k[1:], 0)) if top else dict(shrub=2.2, weed=1.).get(k[1:], 10))), p=[round(float(c), 1) for c in X], **(dict(top=1) if top else {}))); say.append(f'  дерево {k[1:]} {X[0]:.0f},{X[1]:.0f} в {np.hypot(*(X-C)):.0f} м')
            elif k[0] == 'S': X = [ground(*map(float, q.split(','))) for q in rest.split(';')]; gnew.append(dict(k='area', t=k[1:], p=[[round(float(c), 1) for c in q] for q in X], **(dict(m=1) if top and not zm else {}))); say.append(f'  площадка {k[1:]} {Polygon(X).area:.0f} м2')
            else: X = [ground(*map(float, q.split(','))) for q in rest.split(';')]; gnew.append(dict(k='fence', t=k[1:], c=col or '#555555', h=float(hh or 1.2), p=[[round(float(c), 1) for c in q] for q in X])); say.append(f'  забор {k[1:]} длина {sum(np.hypot(*(X[i+1]-X[i])) for i in range(len(X)-1)):.1f} м')
            continue
        if not rest: raise SystemExit(f'не понимаю элемент {it!r} у дома {cur}')
        if rest[0] == '/':                                                                  # стена, которую с улицы видно плохо: /азимут,доля вдоль стены,ширина,низ,высота в метрах
            sel = '~' in rest; rest = rest.replace('~', '');
            az_, fr_, ww, zb, hg = map(float, rest[1:].split(',')); dv_ = lambda q: abs((math.degrees(math.atan2(q.n[0], q.n[1]))-az_+180) % 360-180); w = E[2] if sel and E is not None else max([q for q in walls if dv_(q) < 6] or [q for q in walls if dv_(q) < 40], key=lambda q: q.L); ww = ww if k in 'UI' else min(ww, w.L); uc = float(np.clip(w.L*fr_, min(ww/2, w.L/2), max(w.L-ww/2, w.L/2))); q = w.o+w.t*uc; zb += new[cur].get('H', FJ.get(cur, {}).get('H', 3.)) if k == 'M' else 0
            new[cur]['o'].append(dict(k=k, X=round(float(q[0]), 2), Y=round(float(q[1]), 2), a=round(math.degrees(math.atan2(w.n[0], w.n[1])) % 360), y=round(zb, 2), w=round(ww, 2), h=round(hg, 2), v=key, **({'c': col} if col else {}), **({'d': float(dep)} if dep else {}), **({'s': txt.replace('_', ' ')} if txt else {}))); say.append(f'  {cur} {k} на стене {az_:.0f}: {uc:.1f} из {w.L:.1f}'); continue
        p0, *more = rest.split('+'); x0, y0, x1, y1 = map(float, p0.split(',')); xs = [(x0+x1)/2]+[float(q) for q in more]; w0 = None; OFF[0] = float(dep) if dep and (k in ('W', 'bb', 't') or k == 'P' and txt == 'п') and float(dep) > .3 else 0.; k = 'b' if k == 'bb' else k
        for j, xc in enumerate(xs):
            if j == 0: w = wall(xc, (y0+y1)/2)[0]; ua, ub = fix(w, along(w, x0, (y0+y1)/2)), fix(w, along(w, x1, (y0+y1)/2)); ww = abs(ub-ua); uc = (ua+ub)/2; zt, zb = (front(w, (x0+x1)/2, q) for q in (y0, y1)) if OFF[0] else (wall((x0+x1)/2, q)[2] for q in (y0, y1))
            else: w, uc, _ = wall(xc, (y0+y1)/2); uc = fix(w, along(w, xc, (y0+y1)/2) if OFF[0] else uc)
            u0 = uc; uc = float(np.clip(uc, min(ww/2, w.L/2), max(w.L-ww/2, w.L/2)))
            if abs(uc-u0) > .3 and k in 'wWandDGt': say.append(f'  СДВИНУТО {cur} {k} {xc:.0f}: стена короче, чем отмечено, {k} подвинут на {abs(uc-u0):.1f} м и может налезть на соседа; нужны оба края E или верный контур')
            q = w.o+w.t*uc; o = dict(k=k, X=round(float(q[0]), 2), Y=round(float(q[1]), 2), a=round(math.degrees(math.atan2(w.n[0], w.n[1])) % 360), y=round(zb, 2), w=round(ww, 2), h=round(zt-zb, 2), v=key)
            if col: o['c'] = col
            if dep: o['d'] = float(dep)
            if txt: o['s'] = txt.replace('_', ' ')
            new[cur]['o'].append(o)
        say.append(f'  {cur} {k} x{len(xs)}: {ww:.2f} x {zt-zb:.2f} м, низ {zb:.2f}, вдоль стены {uc:.1f} из {w.L:.1f}')
    if collect: return PTS
    for i, q in new.items(): e = FJ.setdefault(i, dict(o=[])); e['o'] = [o for o in e['o'] if o.get('v') != key]+q['o']; e.update({k: q[k] for k in q if k != 'o'})
    if gnew: GJ[key] = gnew
    print(f'точка {C[0]:.0f},{C[1]:.0f}'); print('\n'.join(say))
    if not dry: import views; views.log(lon, lat, az, pt, shot, new, key=key, cam=cam, **(dict(kind='top') if top else {})); save(FJ, FA); save(GJ, GR) if gnew else None
    if not dry and (ZEM or key):                                                            # земля у стен: на сколько исходный рельеф выше увиденного, пойдёт в relief.py
        ZJ = forget({key}); [ZJ.setdefault(i, dict(x=x, y=y, v={}))['v'].__setitem__(key, dz) for i, x, y, dz in ZEM]; [q.update(dz=round(float(np.median(list(q['v'].values()))), 2)) for q in ZJ.values()]; save(ZJ, zemlya.F)


def forget(K):
    """Земля у стен без записей этих точек."""
    ZJ = load(zemlya.F) if _os.path.exists(zemlya.F) else {}
    for q in ZJ.values(): q['v'] = {k: v for k, v in q['v'].items() if k not in K}
    return {i: q for i, q in ZJ.items() if q['v']}


JOUR = _ROOT+'/work/fas_idet.json'; KEEP = ['facades', 'ground', 'zemlya', 'outlines', 'survey', 'views', 'parts']
def begin(name):
    """Прогон целиком или никак: прежние данные держим до конца. Раньше обрыв посередине (ошибка в виде, закрытый вывод | head, остановка по времени) оставлял улицу без окон."""
    import signal, atexit
    if _os.path.exists(JOUR): back('прошлый прогон оборван')
    J = {'file': name, 'data': {k: open(f'{_ROOT}/game/data/{k}.json', encoding='utf8').read() for k in KEEP if _os.path.exists(f'{_ROOT}/game/data/{k}.json')}}
    with open(JOUR+'.tmp', 'w', encoding='utf8') as h: json.dump(J, h, ensure_ascii=False)
    _os.replace(JOUR+'.tmp', JOUR); atexit.register(lambda: _os.path.exists(JOUR) and back('прогон оборван'))
    for q in ('SIGTERM', 'SIGHUP', 'SIGINT'): hasattr(signal, q) and signal.signal(getattr(signal, q), lambda *_: sys.exit(1))


def back(why):
    J = json.load(open(JOUR, encoding='utf8'))
    for k, t in J['data'].items():
        with open(f'{_ROOT}/game/data/{k}.json.tmp', 'w', encoding='utf8') as h: h.write(t)
        _os.replace(f'{_ROOT}/game/data/{k}.json.tmp', f'{_ROOT}/game/data/{k}.json')
    _os.remove(JOUR); print(f'{why}, данные как до него, файл {_os.path.basename(J["file"])} надо пересчитать', file=sys.stderr)


def done(): _os.path.exists(JOUR) and _os.remove(JOUR)


def book(a):
    """Файл улицы: 'точка lon,lat,аз,накл снято=...' начинает вид, дальше строками его элементы, 'дом ID|...' как в sv.py, // заметка."""
    V, SV_, AUTO = [], [], False
    for l in open(a[0], encoding='utf8'):
        l = l.split('//')[0].strip()
        if not l: continue
        if l == 'всегда сдвиг=авто': AUTO = True; continue                                   # строка в начале файла: место камеры искать в каждом виде с улицы, выдуманные деревья и сараи в осмотренном секторе (30 м) убирать: всё, что видно, записываем сами
        if l.startswith('точка '): LP = None; V.append(l.split()[1:]+((['мягко', 'K30']+(['сдвиг=авто'] if 'сдвиг=' not in l else [])) if AUTO and 'сверху' not in l else []))
        elif l.startswith('дом '): SV_.append('id:'+l[4:].strip())
        else:
            for w in l.split():
                if w.startswith('лупа='): LP = [float(q) for q in w[5:].split(',')]; LP = LP if len(LP) == 3 else None
                else: V[-1].append(lens(w, *LP) if LP else w)
    SURV.update(load(_ROOT+'/game/data/survey.json'))
    for q in SV_: f_ = q[3:].split('|'); SURV[f_[0]] = {**SURV.get(f_[0], {}), **dict(c.split('=', 1) for c in f_[-1].split(',') if '=' in c)}
    if a[-1] != '?': begin(a[0])
    if a[-1] != '?':                                                                        # прежние записи этих же точек стираем целиком: убранное из файла не должно остаться в данных
        K = {key_of(v[0]) for v in V}; FJ, GJ = load(FA), load(GR)
        for e in FJ.values(): e['o'] = [o for o in e.get('o', []) if o.get('v') not in K]
        save(FJ, FA); save({k: q for k, q in GJ.items() if k not in K}, GR); save(forget(K), zemlya.F)
    for v in V:
        try: main(v+a[1:])
        except Exception as e: raise SystemExit(f'ошибка в виде {v[0]}: {e!r}')
        if a[-1] != '?' and any(q[0] == 'Y' or q[0] == 'X' or q == 'N' or re.fullmatch(r'F-?[\d.]+', q) for q in v[1:]): CACHE.pop('N', None)       # новые контуры видны следующим видам сразу, второй прогон не нужен
    if a[-1] != '?': twins({q[1:] for v in V for q in v if q[0] == '@'})
    if SV_ and a[-1] != '?': import subprocess; subprocess.run([sys.executable, _ROOT+'/game/src/tools/sv.py', *SV_], check=True)
    if a[-1] != '?': done()


def twins(ids):
    """Один проём записан с двух точек: печатает пары, лишний убрать из файла."""
    FJ = load(FA)
    for i in ids:
        O = [o for o in FJ.get(i, {}).get('o', []) if o['k'][0] in 'wWandDG' and o['k'] != 'M']
        for a, b in ((a, b) for n, a in enumerate(O) for b in O[:n] if a.get('v') != b.get('v') and abs((a['a']-b['a']+180) % 360-180) < 8):
            if math.hypot(a['X']-b['X'], a['Y']-b['Y']) < .42*(a['w']+b['w']) and min(a['y']+a['h'], b['y']+b['h'])-max(a['y'], b['y']) > .3*min(a['h'], b['h']): print(f"  ДВАЖДЫ {i} {a['k']} на {a['X']:.1f},{a['Y']:.1f} низ {a['y']:.1f}: {b['v']} и {a['v']}")


def sector(C, az, span, cap, N):
    """Видимая земля: веер лучей от камеры до первого дома."""
    G = [b['g'] for b in N['B']]; T = shapely.STRtree(G); out = [C]
    for d in np.linspace(-span/2, span/2, 25):
        t = math.radians(az+d); e = C+np.array([math.sin(t), math.cos(t)])*cap; l = LineString([C, e]); j = T.query(l, predicate='intersects'); r = min([l.intersection(G[k]).distance(Point(*C)) for k in j], default=cap); out.append(C+np.array([math.sin(t), math.cos(t)])*r)
    return out


if __name__ == '__main__': main()
