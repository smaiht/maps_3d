"""Журнал точек панорамы: какие закрыты полным кругом, чего на каждой ещё не хватает. Пишет game/data/tochki.json и TOCHKI.md.
   ./u tochka "ДОЛГ,ШИР" закрыта "Красная 9 и 11, Коммунальная 37" "чего не хватает" [съёмка]
   ./u tochka "ДОЛГ,ШИР" открыта "что видно" "что осталось"
   ./u tochka                                     показать все
Закрыта значит: осмотрен весь круг, всё заметное на обеих сторонах стоит в веб-версии, остаток мелкий и записан."""
import sys, os, json, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); J, M = R+'/game/data/tochki.json', R+'/TOCHKI.md'


def main():
    d = json.load(open(J, encoding='utf8')) if os.path.exists(J) else {}; a = sys.argv[1:]
    if a:
        assert a[1] in ('закрыта', 'открыта'), __doc__; lon, lat = (float(v) for v in a[0].split(',')[:2]); k = f'{lon:.6f},{lat:.6f}'
        d[k] = dict(что=a[2], итог=a[1], осталось=a[3] if len(a) > 3 else '', съёмка=a[4] if len(a) > 4 else '2025-08', день=time.strftime('%d.%m.%Y')); json.dump(d, open(J, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    n = sum(v['итог'] == 'закрыта' for v in d.values())
    t = f'# Точки панорамы: весь круг\n\nПишет `./u tochka`, руками не править. Закрыта: осмотрен весь круг, обе стороны улицы сверены с веб-версией с той же точки (`./u krug`). Закрыто {n} из {len(d)} начатых.\n\n| Точка | Что вокруг | Итог | Чего не хватает | Съёмка | Сверено |\n|---|---|---|---|---|---|\n'
    t += ''.join(f"| {k} | {v['что']} | {v['итог']} | {v['осталось'] or 'ничего заметного'} | {v['съёмка']} | {v['день']} |\n" for k, v in sorted(d.items(), key=lambda q: tuple(-float(x) for x in q[0].split(','))[::-1]))
    open(M, 'w', encoding='utf8').write(t); print(t if not a else f'{k}: {a[1]}; закрыто {n} из {len(d)}')


main()
