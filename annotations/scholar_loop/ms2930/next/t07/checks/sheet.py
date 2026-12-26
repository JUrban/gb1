# contact sheet: the word of 97 r17.2 beside sure Disjunktion-/Konjunktion- words of the same hand
from PIL import Image, ImageDraw
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));U=R+"/units/c23/"
p=U+"page097/rows/";g=U+"gallery/Hs973-212_"
L=[("97 r17.2 (item)",p+"r17_a.jpg",(190,20,560,160)),("97 r14 Konjunktions-",p+"r14_a.jpg",None),
("97 r07 disjunktive",p+"r07_a.jpg",(650,60,870,210)),("97 r15 konjunktive",p+"r15_a.jpg",(670,50,900,200)),
("65 Disjunktionsgliedes",g+"p065_l23_w03.png",None),("65 Konjunktionsgliedern",g+"p065_l25_w03.png",None),
("84 Disjunktionsglieder",g+"p084_l19_w07.png",None),("84 Konjunktions",g+"p084_l19_w04.png",None),
("74 Disjunktion",g+"p074_l03_w12.png",None),("41 Konjunktion",g+"p041_l03_w02.png",None)]
S=Image.new("RGB",(1240,5*270),"white");d=ImageDraw.Draw(S)
for i,(t,f,b) in enumerate(L):
    im=Image.open(f).convert("RGB")
    if b: im=im.crop(b)
    k=min(590/im.width,235/im.height);im=im.resize((int(im.width*k),int(im.height*k)),3)
    x,y=(i%2)*620,(i//2)*270;S.paste(im,(x+5,y+22));d.text((x+8,y+5),t,fill="black")
S.save(R+"/checks/sheet.png")
