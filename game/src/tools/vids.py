"""Наши кадры с тех же точек, что и панорамы: vids.py ИМЯ РАДИУС "точка1" "точка2" ... или файл улицы obmer/УЛИЦА.txt (все её точки с земли)   -> out/vid_ИМЯ1.jpg ... и общий лист out/sheet_ИМЯ.jpg
Точки сами делятся на группы: у каждой свой кусок сцены, поэтому улицу любой длины можно проверить одной командой.
Дома и земля считаются одновременно, сцены групп параллельно (не больше трёх), рендер по одному: видеокарта одна."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import math, subprocess as sp, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
G, PY, OUT, OSM = _ROOT+'/game/src', sys.executable, _ROOT+'/out', _ROOT+'/work/ustyug.json'; CW = _ROOT+'/work/g'; GPU = threading.Lock(); t0 = time.time()


def run(a, log=None):
    r = sp.run([PY, *a], cwd=CW, capture_output=True, text=True); q = r.stdout+r.stderr
    if log: open(f'{CW}/{log}', 'w').write(q)
    if r.returncode: raise SystemExit(f'{a[0].split("/")[-1]}: '+q[-900:])
    return r.stdout


def groups(V, R):
    """Середина группы сдвинута на 30 м туда, куда смотрят: там и стоят дома."""
    Q = []
    for k, v in enumerate(V):
        a = math.radians(v[2]); p = (v[0]+30*math.sin(a), v[1]+30*math.cos(a))
        for g in Q:
            P = g[1]+[p]; c = [sum(q[i] for q in P)/len(P) for i in (0, 1)]
            if all(math.dist(c, q) < R*.6 for q in P): g[0].append(k); g[1].append(p); g[2] = c; break
        else: Q.append([[k], [p], list(p)])
    return Q


def main(a):
    import vid; n, R = a[0], float(a[1]); V = []; S = []
    P = []
    for q in a[2:]:
        f = next((w for w in (q, _ROOT+'/'+q) if _os.path.isfile(w)), None); P += [' '.join(l.split()[1:2]+[w for w in l.split() if w.startswith('кадр=')]) for l in open(f, encoding='utf8') if l.startswith('точка ') and 'сверху' not in l and 'google' not in l] if f else [q]
    for k, q in enumerate(P):
        if q.startswith('шар:'):                                                            # шар:lon,lat,высота,азимут по местности,наклон,угол: вид с аэропанорамы, центр куска там, куда смотрит
            lo, la, hh, az, pt, fv = map(float, q[4:].split(',')); x, y = (lo-46.3034)*54514.63, (la-60.7603)*111425.064; d = hh/math.tan(math.radians(-pt))-30
            V.append((x+d*math.sin(math.radians(az)), y+d*math.cos(math.radians(az)), az)); S.append(f'{n}{k+1}:{x:.1f},{y:.1f},+{hh:g},{az},{pt},{fv},.5'); continue
        q, _, fr = q.partition(' кадр='); w, _, h = fr.partition('x'); o = vid.shot(q, f'{n}{k+1}', hw=round(int(h)/int(w), 4) if h else None); V.append(o[0]); S.append(o[1])
    Q = groups(V, R); C = [f'{g[2][0]:.1f},{g[2][1]:.1f},{R:g}' for g in Q]
    with ThreadPoolExecutor(2) as ex: L = [ex.submit(run, [G+'/bldg.py', OSM, 'w', '--near', *C]), ex.submit(run, [G+'/ground.py', OSM, 'w', '--obs'], 'ground_obs.log')]; print(L[0].result().strip()[-120:]); L[1].result()
    print(f'дома и земля {time.time()-t0:.0f} с, групп {len(Q)}')
    def one(j):
        f = f'{OUT}/kadr_{n}_{j}.blend'; run([G+'/blend.py', 'w', _ROOT+'/work/tx', _ROOT+'/work/trees3', f, '--osm', OSM, '--around', C[j]], f'scene_{j}.log')
        with GPU: o = run([G+'/shot.py', f, OUT+'/vid', '1200', '423', '12', *[S[k] for k in Q[j][0]], '--gpu', *([] if _os.environ.get('FINE') else ['--draft'])])
        for q in (f, f+'1'): _os.path.exists(q) and _os.remove(q)
        return ' '.join(l.strip() for l in o.splitlines() if l.endswith(' с'))
    with ThreadPoolExecutor(min(3, len(Q))) as ex: [print(q) for q in ex.map(one, range(len(Q)))]
    from PIL import Image
    for l in range(0, len(V), 10):                                                          # на листе 10 видов, мельче не разглядеть
        I = [Image.open(f'{OUT}/vid_{n}{k+1}.jpg') for k in range(l, min(l+10, len(V)))]; w = I[0].width; I = [i.resize((w, round(i.height*w/i.width))) for i in I]; h = max(i.height for i in I); m = (len(I)+1)//2; s = Image.new('RGB', (w*2, h*m), '#222')
        for k, i in enumerate(I): s.paste(i, (w*(k % 2), h*(k//2)))
        s.resize((2000, round(2000*h*m/(w*2)))).save(f'{OUT}/sheet_{n}{"" if len(V) <= 10 else "_"+str(l//10+1)}.jpg', quality=88)
    print(f'листы out/sheet_{n}*.jpg, всего {time.time()-t0:.0f} с')


if __name__ == '__main__': main(sys.argv[1:])
