import json,sys
from PIL import Image,ImageDraw
g='units/c24/gallery/'; d=json.load(open(g+'index.json'))
def sheet(words,out,crops):
    W=1500; im=Image.new('RGB',(W,2600),'white'); dr=ImageDraw.Draw(im); y=5
    for (f,box,s) in crops:
        c=Image.open(f).convert('RGB').crop(box); c=c.resize((int(c.width*s),int(c.height*s))); im.paste(c,(5,y)); y+=c.height+8
    x=5;h=0
    for w in words:
        for f in d.get(w,[])[:4]:
            c=Image.open(g+f).convert('RGB'); k=min(1.6,110/c.height,260/c.width); c=c.resize((max(1,int(c.width*k)),max(1,int(c.height*k))))
            if x+max(c.width,130)>W: x=5;y+=h+22;h=0
            dr.text((x,y),w+' '+f[11:23],fill='red'); im.paste(c,(x,y+13)); x+=max(c.width,130)+12; h=max(h,c.height)
    im.crop((0,0,W,min(2600,y+h+25))).save(out)
r='units/c24/page098/rows/r18_a.jpg'
sheet(['aus','auswertung','ausschaltung','ausgehen','ausprobiert','aussage','aussagen','ausreichen','auskommt','usw','so','und','zahl','anzahl','bestimmt','bestimmtes','vertauschung','ausdehnung','sein','sogar'],'checks/sheet_auswahl.png',[(r,(980,30,1362,200),2.5)])
sheet(['identisch','identische','erfüllbar','erfüllbarkeit','erfüllt','unendlich','unendliche','endlichen','endliche'],'checks/sheet_identisch.png',[('units/c24/page099/rows/r21_a.jpg',(1080,40,1598,200),2),('units/c24/page099/rows/r17_a.jpg',(300,20,740,199),2),('units/c24/page098/rows/r10_a.jpg',(560,20,900,220),2)])
