from PIL import Image, ImageOps
u='units/c10/'
def c(p,box,s): 
    im=Image.open(u+p).convert('L').crop(box); return ImageOps.autocontrast(im.resize((im.width*s,im.height*s),3))
a=[c('page038/rows/r11_a.jpg',(1300,20,1733,150),3),c('page038/rows/r16_a.jpg',(1230,50,1783,200),3),c('page040/rows/r12_a.jpg',(0,40,460,198),3),c('page038/rows/r14_a.jpg',(900,0,1783,150),2)]
S=Image.new('L',(max(i.width for i in a),sum(i.height+10 for i in a)),255);y=0
for i in a: S.paste(i,(0,y)); y+=i.height+10
S.save('checks/stems.png')
