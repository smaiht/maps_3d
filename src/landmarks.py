"""Церкви: простые объёмы по контуру OSM. Набор частей у каждой описан словарём.
Размеры по высоте оценочные (обмеров в открытых данных нет), состав глав и ярусов по фото/описаниям."""
import math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

W, D, G, GR, BR = '#f6f2e8', '#3a3d45', '#d8a830', '#5f8f6e', '#8a5a45'

# axis: направление алтаря (градусы от востока против часовой). Координаты частей: a вдоль оси, b влево, метры от центра контура.
CHURCHES = {}


def spec(i, **k):
    CHURCHES[i] = k


# Что где стоит, цвета и число глав - глазами по панорамам и спутнику Яндекса. Метры - на глаз, обмеров нет.
# o - что видно на виде, y - где/когда смотрел. Без o - вид не найден, форма условная.
SV, GRN, BLK, RST = '#a9b3b1', '#2f8a57', '#33363c', '#7a4436'
YA = 'Яндекс, панорама, год на странице не показан'
spec(96052035, axis=28, name='Успенский собор', roof='#b4babd', dome=G, arch=(8.2, 1), src=YA,
     o='белый, большой восьмерик с тёмной кровлей, золотые главы; с северо-востока колокольня со шпилем и часами и звонница с тёмным куполом',
     parts=[('body', 8, .1), ('apse', 16, -6, 7, 11.5), ('cube', -6, -4, 22, 21, 16.5, .12), ('oct', -6, -4, 13, 16.5, 6, 4, BLK),
            ('oct', -6, -4, 4, 26, 3.2, 1, G), ('head', -6, -4, 1.5, 30, .6, G)]
     + [p for x in (-14, 2) for y in (-12, 4) for p in (('oct', x, y, 4, 16.5, 4, 1.2, BLK), ('head', x, y, .95, 21, 2.2, G))]
     + [('cube', 6, 13, 9.5, 9.5, 20, .1), ('round', 6, 13, 4.7, 20, .6, 3.6, BLK), ('head', 6, 13, .7, 24, 1, G),
        ('cube', 16, 13, 11, 11, 8, .3, 0, RST), ('tower', 16, 13, 9, [(9, 1, 8), (6, .96, 8), (3.6, .55, 8)], ('spire', 11, BLK), 8)])
spec(96051951, axis=35, name='Собор Прокопия Праведного', roof='#8d6b52', dome=BLK, arch=(4.2, 1), src=YA,
     o='белый куб с полукружиями под карнизом, пять чёрных глав, низкая паперть с запада, пятигранный алтарь',
     parts=[('body', 5.6, .3), ('cube', -.5, 5.5, 14, 15.5, 14, .3, 0, '#3f444b'), ('kok', -.5, 5.5, 14, 15.5, 10.6, 3, 1),
            ('five', -.5, 5.5, 4.6, 5, 2.1, 1.5, 15.4, 5, 4.2), ('apse', 10, 5.5, 6, 4.8, BLK)])
spec(96052027, axis=16, name='Собор Иоанна Устюжского', roof=GRN, dome=GRN, arch=(5, 1), src=YA,
     o='белый, зелёные крыши, западный фасад с большой полукруглой аркой, восьмерик и куб с круглым барабаном и четырьмя башенками',
     parts=[('body', 5.4, .22), ('kok', -7, 0, 13.4, 9, 5.4, 1, 0, 4.2), ('oct', -7, 0, 7.4, 6, 3.6, 2.2, GRN), ('head', -7, 0, .8, 11.6, .5),
            ('cube', 4, 0, 12.5, 12.5, 9.5, .22), ('kok', 4, 0, 12.5, 12.5, 6.8, 3, 1), ('round', 4, 0, 3.4, 10.4, 3.4, 2.4, GRN), ('head', 4, 0, .8, 16, .4),
            ('apse', 11.5, 0, 6, 4.4)] + [p for x in (-.8, 8.8) for y in (-4.8, 4.8) for p in (('round', x, y, 1.25, 9.6, 3.4, .9, GRN), ('head', x, y, .55, 13.6, .3))])
