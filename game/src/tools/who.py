"""Кто виден с точки: who.py lon lat az [fov] -> дома слева направо: пиксель, дальность, номер OSM, адрес, тип, этажи, что уже записано"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys, json, math, pickle, numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point
import os; H=_ROOT+'/work/g/'
N=pickle.load(open(H+'w/who.pkl','rb')) if os.path.exists(H+'w/who.pkl') else None
if N is None:
    q=pickle.load(open(H+'w/net.pkl','rb')); K={k:v['info'] for k,v in pickle.load(open(H+'w/houses.pkl','rb')).items()}; N=[(b['id'],b['g'],b['t'],K.get(b['id'],{}),b['z']) for b in q['B']]; pickle.dump(N,open(H+'w/who.pkl','wb'))
OB=json.load(open(_ROOT+'/src/observed.json')); Z=np.load(H+'w/relief.npy',mmap_mode='r')
def show(lon,lat,az,fov=91.3,W=1440):
    x,y=(lon-46.3034)*54514.63,(lat-60.7603)*111425.064; T=shapely.STRtree([b[1] for b in N]); p=Point(x,y); f=W/2/math.tan(math.radians(fov/2)); print(f'точка {x:.0f},{y:.0f} земля {Z[int(y)+3072,int(x)+3584]:.1f}'); R=[]
    for j in T.query(p.buffer(170)):
        i,g,t,k,z=N[j]; c=np.array((g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)).exterior.coords); a=(np.degrees(np.arctan2(c[:,0]-x,c[:,1]-y))-az+180)%360-180; d=g.distance(p)
        if np.abs(a).min()>fov/2 or a.max()-a.min()>180: continue
        s=shapely.ops.nearest_points(g,p)[0]; bl=sum(1 for m in T.query(LineString([p,s])) if N[m][0]!=i and N[m][1].intersects(LineString([p,s])))
        if bl: continue
        a=np.clip(a,-fov/2,fov/2); px=(W/2+f*np.tan(np.radians([a.min(),a.max()]))).round().astype(int); R.append((px[0],px[1],round(d),i,' '.join(q for q in(t.get('addr:street','').replace('улица','').strip(),t.get('addr:housenumber',''),t.get('name','')) if q),k.get('kind'),k.get('fl'),round(g.area),OB.get(str(i))))
    for r in sorted(R): print(*r)
if __name__=='__main__': show(*map(float,sys.argv[1:5]))
