"""After anchor.py: the skin under the back plate near Body vertex 1707 (right shoulder blade, 13 mm under the plate) follows the
plate's weights, fading out over R. With the hood corners held to Jnt_C_Spine2 (prepare.check_hood), that vertex came 24 mm
through the hood in arm-raised attacks. Weights from the nearest plate vertex; positions unchanged. Idempotent (marks the object)."""
import bpy,numpy as np,os
from mathutils.kdtree import KDTree
R=float(os.environ.get('R','0.025'))
body=bpy.data.objects['Credna • CD_414a_Body']; dress=bpy.data.objects[os.environ.get('SRC','Credna • CD_414a_Dress')]
if body.get('fw_plate_skin'): print('BODY already'); raise SystemExit
kd=KDTree(len(dress.data.vertices))
for v in dress.data.vertices: kd.insert(v.co,v.index)
kd.balance()
DG={g.index:g.name for g in dress.vertex_groups}; BG={g.name:g for g in body.vertex_groups}
c=body.data.vertices[1707].co.copy(); n=0
for v in body.data.vertices:
    d=(v.co-c).length
    if d>=R: continue
    t=min(1,max(0,1-d/R)); a=t*t*(3-2*t)
    _,j,_=kd.find(v.co); pw={DG[g.group]:g.weight for g in dress.data.vertices[j].groups}
    own={body.vertex_groups[g.group].name:g.weight for g in v.groups}
    m={k:(1-a)*own.get(k,0)+a*pw.get(k,0) for k in set(own)|set(pw)}
    top=sorted(m.items(),key=lambda x:-x[1])[:4]; s=sum(x for _,x in top); m={k:x/s for k,x in top if x>1e-5}
    s=sum(m.values()); m={k:x/s for k,x in m.items()}
    for g in list(v.groups): body.vertex_groups[g.group].remove([v.index])
    for k,x in m.items():
        if k not in BG: BG[k]=body.vertex_groups.new(name=k)
        BG[k].add([v.index],x,'REPLACE')
    n+=1
body['fw_plate_skin']=R
print('BODY reweighted',n,'within %.0f mm'%(R*1000)); bpy.ops.wm.save_mainfile(); print('BODY saved')
