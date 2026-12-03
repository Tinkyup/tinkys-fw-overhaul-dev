import sys,struct,json;sys.path.insert(0,'/home/claude/repo/fefw-editor');sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72')
import fefw_core as core
from sk import SK
from dump import key
R=SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Reliance.bin')
RID=[key(R.K,R.i['rows']+R.t['rs']*r) for r in range(R.i['count'])]; assert len(RID)==79 and RID[-2:]==['RID_イシエト','RID_ガンシン']
def fnv1_32(b):
    h=0x811c9dc5
    for c in b: h=(h*0x01000193)&0xffffffff; h^=c
    return h
NEW=[fnv1_32(f'{RID[i]}_{RID[j]}'.encode()) for i in range(79) for j in range(i+1,79)]
OLD=[fnv1_32(f'{RID[i]}_{RID[j]}'.encode()) for i in range(77) for j in range(i+1,77)]
L=['カイ','ディートリヒ','セオドラ','レダ','ベルトラン','タリムーン','オルヘル','アナトリア']
LIM={core.id_hash(f'限定参戦_{l}'):l for l in L}
def copies(p,cnt,ref,tol=40):
    out=[]; i=p.find(struct.pack('<H',cnt))
    while i!=-1:
        if i+2+12*cnt<=len(p):
            seq=[struct.unpack_from('<I',p,i+2+12*k)[0] for k in range(cnt)]
            if sum(1 for a,b in zip(seq,ref) if a!=b)<=tol: out.append(i)
        i=p.find(struct.pack('<H',cnt),i+1)
    return out
def splice_nocheck(tr,owner,at,length,insert):
    import fefw_core as c
    delta=len(insert)-length; stop=at+length; old=tr.payload
    new=bytearray(len(old)+delta); new[0:at]=old[0:at]; new[at:at+len(insert)]=insert; new[at+len(insert):]=old[stop:]
    for r in tr.refs:
        if at<=r.at<stop: continue
        pos=r.at+delta if r.at>=stop else r.at; target=r.target
        if at<target<stop: continue
        if target>stop or (target==stop and (not r.is_end or tr._ancestor_or_self(r.owner,owner))): target+=delta
        v=struct.unpack_from('<I',new,pos)[0]; struct.pack_into('<I',new,pos,(v&0xFF000000)|((target+32)&0xFFFFFF))
    return new
def run(fn):
    raw=open('/home/claude/p1rec/save3/in/000/'+fn,'rb').read(); p=core.unpack(raw)
    pre=copies(p,3081,NEW); prev={a:bytes(p[a+2:a+2+12*3081]) for a in pre}
    cs=copies(p,2926,OLD); vals=[]
    for at in cs:
        vals.append({OLD[k]:struct.unpack_from('<II',p,at+2+4+12*k) for k in range(2926)})
    note=[]
    for at,v in sorted(zip(cs,vals),reverse=True):
        body=struct.pack('<H',3081)+b''.join(struct.pack('<III',h,*v.get(h,(0,0))) for h in NEW)
        tr=core.SaveTree.read(p); hi=at+2+12*2926
        cov=[i for i,x in enumerate(tr.nodes) if x.start<at and hi<=x.end]; own=max(cov,key=lambda i:tr.nodes[i].start)
        try: p=tr.splice(own,at,2+12*2926,body)
        except core.SaveError as e: p=splice_nocheck(tr,own,at,2+12*2926,body); note.append('nocheck')
    # rewrite every copy in place (undo any false-pointer relocation)
    ncs=copies(p,3081,NEW)
    assert len(ncs)==len(cs)+len(pre),(fn,len(ncs),len(cs),len(pre))
    order=sorted([(at,'old',v) for at,v in zip(cs,vals)]+[(at,'pre',prev[at]) for at in pre])
    for at,(_,kind,v) in zip(sorted(ncs),order):
        if kind=='old':
            for k,h in enumerate(NEW): struct.pack_into('<III',p,at+2+12*k,h,*v.get(h,(0,0)))
        else: p[at+2:at+2+12*3081]=v
    z=[]
    core.SaveTree.read(p); core.SaveFile(p).units()
    exact=[all(struct.unpack_from('<I',p,at+2+12*k)[0]==NEW[k] for k in range(3081)) for at in copies(p,3081,NEW)]
    open('/home/claude/p1rec/save3/mid/'+fn,'wb').write(core.pack(raw,p))
    print(fn,'already new',len(pre),'copies',len(cs),'exact',exact,'limited->0',len(z),note,flush=True)
run(sys.argv[1])
