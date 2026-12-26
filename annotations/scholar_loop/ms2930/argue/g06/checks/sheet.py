import json,re,sys
from PIL import Image,ImageDraw,ImageFont
d=json.load(open('units/c10/gallery/index.json'))
def sheet(rx,out,n=3,cap=60,z=2):
    items=[(k,f) for k,v in d.items() if re.search(rx,k) for f in v[:n]][:cap]
    W=1500;x=y=0;rowh=0;im=Image.new('L',(W,2200),255);dr=ImageDraw.Draw(im)
    for k,f in items:
        g=Image.open('units/c10/gallery/'+f).convert('L'); s=min(z,280/g.width,170/g.height); g=g.resize((max(1,int(g.width*s)),max(1,int(g.height*s))))
        w=max(g.width,120)+14
        if x+w>W: x=0;y+=200
        if y>2000: break
        im.paste(g,(x,y+16)); dr.text((x,y),k+' '+f[13:17],fill=0); x+=w
    im.crop((0,0,W,y+200)).save('checks/'+out); print(out,len(items),sorted({k for k,_ in items}))
sheet(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 3)
