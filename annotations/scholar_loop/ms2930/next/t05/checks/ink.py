"""Slant and bow of single strokes: connected dark component at a seed, chord angle, sideways bow in % of chord."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as N
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','units','c25')
S={'104 r18 stroke before A(x)':(104,18,590,104),'102 r09 insertion mark after a,b':(102,9,373,77),
'104 r18 stroke before & Z(x)':(104,18,746,181),
'102 r05 bracket before A(x)':(102,5,253,81),'102 r06 bracket':(102,6,312,77),'102 r07 bracket':(102,7,334,79),
'104 r11 bracket after (y)':(104,11,218,124),'104 r20 bracket':(104,20,45,100)}
def m(p,r,x,y):
    g=np.asarray(Image.open(f'{B}/page{p}/rows/r{r:02d}_a.jpg').convert('L')).astype(float)
    d=g<N.gaussian_filter(g,25)-18
    l,_=N.label(d)
    ys,xs=np.nonzero(l); k=np.argmin((ys-y)**2+(xs-x)**2); c=l==l[ys[k],xs[k]]
    yy,xx=np.nonzero(c); rows=np.unique(yy); mid=np.array([xx[yy==i].mean() for i in rows])
    h=rows[-1]-rows[0]; w=mid[0]-mid[-1]; L=np.hypot(h,w)
    chord=mid[0]+(rows-rows[0])*(mid[-1]-mid[0])/h
    bow=((chord-mid)*h/L); 
    return round(float(np.degrees(np.arctan2(h,w)))),round(float(100*bow[np.argmax(abs(bow))]/L),1),int(h),int(xx.max()-xx.min()),int(c.sum())
def table(): return {k:m(*v) for k,v in S.items()}
if __name__=='__main__':
    for k,v in table().items(): print(k,'angle %d bow %.1f%% h %d w %d area %d'%v)
