"""Своя карта контуров OSM с номерами для окна: plan.py имя cx cy W_m H_m px/m"""
import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import sys,numpy as np,cv2,json; sys.path.insert(0,_ROOT+'/work/g'); import who
def go(o,cx,cy,w=434,h=288,k=2.744,amin=38):
    im=np.full((int(h*k),int(w*k)+334,3),30,'u1'); L=[]
    for i,g,t,kk,z in who.N:
        c=g.centroid
        if abs(c.x-cx)>w/2 or abs(c.y-cy)>h/2: continue
        L.append((i,g))
    L=[q for q in L if q[1].area>amin]; L.sort(key=lambda q:(-round(q[1].centroid.y/30),q[1].centroid.x)); json.dump([q[0] for q in L],open(_ROOT+f'/work/g/pl_{o}.json','w'))
    for n,(i,g) in enumerate(L):
        p=max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g; a=np.array(p.exterior.coords); P=np.column_stack([(a[:,0]-cx+w/2)*k+334,(cy+h/2-a[:,1])*k]).astype(int); cv2.fillPoly(im,[P],(110,90,70) if str(i) not in who.OB else (60,110,60)); cv2.polylines(im,[P],True,(170,170,170),1); c=P.mean(0).astype(int); cv2.putText(im,str(n),(c[0]-7,c[1]+4),0,.4,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite(_ROOT+f'/work/g/pl_{o}.png',im); print(o,len(L))
a=sys.argv[1:]
for q in a:
    n,x,y=q.split(','); go(n,float(x),float(y)); print(f"ll={46.3034+float(x)/54514.63:.6f}%2C{60.7603+float(y)/111425.064:.6f}")