spec(96051978, axis=28, name='Церковь Богоявления (выставочный зал)', roof='#b7bbbd', arch=(3.6, 1, '#4fa98c'), src=YA,
     o='один этаж, белая, светло-серая вальмовая крыша, зелёные ставни, одна тонкая глава',
     parts=[('body', 4.2, .42), ('head', 7, 2, 1.1, 5.5, 4.6, '#8c9298')])
spec(54362206, axis=18, name='Спасо-Преображенская церковь', roof='#98a09f', dome=SV, arch=(4.2, 1), src=YA,
     o='белая, двухъярусный куб с полукружиями, пять серебристых глав на тонких барабанах, низкая обходная галерея, колокольня с оранжевым шатром',
     parts=[('body', 4.4, .32), ('cube', 2, 1, 17, 17, 14.5, .25, 0, '#8f9696'), ('kok', 2, 1, 17, 17, 11.4, 4, 1), ('five', 2, 1, 5.4, 5.4, 1.7, 1.25, 16.3, 6, 4.8),
            ('tower', -10.4, -3, 6.6, [(10, 1, 4), (6.2, .9, 8)], ('tent', 9, '#c9805e'))])
spec(54362202, axis=15, name='Сретенско-Преображенская церковь', roof='#9fb0b3', dome='#4a4340', arch=(8, 2), src=YA,
     o='два этажа, белая, с востока куб с полукруглыми фронтонами, пологий купол, высокий восьмерик и малая тёмная глава',
     parts=[('body', 7.6, .35), ('kok', -17, 0, 10, 11.6, 7.6, 1, 0, 4), ('cube', 14, 0, 13, 12.6, 11.4, .1), ('kok', 14, 0, 13, 12.6, 11.4, 1, 0, 3.6), ('round', 14, 0, 6.1, 11.8, .3, 4.6, '#9db1ad'),
            ('oct', 14, 0, 6, 15.6, 6.6, 1.8, '#9db1ad'), ('oct', 14, 0, 3, 23.6, 3.6, .8, '#9db1ad'), ('head', 14, 0, .9, 27.8, .6)])
spec(167979567, axis=32, name='Собор Михаила Архангела', roof='#8e9aa0', dome='#3f7f6b', arch=(8.6, 2), src=YA,
     o='белый, двухэтажная галерея с большими арочными окнами, пять зелёных глав, белая шатровая колокольня с северо-запада',
     parts=[('body', 8.4, .22), ('cube', 3, -1, 21, 18, 18, .2, 0, '#6b5a4c'), ('kok', 3, -1, 21, 18, 14.4, 3, 1), ('five', 3, -1, 6.6, 5.4, 2.4, 1.8, 19.4, 4.4, 3.6),
            ('tower', -14.5, 10, 9, [(14.5, 1, 4), (6.6, .92, 8)], ('tent', 13, '#e6dfcf'))])
spec(167979570, axis=35, name='Введенская церковь', wall='#e8dcc4', roof='#b3bcc2', arch=(9.6, 2), src=YA,
     o='два высоких этажа, облупленная побелка по кирпичу, крыша серая, с восточной стороны бурая; глав на просмотренных видах нет', parts=[('body', 10, .3), ('cube', 15, 0, 17, 18, 10.6, .3, 9, '#7a5a4c')])
spec(167979580, axis=-53, name='Церковь монастыря с восьмериком', wall='#dcae6a', roof='#b3bcc2', dome='#3d434c', arch=(6.4, 2), src=YA,
     o='охристые стены с белыми лопатками, четверик под тёмно-зелёной крышей с восьмигранным барабаном и малой главой на северо-западе, дальше длинный корпус под серой крышей',
     parts=[('body', 6.4, .35), ('cube', -15.5, 0, 14, 15, 8.4, .4, 0, '#4d6b5e'), ('oct', -15.5, 0, 6, 10.4, 5, 1, BLK, '#dcae6a'), ('round', -15.5, 0, 1.2, 16, 2.4, .3, BLK, '#dcae6a'), ('head', -15.5, 0, 1.3, 18.2, .3)])
