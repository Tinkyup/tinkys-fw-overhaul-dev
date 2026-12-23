"""Visibility sweep (CLIP, EVERY; file = blend opened): per frame, which outfit vertices (Dress plate, Body skin) in the upper back
(z 1.2..1.6, y > 0.03) are seen from the back, over-right and over-left cameras (orthographic, rays to infinity) with the revised
set visible (x06 outfit pieces + 'Credna • Hood revised'). Prints VS clip frame view obj:idx,... Printed as obj:idx:x,y,z (posed); vsdiff.py compares two runs."""
import bpy,numpy as np,os
from mathutils import Vector,Matrix
H='/home/claude/deliver195/native12/credna-hood/blender/'
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; CL=os.environ['CLIP']; E=int(os.environ.get('EVERY','5'))
Z=np.load(H+'clips/'+CL+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
C4=np.eye(4); C4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def pose(D):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
SHOW=['Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add','Credna • Hood revised']
for o in O:
    if o.type=='MESH': o.hide_viewport=o.name not in SHOW
sc=bpy.context.scene
for fi in range(0,len(Z['D']),E):
    pose(Z['D'][fi].astype(float)); deps=bpy.context.evaluated_depsgraph_get()
    pb=rig.pose.bones; mw=rig.matrix_world
    L=np.array(mw@pb['Jnt_L_Clavicle'].head); R=np.array(mw@pb['Jnt_R_Clavicle'].head)
    right=R-L; right[2]=0; right/=np.linalg.norm(right); fwd=np.cross([0,0,1],right); UP=np.array([0,0,1.])
    V={'back':-fwd,'overR':UP*0.55-fwd*0.75+right*0.35,'overL':UP*0.55-fwd*0.75-right*0.35}
    pts={}
    for nm in ('Credna • CD_414a_Dress','Credna • CD_414a_Body'):
        e=O[nm].evaluated_get(deps); me=e.to_mesh(); pts[nm]=[e.matrix_world@v.co for v in me.vertices]
    for vn,dv in V.items():
        dv=Vector((dv/np.linalg.norm(dv)).tolist()); out=[]
        for nm,P in pts.items():
            for i,p in enumerate(P):
                if not (1.2<p.z<1.6 and p.y>0.03): continue
                if (p-Vector(((L+R)/2).tolist())).dot(dv)<-0.02: continue
                hit=sc.ray_cast(deps,p+dv*2e-4,dv)[0]
                if not hit: out.append(f"{nm[-4:]}:{i}:{p.x:.4f},{p.y:.4f},{p.z:.4f}")
        print('VS',CL,fi,vn,' '.join(out),flush=True)
