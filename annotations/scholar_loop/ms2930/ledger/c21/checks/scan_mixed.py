"""Context scan: formulas of whole.md in which & and v stand at one level without brackets (evidence for his binding)."""
import re
pg='';n=0
for i,l in enumerate(open('whole.md',encoding='utf-8'),1):
    if l.startswith('## '): pg=l.strip()
    for f in re.findall(r'\$([^$]*)\$',l):
        g=f
        for _ in range(9): g=re.sub(r'\([^()]*\)','P',g)
        for part in re.split(r'\\seq|\\to|\\sim',g):
            if re.search(r'\\&',part) and re.search(r'\\lor|\\vee',part) and '\\overline{' not in re.sub(r'\\overline\{[^{}&]*\}','',part) and n<25:
                n+=1; print(i,pg[3:],f[:130])
