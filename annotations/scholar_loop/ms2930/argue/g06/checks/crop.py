from PIL import Image, ImageOps
import sys,os
def c(src,box,sc,out):
    im=Image.open('units/c10/'+src).convert('L')
    w,h=im.size
    im=im.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    im=ImageOps.autocontrast(im,cutoff=1).resize((int(im.width*sc),int(im.height*sc)),3); im.save('checks/'+out); print(out,im.size)
if __name__=='__main__':
    o=Image.open('units/c10/page040/overview.jpg').size; print(o)
    c('page040/overview.jpg',(0.42,0.46,1,0.58),2,'i40_question.png')
    c('page040/rows/r12_a.jpg',(0,0,.4,1),4,'i40_r12.png')
    c('page040/rows/r13_a.jpg',(0,0,1,1),6,'i40_r13.png')
    c('page038/rows/r11_a.jpg',(.72,0,1,1),3,'i38_r11.png')
    c('page038/rows/r16_a.jpg',(.55,0,1,1),2.5,'i38_r16.png')
