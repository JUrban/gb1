"""Private H39 development items. No paths from the tar are written to disk."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import re
import tarfile

from PIL import Image, ImageDraw, ImageFont

MARK = "⟦?⟧"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def check(ok,why="unexpected packet structure"):
    if not ok:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,allow_nan=False,
                      separators=(",",":")).encode()+b"\n"


def pictures(raw):
    with Image.open(BytesIO(raw)) as im:
        check(im.format in ("PNG","JPEG") and im.width*im.height<=12000000)
        return im.convert("L")


def image_bytes(pic):
    stream = BytesIO()
    pic.save(stream,format="PNG")
    return stream.getvalue()


def inventory(path,pin):
    check(not path.is_symlink() and path.is_file() and path.stat().st_size<512*1024**2)
    raw = path.read_bytes()
    check(digest(raw)==pin,"archive differs")
    files = {}
    total = 0
    with tarfile.open(fileobj=BytesIO(raw),mode="r:*") as stream:
        for record in stream:
            name = Path(record.name)
            check(not name.is_absolute() and ".." not in name.parts)
            if record.isdir():
                continue
            check(record.isfile() and record.size<16000000)
            total += record.size
            check(total<600000000 and len(files)<850)
            m = re.fullmatch(r"(?:[a-zA-Z0-9._-]+/)*(d0[1-4]/(?:items\.tsv|items/i[0-9]{4}(?:_[ab])?\.(?:png|jpg)))",name.as_posix())
            if not m:
                # The caller must explicitly allow a separate location manifest.
                check(name.name in ("SHA256SUMS","locations.tsv","positions.tsv","README.md"),"unplanned file")
                key = name.name
            else:
                key = m[1]
            check(key not in files,"duplicate path")
            files[key] = stream.extractfile(record).read()
    return files


def ending(x,y):
    # Same common-prefix rule as scripts/scholar_loop.py pair_kind.
    x,y = x.lower(),y.lower()
    n = 0
    for u,v in zip(x,y):
        if u!=v:
            break
        n += 1
    return n>=3 and n>=min(len(x),len(y))-3


@dataclass(frozen=True)
class Item:
    uid: str
    pair: tuple
    text: str
    strips: tuple
    sheet: bytes

    @property
    def group(self):
        return digest(encode([digest(b) for b in self.strips]))

    def split(self):
        # The lower 248 pixels are two 124 px bands. Drop both original labels.
        pic = pictures(self.sheet)
        check(pic.width==1500 and pic.height>258)
        y = pic.height-248
        return pic.crop((0,0,pic.width,y)),tuple(
            pic.crop((470,y+124*i,pic.width,y+124*(i+1))) for i in range(2))

    def display(self,order):
        top,cuts = self.split()
        pic = Image.new("L",(top.width,top.height+248),255)
        pic.paste(top,(0,0))
        draw = ImageDraw.Draw(pic)
        for pos,k in enumerate(order):
            s = "XY"[pos]+": "+self.pair[k]
            y = top.height+pos*124
            font = ImageFont.truetype(FONT,24)
            while font.getlength(s)>456 and font.size>10:
                font = ImageFont.truetype(FONT,font.size-1)
            check(font.getlength(s)<466)
            draw.text((4,y+40),s,font=font,fill=0)
            pic.paste(cuts[k],(470,y))
        return image_bytes(pic)

    def order(self,flip):
        # Start independently of the original A/B ordering.
        pair = tuple(sorted((0,1),key=self.pair.__getitem__))
        turn = int(digest(encode([self.group,self.uid,"H39-v1"]))[:2],16)%2
        return pair[::-1] if turn!=flip else pair


def hide(items):
    """Align the marks by offset. No spelling lookup or use of the other line's solution."""
    rows = [it.text.split() for it in items]
    if any(row.count(MARK)!=1 for row in rows) or len({len(r) for r in rows})!=1:
        return {it.uid:None for it in items}
    at = {r.index(MARK) for r in rows}
    kept = {tuple(w if i not in at else "[...]" for i,w in enumerate(row)) for row in rows}
    if len(kept)!=1 or len(at)!=len(rows):
        return {it.uid:None for it in items}
    masked, = kept
    return {it.uid:" ".join("[HERE]" if w==MARK else masked[i] for i,w in enumerate(row))
            for it,row in zip(items,rows,strict=True)}


def prepare(path,pin):
    archive = inventory(path,pin)
    records,groups = {},defaultdict(list)
    for packet in ("d01","d02","d03","d04"):
        tsv = archive.pop(packet+"/items.tsv").decode("utf-8").splitlines()
        for row in tsv:
            uid,kind,x,y,txt = row.split("\t")
            check(re.fullmatch("i[0-9]{4}",uid) and uid not in records and kind=="word")
            check(0<len(x)<=80 and 0<len(y)<=80 and x!=y and 0<len(txt)<2200)
            stem = packet+"/items/"+uid
            sheet = archive.pop(stem+".png")
            strips = tuple(archive.pop(stem+suffix) for suffix in ("_a.png","_a.jpg","_b.png","_b.jpg")
                           if stem+suffix in archive)
            check(1<=len(strips)<=2)
            it = Item(uid,(x,y),txt,strips,sheet)
            groups[it.group].append(it)
            records[uid] = it
    check(not any("/" in name for name in archive))
    check(len(records)==135 and sum(ending(*r.pair) for r in records.values())==71,"wrong development panel")
    prompts = {}
    counts = Counter(items=len(records),rows=len(groups))
    for group in groups.values():
        masked = hide(group)
        prompts.update(masked)
        for it in group:
            top,cuts = it.split()
            check(top.height==10+sum(round(im.height*min(2.0,1500/im.width))+6
                                      for im in map(pictures,it.strips)), "wrong image layout")
            counts["multiple"] += int(len(group)>1)
            counts["no_context"] += int(masked[it.uid] is None)
            counts["examples_"+str(sum(pic.getextrema()[0]<200 for pic in cuts))] += 1
    return records,prompts,counts