spec(973257802, axis=3, name='Церковь Вознесения', roof='#555759', dome=BLK, arch=(8, 2), src=YA,
     o='белая, узорочье, ряды кокошников, пять чёрных глав, южный придел со своей главой, восьмигранная колокольня; верх колокольни не видно',
     parts=[('body', 7.4, .22), ('cube', 4, -1, 14, 13.5, 13, .1), ('kok', 4, -1, 14, 13.5, 13, 4, 0), ('cube', 4, -1, 10.6, 10.2, 14.4, .1, 13), ('kok', 4, -1, 10.6, 10.2, 14.4, 3, 0),
            ('five', 4, -1, 4.2, 4, 2.2, 1.45, 15.6, 4.6, 3.4), ('cube', -5, -9, 9, 8.6, 10.8, .1), ('kok', -5, -9, 9, 8.6, 10.8, 3, 0), ('round', -5, -9, 1.5, 11.6, 3.6, .3, BLK), ('head', -5, -9, 1.1, 15.4, 2.8),
            ('tower', -7, 3, 7.6, [(10, 1, 4), (6, .95, 8), (6, .92, 8)], ('dome', 5, BLK)), ('apse', 14, -1, 6.4, 5.8)])
spec(678827907, axis=51, name='Церковь Николы Гостунского', roof='#5d666b', dome='#5a5040', arch=(4.2, 1), src=YA,
     o='белая с чёрным контуром декора, два сужающихся четверика и восьмерик, зелёные кровли',
     parts=[('body', 4.4, .28), ('cube', 3, -2, 14.5, 14.5, 10, .22, 0, '#3f8f68'), ('cube', 3, -2, 11.6, 11.6, 15.4, .3, 10, '#3f8f68'), ('oct', 3, -2, 7, 16.8, 4.4, 2, '#3f8f68'),
            ('round', 3, -2, 1, 23, 2.4, .3, '#3f8f68'), ('head', 3, -2, .85, 25.4, .3), ('head', 6, 10, 1, 5.4, 2.6, GRN)])
spec(814299587, axis=12, name='Колокольня Николы Гостунского', roof='#7c7a4a', dome='#3c7a5c', arch=(8, 2), src=YA,
     o='белая, квадратный низ с арками, высокий восьмерик в два яруса, малый восьмерик, зелёная глава со шпилем',
     parts=[('body', 8.4, .25), ('tower', 0, 0, 8.6, [(9.6, 1, 8), (6.2, .97, 8), (4, .55, 8)], ('spire', 8, '#3c7a5c'), 8.8)])
spec(96051956, axis=34, name='Ильинская церковь', wall='#efe3d8', roof=RST, dome='#5a7d4c', arch=(5, 1), src='Яндекс, панорама 12.07.2024',
     o='побелка осыпается до кирпича, двухсветный куб, кирпичный восьмерик, зелёная главка; колокольня соединена проездом; её верх не видно',
     parts=[('body', 5, .15), ('cube', 4.5, 0, 14, 13, 11.6, .28), ('oct', 4.5, 0, 5.4, 13, 5, 1.2, RST, '#c98a70'), ('round', 4.5, 0, 1, 19, 2.2, .3, RST), ('head', 4.5, 0, .9, 21, .4),
            ('tower', -9.8, 0, 7.4, [(7, 1.08, 4), (6.6, 1, 8), (6, .95, 8)], ('dome', 5, RST))])
