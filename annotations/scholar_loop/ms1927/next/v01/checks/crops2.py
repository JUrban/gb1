"""The sign of r27.6 (first) beside c's (line 1) and v's (line 2) of the page, each scaled to the same height."""
from PIL import Image, ImageOps
P="units/n19/page096/rows/"
S=("r27_b",1225,95,1305,175)
C=[S,("r22_a",325,170,365,215),("r18_b",190,45,260,115),("r29_b",665,75,730,130),("r29_b",1120,65,1185,125)]
V=[S,("r27_b",670,95,740,165),("r26_b",375,75,425,125),("r25_b",295,105,360,170),("r25_b",1370,100,1445,165)]
o=Image.new("L",(1500,610),255)
for j,l in enumerate((C,V)):
    for k,(f,a,b,c,d) in enumerate(l):
        i=ImageOps.autocontrast(Image.open(P+f+".png").convert("L").crop((a,b,c,d)))
        o.paste(i.resize((290,300),3),(k*300,j*310))
o.save("checks/crops2.png")
