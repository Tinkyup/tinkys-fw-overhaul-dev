import sys,struct;sys.path.insert(0,'/home/claude/save143');sys.path.insert(0,'/home/claude/p1rec');sys.path.insert(0,'/home/claude/lord195')
from rl import *
import audit_clear as A
from bat2 import real_records,slot,NAME
NEW={'Mars':80,'Guzran':80,'Dietrich':80,'Tahonia':99,'Castor':55,'Eshmel':89,'Tialla':60,'Noctula':73,'Diego':82,'Majide':83,'Dante':68}
def entries(f,at):
    p=f.payload; end=f.ptr(at); n=struct.unpack_from('<H',p,at+5)[0]; i=at+7; k=0; out=[]
    while k<n and i<end:
        if p[i]==0: i+=1; k+=1; continue
        out.append(i); i+=17; k+=1
    return out
def run(fn,part3):
    global PART3; PART3=part3
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    try: f=core.SaveFile(core.unpack(raw)); T=core.SaveTree.read(f.payload)
    except Exception as e: print(fn,'skip',e); return
    ps=core.party_store(f)
    if not ps: print(fn,'no party store'); return
    log=[]
    T=core.SaveTree.read(f.payload)
    # live army: take a spare (owner 0) pool copy of the new row
    for u in pool_units(f,T):
        n=A.nm(u.person)
        if n not in NEW: continue
        g=core.gear(f,u)
        if g is None or g.unit_number is None: log.append((n,'no gear')); continue
        cur=g.legion
        if cur and cur.row==NEW[n]: continue
        p=f.payload; ent=entries(f,core.party_store(f)[2])
        spare=next((o for o in ent if p[o+1]==NEW[n] and p[o+2]==0),None)
        if spare is None:
            rs0=core.reliquary_store(f); sid=next((l.id for l in core.legions(f,rs0[2]) if l.row==NEW[n]),None) if rs0 else None
            if sid is None and not part3:
                import random; sid=random.getrandbits(63)|(1<<62)
            if sid is None: log.append((n,'no spare and no store entry',NEW[n])); continue
            PL=core.legions(f,core.party_store(f)[2]); PL.append(core.Legion(NEW[n],g.unit_number,sid))
            f=core.SaveFile(core.with_legions(f,core.party_store(f)[2],PL)); T=core.SaveTree.read(f.payload)
            u=next(x for x in pool_units(f,T) if x.person==u.person); g=core.gear(f,u); p=f.payload; ent=entries(f,core.party_store(f)[2])
            lid=sid; log.append((n,'added to inventory'))
        else:
            p[spare+2]=g.unit_number; lid=struct.unpack_from('<Q',p,spare+9)[0]
        if cur:   # free the old pool copy if it is still listed as this unit's
            for o in ent:
                if struct.unpack_from('<Q',p,o+9)[0]==cur.id and p[o+2]==g.unit_number: p[o+2]=0
        f=core.SaveFile(core.with_gear(f,u,g,g.ride,core.Legion(NEW[n],g.unit_number,lid))); T=core.SaveTree.read(f.payload)
        log.append((n,'->',NEW[n]))
    # clear-data roster (GameUserData records): point at the store's entry for the new row, owner 0
    rs=core.reliquary_store(f)
    if rs:
        R=core.legions(f,rs[2]); byrow={}
        for l in R: byrow.setdefault(l.row,l.id)
        p=f.payload; nr=0
        for u in real_records(f,'GameUserData'):
            n=NAME.get(u.person)
            if n not in NEW or NEW[n] not in byrow: continue
            a=slot(p,u)
            if a is None or p[a]!=1: continue
            if p[a+1]==NEW[n] and struct.unpack_from('<Q',p,a+9)[0]==byrow[NEW[n]]: continue
            p[a+1]=NEW[n]; p[a+2]=0; struct.pack_into('<Q',p,a+9,byrow[NEW[n]]); nr+=1
        if nr: log.append(('roster records',nr))
    if part3:   # drop every row<31 battalion (Part 3 has none); clear units that point at them first
        P=core.legions(f,ps[2]); bad={l.id for l in P if l.row<31}
        rs=core.reliquary_store(f); R=core.legions(f,rs[2]) if rs else []; bad|={l.id for l in R if l.row<31}
        if any(l.row<31 for l in P): f=core.SaveFile(core.with_legions(f,core.party_store(f)[2],[l for l in P if l.row>=31])); log.append('pool -%d'%sum(1 for l in P if l.row<31))
        rs=core.reliquary_store(f)
        if rs and any(l.row<31 for l in R): f=core.SaveFile(core.with_legions(f,rs[2],[l for l in R if l.row>=31])); log.append('store -%d'%sum(1 for l in R if l.row<31))
    core.SaveTree.read(f.payload); core.SaveFile(f.payload).units()
    out=core.pack(raw,f.payload); open(path,'wb').write(out)
    print(fn,'hash',core.hashes_match(out),log,flush=True)
P3={'Auto','Chapter_Ism_3_1','Chapter_Ism_3_2','Chapter_Ism_3_3','Part_Ism_3','Route_Ism'}
for fn in sys.argv[1:]: run(fn,fn in P3)