spec(96051969, axis=32, name='Церковь Леонтия Ростовского', wall='#efe6d2', roof='#7fa26a', arch=(6, 1), src=YA,
     o='в строительных лесах, полукруглые фронтоны, арочные окна; верх почти не видно',
     parts=[('body', 5.4, .35), ('cube', 6, 0, 12.5, 12.5, 11.4, .12), ('kok', 6, 0, 12.5, 12.5, 11.4, 1, 0, 3.6), ('oct', 6, 0, 5.4, 12.4, 4.4, 1.6, '#7fa26a')])
spec(168434633, axis=16, name='Церковь Симеона Столпника', wall='#cf7e5e', roof='#4f8a68', dome='#4f8a68', drum='#f1e6da', arch=(6.6, 2), src=YA,
     o='терракотовая с белым декором, большой зелёный купол, четыре башенки по углам, наружная лестница',
     parts=[('body', 6.6, .3), ('cube', 3, 0, 17, 17, 13, .1), ('kok', 3, 0, 17, 17, 13, 1, 0, 3.4), ('round', 3, 0, 6.6, 13.4, .5, 5, '#4f8a68'), ('oct', 3, 0, 4, 18.4, 4.6, 1.2, '#4f8a68', '#f1e6da'), ('head', 3, 0, .8, 24.2, .4)]
     + [p for x in (-4, 10) for y in (-7, 7) for p in (('oct', x, y, 2.8, 13, 3.8, .9, '#4f8a68', '#f1e6da'), ('head', x, y, .7, 17.6, .3))])
spec(168434648, axis=16, name='Колокольня церкви Симеона Столпника', wall='#cf7e5e', roof='#4f8a68', dome='#4f8a68', src=YA,
     o='терракотовая с белым декором, квадратный низ, восьмигранный ярус звона, зелёная кровля; завершение не видно',
     parts=[('tower', 0, 0, 8.6, [(7, 1.08, 4), (9, 1, 4), (7, .92, 8)], ('dome', 5, '#4f8a68'))])
spec(628957008, axis=14, name='Георгиевская церковь', roof='#8e9aa5', dome='#8e9aa5', arch=(4.2, 1), src=YA,
     o='белая, низкая, серая металлическая крыша, серебристый купол с двумя ярусами барабанов',
     parts=[('body', 4.2, .4), ('cube', 10, 0, 10.5, 10.5, 8, .15), ('round', 10, 0, 4.9, 8.6, .3, 2.6, '#8e9aa5'), ('round', 10, 0, 2.4, 10.6, 4.2, 1.6, '#8e9aa5'), ('round', 10, 0, 1.1, 16.2, 2.8, .6, '#8e9aa5'), ('head', 10, 0, .8, 19.4, .2),
            ('head', -3, 0, .75, 6.6, 1)])
spec(71500664, axis=0, name='Церковь Стефана Пермского', roof='#8ea0ad', dome=G, arch=(4.6, 1), src=YA,
     o='белая, серо-голубая крыша, гранёный купол, круглый барабан с золотой главкой, колокольня с коротким шпилем',
     parts=[('body', 4.6, .35), ('cube', 5, 0, 12.5, 12.5, 8.6, .12), ('round', 5, 0, 6, 8.8, .3, 4.4, '#7d98ac'), ('round', 5, 0, 1.8, 13, 3.6, 1.2, '#7d98ac'), ('head', 5, 0, .7, 17.6, .6),
            ('tower', -7, 0, 5.8, [(8, 1.1, 4), (5.6, 1, 8)], ('spire', 6, '#8ea0ad'))])
spec(671911073, axis=4, name='Церковь Михаила Архангела на Городище', wall='#ece0d6', roof='#6d4038', dome=BLK, arch=(4.6, 1), src=YA,
     o='побелка по кирпичу, колокольня с высоким шпилем, приземистый тёмный купол с одной чёрной главой',
     parts=[('body', 4.8, .3), ('cube', 7, 0, 13, 13, 8.8, .2), ('round', 7, 0, 5.8, 9.6, .8, 5, '#463c3c'), ('head', 7, 0, 1.5, 14.6, 1.6), ('apse', 14.6, 0, 4.8, 4.8),
            ('tower', -11.5, 0, 6.2, [(7, 1, 4), (6.2, .92, 4)], ('spire', 14, RST))])
