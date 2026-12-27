"""Не пропало ли что-то из обмера перед коммитом.  ./u poteri [КОММИТ=HEAD]
Сравнивает game/data с прошлым коммитом: дома с окнами и число элементов по улицам, записи земли, контуры, цвета. Убыль без причины печатается и даёт код 1.
Причина бывает одна: в game/data/obmer в этом коммите изменился или убран сам вид, с которого записан пропавший элемент. Отдельно, без сравнения с прошлым: в файле улицы у вида есть
проёмы, а в facades.json от него пусто. Значит, прогон fas оборвался: повторить ./u fas для этого файла."""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, re, glob, subprocess, collections
WALL = re.compile(r'^(?:[wWandDGebstRPUIAVM]|bb)(?:[#=^:!]|[-\d])')                         # элементы, которые ложатся на стену дома


def key_of(p):
    v = [float(q) for q in p.split(':')[-1].split(',')]
    if p.startswith('сверху:'): return f'сверху {v[0]:.6f},{v[1]:.6f}'
    return ('google ' if p.startswith('google:') else '')+f'{v[0]:.6f},{v[1]:.6f},{v[2]:.0f}'+(f'/{v[4]:.0f}' if len(v) > 4 and v[4] < 110 else '')


def blocks(texts):
    """Вид -> его строки, по всем файлам улиц."""
    B = collections.defaultdict(list)
    for t in texts:
        k = None
        for l in t.split('\n'):
            l = l.split('//')[0].strip()
            if l.startswith('точка '): k = key_of(l.split()[1]); B[k].append(' '.join(l.split()[1:]))
            elif l.startswith('дом '): continue
            elif l and k: B[k].append(l)
    return B


def openings(rows):
    """Сколько элементов стен записано в строках вида, по домам."""
    n, i = collections.Counter(), None
    for w in ' '.join(rows).split():
        if w[0] == '@': i = w[1:]
        elif i and WALL.match(w): n[i] += 1+w.count('+')
    return n


def main():
    rev = sys.argv[1] if len(sys.argv) > 1 else 'HEAD'; git = lambda *a: subprocess.run(['git', '-C', _ROOT, *a], capture_output=True, text=True, encoding='utf8')
    old = lambda f: json.loads(git('show', f'{rev}:game/data/{f}').stdout or '{}'); new = lambda f: json.load(open(f'{_ROOT}/game/data/{f}', encoding='utf8')); bad = 0
    names = [f for f in git('ls-tree', '-r', '--name-only', rev, 'game/data/obmer').stdout.split('\n') if f]
    A = blocks(git('show', f'{rev}:{f}').stdout for f in names); B = blocks(open(f, encoding='utf8').read() for f in sorted(glob.glob(_ROOT+'/game/data/obmer/*.txt'))); same = {k for k in A if A[k] == B.get(k)}
    FA, FB = old('facades.json'), new('facades.json')
    by = lambda F: collections.Counter((i, o.get('v')) for i, e in F.items() for o in e.get('o', []))
    a, b = by(FA), by(FB); lost = set(); st = collections.defaultdict(lambda: [set(), 0, 0]); why = collections.Counter()
    try: import pickle; sys.path[:0] = [_ROOT+'/game/src', _ROOT+'/src']; import bldg; street = {str(q['id']): q['t'].get('addr:street', '') for q in bldg.net(_ROOT+'/work/g/w')['B']}
    except Exception: street = {}
    for (i, v), n in sorted(a.items(), key=str):
        d = n-b.get((i, v), 0)
        if d <= 0: continue
        if v in same: lost.add(v); s = st[street.get(i.split('/')[0], '') or 'без улицы']; s[0].add(i); s[1] += d
        else: why['изменён или убран вид'] += d
    for s, (ids, n, _) in sorted(st.items(), key=lambda q: -q[1][1]): bad += n; print(f'ПРОПАЛО {s}: домов {len(ids)}, элементов {n}: {", ".join(sorted(ids)[:12])}{" ..." if len(ids) > 12 else ""}')
    seen = collections.Counter(o.get('v') for e in FB.values() for o in e.get('o', []))
    for k, rows in B.items():
        n = openings(rows)
        if n and not seen.get(k) and not k.startswith('сверху'): bad += sum(n.values())*(k not in lost); print(f'ПУСТО {k}: в файле {sum(n.values())} элементов у домов {", ".join(list(n)[:6])}, в данных ни одного')
    for f in ('ground.json', 'outlines.json', 'survey.json', 'zemlya.json'):
        X, Y = old(f), new(f); g = [k for k in X if k not in Y and (f != 'ground.json' or k in same)]
        if f == 'zemlya.json': g = [k for k in g if str(X[k].get('v', '')) in same or not X[k].get('v')]
        if g: bad += len(g); print(f'ПРОПАЛО в {f}: {len(g)}: {", ".join(map(str, g[:8]))}{" ..." if len(g) > 8 else ""}')
    h = lambda F: sum(any(o['k'][0] in 'wWandDGe' for o in e.get('o', [])) for e in F.values())
    print(f'домов с окнами {h(FA)} -> {h(FB)}, элементов {sum(a.values())} -> {sum(b.values())}, убрано вместе с видами {sum(why.values())}, пропало без причины {bad}')
    j = _ROOT+'/work/fas_idet.json'
    if _os.path.exists(j): bad += 1; print('ОБОРВАН прогон fas:', json.load(open(j, encoding='utf8'))['file'], '- повторить его')
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
