"""Copies of photographs without embedded metadata; the image data is not touched.

    strip_photo_metadata.py SRC_DIR DST_DIR

Phone and camera files carry where and when a photograph was taken, the device, and sometimes a name.  The
supplied originals stay as they are (HANDOFF: byte-for-byte unchanged); what goes into the public repository
is a copy of each JPEG file in which

* every application segment is left out except the JFIF header (APP0), an ICC colour profile (APP2
  `ICC_PROFILE`) and Adobe's colour marker (APP14): that removes EXIF with its GPS block and maker notes,
  XMP, IPTC/Photoshop blocks and multi-picture indexes;
* comment segments are left out;
* anything after the end of the first image is left out (phones append further images there);
* if the original's EXIF orientation is not 1, a minimal EXIF block with that one tag is put in, so that the
  copy is shown the same way round.

Quantisation and Huffman tables, the frame header and the entropy-coded data are copied byte for byte, so
the decoded pixels are identical.  The script checks that for every file (and that no GPS block, XMP or
comment is left) and writes MANIFEST.tsv: name, bytes, SHA-256 of the copy, SHA-256 of the original, width,
height, orientation.  File names are kept; macOS side files (`._*`) are not copied.
"""
import collections, hashlib, os, sys


def orientation_segment(value: int) -> bytes:
    """APP1 with an EXIF block that holds the orientation tag only"""
    tiff = b"MM\x00\x2a\x00\x00\x00\x08" + b"\x00\x01" + b"\x01\x12\x00\x03\x00\x00\x00\x01" + value.to_bytes(2, "big") + b"\x00\x00" + b"\x00\x00\x00\x00"
    payload = b"Exif\x00\x00" + tiff
    return b"\xff\xe1" + (len(payload) + 2).to_bytes(2, "big") + payload


def strip(data: bytes, orientation: int = 1):
    """(copy, Counter of segments left out, bytes after the first image that were dropped)"""
    assert data[:2] == b"\xff\xd8", "not a JPEG file"
    out, i, removed = [b"\xff\xd8"], 2, collections.Counter()
    extra = orientation_segment(orientation) if orientation and orientation != 1 else b""
    placed = False
    while True:
        assert data[i] == 0xFF, f"marker expected at byte {i}"
        while data[i + 1] == 0xFF:                       # fill bytes before a marker
            i += 1
        m = data[i + 1]
        is_jfif = m == 0xE0 and data[i + 4:i + 9] == b"JFIF\x00"
        if not placed and not is_jfif:                   # the orientation block goes after the JFIF header, before everything else
            out.append(extra); placed = True
        if m == 0xD9:                                    # end of image
            out.append(b"\xff\xd9"); i += 2
            break
        if m == 0x01 or 0xD0 <= m <= 0xD7:               # markers without a length
            out.append(data[i:i + 2]); i += 2
            continue
        n = int.from_bytes(data[i + 2:i + 4], "big")
        seg = data[i:i + 2 + n]
        if m == 0xDA:                                    # start of scan: header, then entropy-coded data up to the next real marker
            j = i + 2 + n
            while True:
                j = data.index(b"\xff", j)
                nx = data[j + 1]
                if nx == 0x00 or 0xD0 <= nx <= 0xD7:     # stuffed byte or restart marker: part of the scan
                    j += 2
                elif nx == 0xFF:
                    j += 1
                else:
                    break
            out.append(data[i:j]); i = j
            continue
        keep = True
        if 0xE0 <= m <= 0xEF:
            keep = is_jfif or (m == 0xE2 and seg[4:16] == b"ICC_PROFILE\x00") or (m == 0xEE and seg[4:9] == b"Adobe")
        elif m == 0xFE:
            keep = False
        if keep:
            out.append(seg)
        else:
            removed["COM" if m == 0xFE else f"APP{m - 0xE0}"] += 1
        i += 2 + n
    return b"".join(out), removed, len(data) - i


def main(src, dst):
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    os.makedirs(dst, exist_ok=True)
    names = sorted(f for f in os.listdir(src) if not f.startswith(".") and f.lower().endswith((".jpg", ".jpeg")))
    rows, total = [], collections.Counter()
    for f in names:
        data = open(os.path.join(src, f), "rb").read()
        with Image.open(os.path.join(src, f)) as im:
            orient = int(im.getexif().get(274) or 1)
            ref = np.asarray(im)
        copy, removed, tail = strip(data, orient)
        total.update(removed); total["bytes after the first image"] += tail
        path = os.path.join(dst, f)
        with open(path, "wb") as fh:
            fh.write(copy)
        with Image.open(path) as im:                      # the checks
            ex = im.getexif()
            assert np.array_equal(np.asarray(im), ref), f"{f}: pixels differ"
            assert set(ex.keys()) <= {274} and int(ex.get(274) or 1) == orient, f"{f}: EXIF left: {dict(ex)}"
            assert not ex.get_ifd(0x8825) and not ex.get_ifd(0x8769), f"{f}: GPS or EXIF sub-block left"
            assert not ({"xmp", "comment", "photoshop", "mp", "exif"} - ({"exif"} if orient != 1 else set())) & set(im.info), f"{f}: {sorted(im.info)}"
            w, h = im.size
        for needle in (b"http://ns.adobe.com", b"GPS", b"Apple", b"OLYMPUS", b"iPhone"):
            assert needle not in copy[:copy.index(b"\xff\xda")], f"{f}: {needle!r} left in the header"
        rows.append((f, len(copy), hashlib.sha256(copy).hexdigest(), hashlib.sha256(data).hexdigest(), w, h, orient))
    with open(os.path.join(dst, "MANIFEST.tsv"), "w", encoding="utf-8") as fh:
        fh.write("file\tbytes\tsha256\tsha256_of_original\twidth\theight\torientation\n")
        for r in rows:
            fh.write("\t".join(map(str, r)) + "\n")
    print(f"{len(rows)} files -> {dst}; left out: {dict(total)}; with an orientation tag kept: {sum(r[6] != 1 for r in rows)}; pixels identical in all")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