spec(168255015, axis=23, name='Бывшая церковь, площадь Коммуны 11', wall='#c79c86', roof='#8d4a3b', arch=(8.6, 2, '#6b4a40'), src=YA,
     o='кирпич с остатками побелки, два этажа, без глав, над серединой ржавая шатровая крыша',
     parts=[('body', 8.6, .04), ('cube', 0, 0, 16, 16, 12, .45)])
spec(168255150, axis=16, name='Музей новогодней игрушки (церковь)', wall='#f1ede2', roof='#a8674a', dome=G, arch=(8, 2), src=YA,
     o='белая, два этажа, рыжая крыша, группа золотых глав на тонких барабанах',
     parts=[('body', 7.8, .32), ('cube', 4, 0, 10.5, 10.5, 11, .3), ('five', 4, 0, 3, 3, 1.3, .9, 12, 4.4, 3.4), ('head', -5, 0, .8, 9.6, 2.6)])
spec(896339461, axis=31, name='Церковь Дмитрия Солунского', wall='#ece2d6', roof='#6d4a3c', dome='#5a7d3c', arch=(6, 1), src=YA,
     o='побелка по кирпичу, куб с полукружиями, видна зелёная глава; колокольня с запада, её верх не видно',
     parts=[('body', 5.8, .3), ('cube', 6.5, 0, 13, 13, 13.4, .25), ('kok', 6.5, 0, 13, 13, 10.4, 3, 1), ('head', 6.5, 0, 1.8, 14.8, 5),
            ('tower', -11, 0, 9, [(7, 1.06, 4), (6, 1, 4), (7, .88, 8)], ('tent', 9, '#d9c9b8'))])
spec(896339460, axis=27, name='Церковь Сергия Радонежского', roof='#8fc0a8', dome=G, arch=(8, 2), src=YA,
     o='белая, два этажа, светло-зелёные крыши, купол с восьмериком и малой золотой главой',
     parts=[('body', 7.8, .28), ('cube', 8, 0, 13, 13, 11.6, .12), ('round', 8, 0, 5.8, 12, .3, 4.4, '#8fc0a8'), ('oct', 8, 0, 5.4, 15.6, 4.8, 1.5, '#8fc0a8'), ('round', 8, 0, .9, 21.6, 2, .3, W), ('head', 8, 0, .75, 23.6, .3)])
for _i in (190017368, 667955368):
    spec(_i, axis=None)


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))


def lathe(M, x, y, prof, col, bid, seg=16):
    """Тело вращения по профилю [(r,z),...]."""
    an = np.linspace(0, 2*np.pi, seg+1)
    c, s = np.cos(an), np.sin(an); t = []
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        for i in range(seg):
            A = (x+r0*c[i], y+r0*s[i], z0); B = (x+r0*c[i+1], y+r0*s[i+1], z0)
            C = (x+r1*c[i+1], y+r1*s[i+1], z1); E = (x+r1*c[i], y+r1*s[i], z1)
            if r0 > 1e-6: t.append((A, B, C))
            if r1 > 1e-6: t.append((A, C, E))
    M.tris(t, col, bid)


def lathe_rot(M, x, y, prof, col, bid, seg, rot):
    t = []
    an = rot+np.arange(seg+1)*2*np.pi/seg; c, s = np.cos(an), np.sin(an)
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        for i in range(seg):
            A = (x+r0*c[i], y+r0*s[i], z0); B = (x+r0*c[i+1], y+r0*s[i+1], z0); C = (x+r1*c[i+1], y+r1*s[i+1], z1); E = (x+r1*c[i], y+r1*s[i], z1)
            t += [(A, B, C), (A, C, E)]
    r, z = prof[-1]; t += [((x+r*c[i], y+r*s[i], z), (x+r*c[i+1], y+r*s[i+1], z), (x, y, z)) for i in range(seg)]
    M.tris(t, col, bid)


