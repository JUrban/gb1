"""Build the readers' prompts for N79 from config/reader_briefs.md, word for word (only folder, pages, letter change)."""
import json, re, sys
S = '/tmp/claude-1001/s/330651796628/scratchpad/m34'
man = [m['name'] for m in json.load(open('/project/data/ms1934/R1/pages.json'))]
g = json.load(open(S + '/groups.json'))
briefs = open('/project/config/reader_briefs.md').read()
def brief(title):
    m = re.search(r'^## %s\n.*?```\n(.*?)```' % title, briefs, re.S | re.M)
    return m.group(1).rstrip('\n')
NUM = {2: 'two', 3: 'three', 4: 'four', 5: 'five'}
def describe(ks):
    """'four pages: p044 and p045 (the two sides of one opening) ...' from the photograph names."""
    parts = []; i = 0; ks = list(ks); used = set()
    by_photo = {}
    for k in ks: by_photo.setdefault(man[k - 1].rsplit('_', 1)[0], []).append(k)
    for k in ks:
        if k in used: continue
        name = man[k - 1]; photo, side = name.rsplit('_', 1); sib = [x for x in by_photo[photo] if x != k]
        if sib:
            o = sib[0]; used.update((k, o)); a, b = sorted((k, o), key=lambda x: 'LSR'.index(man[x - 1][-1]))
            if 'S' in (man[a - 1][-1], man[b - 1][-1]):
                parts.append(f"p{a:03d} and p{b:03d} (two loose leaves lying side by side in one photograph, p{a:03d} on the left)")
            else:
                parts.append(f"p{a:03d} and p{b:03d} (the two sides of one opening)")
        else:
            used.add(k)
            parts.append(f"p{k:03d} (" + {'L': 'the left side of an opening', 'R': 'the right side of an opening', 'S': 'a page photographed alone'}[side] + ")")
    return f"{NUM[len(ks)]} pages: " + (', '.join(parts[:-1]) + ' and ' + parts[-1] if len(parts) > 1 else parts[0])
if __name__ == '__main__' and len(sys.argv) == 1:
    lay = brief('Layout'); out = {}
    for k, v in g['layout'].items():
        p = lay.replace('FOLDER', f'{S}/lay_{k}').replace('PAGES (say which are the two sides of one opening)', describe(v))
        assert 'FOLDER' not in p and 'PAGES' not in p
        open(f'{S}/lay_{k}.prompt', 'w').write(p); out[k] = describe(v)
    for k, d in out.items(): print(k, '|', d)


def text_prompts():
    tx = brief('Text'); W = {6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven'}
    for t, ks in g['text'].items():
        runs = []; a = b = ks[0]
        for k in ks[1:] + [None]:
            if k == b + 1: b = k; continue
            runs.append(f"{a:03d}-{b:03d}" if a != b else f"{a:03d}"); a = b = k
        gaps = [k for k in range(ks[0], ks[-1] + 1) if k not in ks]
        note = f"{W[len(ks)]} pages of one notebook: " + (" and ".join(runs) if len(runs) < 3 else ", ".join(runs[:-1]) + " and " + runs[-1])
        if gaps:
            note += " (" + (f"{gaps[0]:03d} is a second photograph of one of your pages and is" if len(gaps) == 1 else ", ".join(f"{k:03d}" for k in gaps) + " are second photographs of pages of yours and are") + " not in your folder)"
        p = tx.replace('FOLDER/', f'{S}/{t}/').replace('N pages of one notebook: LIST', note)
        assert 'FOLDER' not in p and 'LIST' not in p
        open(f'{S}/{t}.prompt', 'w').write(p); print(t, '|', note)


def look_prompts():
    lk = brief('Image')
    for i, (key, ks) in enumerate(g['look'].items()):
        letter = 'abcdefghijklmnopqrstuvwxyz'[i]
        names = [f'{k:03d}' for k in ks]
        lst = f"{names[0]}, {names[1]} and {names[2]}" if len(names) == 3 else f"{names[0]} and {names[1]}"
        files = ', '.join(f'p{n}.json' for n in names)
        p = lk.replace('FOLDER/', f'{S}/look/').replace('Your pages are LIST ONLY (other readers do OTHERS in the same folder', f'Your pages are {lst} ONLY (other readers do all the other pages in the same folder')
        p = p.replace('answers/ (pNNN.json).', f'answers/ ({files}).').replace('work_X/', f'work_{letter}/').replace('Do all N pages.', 'Do all three pages.' if len(names) == 3 else 'Do both pages.')
        assert 'FOLDER' not in p and 'LIST' not in p and 'OTHERS' not in p and 'work_X' not in p and 'all N pages' not in p and 'pNNN.json)' not in p
        open(f'{S}/look_{letter}.prompt', 'w').write(p); print(letter, '|', lst)


if len(sys.argv) > 1 and sys.argv[1] == 'text': text_prompts()
if len(sys.argv) > 1 and sys.argv[1] == 'look': look_prompts()
