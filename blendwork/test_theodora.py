"""Blender static comparison. gsettle approximates weighted tips as ordinary joints."""
import sys
sys.path.insert(0,'/home/claude/blendwork')
import survey as s
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
work=Path("/home/claude/deliver195/native12")
stage=work/(sys.argv[-1] if "--" in sys.argv else (work/"latest.txt").read_text().strip())

def surface(b,w,pattern):
    tri=[]
    for v,shape,names in zip(b.skin(w),b.sh,b.main()):
        ix=shape[2]
        ok=np.array([any(p in k for p in pattern) for k in names])
        tri.extend(v[ix[ok[ix].any(axis=1)]])
    assert tri
    return BVHTree.FromPolygons(np.array(tri).reshape(-1,3).tolist(),np.arange(3*len(tri)).reshape(-1,3).tolist(),all_triangles=True)

body=s.Body('CD_022y')
def score(hair,d,A,frame,cape):
    pose=hair.pose(d,A,frame)
    settled=s.gsettle(hair,pose,s.gcols(hair,pose),[],pat='^Z')[0]
    return len(cape.overlap(surface(hair,settled,['__Zl','__Zr'])))

samples=[]
for family,weapon in [('022FA','W2'),('386FA','W2'),('344FA','W3'),('344FA','W5'),('348FA','W2'),('360FA','W6'),('320FA','W1'),('380FA','W1')]:
    for name,frac in s.POSES:
        c=s.clipf([family],weapon,name)
        if not c:continue
        d,A,_=c
        frame=int((A.frames-1)*frac)
        w=body.pose(d,A,frame)
        cape=surface(body,s.gsettle(body,w,s.gcols(body,w),[])[0],['__Mt_'])
        samples.append(((family,weapon,name,frame),d,A,frame,cape))

for src,k in [('HR_022y','HR_022q'),('HR_022k','HR_022r')]:
    old=s.Body(src)
    new=s.Body(k,str(stage/'Mods/romfs/Character/HR'/k[3:]/(k+'.bfres.zst')))
    # Keep the source inverse binds when skinning the rotated rest pose.
    new.skin=old.skin
    for hair in [old,new]:
        assert not hair.skip
        for n,v in s.udm(hair).items():
            if 'cloth_mass_param' in v:v['cloth_use_mass_param']=[0]
    counts=[0,0]
    for tag,*args in samples:
        hits=[score(h,*args) for h in [old,new]]
        print(k,*tag,*hits,flush=True)
        for i,h in enumerate(hits):counts[i]+=bool(h)
    print(k,len(samples),'poses, intersecting before and after',counts,flush=True)
    assert len(samples)>=12 and counts[1]==0<counts[0]
