import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import pickle,json,numpy as np,shapely
from shapely.geometry import LineString,Point
from collections import defaultdict
N=pickle.load(open('w/net.pkl','rb')); SV=json.load(open(_ROOT+'/game/data/survey.json')); OB=json.load(open(_ROOT+'/src/observed.json')); B=[b for b in N['B'] if b['g'].area>55]; T=shapely.STRtree([b['g'] for b in B]); D=defaultdict(list)
for w in N['W']:
    if w['drive'] and w['name'] and w['k'] not in('service','track'): D[w['name']].append(N['X'][w['i']])
R=[]
for n,P in D.items():
    U=shapely.union_all([LineString(p) for p in P]); j=T.query(U.buffer(26),predicate='intersects'); ids=[B[k]['id'] for k in j]; s=sum(str(i) in SV or str(i) in OB for i in ids); c=np.concatenate(P); d=np.hypot(c[:,0],c[:,1]); m=shapely.line_merge(U); L=max(shapely.get_parts(m),key=lambda q:q.length); a,b=L.coords[0],L.coords[-1]; ll=lambda p:'%.4f,%.4f'%(p[0]/54514.63+46.3034,p[1]/111425.064+60.7603); R.append((round(np.median(d)),n,round(U.length),len(ids),s,ll(a),ll(b)))
for r in sorted(R):
    if r[3]-r[4]>3: print(*r)
