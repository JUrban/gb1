"""Puts row photographs one above the other, enlarged: view.py out.png pageNNN/rows/rNN_a.jpg ..."""
import sys
from PIL import Image, ImageOps
ims=[ImageOps.autocontrast(Image.open(p).convert("L"),cutoff=1) for p in sys.argv[2:]]
W=1600; ims=[i.resize((W,max(1,int(i.height*W/i.width)))) for i in ims]
o=Image.new("L",(W,sum(i.height+12 for i in ims)),255); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+12
o.save(sys.argv[1])
