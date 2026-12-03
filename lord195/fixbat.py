import sys,json,struct,random,os
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/work160')
import fefw_core as core
from num import num_at
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
ROWID={}
for l in open('/tmp/legions.txt'):
    r,rest=l.split(' ',1); ROWID[rest.split(' | ')[0].strip()]=int(r)
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
PIDS={}
for hx,v in U.items():
    if v.get('name'): PIDS.setdefault(v['name'],[]).append(int(hx,16))
fn,blkname,which=sys.argv[1],sys.argv[2],sys.argv[3]   # which: reliq|party
path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
random.seed(195)
def load(): return core.SaveFile(core.unpack(raw)) if 'f' not in globals() else f
def store(f): return core.reliquary_store(f) if which=='reliq' else core.party_store(f)
def allids(f):
    s=set()
    for st in (core.party_store(f),core.reliquary_store(f)):
        if st: s|={l.id for l in core.legions(f,st[2])}
    return s
def records(f):
    p=f.payload; b=f.block(blkname); out={}
    for k,hs in PIDS.items():
      for h in hs:
        hb=struct.pack('<I',h); i=b.start
        while True:
              i=p.find(hb,i,b.end)
              if i<0: break
              try:
                  u=core.SaveUnit.read(f,i-10)
                  if u.person==h and 800<u.end-u.start<4000: out.setdefault(k,u)
              except Exception: pass
              i+=1
    return out
def legion_in(f,u,ids):
    p=f.payload
    for i in range(u.end-17,u.start,-1):
        if p[i]==1 and struct.unpack_from('<Q',p,i+9)[0] in ids: return i
    return None
f=core.SaveFile(core.unpack(raw))
ids=allids(f); recs=records(f)
pool=core.legions(f,store(f)[2]); poolids={l.id for l in pool}
cur={k:(lambda a:(f.payload[a+1],struct.unpack_from('<Q',f.payload,a+9)[0]) if a is not None else None)(legion_in(f,u,ids)) for k,u in recs.items()}
# ids held by units we keep as they are
keep_used={v[1] for k,v in cur.items() if v and (k not in PLAN or (v[0]==ROWID[PLAN[k]] and v[1] in poolids))}
# a kept id held by two planned units: only the first keeps it
seen=set(); need={}
for k in PLAN:
    if k not in recs: continue
    v=cur[k]
    if v and v[0]==ROWID[PLAN[k]] and v[1] in poolids and v[1] not in seen: seen.add(v[1]); continue
    need[k]=ROWID[PLAN[k]]
used=keep_used|seen
# kept non-plan holders share? leave them
chosen={}; added=0
for k,row in need.items():
    inst=next((l for l in pool if l.row==row and l.id not in used),None)
    if inst is None:
        inst=core.Legion(row,0,random.getrandbits(63)); pool.append(inst); added+=1
    used.add(inst.id); chosen[k]=inst.id
if added: f=core.SaveFile(core.with_legions(f,store(f)[2],pool))
inplace=0; inserted=0; failed=[]
for k,lid in chosen.items():
    ids=allids(f); u=records(f)[k]; a=legion_in(f,u,ids); row=ROWID[PLAN[k]]
    if a is not None:
        f.payload[a+1]=row; struct.pack_into('<Q',f.payload,a+9,lid); inplace+=1
    else:
        g=core.gear(f,u)
        if g is None:
            n=num_at(f.payload,u); p=f.payload
            if n is not None and p[n-1]==0 and p[n-2]==0 and p[n-3]==0: g=core.Gear(p[n],n-3,1,None,n-2,1,None)
        if g is None: failed.append(k); continue
        owner=g.unit_number or 0
        f=core.SaveFile(core.with_gear(f,u,g,g.ride,core.Legion(row,owner,lid))); inserted+=1
open(path,'wb').write(core.pack(raw,f.payload))
print(fn,blkname,'needed',len(need),'in place',inplace,'inserted',inserted,'new pool entries',added,'failed',failed,flush=True)
