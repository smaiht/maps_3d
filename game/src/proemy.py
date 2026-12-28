"""Проёмы на своих местах: ни одно окно не висит вне стены и не нарисовано дважды.
Дом бывает обмерен с нескольких точек, и у каждой своя ошибка масштаба. Раньше записи всех точек складывались на одну стену:
окна двоились, а верхний ряд ошибочной точки повисал в воздухе над карнизом. Здесь на каждую стену выбирается лучшая точка, остальные только дополняют её.
  one_view: по одной записи на проём;  taller: карниз не ниже верхнего ряда окон;  inside: ничего вне стены и крыши
замечания [(что, вид, сколько метров или штук)]
Замечания копит bldg.py в сведениях о доме, считает их tools/okna.py (./u okna)."""
import math
import numpy as np
WIN, DOOR = 'wWane', 'dDG'


def roof_top(shape, body, H, pitch, mrr, mono=None):
    """Высота низа кровли над точкой стены: на фронтоне выше карниза, у вальмы и плоской ровно карниз."""
    if shape in ('gable', 'gambrel'):
        c, u, v, L, W = mrr(body)
        def top(p):
            q = max(0., W/2-abs(float((np.asarray(p)-c)@v)))
            if shape == 'gable': return H+q*pitch
            k = W/2*.42; return H+W/2*pitch*(.66*min(1., q/k)+.34*max(0., q-k)/max(W/2-k, .01))
        return top
    if shape == 'mono' and mono: c, u, v, L, W = mono; return lambda p: H+max(0., float((np.asarray(p)-c)@v)+W/2)*pitch
    return lambda p: H


def cam(v):
    """Камера вида в местных метрах города."""
    try: a = v.replace('google', '').replace('сверху', '').split('/')[0].split(','); return np.array([(float(a[0])-46.3034)*54514.63, (float(a[1])-60.7603)*111425.064])
    except (ValueError, IndexError): return None


def lap(a0, a1, b0, b1): return min(a1, b1)-max(a0, b0)


def rows_of(Q):
    """Ряды окон по высоте середины: [(середина, низ, высота, ширина, [x...])]"""
    R = []
    for x, o in sorted(Q, key=lambda q: q[1]['y']+q[1]['h']/2):
        m = o['y']+o['h']/2
        if R and m-np.mean([q[1]['y']+q[1]['h']/2 for q in R[-1]]) < .8: R[-1].append((x, o))
        else: R.append([(x, o)])
    return [(float(np.median([o['y']+o['h']/2 for _, o in q])), float(np.median([o['y'] for _, o in q])), float(np.median([o['h'] for _, o in q])), float(np.median([o['w'] for _, o in q])), q) for q in R]


def score(Q, w, H, top, c0):
    """Насколько виду можно верить: окна внутри стены, обычных размеров, стена видна прямо. Меньше лучше."""
    out = np.mean([o['y']+o['h'] > top(w.o+w.t*min(max(x, 0), w.L))+.25 or o['y'] < -1.6 for x, o in Q]); W = [o for _, o in Q if o['k'] in 'wa'] or [o for _, o in Q]
    s = 3*out+abs(math.log(max(.05, float(np.median([o['h'] for o in W])))/1.6))+.6*abs(math.log(max(.05, float(np.median([o['w'] for o in W])))/1.15)); c = cam(Q[0][1].get('v', ''))
    if c is not None: d = c-c0-(w.o+w.t*w.L/2); s += .8*(1-max(0., float(d@w.n))/max(float(np.hypot(*d)), .1))
    return s-.02*min(len(Q), 15)


def facing(ops, H):
    """Куда глядит фронтон: азимут стены, на которой чердачное окно стоит целиком выше карниза."""
    A = [o['a'] for o in ops if o['k'] in 'wa' and o['y'] > H-.35 and o['y']+o['h'] > H+.45]; return max(set(A), key=A.count) if A else None


def taller(MS, WS, H, top, known):
    """Карниз не бывает ниже окон верхнего ряда: на сколько поднять стену. Одинокое чердачное окно не в счёт."""
    need = H
    for k, Q in MS.items():
        w = WS[k]
        for m, y, h, ww, A in rows_of([q for q in Q if q[1]['k'] in 'wa']):
            A = [(x, o) for x, o in A if top(w.o+w.t*min(max(x, 0.), w.L)) < H+.3]
            if A and y+h > H-.12 and (len(A) > 1 or y < H-.6): need = max(need, y+h+.25)
    return need if need-H < (1.25 if known else 1.6) else H


