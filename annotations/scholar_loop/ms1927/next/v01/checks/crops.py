"""Enlarged cuttings for the eye: top line the sign in question, then v's, then c's of the same page."""
from PIL import Image
P="units/n19/page096/rows/"
L=[[("r27_b",1010,60,1440,230)],[("r27_b",580,60,860,190),("r26_b",280,40,450,140),("r28_a",470,80,630,310)],
   [("r24_a",0,0,500,263),("r29_b",0,0,700,145)],[("r22_a",300,0,800,286),("r18_b",0,0,600,305)]]
W=1500; rows=[]
for l in L:
    ims=[Image.open(P+f+".png").convert("L").crop((a,b,c,d)) for f,a,b,c,d in l]
    H=min(560,int(W/sum(i.width/i.height for i in ims)))
    ims=[i.resize((int(i.width*H/i.height),H),3) for i in ims]
    r=Image.new("L",(W,H),255); x=0
    for i in ims: r.paste(i,(x,0)); x+=i.width
    rows.append(r)
o=Image.new("L",(W,sum(r.height+8 for r in rows)),255); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height+8
o.save("checks/crops.png")
