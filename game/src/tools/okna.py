"""Окна вне стен и двойные окна по всему городу.
  okna.py [СКОЛЬКО]   строит обмеренные дома заново и считает, что в обмере противоречит стене; потом смотрит готовый меш всех домов
Первая часть: ошибки записей, их сборка уже не рисует (src/proemy.py), но запись надо поправить. Вторая: стекло, над которым нет крыши, то есть висящее в воздухе; тут должен быть ноль.
Код возврата 1, если стало хуже порогов game/data/okna_lim.json. Подробно в work/okna.json."""
import collections, json, os, pickle, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); G = f'{ROOT}/game/src'; sys.path.insert(0, G)
D, LIM = f'{ROOT}/work/g/w', f'{ROOT}/game/data/okna_lim.json'


def faces(m, *names):
    """Грани меша с нужными материалами, список массивов точек."""
    k = {i for i, q in enumerate(m['mats']) if q in names}; e = np.cumsum(m['n']); b = e-m['n']; return [m['v'][b[j]:e[j]] for j in np.nonzero(np.isin(m['mi'], list(k)))[0]] if k else []


def bare(m):
    """Стёкла, над которыми (на 0.3 м внутрь от стены) нет ни одной грани дома: висят в воздухе."""
    gl = faces(m, 'glass')
    if not gl: return []
    e = np.cumsum(m['n']); b = e-m['n']; T = []
    v, n_ = m['v'], m['n'].astype(int); T = np.concatenate([np.stack([v[b[q]], v[b[q]+j], v[b[q]+j+1]], 1) for j in range(1, int(n_.max())-1) for q in (n_ > j+1,)])
    d = (T[:, 1, 0]-T[:, 0, 0])*(T[:, 2, 1]-T[:, 0, 1])-(T[:, 1, 1]-T[:, 0, 1])*(T[:, 2, 0]-T[:, 0, 0]); T, d = T[abs(d) > 1e-4], d[abs(d) > 1e-4]; out = []
    for f in gl:
        c = f.mean(0); n = np.cross(f[1]-f[0], f[2]-f[0])[:2]; L = np.hypot(*n)
        if L < 1e-6: continue
        ok = False
        for s in (-.3, .3, -.1, .1):
            p = c[:2]+n/L*s; r = p-T[:, 0, :2]; e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; a = (r[:, 0]*e2[:, 1]-r[:, 1]*e2[:, 0])/d; h = (e1[:, 0]*r[:, 1]-e1[:, 1]*r[:, 0])/d; z = T[:, 0, 2]+a*e1[:, 2]+h*e2[:, 2]; ok = ok or bool(((a >= -1e-3) & (h >= -1e-3) & (a+h <= 1.001) & (z > c[2])).any())
        if not ok: out.append([round(float(q), 1) for q in c])
    return out


def main(a):
    import bldg; os.chdir(f'{ROOT}/work/g'); bldg.init('w', f'{ROOT}/work/ustyug.json'); F = json.load(open(f'{ROOT}/game/data/facades.json')); ids = sorted({int(k.split('/')[0]) for k in F}); H = pickle.load(open(f'{D}/houses.pkl', 'rb')); R, air = {}, {}
    own = {k for k in pickle.load(open(f'{D}/detail.pkl', 'rb')) if isinstance(k, int)} if os.path.exists(f'{D}/detail.pkl') else set()      # построены кодом: их обмер в модель не идёт
    ids_ = [i for i in ids if i in bldg.G_['B'] and i not in own]; ids = [i for i in ids if i not in own]
    with ProcessPoolExecutor(4, mp_context=get_context('spawn'), initializer=bldg.init, initargs=('w', f'{ROOT}/work/ustyug.json')) as ex:
        for i, r in ex.map(bldg.one, ids_, chunksize=10):
            if isinstance(r, str): print('ОШИБКА', i, r[-200:]); continue
            H[i] = r; q = r['info'].get('okna')
            if q: R[i] = q
    for i, r in H.items():
        q = bare(r['lods'][0]) if i not in bldg.G_['LM'].CHURCHES and r['info'].get('shape') != 'none' else []
        if q: air[i] = q
    N = {f'домов: {k}': len({i for i, q in R.items() if any(x[0] == k for x in q)}) for k in ('налезают', 'щит на окне', 'двойные', 'повтор', 'над крышей', 'выше карниза', 'мимо стены', 'домиком', 'карниз поднят', 'лопатка над крышей', 'украшение над крышей', 'за углом')}; N['домов со стеклом в воздухе'] = len(air); N['стёкол в воздухе'] = sum(map(len, air.values()))
    L = json.load(open(LIM)) if os.path.exists(LIM) else {}; worse = [k for k, v in N.items() if k in L and v > L[k]]
    print(f'обмерено {len(ids)}, всего домов {len(H)}'); [print(f'  {k:30} {v}'+(f'   ХУЖЕ, было {L[k]}' if k in worse else '')) for k, v in N.items()]
    n = int(a[0]) if a else 12; W = sorted(R, key=lambda i: -sum(x[2] if x[0] == 'двойные' else 3 for x in R[i]))
    for i in W[:n]: c = collections.Counter(); [c.update({(x[0], x[1]): x[2] if x[0] == 'двойные' else 1}) for x in R[i]]; print(f"  {i} {H[i]['o'][0]:.0f},{H[i]['o'][1]:.0f}: "+'; '.join(f'{k} {v} из {q}' for (k, q), v in c.most_common(4)))
    for i in list(air)[:n]: print(f"  В ВОЗДУХЕ {i} {H[i]['o'][0]:.0f},{H[i]['o'][1]:.0f} вид {H[i]['info']['kind']}: {len(air[i])} стёкол, {air[i][0]}")
    json.dump(dict(n=N, dom=R, air=air), open(f'{ROOT}/work/okna.json', 'w'), ensure_ascii=False, indent=0, default=float)
    if '--порог' in sys.argv: json.dump(N, open(LIM, 'w'), ensure_ascii=False, indent=1)
    return 1 if worse else 0


if __name__ == '__main__': sys.exit(main([q for q in sys.argv[1:] if q[0] != '-']))
