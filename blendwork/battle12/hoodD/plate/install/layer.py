"""After speck.py: back-plate vertices whose weights mkplate.py changed but that lie under another layer of the Dress itself
(the first hit of a ray out along the vertex normal at rest, within 3 cm, is the Dress, not the hood) go back to their installed
weights. Their cover moves with the installed weights, so they kept pace with it before (Dress 9899 came through the purple layer
at 999MA_W3_Charge 25). Weights from deliver195/native12/credna-plate/cur.npz. Env OUT or saves in place. Idempotent (fw_plate_layer)."""
import bpy,numpy as np,os
from mathutils import Vector
O=bpy.data.objects; d=O['Credna • CD_414a_Dress']
if d.get('fw_plate_layer'): print('LAYER already'); raise SystemExit
c=np.load('/home/claude/deliver195/native12/credna-plate/cur.npz'); n='Credna • CD_414a_Dress'; G=list(c[n+'|G']); W=c[n+'|W']
deps=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for pb in O['Rig • CD_414a_Credna'].pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update(); deps=bpy.context.evaluated_depsgraph_get()
DG={g.name:g for g in d.vertex_groups}; back=[]
for v in d.data.vertices:
    own={d.vertex_groups[g.group].name:g.weight for g in v.groups}; old={G[j]:float(W[v.index,j]) for j in np.flatnonzero(W[v.index]>1e-5)}
    if set(own)==set(old) and all(abs(own[k]-old[k])<1e-4 for k in old): continue
    p=d.matrix_world@v.co; nrm=(d.matrix_world.to_3x3()@v.normal).normalized()
    hit,loc,_,_,ob,_=sc.ray_cast(deps,p+nrm*3e-4,nrm,distance=0.03)
    if hit and ob.name==n: back.append((v.index,old))
for i,old in back:
    v=d.data.vertices[i]
    for g in list(v.groups): d.vertex_groups[g.group].remove([i])
    s=sum(old.values())
    for k,x in old.items(): DG[k].add([i],x/s,'REPLACE')
d['fw_plate_layer']=len(back); print('LAYER restored',len(back),[i for i,_ in back][:40])
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'])
else: bpy.ops.wm.save_mainfile()
