import sys,json,struct
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude/work160'); sys.path.insert(0,'/home/claude/work179')
import fefw_core as core
from num import num_at
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
src=open('/home/claude/work179/assign.py').read()
PLAN=eval(src[src.index("PLAN={")+5:src.index("}\nassert")+1])
nm=lambda u:U.get('%08x'%u.person,{}).get('name')
for fn in sys.argv[1:]:
    f=core.SaveFile(core.unpack(open('/home/claude/out175/000/'+fn,'rb').read()))
    st=core.party_store(f); pool=core.legions(f,st[2]) if st else []
    pid={l.id:l for l in pool}
    rq=core.reliquary_store(f); pool2=core.legions(f,rq[2]) if rq else []
    for l in pool2: pid.setdefault(l.id,l)
    res={'ok':[], 'none':[], 'orphan':[], 'ownerwrong':[]}
    for u in f.units():
        k=nm(u)
        if k not in PLAN: continue
        p=f.payload; t=core.tail_at(p,u.start,u.end)
        if t<0: res['none'].append(k+'?'); continue
        base=t-10
        if p[base-17]==1:
            lid=struct.unpack_from('<Q',p,base-8)[0]; num=p[t-9]
            if lid not in pid: res['orphan'].append(k)
            elif pid[lid].owner!=num: res['ownerwrong'].append(f'{k}({pid[lid].owner}/{num})')
            else: res['ok'].append(k)
        else: res['none'].append(k)
    print(fn,'pool',len(pool),'+',len(pool2),{a:len(b) for a,b in res.items()},'| none:',res['none'][:12],'| orphan:',res['orphan'][:12],'| owner:',res['ownerwrong'][:6],flush=True)
