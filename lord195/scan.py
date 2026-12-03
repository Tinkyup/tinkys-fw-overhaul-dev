import sys,json,struct
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
nm=lambda u:U.get('%08x'%u.person,{}).get('name')
f=core.SaveFile(core.unpack(open(sys.argv[1],'rb').read())); p=f.payload
pool={l.id:l for l in core.legions(f,core.party_store(f)[2])}
rq=core.reliquary_store(f); pool2={l.id:l for l in core.legions(f,rq[2])} if rq else {}
res=[]
for u in f.units():
    t=core.tail_at(p,u.start,u.end); num=p[t-9] if t>=0 else None
    lid=None
    for i in range(u.end-9,u.start,-1):
        if p[i]==1:
            q=struct.unpack_from('<Q',p,i+9)[0] if i+17<=u.end else None
            if q in pool or q in pool2: lid=q; break
    L=pool.get(lid) or pool2.get(lid)
    res.append((nm(u),num,(L.row,L.owner,p[i+2]) if L else None))
print(sys.argv[1],'pool',len(pool),len(pool2),'owned',sum(1 for l in pool.values() if l.owner))
for r in res: print(' ',r)
