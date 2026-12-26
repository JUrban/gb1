# contact sheet of gallery cuttings for comparison
import json
from PIL import Image, ImageDraw, ImageOps
d=json.load(open('units/c10/gallery/index.json'))
print(len(d)); print([k for k in d if k.startswith(('ver','auf','zu','hin','abh','weg','in','ab','ein','ohne','konsequenz','aufheb','fall'))or k.endswith(('nz','cht'))])
def sheet(words,out):
    cells=[]
    for w in words:
        for f in d.get(w,[])[:3]:
            im=ImageOps.autocontrast(Image.open('units/c10/gallery/'+f).convert('L')); s=min(3,200/im.height,300/im.width); im=im.resize((int(im.width*s),int(im.height*s)))
            cells.append((w,im))
    W=5;H=(len(cells)+W-1)//W
    S=Image.new('L',(W*310,H*230),255);dr=ImageDraw.Draw(S)
    for i,(w,im) in enumerate(cells):
        x,y=(i%W)*310,(i//W)*230; dr.text((x+4,y+2),w,fill=0); S.paste(im,(x+4,y+18))
    S.save('checks/'+out)
sheet(['auf','auf die','die','der','auch','zulassen','ersetzen','ersetzung','verschiedene','verfahren','vertauschung','vermeidung','hinzufügt','existenz','konsequenz','nicht'],'sheet1.png')