def one_view(MS, WS, H, top, c0):
    R, bad = {}, []
    for k, Q in MS.items():
        w = WS[k]; V = {}; rest = [q for q in Q if q[1]['k'] not in WIN]; keep = []
        for q in Q:
            if q[1]['k'] in WIN: V.setdefault(q[1].get('v', ''), []).append(q)
        for v in sorted(V, key=lambda v: score(V[v], w, H, top, c0)):
            q = V[v]; fit = {}
            if keep:                                                                     # вид спорит с лучшим: его ряды ставятся по рядам лучшего
                clash = [a for a in q if any(lap(a[0]-a[1]['w']/2, a[0]+a[1]['w']/2, b[0]-b[1]['w']/2, b[0]+b[1]['w']/2) > .3*min(a[1]['w'], b[1]['w']) and lap(a[1]['y'], a[1]['y']+a[1]['h'], b[1]['y'], b[1]['y']+b[1]['h']) > .3*min(a[1]['h'], b[1]['h']) for b in keep)]
                K, S = rows_of(keep), rows_of(q)
                if clash:
                    n0 = len(q); new = []
                    for j, (m, y, h, ww, A) in enumerate(S):
                        t = K[j] if len(K) == len(S) else min(K, key=lambda r: abs(r[0]-m)); same = len(K) == len(S) or abs(t[0]-m) < 1.1; xs = sorted(b[0] for b in t[4]); gap = np.median(np.diff(xs)) if len(xs) > 1 else 0.
                        for x, o in A:
                            if same and any(abs(x-b[0]) < max(.6*gap, (o['w']+b[1]['w'])/2+.15) for b in t[4]): continue
                            if any(lap(x-o['w']/2, x+o['w']/2, b[0]-b[1]['w']/2, b[0]+b[1]['w']/2) > .05 and lap(o['y'], o['y']+o['h'], b[1]['y'], b[1]['y']+b[1]['h']) > .05 for b in keep): continue
                            new.append((x, {**o, 'y': o['y']+t[1]-y, 'h': max(.3, o['h']+t[2]-h), 'w': o['w']*float(np.clip(t[3]/max(ww, .1), .6, 1.4))} if same and o['k'] in 'wa' else o))
                    bad.append(('двойные', v, n0-len(new))) if n0 > len(new) else None; q = new
            for x, o in q:                                                               # то же окно, записанное из одного вида дважды
                if any(b['k'] == o['k'] and b.get('v') == o.get('v') and abs(xb-x) < .25*o['w'] and lap(o['y'], o['y']+o['h'], b['y'], b['y']+b['h']) > .75*min(o['h'], b['h']) for xb, b in keep): bad.append(('повтор', v, 1)); continue
                keep.append((x, o))
        R[k] = keep+rest
    return R, bad


def apart(ok, bad):
    """Соседние окна не налезают друг на друга: чуть задели, подвинуть кромки; перекрылись сильно, оставить первое."""
    R = []
    for x, o in ok:
        if o['k'] in WIN:
            for j, (y, q) in enumerate(R):
                if q['k'] not in WIN: continue
                lx, lz = lap(x-o['w']/2, x+o['w']/2, y-q['w']/2, y+q['w']/2), lap(o['y'], o['y']+o['h'], q['y'], q['y']+q['h'])
                if lx < -.02 or lz < .02: continue
                if lx > .12 and lz > .12: bad.append(('налезают', o.get('v', ''), 1))
                if lx < .45*min(o['w'], q['w']): c = (lx+.14)/2; e = 1 if x > y else -1; o = {**o, 'w': o['w']-c}; x += e*c/2; R[j] = (y-e*c/2, {**q, 'w': q['w']-c})      # между окнами простенок
                elif lz < .45*min(o['h'], q['h']): up = o['y'] > q['y']; o, q = ({**o, 'y': o['y']+lz+.1, 'h': o['h']-lz-.1}, q) if up else (o, {**q, 'y': q['y']+lz+.1, 'h': q['h']-lz-.1}); R[j] = (y, q)
                else: bad.append(('двойные', o.get('v', ''), 1)); o = None; break
        if o: R.append((x, o))
    return R


def shut(x, b, xq, q):
    """Окно забито: накладка ровно по проёму, так записаны доски и фанера вместо стекла. Вывеска, задевшая окно, другого размера."""
    return b['k'] == 'b' and abs(x-xq) < .15 and abs(b['w']-q['w']) < .25*q['w'] and abs(b['y']-q['y']) < .2 and abs(b['h']-q['h']) < .25*q['h']


