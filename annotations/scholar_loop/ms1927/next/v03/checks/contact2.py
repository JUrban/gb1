import json
from PIL import Image, ImageDraw
d=json.load(open('units/n21/gallery/index.json'))
P='units/n09/page055/rows/';Q='units/n21/page108/rows/'
def L(f,b=None,h=None):
    i=Image.open(f).convert('L'); i=i.crop(b) if b else i
    return i.resize((int(i.width*h/i.height),h)) if h else i
rows=[('055 r28a',[L(P+'r28_a.png',None,200)]),('055 r28b',[L(P+'r28_b.png',None,200)]),('055 r09b',[L(P+'r09_b.png',None,150)]),('055 r08',[L(P+'r08_a.png',None,150)]),
('108 r12b',[L(Q+'r12_b.png',None,150)]),('108 r19a',[L(Q+'r19_a.png',None,150)]),('055 r31b',[L(P+'r31_b.png',(780,0,1100,260),180),L(Q+'r01_a.png',(0,0,400,240),180),L('units/n09/page056/rows/r14_b.png',(900,60,1200,250),180),L(Q+'r00_a.png',(620,60,880,200),180)])]
for w in ['ja','jede','jene','je','menge','mengen','ding','dinge','auf','paar','solche','eine','nun']:
    if w in d: rows.append((w,[L('units/n21/gallery/'+f,None,90) for f in d[w][:6]]))
y=0;H=sum(max(i.height for i in r)+6 for _,r in rows);c=Image.new('L',(1450,H),255);dr=ImageDraw.Draw(c)
for n,r in rows:
    dr.text((2,y+20),n,fill=0);x=70
    for i in r:c.paste(i,(x,y));x+=i.width+10
    y+=max(i.height for i in r)+6
c.save('checks/contact2.png');print([w for w in d if w.startswith('j')])
