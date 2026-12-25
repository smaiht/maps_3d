"""Точка панорамы -> x,y и вид для shot.py.  vid.py "lon,lat,азимут,наклон[,угол]" или ссылка Яндекса; высота камеры hc=2.5, у воздушных 95"""
import re, sys, urllib.parse, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import views
def view(s):
    """-> lon, lat, азимут, наклон, угол, воздушная ли"""
    if 'panorama' not in s: v = [float(q) for q in s.split(',')]; return (*v[:4], v[4] if len(v) > 4 else 117.2, False)
    s = urllib.parse.unquote(s); g = lambda k: [float(q) for q in re.search(r'panorama\['+k+r'\]=([-\d.,]+)', s)[1].split(',')]; return (*g('point'), *g('direction'), g('span')[0], 'panorama[air]=true' in s)
def shot(q, name, h=None, hw=None):
    """-> (x, y, азимут), строка вида для shot.py"""
    lon, lat, az, pt, fv, air = view(q); h = h or (95. if air else 2.5); x, y = (lon-46.3034)*54514.63, (lat-60.7603)*111425.064; J = views.load(); k = f'{lon:.6f},{lat:.6f},{az:.0f}'
    c = (J.get(k) or J.get(k+f'/{fv:.0f}') or next((v for w, v in J.items() if w.startswith(k.rsplit(',', 1)[0]) and v.get('cam')), {})).get('cam') or (0, 0); x += c[0]; y += c[1]
    return (x, y, az), f'{name}:{x:.1f},{y:.1f},+{h},{az},{pt},{fv}'+(f',{hw}' if hw else '')
if __name__ == '__main__': (x_, y_, _), s_ = shot(sys.argv[1], sys.argv[2], next((float(a[3:]) for a in sys.argv[3:] if a.startswith('hc=')), None)); print(f'{x_:.1f},{y_:.1f} {s_}')
