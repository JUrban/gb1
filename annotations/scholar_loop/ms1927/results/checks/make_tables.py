"""Builds results.tsv, slips.tsv, corrections.tsv, cross.tsv from checks/src/*.txt and tests references and formulas."""
import sys, re, os, collections
sys.path.insert(0, 'tools'); import logic
ids = {}
for u in sorted(os.listdir('units')):
    f = f'units/{u}/ledger.tsv'
    if os.path.exists(f): ids[u] = {l.split('\t')[0]: l.split('\t') for l in open(f, encoding='utf8').read().split('\n') if l.strip()}
def refs(s, where):
    for u, ls in re.findall(r'\b([dhn]\d\d):((?:L\d+)(?:,L\d+)*)', s):
        for l in ls.split(','):
            if l not in ids[u]: print('NO SUCH LINE', where, u, l)
def rows(*fs, n):
    out = []
    for f in fs:
        if not os.path.exists('checks/src/'+f): continue
        for k, l in enumerate(open('checks/src/'+f, encoding='utf8').read().split('\n')):
            if not l.strip(): continue
            r = [c.strip() for c in l.split('¦')]
            if len(r) != n: print('COLUMNS', f, k+1, len(r), l[:80])
            if '\t' in l: print('TAB', f, k+1)
            out.append(r)
    return out
def write(name, rs):
    open(name, 'w', encoding='utf8').write('\n'.join('\t'.join(c or '-' for c in r) for r in rs) + '\n')
ST = ['proved on the page','proved on the page with a repair','stated, proof supplied by a reader','stated, tested only','stated, not checked','fails as written','left open by the page']
R = rows('results_1.txt','results_2.txt','results_3.txt', n=8)
R = [[f'R{i+1:03d}'] + r for i, r in enumerate(R)]
used = collections.defaultdict(set)
for r in R:
    refs(r[7], r[0])
    for u, ls in re.findall(r'\b([dhn]\d\d):((?:L\d+)(?:,L\d+)*)', r[7]): used[u] |= set(ls.split(','))
    if r[6] not in ST: print('STATUS', r[0], r[6])
    if r[5] != '-':
        try:
            f = r[5]
            ok = logic.taut(f) if not re.search(r'\w\(|=', f) else None
            if ok is None:
                for n in (3, 2):
                    try: ok = logic.valid_upto(f, n) is None; break
                    except ValueError: continue
            if (ok is False) != (r[6] == 'fails as written') : print('FORMULA', r[0], ok, f[:90])
        except Exception as e: print('PARSE', r[0], e, f[:80])
write('results.tsv', R)
S = rows('slips.txt', n=9); S = [[f'S{i+1:02d}'] + r for i, r in enumerate(S)]
for r in S: refs(r[8], r[0])
write('slips.tsv', S)
K = rows('corrections.txt', n=5); write('corrections.tsv', K)
for i, r in enumerate(K): refs(r[2], f'corr {i+1}')
X = rows('cross.txt', n=8); write('cross.tsv', X)
for r in X: refs(r[4], r[0])
print(len(R), 'results', dict(collections.Counter(r[6] for r in R)))
print(len(S), 'slips', dict(collections.Counter(r[4] for r in S)), dict(collections.Counter(r[7] for r in S)))
print(len(K), 'corrections', dict(collections.Counter(r[3] for r in K)))
print(len(X), 'cross', dict(collections.Counter(r[6].split(':')[0] for r in X)))
cited = {x for r in R + S for x in re.findall(r'\bS\d\d\b', r[8] if len(r) == 9 else '')}
print('S not cited in results:', [r[0] for r in S if r[0] not in cited])
print('X cited but absent:', sorted({x for r in R + S for x in re.findall(r'\bX\d\d\b', ' '.join(r))} - {r[0] for r in X}))
if 'left' in sys.argv:
    for u in ids: 
        m = [l for l in ids[u] if l not in used[u] and ids[u][l][3] != 'reading' and ids[u][l][9] != 'not checkable']
        if m: print(u, ' '.join(f"{l}" for l in m))
