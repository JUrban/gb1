from PIL import Image,ImageOps
bs=[('page038/rows/r11_a.jpg',(.76,0,.91,1)),('page038/rows/r16_a.jpg',(.73,0,.89,1)),('page040/rows/r12_a.jpg',(.14,0,.32,1))]
ims=[]
for s,b in bs:
    im=Image.open('units/c10/'+s).convert('L');w,h=im.size
    im=ImageOps.autocontrast(im.crop((int(b[0]*w),0,int(b[2]*w),h)),cutoff=1);ims.append(im.resize((im.width*4,im.height*4),3))
W=sum(i.width for i in ims)+40;H=max(i.height for i in ims);o=Image.new('L',(W,H),255);x=0
for i in ims:o.paste(i,(x,0));x+=i.width+20
o.save('checks/side.png');print(o.size)
