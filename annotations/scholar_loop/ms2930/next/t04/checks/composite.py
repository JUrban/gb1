# builds look_*.png: crops placed side by side (overview coordinates)
import os
from PIL import Image, ImageDraw
U=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
P={2:'c01/page002',3:'c01/page003',4:'c01/page004',5:'c02/page005'}
def sheet(items,out,w=1500,h=300):
    S=Image.new('RGB',(w,((len(items)+3)//4)*h),'white'); d=ImageDraw.Draw(S)
    for i,(lab,p,box) in enumerate(items):
        if isinstance(p,int): im=Image.open(f'{U}/units/{P[p]}/overview.jpg').convert('L').crop(box)
        else: im=Image.open(f'{U}/units/c01/gallery/{p}').convert('L')
        s=min((w//4-10)/im.width,(h-30)/im.height); im=im.resize((int(im.width*s),int(im.height*s)),3)
        lo,hi=im.getextrema(); im=im.point(lambda v:int((v-lo)*255/max(1,hi-lo)))
        x,y=(i%4)*(w//4),(i//4)*h; S.paste(im,(x,y+22)); d.text((x+4,y+4),lab,fill='red')
    S.save(f'{U}/checks/{out}')
sheet([('p4 r19',4,(325,1855,415,1925)),('p5 r08 sign',5,(355,700,445,770)),('p3 end',3,(1270,1850,1390,1960)),('p5 start',5,(110,45,230,165)),
 ('p4 3)',4,(110,1310,190,1380)),('p5 Nun 3) S.4',5,(195,645,560,775)),('p5 S.4',5,(465,645,550,700)),('p3 2.)',3,(160,885,250,955))],'look_signs.png')
g='Hs973-212_'
sheet([('p4 r14.2',4,(185,1275,315,1370)),('p3 r09.3 zweiter',3,(330,895,480,1000)),('p3 r16.1 weitere',3,(150,1625,280,1700)),('p3 r17.5 weiteren',3,(655,1730,790,1810)),
 ('weiter',g+'p023_l09_w02.png',0),('weiteren',g+'p051_l21_w00.png',0),('weiteres',g+'p021_l09_w06.png',0),('zweiter',g+'p120_l06_w03.png',0),
 ('unter',g+'p067_l17_w01.png',0),('unter',g+'p028_l01_w05.png',0),('dieser',g+'p005_l05_w02.png',0),('dieser',g+'p042_l19_w04.png',0),
 ('p4 r14.3',4,(300,1315,410,1400)),('p3 r09.4 Grund',3,(490,910,570,990)),('p2 r05.4 Gruende',2,(510,735,650,820)),('p5 r08.1 Nun',5,(200,690,245,740))],'look_words.png')
