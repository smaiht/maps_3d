# высоты вдоль улицы: prof.py "имя" [шаг]  (для сверки подъёмов с панорамой)
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, numpy as np
from shapely.geometry import LineString; from shapely.ops import linemerge
from scipy.ndimage import map_coordinates
d=json.load(open(_ROOT+'/work/ustyug.json')); H=np.load(_ROOT+'/work/g/w/relief.npy'); st=float(sys.argv[2]) if len(sys.argv)>2 else 25
ls=[]
for e in d['elements']:
    t=e.get('tags') or {}
    if e['type']=='way' and t.get('highway') and t.get('name')==sys.argv[1]:
        ls.append(LineString([((p['lon']-46.3034)*54514.63,(p['lat']-60.7603)*111425.064) for p in e['geometry']]))
m=linemerge(ls) if len(ls)>1 else ls[0]
for g in (m.geoms if hasattr(m,'geoms') else [m]):
    P=np.array([g.interpolate(s).coords[0] for s in np.arange(0,g.length,st)]); z=map_coordinates(H,[P[:,1]+3072,P[:,0]+3584],order=1)
    print('---',round(g.length)); 
    for p,zz in zip(P,z): print('%.5f %.5f  %5.0f %5.0f  %.1f'%(p[0]/54514.63+46.3034,p[1]/111425.064+60.7603,p[0],p[1],zz))
