import sys,json,struct,random
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
PIDS={}
for hx,v in U.items():
    if v.get('name'): PIDS.setdefault(v['name'],[]).append(int(hx,16))
ROWID={}
for l in open('/tmp/legions.txt'):
    r,rest=l.split(' ',1); ROWID[rest.split(' | ')[0].strip()]=int(r)
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
fn,blk,which=sys.argv[1:4]; names=sys.argv[4:]
path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); random.seed(1951)
f=core.SaveFile(core.unpack(raw))
def rec(f,k):
    p=f.payload;b=f.block(blk)
    for hh in PIDS[k]:
        h=struct.pack('<I',hh);i=b.start
        while True:
            i=p.find(h,i,b.end)
            if i<0:break
            try:
                u=core.SaveUnit.read(f,i-10)
                if u.person==hh and 800<u.end-u.start<4000: return u
            except Exception: pass
            i+=1
def slot(p,u):
    j=None
    for x in range(u.end-5,u.start+10,-1):
        if p[x]==0x43 and p[x-5]==0x43 and p[x-10]==0x43: j=x;break
    x=j+5
    while p[x]==0: x+=1
    assert p[x]==0x23 and p[x+1]==0, (hex(u.start),p[x:x+4].hex())
    return x+2
def allused(f):
    p=f.payload; s=set()
    for b in ('GameUserData','UnitPool'):
        bb=f.block(b)
        for i in range(bb.start,bb.end-17):
            if p[i]==1: s.add(struct.unpack_from('<Q',p,i+9)[0])
    return s
st=lambda f: core.reliquary_store(f) if which=='reliq' else core.party_store(f)
pool=core.legions(f,st(f)[2]); used=allused(f)
chosen={}
for k in names:
    row=ROWID[PLAN[k]]
    inst=next((l for l in pool if l.row==row and l.id not in used),None)
    if inst is None: inst=core.Legion(row,0,random.getrandbits(63)); pool.append(inst)
    used.add(inst.id); chosen[k]=inst
f=core.SaveFile(core.with_legions(f,st(f)[2],pool))
for k in names:
    u=rec(f,k); p=f.payload; a=slot(p,u); t=core.tail_at(p,u.start,u.end)
    owner=0 if blk=='GameUserData' else p[t-9]
    L=core.Legion(chosen[k].row,owner,chosen[k].id)
    if p[a]==1:
        p[a:a+17]=L.bytes(); print(k,'replaced stale entry')
    else:
        assert p[a]==0
        tr=core.SaveTree.read(p); node=tr.node_at(u.start)
        f=core.SaveFile(tr.splice(node,a,1,L.bytes())); print(k,'inserted, owner',owner)
open(path,'wb').write(core.pack(raw,f.payload))
