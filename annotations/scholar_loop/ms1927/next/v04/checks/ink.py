"""Show-through test: is the sheet photographed on page 030 the back of the leaf of page 029?
A mirrored patch of faint writing is laid over every page (all shifts, small turns and scales); masked correlation."""
import numpy as np
from PIL import Image, ImageOps, ImageFilter
import os
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG={26:'n03',27:'n03',28:'n03',29:'n03',30:'n04',31:'n04',32:'n04',33:'n04'}
def flat(im,clip):
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(2)),float); b=np.asarray(im.filter(ImageFilter.GaussianBlur(20)),float)
    return np.clip(b-a,0,clip)/clip          # dark strokes only, strength cut off
def load(p): return Image.open(f'{T}/units/{PG[p]}/page{p:03d}/overview.jpg').convert('L')
def patch(p,box,skip):
    im=load(p); d=flat(im,8.0)[box[1]:box[3],box[0]:box[2]]; m=np.ones_like(d)
    for x0,x1 in skip: m[:,max(0,x0-box[0]):max(0,x1-box[0])]=0
    return d[:,::-1],m[:,::-1]
def best(t,m,p,mirror_control=False,scales=(.80,.82,.84,.86,.88,.90),turns=(-2,-1,0,1,2,3,4,5,6,7)):
    im=load(p)
    if mirror_control: im=ImageOps.mirror(im)
    A=flat(im,30.0)[::3,::3]; H,W=A.shape; F=np.fft.rfft2; s=(720,720); I=lambda z:np.fft.irfft2(z,s)[:H,:W]
    FA,FA2=F(A,s),F(A*A,s); top=(-1,)
    for sc in scales:
        for r in turns:
            f=lambda z:np.asarray(Image.fromarray((z*255).astype('uint8')).resize((int(z.shape[1]*sc/3),int(z.shape[0]*sc/3))).rotate(r,expand=True),float)/255
            tt=f(t); mm=(f(m)>.9)*1.; n=mm.sum(); tt=(tt-(tt*mm).sum()/n)*mm
            num=I(FA*np.conj(F(tt,s))); mu=I(FA*np.conj(F(mm,s)))/n; v=I(FA2*np.conj(F(mm,s)))/n-mu**2
            c=num/np.sqrt(np.maximum(v,4e-4)*n*(tt**2).sum())
            c=c[:H-tt.shape[0],:W-tt.shape[1]]
            i=np.unravel_index(c.argmax(),c.shape)
            if c[i]>top[0]: top=(round(float(c[i]),3),int(i[1]*3),int(i[0]*3),sc,r)
    return top
