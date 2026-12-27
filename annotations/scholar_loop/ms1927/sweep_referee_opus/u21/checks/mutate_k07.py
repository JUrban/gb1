"""Reader's K07 with a deliberately wrong 'sub' (functions keep only the first child replaced): does its equality notice?"""
import os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','proof','checks','run_all.py')
s=open(p,encoding='utf-8').read()
new="    return (e[0],) + (sub(e[1], m),) + tuple(e[2:])"
old="    return (e[0],) + tuple(sub(x, m) for x in e[1:])"
assert s.count(old)==1
exec(compile(s.replace(old,new),'mutant','exec'),{'__name__':'m'})
