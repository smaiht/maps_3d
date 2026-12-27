"""Справка о домах карты и наших новых домах, ничего не меняет.
  ./u doma улица "Красноарм"                   дома улицы с юго-запада на северо-восток: место, номер, ID, что уже записано
  ./u doma рядом ДОЛГ,ШИР 60                   дома в радиусе от точки (точка панорамы или середина снимка сверху)
  ./u doma стороны ID [ID ...]                 стены контура: азимут, куда глядит стена, и длина в метрах; азимут писать в E0,100/АЗИМУТ
  ./u doma стена КАМЕРА СНИМОК x0,x1/АЗ bx,by  край стены на панораме -> метры и пиксели снимка сверху: где обвести дом, которого на снимке не видно
                                               КАМЕРА долгота,широта,азимут; СНИМОК долгота,широта середины; bx,by точка, где эта стена стоит на земле"""
import os, sys, json, math, signal
signal.signal(signal.SIGPIPE, signal.SIG_DFL)                                                    # ./u doma ... | head
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); D = ROOT+'/game/data'; LON, LAT, KX, KY = 46.3034, 60.7603, 54514.63, 111425.064


def houses():
    """ID -> (метки, контур в метрах): карта, поверх неё наши контуры."""
    E = json.load(open(ROOT+'/work/ustyug.json'))['elements']; N = {e['id']: (e['lon'], e['lat']) for e in E if e['type'] == 'node' and 'lon' in e}; H = {}
    for e in E:
        if e['type'] != 'way' or 'building' not in e.get('tags', {}): continue
        P = [(g['lon'], g['lat']) for g in e['geometry']] if 'geometry' in e else [N[n] for n in e['nodes'] if n in N]
        if len(P) > 3: H[str(e['id'])] = (e['tags'], [((x-LON)*KX, (y-LAT)*KY) for x, y in P[:-1]])
    for k, v in json.load(open(D+'/outlines.json')).items():
        P = v.get('p')
        if P and len(P) > 2: H[k] = (H.get(k, ({}, 0))[0], [tuple(q[:2]) for q in P])
    return H


def line(k, t, P, S, F):
    x, y = (sum(p[i] for p in P)/len(P) for i in (0, 1)); return x, y, f"{LON+x/KX:.6f},{LAT+y/KY:.6f}  {t.get('addr:street', '')[:18]} {t.get('addr:housenumber', '-')}  @{k}  {'обмерен' if F.get(k, {}).get('o') else 'осмотрен' if k in S else 'НЕТ'}"


def main(a):
    if len(a) < 2: print(__doc__); return
    H = houses(); S = json.load(open(D+'/survey.json')); F = json.load(open(D+'/facades.json'))
    if a[0] == 'улица': R = sorted(line(k, t, P, S, F) for k, (t, P) in H.items() if a[1].lower() in t.get('addr:street', '').lower()); print(*[r[2] for r in R], f'всего {len(R)}', sep='\n')
    elif a[0] == 'рядом':
        lo, la = map(float, a[1].split(',')[:2]); x, y, r = (lo-LON)*KX, (la-LAT)*KY, float(a[2]) if len(a) > 2 else 60
        R = sorted((math.dist((x, y), q[:2]), q[2]) for q in (line(k, t, P, S, F) for k, (t, P) in H.items())); print(*[f'{d:4.0f} м  {s}' for d, s in R if d < r], sep='\n')
    elif a[0] == 'стороны':
        for k in a[1:]:
            t, P = H[k]; A = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(P, P[1:]+P[:1]))
            print(k, t.get('addr:housenumber', ''), ' '.join(f'{(math.degrees(math.atan2(q[0]-p[0], q[1]-p[1]))+(90 if A > 0 else -90)) % 360:.0f}:{math.dist(p, q):.1f}' for p, q in zip(P, P[1:]+P[:1])))
    elif a[0] == 'стена':
        cl, ct, az = map(float, a[1].split(',')[:3]); sl, st = map(float, a[2].split(',')[:2]); xs, wa = a[3].split('/'); bx, by = map(float, a[4].split(',')); T, al, d = math.radians(4), math.radians(az), math.radians(float(wa)-90)
        def ray(x, y):                                                                      # окно 1536 x 768, угол 98.2, наклон 4, камера 2,5 м над землёй
            X, Y = (x-768)/665, (384-y)/665; f = math.cos(T)-Y*math.sin(T); return math.sin(al)*f+math.cos(al)*X, math.cos(al)*f-math.sin(al)*X, Y*math.cos(T)+math.sin(T)
        r = ray(bx, by); assert r[2] < 0, 'точка bx,by выше горизонта'; P = (-2.5*r[0]/r[2], -2.5*r[1]/r[2]); w = (math.sin(d), math.cos(d)); out = []
        for x in (float(v) for v in xs.split(',') if v):
            q = ray(x, 430); t = -(P[0]*q[1]-P[1]*q[0])/(w[0]*q[1]-w[1]*q[0]); p = (P[0]+t*w[0], P[1]+t*w[1]); out.append(p)
            print(f'x={x:g}: от камеры {p[0]:.1f},{p[1]:.1f} м, на снимке {978+(p[0]+(cl-sl)*KX+.5)/.0731:.0f},{384-(p[1]+(ct-st)*KY-1.5)/.0731:.0f}')
        if len(out) == 2: print(f'длина {math.dist(*out):.1f} м')
    else: print(__doc__)


if __name__ == '__main__': main(sys.argv[1:])
