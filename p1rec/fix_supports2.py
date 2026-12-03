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
def find_old(p):
    i=p.find(struct.pack('<H',2628))
    while i!=-1:
        if [struct.unpack_from('<I',p,i+2+12*k)[0] for k in range(2628)]==OLD: return i
        i=p.find(struct.pack('<H',2628),i+1)
    return None
def run(fn):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read(); p=core.unpack(raw); n=0
    while True:
        at=find_old(p)
        if at is None: break
        lo=at+2; hi=lo+12*2628
        old={struct.unpack_from('<I',p,lo+12*k)[0]:struct.unpack_from('<II',p,lo+12*k+4) for k in range(2628)}
        body=struct.pack('<H',len(NEW))+b''.join(struct.pack('<III',h,*old.get(h,(0,0))) for h in NEW)
        tr=core.SaveTree.read(p)
        cov=[i for i,x in enumerate(tr.nodes) if x.start<at and hi<=x.end]; own=max(cov,key=lambda i:tr.nodes[i].start)
        p=tr.splice(own,at,2+12*2628,body); n+=1
    # count new-layout copies
    m=0; i=p.find(struct.pack('<H',2850))
    while i!=-1:
        if [struct.unpack_from('<I',p,i+2+12*k)[0] for k in range(3)]==NEW[:3]: m+=1
        i=p.find(struct.pack('<H',2850),i+1)
    if n: open(path,'wb').write(core.pack(raw,p))
    print(fn,'converted',n,'copies; new-layout copies now',m,flush=True)
run(sys.argv[1])