def onion(M, x, y, z, r, col, bid, k=1.0):
    p = [(.62, 0), (.86, .16), (1.0, .42), (1.02, .62), (.93, .88), (.7, 1.15), (.42, 1.4), (.2, 1.62), (.07, 1.9), (.05, 2.15)]
    lathe(M, x, y, [(a*r, z+b*r*k) for a, b in p], col, bid)
    return z+2.15*r*k


def cross(M, x, y, z, h, bid, ang=0):
    t = max(.09, h*.035); g = hexrgb(G)
    def bar(cx, cz, w, hh):
        u = np.array([-math.sin(ang), math.cos(ang)]); n = np.array([math.cos(ang), math.sin(ang)])*t
        for s in (1, -1):
            q = [np.array([x, y])+u*sx*w/2+n*s for sx in (-1, 1)]
            a, b = q; T = [(*a, cz-hh/2), (*b, cz-hh/2), (*b, cz+hh/2)], [(*a, cz-hh/2), (*b, cz+hh/2), (*a, cz+hh/2)]
            M.tris(T if s > 0 else [r[::-1] for r in T], g, bid)
    bar(0, z+h/2, t*2, h); bar(0, z+h*.68, h*.5, t*2); bar(0, z+h*.85, h*.25, t*2)


def ngon(x, y, r, n, rot=0):
    return Polygon([(x+r*math.cos(rot+2*math.pi*i/n), y+r*math.sin(rot+2*math.pi*i/n)) for i in range(n)])


