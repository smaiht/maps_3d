"""kamera.py: место, азимут, наклон и высота камеры панорамы по известным углам дома, потом размеры на стене в метрах.
Облачный браузер 1536x768, угол 98.2. Образец:
  k=Cam(x,y,азимут,наклон).fit([(px,py,X,Y,высота от земли или None),...]); k.box((A,B),('окно',x0,y0,x1,y1)); k.pt((A,B),('карниз',x,y))   A,B концы стены слева направо с улицы
Когда OSM врёт, углы дома решать вместе с камерами из 3-7 точек через scipy least_squares с rays(): так сняты Советский 61, 63А, Виноградова 4 и 6."""
import numpy as np, math
from scipy.optimize import least_squares
F=768/math.tan(math.radians(49.1))
def rays(x,y,az,p,roll=0):
    a=(np.asarray(x,float)-768)/F; b=(384-np.asarray(y,float))/F; c,s=math.cos(roll),math.sin(roll); a,b=a*c-b*s,a*s+b*c
    P=math.radians(p); A=math.radians(az); fw=math.cos(P)-b*math.sin(P); up=math.sin(P)+b*math.cos(P)
    return np.stack([a*math.cos(A)+fw*math.sin(A),-a*math.sin(A)+fw*math.cos(A),up],-1)
class Cam:
    def __init__(s,x,y,az,p=8,h=2.5): s.q=np.array([x,y,az,p,h,0.],float)
    def fit(s,pts,tie=(1.5,1.5,6,3,.3,.02),verbose=True):
        """pts: (px,py,X,Y,Z|None) точка мира; высота Z от земли у стены; или ('=',(px,py),(px,py),wall,размер)"""
        q0=s.q.copy(); T=np.array(tie)
        def r(q):
            R=list((q-q0)/T*.3)
            for p in pts:
                d=rays(p[0],p[1],q[2],q[3],q[5]); v=np.array([p[2]-q[0],p[3]-q[1]]); L=np.hypot(*v); R.append((d[0]*v[1]-d[1]*v[0])/np.hypot(d[0],d[1])/L*57.3*1.5)
                if p[4] is not None: R.append((q[4]+d[2]/np.hypot(d[0],d[1])*L-p[4])/L*57.3)
            return np.array(R)
        o=least_squares(r,q0); s.q=o.x
        if verbose: print('камера',s.q.round(2),'сдвиг',(s.q-q0).round(2),'ост',np.abs(r(s.q)[6:]).round(1))
        return s
    def on(s,W,x,y):
        """W=(a,b): стена слева направо с улицы -> u от a, высота от земли, дальность"""
        a,b=map(np.array,W); t=(b-a)/np.hypot(*(b-a)); d=rays(x,y,s.q[2],s.q[3],s.q[5]); M=np.array([[d[0],-t[0]],[d[1],-t[1]]]); k,u=np.linalg.solve(M,a-s.q[:2]); return u,s.q[4]+d[2]*k,k
    def box(s,W,*B):
        for n,x0,y0,x1,y1 in B:
            xm=(x0+x1)/2; ym=(y0+y1)/2; u0=s.on(W,x0,ym)[0]; u1=s.on(W,x1,ym)[0]; print('%-12s u %.2f..%.2f (ц %.2f ш %.2f)  низ %.2f верх %.2f'%(n,u0,u1,(u0+u1)/2,u1-u0,s.on(W,xm,y1)[1],s.on(W,xm,y0)[1]))
    def pt(s,W,*B):
        for n,x,y in B: u,h,k=s.on(W,x,y); print('%-12s u %.2f h %.2f  %.1f м'%(n,u,h,k))
