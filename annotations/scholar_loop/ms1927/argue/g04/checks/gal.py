import json,sys,os
from PIL import Image,ImageDraw
out=sys.argv[1]; words=sys.argv[2:]
rows=[]
for w in words:
    ims=[];seen=set()
    for u in ('n03','n10','n21'):
        d=json.load(open(f'units/{u}/gallery/index.json'))
        d=d.get('words',d)
        for f in d.get(w,[]):
            f=f if isinstance(f,str) else f.get('file','')
            p=f'units/{u}/gallery/{f}'
            if f not in seen and os.path.exists(p): seen.add(f); ims.append((f,Image.open(p).convert('L')))
    print(w,[f[11:-4] for f,_ in ims][:7]); rows.append((w,ims[:7]))
W=1400;H=130
S=Image.new('L',(W,H*len(rows)),255);D=ImageDraw.Draw(S)
for i,(w,ims) in enumerate(rows):
    D.text((2,i*H+50),w,fill=0);x=130
    for f,im in ims:
        r=min(100/im.height,170/im.width);im=im.resize((max(1,int(im.width*r)),max(1,int(im.height*r))))
        S.paste(im,(x,i*H+14));D.text((x,i*H+1),f[11:-4],fill=0);x+=180
S.save(out)
