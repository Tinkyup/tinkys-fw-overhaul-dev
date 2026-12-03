import sys,json,struct,random
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
NAME={int(hx,16):v['name'] for hx,v in U.items() if v.get('name')}
ROWID={};ROWNM={}
for l in open('/tmp/legions.txt'):
    r,rest=l.split(' ',1); n=rest.split(' | ')[0].strip(); ROWID[n]=int(r); ROWNM[int(r)]=n
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
def real_records(f,blk):
    """unit records in a block; a 'record' starting inside another one is just an id in its data"""
    p=f.payload;b=f.block(blk);c=[]
    for h in NAME:
        hb=struct.pack('<I',h);i=b.start
        while True:
            i=p.find(hb,i,b.end)
            if i<0:break
            try:
                u=core.SaveUnit.read(f,i-10)
                if u.person==h and 800<u.end-u.start<4000 and u.end<=b.end: c.append(u)
            except Exception: pass
            i+=1
    c.sort(key=lambda u:u.start); out=[]; reach=-1
    for u in c:
        if u.start<reach: continue
        out.append(u); reach=u.end
    return out
def slot(p,u):
    j=None
    for x in range(u.end-5,u.start+10,-1):
        if p[x]==0x43 and p[x-5]==0x43 and p[x-10]==0x43: j=x;break
    if j is None: return None
    x=j+5
    while p[x]==0: x+=1
    if p[x]!=0x23 or p[x+1]!=0: return None
    return x+2
def number(p,u):
    t=core.tail_at(p,u.start,u.end); return p[t-9] if t>=0 else 0
def report(f,blk,store):
    p=f.payload; pool={l.id:l for l in core.legions(f,store(f)[2])}; res=[];seen={}
    for u in real_records(f,blk):
        k=NAME[u.person]; a=slot(p,u)
        if a is None: res.append((k,'?')); continue
        if p[a]==0: res.append((k,None)); continue
        lid=struct.unpack_from('<Q',p,a+9)[0]
        res.append((k,(ROWNM.get(p[a+1]),lid in pool,p[a+2]))); seen.setdefault(lid,[]).append(k)
    return res,[v for v in seen.values() if len(v)>1]
if __name__=='__main__':
    fn,blk,which=sys.argv[1:4]; dry=len(sys.argv)>4
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); random.seed(1952)
    store=(lambda f:core.reliquary_store(f)) if which=='reliq' else (lambda f:core.party_store(f))
    f=core.SaveFile(core.unpack(raw)); p=f.payload
    recs=real_records(f,blk); pool=core.legions(f,store(f)[2]); pid={l.id for l in pool}
    print(fn,blk,'records',len(recs),'names',len({NAME[u.person] for u in recs}))
    state={}
    for u in recs:
        k=NAME[u.person]; a=slot(p,u)
        state.setdefault(k,(u,a,None if a is None or p[a]==0 else (p[a+1],struct.unpack_from('<Q',p,a+9)[0])))
    used=set(); need={}
    # keep: non-plan units' ids, and plan units already right (first holder only)
    for k,(u,a,cur) in state.items():
        if cur and k not in PLAN: used.add(cur[1])
    for k,(u,a,cur) in state.items():
        if k not in PLAN: continue
        if a is None: print('  no slot found:',k); continue
        if cur and cur[0]==ROWID[PLAN[k]] and cur[1] in pid and cur[1] not in used: used.add(cur[1]); continue
        need[k]=ROWID[PLAN[k]]
    chosen={}; added=0
    for k,row in need.items():
        inst=next((l for l in pool if l.row==row and l.id not in used),None)
        if inst is None: inst=core.Legion(row,0,random.getrandbits(63)); pool.append(inst); added+=1
        used.add(inst.id); chosen[k]=inst.id
    print('  to fix',len(need),sorted(need),'new pool entries',added)
    if dry: sys.exit()
    if added: f=core.SaveFile(core.with_legions(f,store(f)[2],pool))
    # re-find after the pool write; in-place first, then inserts from the back
    p=f.payload; ins=[]
    for u in real_records(f,blk):
        k=NAME[u.person]
        if k not in chosen or k in [x[1] for x in ins]: continue
        a=slot(p,u); owner=0 if blk=='GameUserData' else number(p,u)
        L=core.Legion(need[k],owner,chosen[k])
        if p[a]==1: p[a:a+17]=L.bytes()
        else: ins.append((a,k,u.start,L))
        chosen[k]=None if p[a]==1 else chosen[k]
    for a,k,start,L in sorted(ins,reverse=True):
        tr=core.SaveTree.read(f.payload); node=tr.node_at(start)
        f=core.SaveFile(tr.splice(node,a,1,L.bytes()))
    open(path,'wb').write(core.pack(raw,f.payload))
    g=core.SaveFile(core.unpack(open(path,'rb').read()))
    res,shared=report(g,blk,store)
    bad=[(k,v) for k,v in res if k in PLAN and (not v or v=='?' or v[0]!=PLAN[k] or not v[1])]
    print('  after: planned units wrong',bad,'| shared',shared,'| editor units',len(g.units()),flush=True)
