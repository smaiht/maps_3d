"""Журнал просмотренных точек, game/data/views.json: откуда, когда снято, что записано.  Пишут fas.py (сам) и команда
  ./u seen "lon,lat,азимут,наклон" 2025-08 "что видел"     для точек, где только посмотрел;   ./u seen    показать последние"""
import datetime, json, os, sys
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/views.json')
def load(): return json.load(open(F, encoding='utf8')) if os.path.exists(F) else {}
def log(lon, lat, az, pt, shot, houses=(), note='', kind='street', key=None, cam=None):
    J = load(); k = key or f'{lon:.6f},{lat:.6f},{az:.0f}'; e = J.setdefault(k, {}); e.pop('cam', 0); e.update(cam=cam) if cam and any(cam) else None; e.update(pt=pt, kind=kind, shot=shot or e.get('shot', ''), seen=datetime.date.today().isoformat()); e['houses'] = sorted({*e.get('houses', []), *map(str, houses)}); e['note'] = note or e.get('note', ''); json.dump(J, open(F, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
if __name__ == '__main__':
    if len(sys.argv) < 2: [print(k, v['shot'], v['kind'], 'домов', len(v['houses']), v['note']) for k, v in sorted(load().items(), key=lambda q: q[1]['seen'])[-25:]]
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from vid import view; lon, lat, az, pt, _, air = view(sys.argv[1]); log(lon, lat, az, pt, sys.argv[2], note=sys.argv[3] if len(sys.argv) > 3 else '', kind='air' if air else 'street'); print('записано')
