from PIL import Image,ImageOps,ImageFilter
def enh(im,lo,hi):
    im=im.convert('L').filter(ImageFilter.GaussianBlur(1.5))
    return im.point(lambda v:max(0,min(255,int((v-lo)*255/(hi-lo)))))
a=Image.open('units/n04/page030/overview.jpg').convert('L')
b=Image.open('units/n03/page029/overview.jpg').convert('L')
import statistics
def loc(im): # flatten light
    bg=im.filter(ImageFilter.GaussianBlur(25))
    from PIL import ImageChops
    d=ImageChops.subtract(im,bg,scale=1,offset=128).filter(ImageFilter.GaussianBlur(1))
    return d.point(lambda v:max(0,min(255,int((v-108)*255/32))))
m=ImageOps.mirror(loc(a.crop((150,20,1400,1740))))
n=ImageOps.mirror(loc(b.crop((0,0,1110,1450))))
S=Image.new('L',(1400,1100),255)
S.paste(m.crop((0,0,1250,500)).resize((1400,560)),(0,0)); S.paste(b.crop((0,30,1110,440)).resize((1400,517)),(0,570)); S.save('fig_back30_front29.png')
S=Image.new('L',(1400,1120),255)
S.paste(n.crop((0,0,1110,440)).resize((1400,555)),(0,0)); S.paste(a.crop((150,20,1400,500)).resize((1400,538)),(0,570)); S.save('fig_back29_front30.png')
