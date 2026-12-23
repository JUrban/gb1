#!/usr/bin/env python
"""Print the indexed transcription tokens of the block containing a page, and
the segmented lines of that page (id, #blobs, width).  Used while preparing
line alignments by hand (annotations/align/pNNN.txt)."""
import json, sys
P = json.load(open('/project/data/transcript/pages.json'))
for a in sys.argv[1:]:
    pg = int(a)
    b = [p for p in P if pg in p['pages']]
    if not b:
        print(pg, 'NO TRANSCRIPT BLOCK'); continue
    b = b[0]
    s = []
    for i, t in enumerate(b['tokens']):
        if t['k'] == 'm': x = '⟦' + t['t'][:36] + '⟧'
        elif t['k'] == 'gap': x = '<<GAP>>'
        elif t['k'] == 'note': x = '{NOTE:' + t['t'][:50] + '}'
        else: x = t['t'] + ('?' if t.get('unc') else '') + ('~' if t.get('cancelled') else '') + ('^' if t.get('ed') else '')
        s.append(f'{i}:{x}')
    print(f'== page {pg} (block pages {b["pages"]}) ==')
    print(' '.join(s))
    L = json.load(open(f'/project/data/lines/p{pg:03d}.json'))
    print('lines(id,blobs,width):', ' '.join(f'{l["line"]}:{len(l["tokens"])}/{l["w"]}' for l in L['lines']))
