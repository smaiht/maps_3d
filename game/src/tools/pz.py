import os as _os; _ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '../../..'))
import numpy as np,cv2,sys
# pz.py out x0 y0 x1 y1 [k]: слева съёмка, справа земля
q=np.load(_ROOT+'/work/g/g2.npz'); Z,S=q['Z'],q['S']; gx0,gy0=float(q['x0']),float(q['y0']); o=sys.argv[1]; a=list(map(float,sys.argv[2:6])); k=float(sys.argv[6]) if len(sys.argv)>6 else 1
j0,i0,j1,i1=[int(v) for v in ((a[0]-gx0)/2,(a[1]-gy0)/2,(a[2]-gx0)/2,(a[3]-gy0)/2)]
def pic(A):
    A=A[i0:i1,j0:j1]; gy,gx=np.gradient(A,2.); s=np.clip(.62+(-gx*.7+gy*.7)*1.4,0,1); im=np.clip((cv2.applyColorMap((np.clip((A-50)/45,0,1)*255).astype('u1'),cv2.COLORMAP_TURBO)*.45+125)*s[...,None],0,255).astype('u1')[::-1]; return cv2.resize(im,None,fx=k,fy=k)
cv2.imwrite(o,np.hstack([pic(S),pic(Z)]))
