"""Одно место за одну команду: ./u mesto УЛИЦА.txt ИМЯ "точка1" "точка2" ...   (точка: долгота,широта,азимут,наклон,угол, как в файле)
Считает улицу (fas), печатает замечания только этих точек, потом кадры с них без деревьев: out/sheet_ИМЯ.jpg, рядом с панорамой сверять по нему.
С деревьями: ДЕРЕВЬЯ=1 ./u mesto ...   Полный ответ fas в work/fas.log. Без точек: замечания по всей улице, кадров нет."""
import os, re, subprocess as sp, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); T = os.path.dirname(os.path.abspath(__file__))
BAD = re.compile('ошибка|выше гор|мимо стены|РАЗМЕР|ДВАЖДЫ|ЗАНЯТ|ВНИМАНИЕ|не понимаю|нет такого')


def notes(log, heads):
    """Блоки ответа идут в том же порядке, что точки в файле."""
    k = -1; out = {}
    for l in log.splitlines():
        if l.startswith('точка'): k += 1; continue
        h = heads[k] if 0 <= k < len(heads) and 'ДВАЖДЫ' not in l else 'в конце'; m = re.search(r'расхождение до ([\d.]+)', l); e = re.search(r'по контуру ([-\d.]+)\.\.([-\d.]+), на экране ([-\d.]+)\.\.([-\d.]+)', l)
        if BAD.search(l) or (m and float(m[1]) > 4) or (e and max(abs(float(e[1])-float(e[3])), abs(float(e[2])-float(e[4]))) > 1.5): out.setdefault(h, []).append(l.strip()[:190])
    return out


def main(a):
    if not a: print(__doc__); return
    f = a[0] if os.path.isfile(a[0]) else f'{ROOT}/game/data/obmer/{os.path.basename(a[0])}'; heads = [l.split()[1] for l in open(f, encoding='utf8') if l.startswith('точка')]
    r = sp.run([sys.executable, T+'/fas.py', f], capture_output=True, text=True, cwd=ROOT+'/work/g'); log = r.stdout+r.stderr; open(ROOT+'/work/fas.log', 'w', encoding='utf8').write(log)
    if r.returncode: raise SystemExit('fas остановился, данные прежние:\n'+log[-1200:])
    P = a[2:]; near = lambda h: not P or h == 'в конце' or any(h.split(',')[:2] == p.split(',')[:2] and abs(float(h.split(',')[2])-float(p.split(',')[2])) < 2 for p in P if h.count(',') > 1); N = notes(log, heads); rest = 0
    for h, L in N.items():
        if near(h): print(h, *L, sep='\n   ')
        else: rest += len(L)
    print(log.strip().splitlines()[-1][:200]+(f'; замечаний у других точек {rest}, см. work/fas.log' if rest else '')); sys.stdout.flush()
    if P: sp.run([sys.executable, T+'/vids.py', a[1], '170', *[p if 'кадр=' in p or not p.endswith(',98.2') else p+' кадр=1536x768' for p in P]], cwd=ROOT+'/work/g', env={**os.environ, **({} if os.environ.get('ДЕРЕВЬЯ') else {'BEZ': 'деревья'})}, check=True)


if __name__ == '__main__': main(sys.argv[1:])
