"""geometry of a pen stroke: chord angle, length, sagitta (largest distance from the chord), all scale-free but the length"""
import os
from collections import deque
import numpy as np
from PIL import Image
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def comps(a):
    H,W=a.shape;seen=np.zeros_like(a);out=[]
    for y,x in zip(*np.nonzero(a)):
        if seen[y,x]: continue
        q=deque([(y,x)]);seen[y,x]=1;c=[]
        while q:
            i,j=q.popleft();c.append((j,i))
            for u in range(max(0,i-1),min(H,i+2)):
                for v in range(max(0,j-1),min(W,j+2)):
                    if a[u,v] and not seen[u,v]: seen[u,v]=1;q.append((u,v))
        out.append(np.array(c,float))
    return sorted(out,key=len,reverse=True)
def mask(src,box=None):
    im=np.asarray(Image.open(os.path.join(T,'units/c06',src)).convert('L'),float)
    if box: x0,y0,x1,y1=box; im=im[y0:y1,x0:x1]
    if 'gallery' in src: return im>110 if np.median(im)<60 else im<np.median(im)*.72
    return im<np.median(im)*.72
def stroke(c):
    """midline by position along the principal axis; angle in degrees, length, sagitta/length"""
    m=c.mean(0);u=np.linalg.svd(c-m,full_matrices=False)[2][0]
    if u[0]<0:u=-u
    t=(c-m)@u;n=(c-m)@np.array([-u[1],u[0]]);k=np.linspace(t.min(),t.max(),13)
    mid=np.array([[t[s].mean(),n[s].mean()] for a,b in zip(k,k[1:]) for s in [(t>=a)&(t<=b)] if s.any()])
    L=t.max()-t.min();d=mid[-1]-mid[0];sag=np.abs((mid[:,0]-mid[0,0])*d[1]-(mid[:,1]-mid[0,1])*d[0])/np.hypot(*d)
    return np.degrees(np.arctan2(-u[1],u[0])),L,sag.max()/L
