"""Просмотр города для страницы по ссылке: мелкие плитки out/web/data складываются в пачки до 6 МБ, вместе с картинками меньше двухсот файлов вместо 1800.
  ./u web выложить            после ./u web строить: out/web_pub и список, что изменилось с прошлой выкладки (web/vylozheno.json в git)
  ./u web выложено            отметить выложенным: после удачной публикации, потом закоммитить web/vylozheno.json
Имена пачек постоянные, поэтому обновление это замена файлов с тем же путём. Лимиты страницы: 32 МБ на файл, 64 МБ и 256 файлов за вызов: список уже разбит на вызовы."""
import os, sys, gzip, json, glob, hashlib, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); W, P, LOG = ROOT+'/out/web', ROOT+'/out/web_pub', ROOT+'/web/vylozheno.json'; CAP = 6_000_000
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def groups(tiles):
    """Соседние плитки одного вида вместе: квадраты 8, 4, 2, 1, пока пачка не больше CAP."""
    out = {}
    def cut(kind, i, j, n):
        q = {k: v for k, v in tiles.items() if k[0] == kind and i <= int(k[1:].split('_')[0]) < i+n and j <= int(k[1:].split('_')[1]) < j+n}
        if not q: return
        if n == 1 or sum(v['z'] for v in q.values()) <= CAP: out[f'{kind}{i}_{j}_{n}.bin'] = [v['f'] for _, v in sorted(q.items())]; return
        for a in (0, n//2):
            for b in (0, n//2): cut(kind, i+a, j+b, n//2)
    for kind in 'gabm':
        for i in range(0, 32, 8):
            for j in range(0, 32, 8): cut(kind, i, j, 8)
    return out


def main():
    if sys.argv[1:] == ['выложено']: json.dump({os.path.relpath(p, P): sha(p) for p in sorted(glob.glob(P+'/**', recursive=True)) if os.path.isfile(p)}, open(LOG, 'w'), indent=0); print('отмечено'); return
    idx = json.load(open(W+'/data/index.json', encoding='utf8')); shutil.rmtree(P, ignore_errors=True); os.makedirs(P+'/data'); G = groups(idx['tiles'])
    G['obshee.bin'] = [idx[k]['f'] for k in ('far', 'trees', 'points', 'height', 'houses')]; pack = {}; pics = sorted({idx['top'], *idx['col'], *idx['nor']})
    for name, files in G.items():
        at = 0
        z = []
        for f in files: b = open(f'{W}/data/{f}', 'rb').read(); z.append(b); pack[f] = [name, at, len(b)]; at += len(b)
        open(f'{P}/data/{name}', 'wb').write(gzip.compress(b''.join(z), 9, mtime=0))      # второй раз поверх сжатых плиток: ещё минус 11 %, одна версия страницы держит не больше 256 МиБ
    for f in pics: os.makedirs(os.path.dirname(f'{P}/data/{f}'), exist_ok=True); shutil.copy(f'{W}/data/{f}', f'{P}/data/{f}')   # картинки только своими файлами .jpg: в пачке .bin страница их не принимает
    idx['pack'] = pack; idx['zip'] = 1; json.dump(idx, open(P+'/data/index.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    for f in ('index.html', 'app.js', 'style.css'): shutil.copy(f'{ROOT}/web/page/{f}', P)
    shutil.copytree(W+'/pkg', P+'/pkg'); old = json.load(open(LOG)) if os.path.exists(LOG) else {}; now = {os.path.relpath(p, P): p for p in sorted(glob.glob(P+'/**', recursive=True)) if os.path.isfile(p)}
    ch = [f for f, p in now.items() if old.get(f) != sha(p)]; calls, size = [[]], 0                # index.html и index.json последними: страница переключится, когда пачки уже на месте
    ch.sort(key=lambda f: (f in ('data/index.json', 'app.js', 'style.css', 'index.html'), f))
    for f in ch:
        z = os.path.getsize(now[f])
        if size+z > 60e6 or len(calls[-1]) >= 200: calls.append([]); size = 0
        calls[-1].append(f); size += z
    gone = [f for f in old if f not in now]
    print(f'файлов {len(now)}, {sum(os.path.getsize(p) for p in now.values())/1e6:.0f} МБ, самый большой {max(os.path.getsize(p) for p in now.values())/1e6:.1f} МБ; изменилось {len(ch)}, вызовов {len(calls) if ch else 0}, папка {P}')
    for n, c in enumerate(calls if ch else [], 1): print(f'вызов {n}, {sum(os.path.getsize(now[f]) for f in c)/1e6:.0f} МБ: {" ".join(c)}')
    if gone: print('убрать (remove):', ' '.join(gone))


if __name__ == '__main__': main()
