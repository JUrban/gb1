# helper for the looks at the ink: enlarge parts of the photographs into checks/crops
from PIL import Image, ImageOps
def c(src,box,out,s=2):
    im=Image.open(src).convert('L')
    if box: im=im.crop(box)
    im=ImageOps.autocontrast(im,cutoff=1).resize((im.width*s,im.height*s),Image.LANCZOS); im.save('checks/crops/'+out)
R='units/%s/rows/%s_a.jpg'
c(R%('c28/page115','r17'),None,'115r17.png',2)
c(R%('c24/page098','r08'),None,'098r08.png',1)
c(R%('c24/page101','r17'),None,'101r17.png',1)
c(R%('c24/page101','r14'),None,'101r14.png',1)
c(R%('c24/page101','r13'),None,'101r13.png',1)
G='units/c28/gallery/Hs973-212_%s.png'
names=['p120_l04_w04','p002_l02_w03','p098_l08_w03','p120_l04_w03','p017_l17_w03','p094_l09_w02','p090_l14_w01','p084_l02_w05','p082_l14_w08','p084_l03_w03','p062_l15_w02']
import os
ims=[(n,Image.open(G%n).convert('L')) for n in names if os.path.exists(G%n)]
W=1300;x=y=0;h=0;sheet=Image.new('L',(W,900),255)
from PIL import ImageDraw
d=ImageDraw.Draw(sheet)
for n,i in ims:
    i=i.resize((i.width*2,i.height*2)) if i.width<300 else i
    if x+i.width>W: x=0;y+=h+30;h=0
    sheet.paste(i,(x,y+14));d.text((x,y),n,fill=0);x+=i.width+30;h=max(h,i.height)
sheet.crop((0,0,W,min(900,y+h+30))).save('checks/crops/gal.png')
P='units/c24/page101/'
c(R%('c24/page101','r14'),(380,50,720,240),'101r14_struck.png',4)
c(R%('c24/page101','r14'),(1480,50,1906,293),'101r14_end.png',4)
c(R%('c24/page101','r17'),(330,20,620,208),'101r17_struck.png',4)
c(R%('c24/page101','r15'),None,'101r15.png',1)
c(R%('c24/page101','r16'),None,'101r16.png',2)
c(R%('c24/page101','r09'),None,'101r09.png',1)
print(Image.open(P+'overview.jpg').size)
c(R%('c28/page116','r01'),None,'116r01.png',2)
c('units/c24/page101/overview.jpg',(0,1360,1400,1981),'101_foot.png',1)
c('units/c28/page115/overview.jpg',(0,1600,1400,1964),'115_foot.png',1)
