import sys; sys.path.insert(0,'/home/claude/animtool')
from splice import read_frames
from bfres import *
def verify(path, ref_path):
    d=load(path); r=load(ref_path)
    o,secs,locs=rlt(d); ro,rsecs,rlocs=rlt(r); L=set(locs)
    out={}
    out['sections']=[(s['idx'],s['cnt']) for s in secs]
    out['sec4_targets']=[hex(u64(d,l)) for l in locs if u64(d,l)>=secs[4]['off']]
    out['ptr_out_of_range']=sum(1 for l in locs if u64(d,l)>=len(d))
    F=fskas(d); RF=fskas(r)
    miss=bad=0
    for f in F:
        for b in f.bones:
            miss+=sum((b.o+k) not in L for k in (0,8,0x10,0x18,0x20))
            for c in b.curves:
                miss+=(c.o not in L)+((c.o+8) not in L)
                fr=read_frames(d,c)
                if any(y<x for x,y in zip(fr,fr[1:])) or fr[0]<c.start-1e-3 or fr[-1]>c.end+1e-3: bad+=1
        out['curvecount_ok_'+f.name]= f.frames==sum(b.ncurves for b in f.bones) and f.baked==f.frames*4*(((u32(d,f.o+0x40)+9)//2)*2)
    out['unrelocated']=miss; out['bad_frames']=bad
    # mount animation must be byte-identical in content to the base file's
    mb=[(b.name,b.flags,b.ncurves,[(c.flags,c.nkeys,c.target,read_frames(d,c)) for c in b.curves]) for b in F[1].bones]
    rb=[(b.name,b.flags,b.ncurves,[(c.flags,c.nkeys,c.target,read_frames(r,c)) for c in b.curves]) for b in RF[1].bones]
    out['mount_identical']=mb==rb
    # non-upper rider bones identical to base
    from splice import UPPER
    keep=lambda b: not any(k in b.name for k in UPPER) or 'Camera' in b.name
    out['rider_lower_identical']=[(b.name,b.flags,[(c.flags,read_frames(d,c)) for c in b.curves]) for b in F[0].bones if keep(b)]==\
        [(b.name,b.flags,[(c.flags,read_frames(r,c)) for c in b.curves]) for b in RF[0].bones if keep(b)]
    out['events']=[x for x in events(d)[0][1] if x[0] in('Signal_Shoot','Signal_Particle')]
    out['names']=[f.name for f in F]
    return out
