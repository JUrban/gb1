"""Enlarged pieces of rows: zoom.py out.png  page/row:from:to ..."""
import sys
from PIL import Image, ImageOps
ims=[]
for a in sys.argv[2:]:
    p,f,t=a.split(":"); pg,r=p.split("/")
    im=Image.open(f"{pg}/rows/{r}_a.jpg").convert("L"); w,h=im.size
    im=ImageOps.autocontrast(im.crop((int(w*float(f)),0,int(w*float(t)),h)))
    k=min(1100/im.width,4); ims.append(im.resize((int(im.width*k),int(im.height*k)),3))
W=max(i.width for i in ims); H=sum(i.height+12 for i in ims); o=Image.new("L",(W,H),255); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+12
o.save(sys.argv[1])
