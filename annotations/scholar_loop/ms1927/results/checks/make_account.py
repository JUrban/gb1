"""Writes lecture_v3.md from lecture/lecture.md: exact replacements (each must occur once) and result / fault numbers."""
import re, sys
s = open('lecture/lecture.md', encoding='utf8').read()
R = []
for blk in open('checks/src/account.txt', encoding='utf8').read().split('\n%%\n'):
    if not blk.strip(): continue
    a, b = blk.split('\n=>\n'); R.append((a.strip('\n'), b.strip('\n')))
bad = 0
for a, b in R:
    n = s.count(a)
    if n != 1: bad += 1; print('FOUND', n, 'TIMES:', a[:90])
    else: s = s.replace(a, b)
tail = open('checks/src/account_tail.txt', encoding='utf8').read()
open('lecture_v3.md', 'w', encoding='utf8').write(s.rstrip('\n') + '\n\n' + tail)
ids = {l.split('\t')[0] for f in ('results.tsv', 'slips.tsv', 'cross.tsv') for l in open(f, encoding='utf8')}
txt = open('lecture_v3.md', encoding='utf8').read()
got = set(re.findall(r'\b[RSX]\d{2,3}\b', txt))
for m in re.finditer(r'\b([RS])(\d+) ?(?:-|–|to) ?\1(\d+)\b', txt):
    for k in range(int(m[2]), int(m[3])+1): got.add(f"{m[1]}{k:0{len(m[2])}d}")
print(bad, 'not placed;', 'unknown ids', sorted(got - ids)[:10])
print('results not cited:', ' '.join(sorted(i for i in ids if i[0] == 'R' and i not in got)))
print('faults not cited:', ' '.join(sorted(i for i in ids if i[0] == 'S' and i not in got)))
print('marks [Qn] kept:', sorted(re.findall(r'\[Q\d+\]', open('lecture/lecture.md', encoding='utf8').read())) == sorted(re.findall(r'\[Q\d+\]', txt)))
print('words of the last section:', len(tail.split()))
