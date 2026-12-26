"""Puts pieces of rows one above the other, enlarged: python -I -B checks/mont.py out.png row x0 x1 [row x0 x1 ...] (viewing aid only)"""
import sys
from PIL import Image, ImageOps
a=sys.argv[2:]; ims=[]
for i in range(0,len(a),3):
    im=Image.open(a[i]).convert("L"); w,h=im.size
    im=ImageOps.autocontrast(im.crop((int(w*float(a[i+1])),0,int(w*float(a[i+2])),h)))
    s=1300/im.size[0]; s=min(s,2.5); ims.append(im.resize((int(im.size[0]*s),int(im.size[1]*s))))
o=Image.new("L",(max(i.size[0] for i in ims),sum(i.size[1]+12 for i in ims)),0); y=0
for i in ims: o.paste(i,(0,y)); y+=i.size[1]+12
o.save(sys.argv[1])
