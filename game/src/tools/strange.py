"""Обмеренные дома с подозрительными числами: что проверить глазами. Ничего не меняет.
  strange.py            весь город
  strange.py УЛИЦА.txt  только дома этого файла обмера; с файлом ещё печатает РАЗМЕР и ДВАЖДЫ из fas
Полуподвал с окнами ниже пола и лоджия шире 3 м бывают настоящими, поэтому это список на проверку, а не ошибки."""
import json, os, re, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))


def odd(f):
    w = [o for o in f['o'] if o['k'] == 'w']; r = []; H = f.get('H')
    if H is not None and H < 1.75: r.append(f'карниз {H} м: рельеф под домом завышен, попробовать F-.7')
    lo = min((o['y'] for o in w), default=1)
    if lo < -.35: r.append(f'окно ниже пола на {-lo:.1f} м: полуподвал или нужен F-')
    if H is not None and 1.75 <= H < 2.2 and lo < .15: r.append(f'карниз {H} м и окно у пола: скорее всего нужен F-.6')
    big = [f"{o['w']} x {o['h']}" for o in w if o['w'] > 3.2 or o['h'] > 3 or o['w'] < .25 or o['h'] < .25]
    if big: r.append('размер окна '+', '.join(sorted(set(big))[:3]))
    return r


def main(a):
    F = json.load(open(ROOT+'/game/data/facades.json', encoding='utf8')); ids = None
    if a:
        p = a[0] if os.path.exists(a[0]) else f'{ROOT}/game/data/obmer/{a[0]}'; ids = set(re.findall(r'@(-?\d+(?:/\d+)?)', open(p, encoding='utf8').read()))
    R = [(k, r, next((o['v'] for o in f['o'] if 'v' in o), '')) for k, f in F.items() if (ids is None or k in ids) and (r := odd(f))]
    for k, r, v in R: print(f'{k:>12}  {"; ".join(r)}   [{v}]')
    print(f'на проверку {len(R)} из {len(F) if ids is None else len(ids & set(F))} обмеренных')
    if a:
        t = subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__))+'/fas.py', p, '?'], capture_output=True, text=True).stdout
        for l in dict.fromkeys(l for l in t.splitlines() if 'РАЗМЕР' in l or 'ДВАЖДЫ' in l or 'ВНИМАНИЕ' in l): print(l)


if __name__ == '__main__': main(sys.argv[1:])
