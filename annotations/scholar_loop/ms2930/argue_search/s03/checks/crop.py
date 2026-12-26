# enlargements of the photographs, for looking only
from PIL import Image, ImageOps
import os
u='units/c10/'
def c(p,box,out,s=3):
    im=Image.open(u+p).convert('L').crop(box); im=ImageOps.autocontrast(im.resize((im.width*s,im.height*s),3)); im.save('checks/'+out)
for r in ('page040/rows/r12_a.jpg','page040/rows/r13_a.jpg','page038/rows/r11_a.jpg','page038/rows/r16_a.jpg'):
    print(r,Image.open(u+r).size)
c('page040/overview.jpg',(600,930,1390,1130),'p40_question.png',2)
c('page040/overview.jpg',(600,1010,960,1130),'p40_noun.png',4)
c('page038/overview.jpg',(860,1050,1370,1135),'p38_r11.png',3)
c('page038/overview.jpg',(860,1600,1370,1700),'p38_r16.png',3)
