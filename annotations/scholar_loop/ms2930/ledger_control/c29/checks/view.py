# joins row photographs (page row a b, fractions of the width) under one another: view.py out.png p119:r09:0:1 ...
import sys
from PIL import Image
ims=[]
for a in sys.argv[2:]:
    p,r,x,y=a.split(':'); im=Image.open(f'page{p}/rows/{r}_a.jpg').convert('L'); w,h=im.size
    im=im.crop((int(w*float(x)),0,int(w*float(y)),h)); s=min(1500/im.width,330/im.height*1.5); ims.append(im.resize((int(im.width*s),int(im.height*s))))
o=Image.new('L',(1500,sum(i.height+12 for i in ims)),255); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height+12
o.save(sys.argv[1])
