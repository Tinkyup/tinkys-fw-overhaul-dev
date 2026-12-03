import sys,json,struct,collections
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
nm=lambda u:U.get('%08x'%u.person,{}).get('name')
ROW={}
for l in open('/tmp/legions.txt'):
    r,rest=l.split(' ',1); ROW[int(r)]=rest.split(' | ')[0].strip()
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
for fn in sys.argv[1:]:
    f=core.SaveFile(core.unpack(open('/home/claude/out175/000/'+fn,'rb').read())); p=f.payload
    st=core.party_store(f); rq=core.reliquary_store(f)
    pool={l.id:l for l in (core.legions(f,st[2]) if st else [])}
    if rq: pool.update({l.id:l for l in core.legions(f,rq[2])})
    have={}; wrong=[]; none=[]; ids=collections.defaultdict(list)
    for u in f.units():
        k=nm(u)
        lid=None
        for i in range(u.end-17,u.start,-1):
            if p[i]==1:
                q=struct.unpack_from('<Q',p,i+9)[0]
                if q in pool: lid=q; break
        if lid: ids[lid].append(k)
        if k in PLAN:
            if not lid: none.append(k)
            elif ROW.get(pool[lid].row)!=PLAN[k]: wrong.append(f'{k}:{ROW.get(pool[lid].row)}')
    dup=[v for v in ids.values() if len(v)>1]
    print(f'{fn}: units {len(f.units())} | no battalion {none} | other battalion {wrong} | shared {dup}',flush=True)
