# contact sheet: 97 r17.1 beside gallery ein / eine / sein
from PIL import Image, ImageDraw
import os,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));U=R+"/units/c23/";G=U+"gallery/"
j=json.load(open(G+"index.json"));p=U+"page097/rows/"
L=[("97 r17.1",p+"r17_a.jpg",(20,60,180,160)),("97 r16.2 sein",p+"r16_a.jpg",(330,0,520,110)),("97 r06 eine",p+"r06_a.jpg",(1190,80,1260,140)),("97 r12 eine",p+"r12_a.jpg",(1100,40,1300,150))]
for w in ("ein","eine","einem","einer","sein","Ein","seine","den"):
    print(w,j.get(w)); L+=[(w+" "+f[11:-4],G+f,None) for f in (j.get(w) or [])[:4]]
S=Image.new("RGB",(1240,((len(L)+4)//5)*150),"white");d=ImageDraw.Draw(S)
for i,(t,f,b) in enumerate(L):
    im=Image.open(f).convert("RGB")
    if b: im=im.crop(b)
    k=min(1.2,235/im.width,120/im.height);im=im.resize((int(im.width*k),int(im.height*k)),3)
    x,y=(i%5)*248,(i//5)*150;S.paste(im,(x+5,y+22));d.text((x+8,y+5),t,fill="black")
S.save(R+"/checks/sheet2.png")
