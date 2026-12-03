import sys,json,struct,collections
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
ROW={}
for l in open('/tmp/legions.txt'):
    r,rest=l.split(' ',1); ROW[int(r)]=rest.split(' | ')[0].strip()
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
f=core.SaveFile(core.unpack(open(sys.argv[1],'rb').read())); p=f.payload
pool={}
for st in (core.party_store(f),core.reliquary_store(f)):
    if st:
        for l in core.legions(f,st[2]): pool[l.id]=l
recs=[]
for blkname in f.block_names():
    b=f.block(blkname)
    for hx,info in U.items():
        k=info.get('name'); h=struct.pack('<I',int(hx,16)); i=b.start
        while True:
            i=p.find(h,i,b.end)
            if i<0: break
            try:
                u=core.SaveUnit.read(f,i-10)
                if u.person==int(hx,16) and 800<u.end-u.start<4000: recs.append((blkname,u.start,u.end,k))
            except Exception: pass
            i+=1
recs=sorted(set(recs),key=lambda r:r[1])
ids=collections.defaultdict(list); out=[]
for blk,s,e,k in recs:
    lid=None
    for i in range(e-17,s,-1):
        if p[i]==1:
            q=struct.unpack_from('<Q',p,i+9)[0]
            if q in pool: lid=q;at=i; break
    t=core.tail_at(p,s,e)
    name=ROW.get(pool[lid].row) if lid else None
    if lid: ids[lid].append((blk,k))
    out.append((blk,hex(s),k,name,p[at+2] if lid else None,p[t-9] if t>=0 else None,'' if k not in PLAN else ('OK' if name==PLAN[k] else 'PLAN:'+PLAN[k])))
for o in out: print(*o,sep=' | ')
print('shared:',[v for v in ids.values() if len(v)>1])
