import json
from PIL import Image, ImageDraw
d=json.load(open('units/n21/gallery/index.json'))
rows=[]
R='units/n21/page108/rows/'; S='units/n09/page055/rows/'; T='units/n09/page056/rows/'
def crop(f,b): return Image.open(f).convert('L').crop(b)
rows.append(('108 r00 a',[crop(R+'r00_a.png',(200,0,1450,329))]))
rows.append(('108 r00 b',[crop(R+'r00_b.png',(100,60,1450,329))]))
W=lambda w,n=5:[Image.open('units/n21/gallery/'+f).convert('L') for f in d[w][:n]]
for w in ['wertverlauf','wert','variablenwerte','wahrheitswerte','funktion','funktionen','vorhergehenden','einsetzung','ausdrücke','definierte','erhalten','elementare','wobei','hinzunahme']:
    rows.append((w,W(w)))
H=[];
for n,ims in rows:
    ims=[i if n.startswith('108') else i.resize((max(1,int(i.width*110/i.height)),110)) for i in ims]
    H.append((n,ims,max(i.height for i in ims)+8))
c=Image.new('L',(1500,sum(h for *_,h in H)),255);dr=ImageDraw.Draw(c);y=0
for n,ims,h in H:
    dr.text((3,y+30),n,fill=0);x=130
    for i in ims: c.paste(i,(x,y));x+=i.width+12
    y+=h
c.save('checks/contact.png');print(c.size)
