# crop.py: enlarged cuttings (contrast stretched) into checks/*.png ; usage in the hand-in only for the record
import sys,os
from PIL import Image,ImageOps
T=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def crop(src,box,scale,out):
    im=Image.open(os.path.join(T,'units/c06',src)).convert('L')
    if box: im=im.crop(box)
    im=ImageOps.autocontrast(im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS),cutoff=1)
    im.save(os.path.join(T,'checks',out)); print(out,im.size)
if __name__=='__main__':
    a=sys.argv; crop(a[1],tuple(map(int,a[2].split(','))) if a[2]!='-' else None,float(a[3]),a[4])
