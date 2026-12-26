# contact sheet of gallery cuttings: sheet.py out.png word ...
import sys,os,json
from PIL import Image,ImageOps,ImageDraw
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));G=os.path.join(T,'units/c06/gallery')
d=json.load(open(os.path.join(G,'index.json')))
W,H=330,200;rows=sys.argv[2:]
S=Image.new('L',(W*4+110,H*len(rows)),255);D=ImageDraw.Draw(S)
for i,w in enumerate(rows):
    D.text((5,i*H+90),w,fill=0)
    for j,f in enumerate(d[w][:4]):
        im=ImageOps.autocontrast(Image.open(os.path.join(G,f)).convert('L'),cutoff=1);s=min(2,(W-10)/im.width,(H-25)/im.height)
        im=im.resize((int(im.width*s),int(im.height*s)));S.paste(im,(110+j*W,i*H+18));D.text((110+j*W,i*H+3),f[11:-4]+' x%.2f'%s,fill=0)
S.save(os.path.join(T,'checks',sys.argv[1]))
