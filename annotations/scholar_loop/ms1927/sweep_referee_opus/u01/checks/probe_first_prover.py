import io,contextlib,itertools,random
ns={}
with contextlib.redirect_stdout(io.StringIO()): exec(open('checks/run_all.py').read(),ns)
V=ns['valid'];random.seed(5)
def ev(f,e,F,D):
    o=f[0]
    if o=='F':return (e[f[1]],e[f[2]]) in F
    if o=='=':return e[f[1]]==e[f[2]]
    if o=='not':return not ev(f[1],e,F,D)
    if o=='and':return ev(f[1],e,F,D) and ev(f[2],e,F,D)
    if o=='or':return ev(f[1],e,F,D) or ev(f[2],e,F,D)
    if o=='imp':return (not ev(f[1],e,F,D)) or ev(f[2],e,F,D)
    if o=='iff':return ev(f[1],e,F,D)==ev(f[2],e,F,D)
    g=(ev(f[2],{**e,f[1]:d},F,D) for d in D)
    return all(g) if o=='all' else any(g)
def mat(d,vs):
    if d==0: return (random.choice('F=F'),random.choice(vs),random.choice(vs))
    o=random.choice(['not','and','or','imp'])
    return (o,mat(d-1,vs)) if o=='not' else (o,mat(d-1,vs),mat(d-1,vs))
def sent():
    vs=['x','y','z'][:random.choice([2,3])]
    f=mat(2,vs)
    for v in vs: f=(random.choice(['all','ex']),v,f)
    return f
mods=[(range(n),{p for i,p in enumerate(itertools.product(range(n),repeat=2)) if b>>i&1}) for n in (1,2,3) for b in range(2**(n*n))]
pr=bad=tot=inv=0
for _ in range(400):
    f=sent() if random.random()<.5 else ('imp',sent(),sent())
    try: v=V(f,1)
    except AssertionError: continue
    t=all(ev(f,{},F,D) for D,F in mods)
    tot+=1; pr+=v; inv+=not t; bad+= v and not t
print(tot,'sentences',pr,'proved',inv,'have countermodel',bad,'unsound')
