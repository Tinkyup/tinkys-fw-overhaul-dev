"""Layering check of the hood's own parts (owner: banner must come out from under the hood edge; charms on top).
Per frame, ray grids (STEP) from 3 back views (straight back, 40 deg either side, 15 deg from above) over the
banner/charm area. Counted pixels, first surface hit on the hood object itself:
  BANNER_OVER: first hit banner, hood cloth less than GAP behind it (banner on top of the hood).
  CHARM_UNDER: first hit banner or cloth, a charm less than GAP behind it (charm hidden under banner/hood).
env: CLIP (name or rest), HOODS=now,new, EVERY, OUTJ."""
import bpy, numpy as np, os, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
os.environ['TRIMS']='1'
exec(open(H+'nclip.py').read().split("def pose(D,JI):")[0].split('import bpy, numpy as np, os, json')[1])
GAP=float(os.environ.get('GAP','0.03')); STEP=float(os.environ.get('STEP','0.004'))
def pose(D,JI):
    eff={}
    for bb in rig.data.bones:
        dd=C4@D[JI[bb.name]]@C4.T if bb.name in JI else (eff[bb.parent.name] if bb.parent else np.eye(4))
        eff[bb.name]=dd; dp=eff[bb.parent.name] if bb.parent else np.eye(4); Ml=np.array(bb.matrix_local)
        rig.pose.bones[bb.name].matrix_basis=Matrix((np.linalg.inv(Ml)@np.linalg.inv(dp)@dd@Ml).tolist())
    bpy.context.view_layer.update()
def ev(ob):
    deps=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(deps); me=e.to_mesh()
    P=np.array([v.co[:] for v in me.vertices]); e.to_mesh_clear(); return P
def tris(ob):
    me=ob.data; me.calc_loop_triangles(); return np.array([t.vertices[:] for t in me.loop_triangles])
KIND=np.where(TRIM,2,np.where(banner,1,np.where(cloth,0,3)))
VIEWS=[]
for az in (180,140,220):
    a=np.radians(az); el=np.radians(15)
    d=-np.array([np.sin(a)*np.cos(el),-np.cos(a)*np.cos(el),np.sin(el)]); d/=np.linalg.norm(d)
    u=np.cross(d,[0,0,1]); u/=np.linalg.norm(u); v=np.cross(u,d); VIEWS.append((az,d,u,v))
clip=os.environ['CLIP']
if clip=='rest':
    for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update(); frames=[('rest',None)]
else:
    Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}
    frames=[(int(k),Z['D'][k]) for k in range(0,len(Z['names']),int(os.environ.get('EVERY','4')))]
FT={h:tris(ob) for h,ob in HOODS.items()}
rows={h:[] for h in HOODS}; BRK={}
for k,D in frames:
    if D is not None: pose(D.astype(float),JI)
    for h,ob in HOODS.items():
        P=ev(ob); T=FT[h]; kt=KIND[T[:,0]]; keep=kt<3; T=T[keep]; kt=kt[keep]
        bb=BVHTree.FromPolygons([Vector(x) for x in P],T.tolist())
        A=P[TRIM|banner]; A=A[A[:,2]>A[:,2].max()-0.35]
        lo=A.min(0)-0.03; hi=A.max(0)+0.03; ctr=(lo+hi)/2; R=np.linalg.norm(hi-lo)/2; n=int(R/STEP)
        bo=0; cu=0; wv=None
        for az,d,u,v in VIEWS:
            dv=Vector(d); b1=0; c1=0
            for i in range(-n,n+1):
                for j in range(-n,n+1):
                    o=ctr+u*i*STEP+v*j*STEP-d*1.0
                    l,_,fi,_=bb.ray_cast(Vector(o),dv,2.0)
                    if l is None or kt[fi]==2: continue
                    l2,_,f2,_=bb.ray_cast(l+dv*1e-4,dv,GAP)
                    if l2 is None: continue
                    if kt[fi]==1 and kt[f2]==0: b1+=1
                    elif kt[f2]==2:
                        c1+=1; pc=L[T[f2][0]]; BRK[(h,int(kt[fi]),int(pc))]=BRK.get((h,int(kt[fi]),int(pc)),0)+1
            bo+=b1; cu+=c1
            if wv is None or b1+c1>wv[1]+wv[2]: wv=(az,b1,c1)
        rows[h].append({'f':k,'banner_over':bo,'charm_under':cu,'worst':wv})
od=H+os.environ.get('OUTJ','ly'); os.makedirs(od,exist_ok=True); json.dump(rows,open(od+'/'+clip+'.json','w'))
for h,rr in rows.items():
    w=max(rr,key=lambda r:r['banner_over']+r['charm_under'])
    print('LY %-22s %-4s banner_over mean %.1f max %d | charm_under mean %.1f max %d | worst f%s %s'%(clip,h,np.mean([r['banner_over'] for r in rr]),max(r['banner_over'] for r in rr),np.mean([r['charm_under'] for r in rr]),max(r['charm_under'] for r in rr),w['f'],w['worst']),flush=True)

if os.environ.get('BRKP'):
    for (h,top,pc),c in sorted(BRK.items(),key=lambda x:-x[1])[:20]:
        m=L==pc; print('BRK',h,'top',['cloth','banner'][top],'piece',pc,'n',c,'orig centre',np.round(z['orig'][m].mean(0),3),'nverts',int(m.sum()))
