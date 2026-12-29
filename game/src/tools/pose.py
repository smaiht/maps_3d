"""Грубая привязка камеры: стены взяты со спутника, у камеры ищутся место и азимут по горизонтальным углам (углы дома, лопатки). Запускать перед bun, когда точка в адресе врёт на метры и bun сходится не туда.
   pose(имя,(x,y,аз,наклон),{стена:(A,t)},[(стена,u,px,py),...]) -> x,y,аз,наклон. Потом bun с sc=1, sa=.7: остаток 1-2 px."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from bun import *
from scipy.optimize import least_squares
def pose(name,c0,W,pts,sa=1.,sp=1.):
    """W {стена:(A,t)}; pts [(стена,u,px,py)] -> x,y,az,p"""
    best=None
    for dx in (-8,-4,0,4,8):
        for dy in (-8,-4,0,4,8):
            def r(q):
                R=[(q[2]-c0[2])/sa,(q[3]-c0[3])/sp,(q[0]-c0[0])/8,(q[1]-c0[1])/8]
                for w,u,px,py in pts:
                    A,t=W[w]; P=A+t*u; d=rays(px,py,q[2],q[3],0.); v=P-q[:2]; L=np.hypot(*v); c=(d[0]*v[1]-d[1]*v[0])/np.hypot(*d[:2]); R.append(c/L*F/3 if d[0]*v[0]+d[1]*v[1]>0 else 500.)
                return np.array(R)
            o=least_squares(r,[c0[0]+dx,c0[1]+dy,c0[2],c0[3]],loss='soft_l1')
            if best is None or o.cost<best[0]: best=(o.cost,o.x,r(o.x))
    print(name,best[1].round(2),'сдвиг',(best[1]-np.array(c0)).round(2),'ост',(best[2][4:]*3).round(0)); return best[1]
