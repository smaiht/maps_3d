"""Карта рельефа с горизонталями. relmap.py out.jpg x0 y0 x1 y1 step_m [ids]"""
import sys, numpy as np, cv2, pickle
from shapely.geometry import box
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); st=float(sys.argv[6]); Z=np.load('w/relief.npy',mmap_mode='r')[y0+3072:y1+3072,x0+3584:x1+3584]; k=1/st; Z=cv2.resize(np.asarray(Z,'f4'),None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
gy,gx=np.gradient(cv2.GaussianBlur(Z,(0,0),max(.6,.8*k)),st); sh=np.clip(.62+(-gx*.7+gy*.7)*1.9,0,1); im=cv2.applyColorMap((np.clip((Z-50)/40,0,1)*255).astype('u1'),cv2.COLORMAP_TURBO).astype('f4')*.5+120; im=(im*sh[...,None]).clip(0,255)
for z in range(51,114):
    e=cv2.morphologyEx((Z>z).astype('u1'),cv2.MORPH_GRADIENT,np.ones((2,2),'u1')); im[e>0]*=.45 if z%5==0 else .78
im=np.ascontiguousarray(im[::-1].astype('u1')); P=lambda p:(np.column_stack([(p[:,0]-x0)*k,im.shape[0]-1-(p[:,1]-y0)*k])).round().astype(int)
N=pickle.load(open('w/net.pkl','rb')); f=box(x0,y0,x1,y1)
for b in N['B']:
    if b['g'].intersects(f):
        import build_city as bc
        for q in bc.polys(b['g']): cv2.polylines(im,[P(np.array(q.exterior.coords))],True,(60,60,60),1)
for w in N['W']:
    if w['drive']: cv2.polylines(im,[P(N['X'][w['i']])],False,(255,255,255),1)
s=500 if x1-x0>2000 else 100
for a in range(-5000,5000,s):
    if x0<a<x1: x=int((a-x0)*k); cv2.line(im,(x,0),(x,8),(0,0,255),2); cv2.putText(im,str(a),(x+3,12),0,.45,(0,0,255),1)
    if y0<a<y1: y=im.shape[0]-1-int((a-y0)*k); cv2.line(im,(0,y),(8,y),(0,0,255),2); cv2.putText(im,str(a),(10,y+4),0,.45,(0,0,255),1)
cv2.imwrite(out,im); print(im.shape)
