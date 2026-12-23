import bpy, numpy as np, sys, os, math
sys.path.insert(0,'/home/claude/deliver195/native12/credna-hood/blender')
from posebl import pose, mesh_np, NAMES
from mathutils import Vector, Matrix
H='/home/claude/deliver195/native12/credna-hood/blender/'
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; FRAME=os.environ.get('FRAME','IdleLoop 0')
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
CL,FI=os.environ['CLIPF'].split(':'); FI=int(FI)
Z=np.load(H+'clips/'+CL+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
C4=np.eye(4); C4[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]
def _pose(D):
    eff={}
    for b in rig.data.bones:
        d=C4@D[JI[b.name]]@C4.T if b.name in JI else (eff[b.parent.name] if b.parent else np.eye(4))
        eff[b.name]=d; dp=eff[b.parent.name] if b.parent else np.eye(4); Ml=np.array(b.matrix_local)
        rig.pose.bones[b.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@d@Ml).tolist())
    bpy.context.view_layer.update()
if FI>=0: _pose(Z['D'][FI].astype(float))
else:
    for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
# validate posing against the offline posed body
from scipy.spatial import cKDTree

# static imports: original robe and heads at the render frame
R=np.load(H+'render.npz'); groups={}
imgs={}
def mat_for(t):
    if t in imgs: return imgs[t]
    m=bpy.data.materials.new('imp_'+t); m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(H+'tex/'+t+'.png')
    m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); m.node_tree.nodes.active=n; imgs[t]=m; return m
for k in R.files:
    g,tag,kind=k.split('|')
    if kind!='p': continue
    p=R[k]
    if g=='head':
        A=R['head|HR_006:HR_006__Mat_Acc|p'][::8]; Bh=(Z['hair'][FI] if FI>=0 else Z['hair'][0]).astype(float); n_=min(len(A),len(Bh)); A=A[:n_]; Bh=Bh[:n_]
        if FI<0: Bh=A
        ca=A.mean(0); cb=Bh.mean(0); U,_,Vt=np.linalg.svd((A-ca).T@(Bh-cb)); Dd=np.eye(3); Dd[2,2]=np.sign(np.linalg.det(Vt.T@U.T)); Rm=Vt.T@Dd@U.T
        p=(p-ca)@Rm.T+cb
    p=p@C.T; f=R[f'{g}|{tag}|f']; uv=R[f'{g}|{tag}|uv'].astype(float).copy(); t=str(R[f'{g}|{tag}|t'])
    me=bpy.data.meshes.new(tag); me.from_pydata(p.tolist(),[],f.tolist()); me.update()
    lay=me.uv_layers.new(); idx=np.array([l.vertex_index for l in me.loops]); U=uv[idx]; U[:,1]=1-U[:,1]; lay.data.foreach_set('uv',U.ravel())
    me.materials.append(mat_for(t)); ob=O.new(g+':'+tag,me); bpy.context.scene.collection.objects.link(ob); groups.setdefault(g,[]).append(ob)
for m in bpy.data.materials:
    if m.use_nodes:
        tx=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and '_EM' not in n.image.name]
        if tx: m.node_tree.nodes.active=tx[0]
X06=['Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add','Credna • Original • CD_006_Dress']
B=['Credna • Hood revised']
panels0={**({'orig':[o.name for o in groups['orig']+groups['orighead']]} if os.environ.get('ORIG')=='1' else {}),'now':X06+[o.name for o in groups['head']],'revised':[x for x in X06 if x!='Credna • Original • CD_006_Dress']+B+[o.name for o in groups['head']]}
panels={k:v for k,v in panels0.items() if k in os.environ.get('PANELS','now,revised').split(',')}
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading
sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_object_outline=True; sh.object_outline_color=(0,0,0); sh.show_cavity=True; sh.cavity_type='WORLD'
sh.show_backface_culling=os.environ.get('CULL','0')=='1'; sh.show_specular_highlight=False
sc.render.film_transparent=False; sc.display.shading.background_type='VIEWPORT' if hasattr(sh,'background_type') else None
sc.render.resolution_x=600; sc.render.resolution_y=820; sc.render.resolution_percentage=100
cam=O.new('studycam',bpy.data.cameras.new('studycam')); sc.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.sensor_fit='VERTICAL'; sc.camera=cam
pb=rig.pose.bones; mw=rig.matrix_world
L=np.array(mw@pb['Jnt_L_Clavicle'].head); Rr=np.array(mw@pb['Jnt_R_Clavicle'].head)
right=Rr-L; right[2]=0; right/=np.linalg.norm(right); fwd=np.cross([0,0,1],right); top=np.array(mw@pb['Jnt_C_Head'].head)[2]+0.2
mid=(L+Rr)/2
A_=np.radians(float(os.environ.get('SHOT','235'))); ANG={'front':fwd,'back':-fwd,'backright':-fwd*np.cos(np.radians(40))+right*np.sin(np.radians(40)),'right':right,'left':-right,'backleft':-fwd*np.cos(np.radians(40))-right*np.sin(np.radians(40))}
UP=np.array([0,0,1.]); ANG.update(overR=UP*0.55-fwd*0.75+right*0.35,overL=UP*0.55-fwd*0.75-right*0.35)
if os.environ.get('ANGS'): ANG={k:ANG[k] for k in os.environ['ANGS'].split(',')}
ztop=top; zlo=ztop-1.30; cam.data.ortho_scale=1.32
CLOSE=os.environ.get('CLOSE')=='1'; PRE='close_' if CLOSE else ''
if CLOSE:
    ANG={k:ANG[k] for k in (os.environ.get('CANGS','front,backright').split(','))}; cam.data.ortho_scale=0.62; sc.render.resolution_y=600
    zc=mid[2]+float(os.environ.get('ZC','0.10')); ztop=zc+0.31; zlo=zc-0.31
for nm in [o.name for o in O if o.type=='MESH']: O[nm].hide_render=True
for ang,dv in ANG.items():
    dv=dv/np.linalg.norm(dv); loc=np.array([mid[0],mid[1],(ztop+zlo)/2])+dv*6
    cam.location=Vector(loc); cam.rotation_euler=Vector((-dv)).to_track_quat('-Z','Y').to_euler()
    for pn,objs in panels.items():
        for nm in [o.name for o in O if o.type=='MESH']: O[nm].hide_render=nm not in objs
deps=None
for nm in [o.name for o in O if o.type=='MESH']: O[nm].hide_viewport=nm not in panels['revised']
for ang,dv in ANG.items():
    dv=dv/np.linalg.norm(dv); loc=np.array([mid[0],mid[1],(ztop+zlo)/2])+dv*6
    cam.location=Vector(loc); cam.rotation_euler=Vector((-dv)).to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for px,py in [tuple(map(int,s.split(','))) for s in os.environ['PX_'+ang].split(';')]:
        dx=(px-300)/600*cam.data.ortho_scale; dy=(300-py)/600*cam.data.ortho_scale
        o=cam.matrix_world@Vector((dx,dy,0)); d=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
        hit,lp,nrm,fi,ob,_=sc.ray_cast(deps,o,d)
        if hit:
            e=ob.evaluated_get(deps); me=e.data; poly=me.polygons[fi]
            print('PICK',os.environ['TAG'],ang,(px,py),ob.name,'face',fi,'verts',list(poly.vertices),'mat',ob.material_slots[poly.material_index].name if ob.material_slots else '', 'at',[round(c,3) for c in lp])
        else: print('PICK',ang,(px,py),'nothing')
