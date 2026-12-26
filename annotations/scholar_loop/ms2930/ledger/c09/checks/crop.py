# puts named row photographs under one another, enlarged:  out.png page/row/from/to ...
import sys
from PIL import Image, ImageOps
ims = []
for a in sys.argv[2:]:
    p, r, x, y = a.split("/"); im = Image.open(f"page{p}/rows/r{r}_a.jpg").convert("L")
    im = im.crop((int(float(x) * im.width), 0, int(float(y) * im.width), im.height)); s = min(1500 / im.width, 260 / im.height)
    ims.append(ImageOps.autocontrast(im.resize((int(im.width * s), int(im.height * s)))))
o = Image.new("L", (1500, sum(i.height + 12 for i in ims)), 255); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height + 12
o.save(sys.argv[1])
