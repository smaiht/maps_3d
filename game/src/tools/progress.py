"""PROGRESS.md из данных: какие улицы и дома осмотрены, насколько подробно, откуда и когда.  ./u progress"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import json, pickle, datetime, sys, numpy as np, shapely
from collections import defaultdict
from shapely.geometry import LineString
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import views
rd = lambda f: json.load(open(_ROOT+'/'+f, encoding='utf8')) if _os.path.exists(_ROOT+'/'+f) else {}
sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src']; import bldg; N = bldg.net(_ROOT+'/work/g/w'); SV, OB, RF, FA, GR, VW = rd('game/data/survey.json'), rd('src/observed.json'), rd('game/data/roofs.json'), rd('game/data/facades.json'), rd('game/data/ground.json'), views.load()
sys.path.insert(0, _ROOT+'/src'); import landmarks as LM
norm = lambda s: ' '.join(sorted(s.replace('ё', 'е').split())); L, nm = defaultdict(list), {}
for w in N['W']:
    if w['drive'] and w['name'] and w['k'] != 'track': L[norm(w['name'])].append(LineString(N['X'][w['i']])); nm.setdefault(norm(w['name']), w['name'])
keys = list(L); U = [shapely.union_all(L[k]) for k in keys]; T = shapely.STRtree(U); S = defaultdict(lambda: [0]*5); tot = [0]*5; CH = rd('game/data/svereno.json'); yard = 0
for b in N['B']:
    i = str(b['id']); s = norm(b['t'].get('addr:street', ''))
    if not s and b['g'].area < 55: yard += 1; continue
    if s not in L: j = int(T.nearest(b['g'])); s = keys[j] if U[j].distance(b['g']) < 45 else 'без улицы'
    full = bool(FA.get(i, {}).get('o')) or any(k.startswith(i+'/') for k in FA) or b['id'] in LM.CHURCHES or OB.get(i, {}).get('detail'); lv = 2 if full else 1 if i in SV or i in OB else 0
    for A in (S[s], tot): A[0] += 1; A[1] += lv > 0; A[2] += lv > 1; A[3] += i in RF or 'roof' in SV.get(i, {}) or 'roof' in OB.get(i, {}); A[4] += i in CH
VP = defaultdict(list)
for k, v in VW.items():
    lon, lat = map(float, k.replace('сверху ', '').replace('google ', '').split(',')[:2]); p = shapely.Point((lon-46.3034)*54514.63, (lat-60.7603)*111425.064); j = int(T.nearest(p)); VP[keys[j] if v['kind'] == 'street' and U[j].distance(p) < 30 else 'воздушные и дворы'].append(v)
O = [f'# Что осмотрено и что нет', '', f'Файл пишет команда `./u progress`, {datetime.date.today():%d.%m.%Y}. Руками не править: источник правды в `game/data`.', '',
     '- **Осмотрен**: записаны этажи, материал, цвет (`survey.json`). Окна и двери при этом условные.', '- **Обмерен**: окна, двери, карнизы стоят по измерению с панорамы (`facades.json`). Обмерен не значит готов: ошибки ещё есть.', '- **Сверен**: свой кадр сравнён с панорамой с той же точки (`svereno.json`, команда `./u sveren`). Готов только такой дом. Счёт ведётся с 27.12.2026.', '- **Крыша**: цвет и материал по виду сверху.', '- **Точек**: сколько видов записано в журнал `views.json` (ведётся с 24.12.2026). Более ранние просмотры в журнал не попали: улица могла быть пройдена, но откуда и когда смотрели, неизвестно.', '',
     f'**Всего домов: {tot[0]}. Осмотрено {tot[1]}, обмерено {tot[2]}, сверено с панорамой {tot[4]}, крыш {tot[3]}.** Мелких построек без адреса, не в счёт: {yard}. Записано деревьев {sum(o["k"] == "tree" for v in GR.values() for o in v)}, заборов {sum(o["k"] == "fence" for v in GR.values() for o in v)}, точек обзора {len(VW)}.', '',
     '| Улица | м от центра | Домов | Осмотрено | Обмерено | Сверено | Крыш | Точек | Снимки |', '|---|--:|--:|--:|--:|--:|--:|--:|---|']
dist = {k: float(np.median(np.hypot(*shapely.get_coordinates(u).T))) for k, u in zip(keys, U)}
for k in sorted(S, key=lambda k: dist.get(k, 1e6)):
    a = S[k]; v = VP.get(k, []); O.append(f'| {nm.get(k, k)} | {dist[k]:.0f} | {a[0]} | {a[1]} | {a[2]} | {a[4]} | {a[3]} | {len(v)} | {", ".join(sorted({q["shot"] for q in v if q["shot"]}))} |' if k in dist else f'| {k} | | {a[0]} | {a[1]} | {a[2]} | {a[4]} | {a[3]} | | |')
if VP.get('воздушные и дворы'): O += ['', '## Воздушные точки и дворы', '']+[f'- {q["shot"]}: {q["note"] or "домов "+str(len(q["houses"]))}' for q in VP['воздушные и дворы']]
open(_ROOT+'/PROGRESS.md', 'w', encoding='utf8').write('\n'.join(O)+'\n'); print(f'домов {tot[0]}, осмотрено {tot[1]}, обмерено {tot[2]}, крыш {tot[3]}, улиц {len(S)}')
