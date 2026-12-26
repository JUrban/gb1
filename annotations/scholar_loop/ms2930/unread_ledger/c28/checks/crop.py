import sys
from PIL import Image, ImageOps
o=sys.argv[1]; ims=[]
for a in sys.argv[2:]:
    p,r,x,y=a.split(','); im=Image.open(f'page{p}/rows/r{r}_a.jpg').convert('L'); w,h=im.size
    im=ImageOps.autocontrast(im.crop((int(w*float(x)),0,int(w*float(y)),h)),cutoff=1); ims.append(im.resize((im.width*2,im.height*2)))
c=Image.new('L',(max(i.width for i in ims),sum(i.height+10 for i in ims)),255); y=0
for i in ims: c.paste(i,(0,y)); y+=i.height+10
c.save(o)
