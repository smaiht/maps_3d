"""Убрать записанное на земле (забор, дерево, сарай), которое попало внутрь построенного дома или устарело:
  python game/src/tools/ubrat.py улица.txt "сверху 46.289300,60.767900" shed:-777,855 tree:-788.2,848.1 ...
Находит запись по точке и месту (до 1.5 м) и вырезает её из obmer/улица.txt; ground.json обновит следующий ./u fas.
Без списка мест: показывает, что лежит внутри контуров домов: python game/src/tools/ubrat.py проверить ID ID ..."""
import json, sys, os, re, shapely, shapely.affinity
from shapely.geometry import Polygon, LineString, Point
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data'); J = json.load(open(R+'/ground.json', encoding='utf8'))
def mid(o): return (o['x'], o['y']) if 'x' in o else (o['p'] if not isinstance(o['p'][0], list) else o['p'][len(o['p'])//2])
if sys.argv[1] == 'проверить':
    O = json.load(open(R+'/outlines.json', encoding='utf8'))
    for i in sys.argv[2:]:
        p = O[i]; g = Polygon(p['p'] if isinstance(p, dict) else p).buffer(0)
        for k, L in J.items():
            for o in L:
                if o['k'] == 'shed': q = shapely.affinity.translate(shapely.affinity.rotate(shapely.box(-o['L']/2, -o['W']/2, o['L']/2, o['W']/2), o['a'] or 0, origin=(0, 0), use_radians=True), o['x'], o['y']); bad = q.intersection(g).area > .8
                elif o['k'] == 'fence': bad = LineString(o['p']).intersection(g.buffer(-.3)).length > .5
                else: bad = o['k'] == 'tree' and g.buffer(.3).contains(Point(o['p']))
                if bad: print(i, '|', k, '|', '%s:%.1f,%.1f' % (o['k'], *mid(o)), {a: b for a, b in o.items() if a in 'tch'})
    sys.exit()
f = R+'/obmer/'+sys.argv[1]; key = sys.argv[2]; T = open(f, encoding='utf8').read().split('\n'); lonlat = key.replace('сверху ', '').split(',')[:2]
heads = [i for i, l in enumerate(T) if l.startswith('точка')]
def ok(l):
    a = l.split()[1]
    if a.startswith('сверху:') != key.startswith('сверху'): return False
    v = a.replace('сверху:', '').replace('google:', '').split(','); return abs(float(v[0])-float(lonlat[0])) < 1e-6 and abs(float(v[1])-float(lonlat[1])) < 1e-6 and (key.startswith('сверху') or v[2] == key.split(',')[2])
b = [i for i in heads if ok(T[i])]; assert b, 'точка не найдена'; toks = []
for i in b:
    e = next((h for h in heads if h > i), len(T))
    for j in range(i+1, e):
        if T[j][:2] in ('//', '') or T[j][:1] == '@' or T[j].startswith('дом '): continue
        for n, t in enumerate(T[j].split(' ')):
            if t and t[0] in 'KZTOBS': toks += [(j, n, s) for s in range(t.count('+')+1 if t[0] in 'TO' else 1)]
L = J[key]; print(key, 'записей', len(L), 'в тексте', len(toks)); assert len(L) == len(toks), 'не сошлось число записей'
cut = {}
for w in sys.argv[3:]:
    kd, xy = w.split(':'); x, y = map(float, xy.split(',')); c = [i for i, o in enumerate(L) if o['k'] == kd and (mid(o)[0]-x)**2+(mid(o)[1]-y)**2 < 2.3]; assert c, w+' не найдено'
    i = min(c, key=lambda i: (mid(L[i])[0]-x)**2+(mid(L[i])[1]-y)**2); j, n, s = toks[i]; cut.setdefault((j, n), set()).add(s)
for (j, n), ss in cut.items():
    a = T[j].split(' '); t = a[n]
    if '+' in t and t[0] in 'TO': h, r = t.split(':', 1); r = [q for s, q in enumerate(r.split('+')) if s not in ss]; a[n] = h+':'+'+'.join(r) if r else ''
    else: a[n] = ''
    print('-', t[:70], '->', a[n][:70]); T[j] = ' '.join(a)
T = [' '.join(q for q in l.split(' ') if q) if any(j == i for j, _ in cut) else l for i, l in enumerate(T)]
open(f, 'w', encoding='utf8').write('\n'.join(T))
