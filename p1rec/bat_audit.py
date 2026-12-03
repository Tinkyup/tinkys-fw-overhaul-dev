import sys,os;sys.path.insert(0,'/home/claude/save143');sys.path.insert(0,'/home/claude/p1rec')
from rl import *
import audit_clear as A
W=['Mars','Tahonia','Castor','Eshmel','Tialla','Dietrich','Noctula','Diego','Majide','Guzran','Dante']
for fn in sys.argv[1:]:
    try:
        f=core.SaveFile(core.unpack(open(fn,'rb').read())); T=core.SaveTree.read(f.payload)
        P=core.legions(f,core.party_store(f)[2]); R=core.legions(f,core.reliquary_store(f)[2]) if core.reliquary_store(f) else []
    except Exception as e: print(fn,'ERR',e); continue
    pid={l.id for l in P}; rid={l.id for l in R}; res={}
    for u in pool_units(f,T):
        n=A.nm(u.person)
        if n not in W: continue
        g=core.gear(f,u)
        res[n]='none' if not g or not g.legion else ('row%d %s%s'%(g.legion.row,'P' if g.legion.id in pid else '-','R' if g.legion.id in rid else '-'))
    print(f'{fn:18} reliq {len(R):3}',res)
