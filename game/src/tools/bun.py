"""same: пары кадров с одной точки съёмки (общее место и высота). bun: совместное решение стен и камер. cams {имя:(x,y,az,p)}; walls {имя:(A,B)} слева направо; obs [(cam,wall,точка,px,py)], точка: ключ, общий для камер; known {(wall,точка):(u|None,h|None)}"""
from kamera import *
def solve(cams,walls,obs,known={},sw=.6,sa=1.0,sc=1.2,sz=1.0,hc=2.5,same=(),lev=()):
    cn=list(cams); wn=list(walls); K=sorted({(w,p) for _,w,p,_,_ in obs}); nc=6*len(cn); nw=3*len(wn)
    W0=[]
    for w in wn:
        A,B=map(np.array,walls[w]); W0+=[*A,math.degrees(math.atan2(*(B-A)))]
    q0=np.array(sum([[*cams[c][:4],hc[c] if isinstance(hc,dict) else hc,0] for c in cn],[])+W0+[0.]*(2*len(K)))
    def ray(q,c,px,py): i=6*cn.index(c); return q[i:i+6],rays(px,py,q[i+2],q[i+3],q[i+5])
    def hit(q,c,w,px,py):
        C,d=ray(q,c,px,py); j=nc+3*wn.index(w); A=q[j:j+2]; a=math.radians(q[j+2]); t=(math.sin(a),math.cos(a)); k,u=np.linalg.solve([[d[0],-t[0]],[d[1],-t[1]]],A-C[:2]); return u,C[4]+d[2]*k
    for i,(w,p) in enumerate(K):
        o=next(o for o in obs if o[1]==w and o[2]==p); q0[nc+nw+2*i:nc+nw+2*i+2]=hit(q0,o[0],w,o[3],o[4])
    T=np.array([sc,sc,sa,1.5,.25,.012]*len(cn)+[sw,sw,1.2]*len(wn))
    ic=np.array([6*cn.index(o[0]) for o in obs]); iw=np.array([nc+3*wn.index(o[1]) for o in obs]); ip=np.array([nc+nw+2*K.index((o[1],o[2])) for o in obs]); px=np.array([o[3] for o in obs],float); py=np.array([o[4] for o in obs],float); aa=(px-768)/F; bb=(384-py)/F
    kk=[(nc+nw+2*K.index(k)+i_,v[i_]) for k,v in known.items() if k in K for i_ in (0,1) if v[i_] is not None]; ki=np.array([a for a,_ in kk],int); kv=np.array([b for _,b in kk],float); si=np.array([6*cn.index(a) for a,_ in same],int); sj=np.array([6*cn.index(b) for _,b in same],int)
    ix=lambda k:nc+nw+2*K.index(k)+1; li=np.array([ix(k) for g in lev for k in g[1:]],int); lj=np.array([ix(g[0]) for g in lev for k in g[1:]],int); lv=np.array([ix(g[0]) for g in lev[:3]],int)      # lev: группы точек одной высоты, первые три это верх окон по этажам с равным шагом; hc можно словарём по камерам
    def res(q):
        r0=(q[:nc+nw]-q0[:nc+nw])/T; az=np.radians(q[ic+2]); pt=np.radians(q[ic+3]); ro=q[ic+5]; c_,s_=np.cos(ro),np.sin(ro); a=aa*c_-bb*s_; b=aa*s_+bb*c_; fw=np.cos(pt)-b*np.sin(pt); up=np.sin(pt)+b*np.cos(pt)
        d=np.stack([a*np.cos(az)+fw*np.sin(az),-a*np.sin(az)+fw*np.cos(az),up],1); d/=np.linalg.norm(d,axis=1)[:,None]; w=np.radians(q[iw+2]); P=np.stack([q[iw]+q[ip]*np.sin(w)-q[ic],q[iw+1]+q[ip]*np.cos(w)-q[ic+1],q[ip+1]-q[ic+4]],1); P/=np.linalg.norm(P,axis=1)[:,None]
        R=[r0,((P-d)*F/3.).ravel()]
        if len(si): R+=[(q[si]-q[sj])/.03,(q[si+1]-q[sj+1])/.03,(q[si+4]-q[sj+4])/.02]
        if len(ki): R+=[(q[ki]-kv)/.05]
        if len(li): R+=[(q[li]-q[lj])/.03]
        if len(lv)>2: R+=[(np.diff(q[lv],2))/.03]
        return np.concatenate(R)
    o=least_squares(res,q0,loss='soft_l1',x_scale='jac',ftol=1e-4,xtol=1e-5,max_nfev=60); q=o.x
    out={}
    for i,c in enumerate(cn): C=Cam(*q[6*i:6*i+5]); C.q[5]=q[6*i+5]; out[c]=C; print(c,q[6*i:6*i+6].round(2),'сдвиг',(q-q0)[6*i:6*i+4].round(2))
    WW={}
    for i,w in enumerate(wn):
        j=nc+3*i; a=math.radians(q[j+2]); A=q[j:j+2]; L=np.hypot(*(np.array(walls[w][1])-np.array(walls[w][0]))); WW[w]=(A,A+L*np.array([math.sin(a),math.cos(a)])); print('стена',w,A.round(2),'аз',q[j+2].round(2),'сдвиг',(q-q0)[j:j+3].round(2))
    for i,(w,p) in enumerate(K): print('  ',w,p,q[nc+nw+2*i:nc+nw+2*i+2].round(2),end='')
    print(); r=res(q)[nc+nw:nc+nw+3*len(obs)]; print('ост px',(np.abs(r[:3*len(obs)]).reshape(-1,3).max(1)*3).round(0)); return out,WW
def tri(C,W,pts,O):
    """точка по лучам нескольких камер -> (u вдоль стены, h, d наружу). O {камера:(x0,y0,масштаб)} вырезка"""
    A,B=W; t=(B-A)/np.hypot(*(B-A)); n=np.array([t[1],-t[0]])
    for name,o in pts.items():
        M=np.zeros((3,3)); b=np.zeros(3); D=[]
        for c,(x,y) in o.items():
            x0,y0,s=O[c]; q=C[c].q; d=rays(x0+x/s,y0+y/s,q[2],q[3],q[5]); d=d/np.linalg.norm(d); P=np.eye(3)-np.outer(d,d); p=np.array([q[0],q[1],q[4]]); M+=P; b+=P@p; D.append((d,p))
        X=np.linalg.solve(M,b); e=max(np.linalg.norm(np.cross(X-p,d)) for d,p in D); v=X[:2]-A; print('%-14s u %.2f h %.2f d %.2f  ош %.2f'%(name,v@t,X[2],v@n,e))
