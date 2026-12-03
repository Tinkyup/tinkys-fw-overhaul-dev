import sys,struct,json;sys.path.insert(0,'/home/claude/repo/fefw-editor');sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72')
import fefw_core as core
from sk import SK
from dump import key
R=SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Reliance.bin')
RID=[key(R.K,R.i['rows']+R.t['rs']*r) for r in range(R.i['count'])]; assert len(RID)==76
def fnv1_32(b):
    h=0x811c9dc5
    for c in b: h=(h*0x01000193)&0xffffffff; h^=c
    return h
NEW=[fnv1_32(f'{RID[i]}_{RID[j]}'.encode()) for i in range(76) for j in range(i+1,76)]
OLD=[h for _,_,h in json.load(open('/home/claude/repo/fefw-editor/support_points.json'))['pairs']]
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
    raw=open('/home/claude/p1rec/savebak_supports/'+fn,'rb').read(); p=core.unpack(raw)
    cs=copies(p,2628,OLD); vals=[]
    for at in cs:
        vals.append({OLD[k]:struct.unpack_from('<II',p,at+2+4+12*k) for k in range(2628)})
    note=[]
    for at,v in sorted(zip(cs,vals),reverse=True):
        body=struct.pack('<H',2850)+b''.join(struct.pack('<III',h,*v.get(h,(0,0))) for h in NEW)
        tr=core.SaveTree.read(p); hi=at+2+12*2628
        cov=[i for i,x in enumerate(tr.nodes) if x.start<at and hi<=x.end]; own=max(cov,key=lambda i:tr.nodes[i].start)
        try: p=tr.splice(own,at,2+12*2628,body)
        except core.SaveError as e: p=splice_nocheck(tr,own,at,2+12*2628,body); note.append('nocheck')
    # rewrite every copy in place (undo any false-pointer relocation)
    ncs=copies(p,2850,NEW)
    assert len(ncs)==len(cs),(fn,len(ncs),len(cs))
    for at,v in zip(sorted(ncs),[v for _,v in sorted(zip(cs,vals))]):
        for k,h in enumerate(NEW): struct.pack_into('<III',p,at+2+12*k,h,*v.get(h,(0,0)))
    f=core.SaveFile(p); z=[]
    for m in core.flag_maps(f):
        for fl in m.flags:
            if fl.hash in LIM and fl.value:
                if fl.wide: struct.pack_into('<i',f.payload,fl.offset,0)
                else: f.payload[fl.offset]=0
                z.append(LIM[fl.hash])
    p=f.payload
    core.SaveTree.read(p); core.SaveFile(p).units()
    exact=[all(struct.unpack_from('<I',p,at+2+12*k)[0]==NEW[k] for k in range(2850)) for at in copies(p,2850,NEW)]
    open('/home/claude/out175/000/'+fn,'wb').write(core.pack(raw,p))
    print(fn,'copies',len(cs),'exact',exact,'limited->0',len(z),note,flush=True)
run(sys.argv[1])
