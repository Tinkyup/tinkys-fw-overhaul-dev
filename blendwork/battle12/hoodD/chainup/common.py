# shared: chain mask, rig posing, posed meshes (rest = identity pose)
import bpy,numpy as np,os
from mathutils import Matrix,Vector
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; RN=os.environ.get('ROBE','Credna • Hood revised'); N=O[RN]
C4=np.eye(4); C4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def pose(D,JI):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
def rest():
    for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
NAMES=(RN,'Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
def meshes(names=NAMES):
    deps=bpy.context.evaluated_depsgraph_get(); out={}
    for nm in names:
        e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles()
        P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)@np.array(e.matrix_world.to_3x3()).T+np.array(e.matrix_world.translation)
        out[nm]=(P,[tuple(x.vertices) for x in me.loop_triangles]); e.to_mesh_clear()
    return out
rest(); M0=meshes(); P0=M0[RN][0][T]; lab=L[T]
src=open('/home/claude/blendwork/battle12/prepare.py').read(); _ns={}
exec('spans='+src.split('    spans = ')[1].split('\n')[0],_ns); HOODIDS={i for lo,hi in _ns['spans'] for i in range(lo,hi+1)}
fv=np.array([a.value for a in N.data.attributes['fw_vertex'].data]); HOODV=np.isin(fv,list(HOODIDS))
RT=M0[RN][1]; HOODT=[t for t in RT if not T[t[0]] and all(HOODV[list(t)])]; STOLET=[t for t in RT if not T[t[0]] and not all(HOODV[list(t)])]