def church(M, poly, sp, bid, PAL, bc):
    c, u, L, Wd = bc.mrr(poly)
    if sp.get('axis') is not None:
        a = math.radians(sp['axis']); u = np.array([math.cos(a), math.sin(a)])
    elif u[0] < 0:
        u = -u                                         # алтарь к востоку
    v = np.array([-u[1], u[0]]); ang = math.atan2(u[1], u[0])
    white = hexrgb(sp.get('wall', W)); roof = hexrgb(sp.get('roof', GR)); dome = hexrgb(sp.get('dome', D)); drumc = hexrgb(sp.get('drum', W))
    P = lambda a, b: c+u*a+v*b

    def boxp(a, b, l, w):
        return Polygon([P(a-l/2, b-w/2), P(a+l/2, b-w/2), P(a+l/2, b+w/2), P(a-l/2, b+w/2)])

    def head(a, b, r, z, hd, col=None, cr=True, k=1.0, seg=14, dc=None):
        x, y = P(a, b)
        lathe(M, x, y, [(r*.78, z), (r*.78, z+hd), (r*.9, z+hd), (r*.9, z+hd+.25), (r*.6, z+hd+.25)], hexrgb(dc) if dc else drumc, bid, seg)
        t = onion(M, x, y, z+hd+.25, r, hexrgb(col) if col else dome, bid, k)
        if cr: cross(M, x, y, t-.1*r, max(1.4, r*1.3), bid, ang)

    def tower(a, b, w, tiers, top, z=0.0):
        """Ярусы: (высота, доля ширины, 4|8). top: ('spire'|'dome'|'tent', высота, цвет)."""
        x, y = P(a, b); s = w
        for h, f, n in tiers:
            s = w*f
            pg = boxp(a, b, s, s) if n == 4 else ngon(x, y, s*.541, 8, ang+math.pi/8)
            bc.extrude(M, pg, z, z+h, white, None, bid)
            lip = affinity.scale(pg, 1.07, 1.07); bc.extrude(M, lip, z+h-.35, z+h, white, white, bid)
            if h > 4:                                   # проёмы звона
                nn = 4 if n == 4 else 8
                for i in range(nn):
                    an = ang+i*2*math.pi/nn; d = s*.5+.04; w2 = s*(.17 if n == 4 else .1)
                    cx, cy = x+math.cos(an)*d, y+math.sin(an)*d; tx, ty = -math.sin(an)*w2, math.cos(an)*w2
                    z0, z1 = z+h*.22, z+h*.8
                    M.tris([[(cx-tx, cy-ty, z0), (cx+tx, cy+ty, z0), (cx+tx, cy+ty, z1)], [(cx-tx, cy-ty, z0), (cx+tx, cy+ty, z1), (cx-tx, cy-ty, z1)]], hexrgb('#59544e'), bid)
            z += h
        kind, h, col = top; col = hexrgb(col)
        if kind == 'spire':
            r = s*.55
            t = [(r, z), (r*.95, z+h*.07), (r*.62, z+h*.16), (r*.4, z+h*.22), (r*.4, z+h*.3), (r*.5, z+h*.34), (r*.3, z+h*.42), (r*.1, z+h*.5), (.06, z+h)]
            lathe(M, x, y, t, col, bid, 12); cross(M, x, y, z+h-.3, 1.8, bid, ang)
        elif kind == 'tent':
            lathe(M, x, y, [(s*.6, z), (s*.12, z+h)], col, bid, 8)
            t = onion(M, x, y, z+h-.2, s*.17, dome, bid); cross(M, x, y, t-.1, 1.6, bid, ang)
        else:
            lathe(M, x, y, [(s*.58, z), (s*.56, z+h*.12), (s*.44, z+h*.28), (s*.2, z+h*.4), (s*.16, z+h*.44), (s*.16, z+h*.6)], col, bid, 14)
            t = onion(M, x, y, z+h*.6, s*.2, col, bid); cross(M, x, y, t-.1, 1.8, bid, ang)

    parts = sp.get('parts')
    if not parts:                                      # по умолчанию: низкий объём по контуру, куб, глава, колокольня если контур длинный
        long = L > 30
        cube = min(Wd*.72, 13); hb = 5.5; hc = 11 if long else 9
        parts = [('body', hb), ('cube', L*.14, 0, cube, cube, hc), ('head', L*.14, 0, cube*.2, hc+cube*.22, 2.6)]
        if long:
            parts.append(('tower', -L*.38, 0, min(Wd*.45, 7), [(8, 1, 4), (6, .85, 4), (4.5, .75, 8)], ('spire', 12, D)))
        if max(L, Wd) < 20 and L*Wd < 260:
            parts = [('tower', 0, 0, min(L, Wd)*.75, [(9, 1, 4), (7, .82, 8)], ('tent', 9, GR))]
    for p in parts:
        k = p[0]
        if k == 'body':
            bc.extrude(M, poly, 0, p[1], white, None, bid); bc.hipped(M, poly, p[1], roof, bid, p[2] if len(p) > 2 else .42)
            ar = sp.get('arch')
            if ar:
                hh, n = ar[0]/ar[1], ar[1]
                bc.windows(M, poly, bid, [(i*hh+hh*.3, hh*.42) for i in range(n)], step=3.8, w=1.2, glass=ar[2] if len(ar) > 2 else '#5d5a56', frame=None, arch=True)
        elif k == 'cube':
            _, a, b, l, w, h = p[:6]; q = boxp(a, b, l, w)
            bc.extrude(M, q, p[7] if len(p) > 7 else 0, h, white, None, bid)
            bc.gable(M, q, h, white, hexrgb(p[8]) if len(p) > 8 else roof, bid, p[6] if len(p) > 6 else .42, hip=True)
            if len(p) <= 7 or p[7] == 0:
                bc.windows(M, q, bid, [(h*.62, 2.0)], step=3.6, w=1.15, glass='#6b665f', frame=None, arch=True)
        elif k in ('oct', 'round'):                    # гранёный или круглый ярус с куполком
            _, a, b, w, z0, h, rh, col = p[:8]; x, y = P(a, b); seg = 8 if k == 'oct' else 18; r = w*.541 if k == 'oct' else w
            wc = hexrgb(p[8]) if len(p) > 8 else white; rot = ang+math.pi/8 if k == 'oct' else 0
            pg = ngon(x, y, r, seg, rot); bc.extrude(M, pg, z0, z0+h, wc, None, bid)
            if w > 3.5 and h > 2.5:
                bc.windows(M, pg if k == 'oct' else ngon(x, y, r, 8, ang), bid, [(z0+h*.2, h*.55)], step=9, w=min(1.2, w*.16), glass='#5b5a58', frame=None, arch=True)
            pr = [(r*1.06, z0+h-.12), (r*1.06, z0+h+.05), (r*.97, z0+h+rh*.3), (r*.72, z0+h+rh*.66), (r*.38, z0+h+rh*.9), (r*.12, z0+h+rh)]
            lathe_rot(M, x, y, pr, hexrgb(col), bid, seg, rot)
        elif k == 'kok':                               # полукружия: 1 = накладные на стене, 0 = гребень над карнизом
            _, a, b, l, w, z0, n, flat = p[:8]
            for (ca, cb, ln, da, db) in ((a, b+w/2, l, 0, 1), (a, b-w/2, l, 0, -1), (a+l/2, b, w, 1, 0), (a-l/2, b, w, -1, 0)):
                r = min(p[8] if len(p) > 8 else 9, ln/n/2*.94)
                for i in range(n):
                    t = (i+.5)/n*ln-ln/2; off = .14
                    A, B2 = ca+da*off+(t if db else 0), cb+db*off+(t if da else 0)
                    pts = []
                    for j in range(9):
                        th = math.pi*j/8; s2 = r*math.cos(th)
                        q = P(A+(s2 if db else 0), B2+(s2 if da else 0)); pts.append((q[0], q[1], z0+r*math.sin(th)))
                    m0 = P(A, B2); m0 = (m0[0], m0[1], z0)
                    T = [(m0, pts[j], pts[j+1]) for j in range(8)]
                    cc = bc.shade(white, .86) if flat else white
                    M.tris(T, cc, bid); M.tris([t3[::-1] for t3 in T], cc, bid)
                    if not flat:                       # свод за гребнем
                        d2 = min(1.6, (w if db else l)*.25); inn = [P(A+(r*math.cos(math.pi*j/8) if db else 0)-da*d2, B2+(r*math.cos(math.pi*j/8) if da else 0)-db*d2) for j in range(9)]
                        T = []
                        for j in range(8):
                            c0 = (*inn[j], pts[j][2]); c1 = (*inn[j+1], pts[j+1][2]); T += [(pts[j], pts[j+1], c1), (pts[j], c1, c0)]
                        M.tris(T, roof, bid)
        elif k == 'head':
            head(*p[1:6], *(p[6:] if len(p) > 6 else ()))
        elif k == 'five':                              # пятиглавие: центр a,b; разнос dx,dy; r большой/малый; z; высоты барабанов
            _, a, b, dx, dy, r, r2, z, h, h2 = p[:10]
            head(a, b, r, z, h)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    head(a+sx*dx, b+sy*dy, r2, z-.6, h2, p[10] if len(p) > 10 else None)
        elif k == 'tower':
            tower(*p[1:6], *(p[6:7]))
        elif k == 'apse':
            _, a, b, r, h = p[:5]; x, y = P(a, b)
            pg = ngon(x, y, r, 14, ang); bc.extrude(M, pg, 0, h, white, None, bid)
            lathe(M, x, y, [(r*1.05, h-.1), (r*.05, h+r*.45)], hexrgb(p[5]) if len(p) > 5 else roof, bid, 14)
        elif k == 'low':
            _, a, b, l, w, h = p[:6]; q = boxp(a, b, l, w)
            bc.extrude(M, q, 0, h, white, None, bid); bc.gable(M, q, h, white, roof, bid, .4, hip=True)