def inside(MS, WS, H, top):
    """Чего крыша не накрывает, того на стене нет: чердачное окно уходит под скат, на вальмовой крыше становится чердачным домиком, остальное обрезается по карнизу."""
    R, bad = {}, []
    for k, Q in MS.items():
        w = WS[k]; ok = []
        for x, o in [q for q in Q if q[1]['k'] in WIN+DOOR]:
            a, b = x-o['w']/2, x+o['w']/2; g = max(-a, b-w.L)
            t = min(top(w.o+w.t*min(max(c, 0.), w.L)) for c in (x-o['w']*.4, x+o['w']*.4)); up = o['y']+o['h']-t; v = o.get('v', '')
            if g > .5*o['w']: bad.append(('мимо стены', v, round(g, 2))); continue
            if o['k'] in DOOR:
                if o['y'] > max(t, H)-.8: bad.append(('над крышей', v, round(up, 2))); continue
            elif up > .02:
                if o['y'] >= H-.15 or up > .35*o['h']:                                       # чердачное чуть сдвинуть под скат, а чего крыша не накрывает, того на доме нет
                    m = t-.12-o['h']
                    if t > H+.5 and up < .9 and m > H-.6: o = {**o, 'y': m}
                    elif t < H+.3 and o['k'] in 'wa' and H-.7 < o['y'] < H+1.2 and up < 2.4 and w.L > 3: bad.append(('домиком', v, 1)); d = {**o, 'k': 'M', 'y': H, 'h': min(1.7, max(1.1, o['h']+.35)), 'w': min(2.4, max(1.3, o['w']*1.5))}; d.pop('c', None); o = d
                    elif t-o['y'] > .7 and o['h'] < 4.5 and up < .75*o['h']: o = {**o, 'h': t-.12-o['y']}; bad.append(('выше карниза', v, round(up, 2)))
                    else: bad.append(('над крышей', v, round(up, 2))); continue
            ok.append((x, o))
        ok = apart(ok, bad)
        dec = [q for q in Q if q[1]['k'] not in WIN+DOOR]; over = lambda x, o, z0, z1: any(p is not o and p['k'] in 'bAVMU' and lap(x-o['w']/2, x+o['w']/2, xp-p['w']/2, xp+p['w']/2) > .3*min(o['w'], p['w']) and z0 < p['y'] < z1 for xp, p in dec)
        for x, o in dec:                                                                 # лопатки и пояса: выше карниза только то, что стоит на аттике или парапете
            t = top(w.o+w.t*min(max(x, 0.), w.L)); up = o['y']+o['h']-t; v = o.get('v', '')
            if o['k'] == 'b' and up > .1 and o['y'] < t-1 and not over(x, o, t-.5, t+.6): bad.append(('лопатка над крышей', v, round(up, 2))) if up > .3 else None; o = {**o, 'h': t-o['y']-.02}
            elif o['k'] in 'bstR' and o['y'] > t+.25 and not any(p is not o and p['k'] in 'bAVMUW' and p['y'] < o['y']+.1 and p['y']+p['h'] > o['y']-.25 and lap(x-o['w']/2, x+o['w']/2, xp-p['w']/2, xp+p['w']/2) > .2*o['w'] for xp, p in dec):
                if o['k'] == 'b' and o['h'] < .8 and up < 1.6: o = {**o, 'y': t-o['h']-.02}
                else: bad.append(('украшение над крышей', v, round(up, 2))); continue
            if o['k'] in 'btPR':                                                         # пояс, крыльцо, перила не длиннее стены: у угла не дальше своего выноса
                e = o.get('d', .06)*(.55 if o['k'] == 'b' and str(o.get('s', '')) == '-' else 1)+.02; a, b = max(x-o['w']/2, -e), min(x+o['w']/2, w.L+e)
                if b-a < o['w']-.3: bad.append(('за углом', v, round(o['w']-b+a, 2)))
                if b-a < .05: continue
                x, o = (a+b)/2, {**o, 'w': b-a}
            if o['k'] in 'bt' and (o['k'] == 't' or .06 < o.get('d', .06) < .4) and any(q['k'] in 'wWa' and max(0., lap(x-o['w']/2, x+o['w']/2, xq-q['w']/2, xq+q['w']/2))*max(0., lap(o['y'], o['y']+o['h'], q['y'], q['y']+q['h'])) > .2*q['w']*q['h'] and not shut(x, o, xq, q) for xq, q in ok): bad.append(('щит на окне', v, 1))
            ok.append((x, o))
        R[k] = ok
    return R, bad
