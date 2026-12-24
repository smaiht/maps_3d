# высота земли и ближайшие дороги у точки: near.py LON LAT [радиус]
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, numpy as np
from shapely.geometry import LineString, Point; from scipy.ndimage import map_coordinates
lon,lat=map(float,sys.argv[1:3]); R=float(sys.argv[3]) if len(sys.argv)>3 else 40
x=(lon-46.3034)*54514.63; y=(lat-60.7603)*111425.064; H=np.load(_ROOT+'/work/g/w/relief.npy',mmap_mode='r'); print('z %.1f'%H[int(round(y+3072)),int(round(x+3584))], 'x,y',round(x),round(y))
d=json.load(open(_ROOT+'/work/ustyug.json')); p=Point(x,y)
for e in d['elements']:
    t=e.get('tags') or {}
    if e['type']=='way' and t.get('highway'):
        g=LineString([((q['lon']-46.3034)*54514.63,(q['lat']-60.7603)*111425.064) for q in e['geometry']])
        if g.distance(p)<R: print(e['id'],t.get('name'),t['highway'],t.get('surface'),round(g.length),'м; до точки',round(g.distance(p),1))
