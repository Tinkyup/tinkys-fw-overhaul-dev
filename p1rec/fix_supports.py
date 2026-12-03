import sys,struct,json;sys.path.insert(0,'/home/claude/repo/fefw-editor');sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72')
import fefw_core as core, supports
from sk import SK
from dump import key
R=SK('/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Reliance.bin')
RID=[key(R.K,R.i['rows']+R.t['rs']*r) for r in range(R.i['count'])]; assert len(RID)==76
def fnv1_32(b):
    h=0x811c9dc5
    for c in b: h=(h*0x01000193)&0xffffffff; h^=c
    return h
NEW=[fnv1_32(f'{RID[i]}_{RID[j]}'.encode()) for i in range(76) for j in range(i+1,76)]
L=['カイ','ディートリヒ','セオドラ','レダ','ベルトラン','タリムーン','オルヘル','アナトリア']
LIM={core.id_hash(f'限定参戦_{l}'):l for l in L}
def run(fn):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    p=core.unpack(raw); rep=[]
    tab=supports.find_table(p,0,len(p))
    if tab and len(tab)==2628:
        lo=min(v[2] for v in tab.values()); hi=lo+12*2628
        assert struct.unpack_from('<H',p,lo-2)[0]==2628
        assert [struct.unpack_from('<I',p,lo+12*k)[0] for k in range(2628)]==[h for _,_,h in supports.points_data()['pairs']]
        old={h:(pts,ex) for h,(pts,ex,_) in tab.items()}
        body=struct.pack('<H',len(NEW))+b''.join(struct.pack('<III',h,*old.get(h,(0,0))) for h in NEW)
        tr=core.SaveTree.read(p)
        cov=[i for i,x in enumerate(tr.nodes) if x.start<lo-2 and hi<=x.end]; leaf=[max(cov,key=lambda i:tr.nodes[i].start)]
        assert not any(x.start<lo-2<x.end<hi or lo-2<x.start<hi<x.end for x in tr.nodes)
        p=tr.splice(leaf[0],lo-2,2+12*2628,body)
        rep.append('supports 2628->%d (kept %d)'%(len(NEW),sum(1 for h in NEW if h in old)))
    f=core.SaveFile(p)
    is3=any(fl.hash==core.id_hash('2部クリア') and fl.value for m in core.flag_maps(f) for fl in m.flags)
    if is3:
        z=[]
        for m in core.flag_maps(f):
            for fl in m.flags:
                if fl.hash in LIM and fl.value:
                    if fl.wide: struct.pack_into('<i',f.payload,fl.offset,0)
                    else: f.payload[fl.offset]=0
                    z.append(LIM[fl.hash])
        if z: rep.append('limited->0: '+','.join(z))
        p=f.payload
    open(path,'wb').write(core.pack(raw,p)); print(fn,rep,flush=True)
run(sys.argv[1])
