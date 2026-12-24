"""Точка панорамы -> x,y и вид для shot.py.  vid.py "lon,lat,азимут,наклон[,угол]" или ссылка Яндекса; высота камеры hc=2.5, у воздушных 95"""
import re, sys, urllib.parse
def view(s):
    """-> lon, lat, азимут, наклон, угол, воздушная ли"""
    if 'panorama' not in s: v = [float(q) for q in s.split(',')]; return (*v[:4], v[4] if len(v) > 4 else 117.2, False)
    s = urllib.parse.unquote(s); g = lambda k: [float(q) for q in re.search(r'panorama\['+k+r'\]=([-\d.,]+)', s)[1].split(',')]; return (*g('point'), *g('direction'), g('span')[0], 'panorama[air]=true' in s)
if __name__ == '__main__':
    lon, lat, az, pt, fv, air = view(sys.argv[1]); h = next((float(a[3:]) for a in sys.argv[3:] if a.startswith('hc=')), 95. if air else 2.5); x, y = (lon-46.3034)*54514.63, (lat-60.7603)*111425.064; print(f'{x:.1f},{y:.1f} {sys.argv[2]}:{x:.1f},{y:.1f},+{h},{az},{pt},{fv}')
