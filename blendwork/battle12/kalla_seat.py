"""Fit Kalla’s original shoulder leaves and continue her arm vines."""
from pathlib import Path
import sys,json
import numpy as np

TAGS=(1408,1245,1075,2513,2659,3113)
def shape(p,side,params):
    # Contract the spray radially onto a sleeve around the upper arm.
    x=np.abs(p[:,0])
    z=p[:,2]
    y=p[:,1]
    t=np.clip((x-.16)/.108,0,1)
    t=t*t*(3-2*t)*(p[:,0]*side>0)
    arc=(.80*(x-.169)+.60*(y-1.32))
    depth=(z+.024)
    r=np.sqrt(arc**2+depth**2)
    rad=np.clip((r-.060)/.097,0,1)*t
    sx,sy,sz,dx,dy,dz,off,res=params
    d=np.column_stack((-side*(sx*arc+dx*.001),-sy*arc-dy*.001,-sz*depth+dz*.001))*rad[:,None]
    # Lower the broad outer tips while keeping the shoulder socket fixed.
    d[:,1]-=off*.001*t*np.clip((x-.19)/.132,0,1)
    d[:,0]-=res*.001*side*t*np.clip((x-.19)/.132,0,1)
    return p+d

def refit(p):
    q=shape(p,-1,[.241964,.292978,.228779,2.393497,9.952315,3.811562,-10.072108,-8.])
    return shape(q,1,[.133551,.165252,.262378,8.602395,12.336508,-3.476077,-10.708568,1.319095])

def support(side,coil,cw,fan,fw,bones):
    # Let each stem rise directly from the top turn of the arm vine.
    start=8 if side<0 else 195
    end=114 if side<0 else 639
    points=np.array([[211,1246,-62],[217,1254,-61],[225,1259,-56],
              [232,1264,-48],[235,1269,-39],[235,1273,-27],[231,1279,-15],
              [222,1285,-5],[211,1290,1],[200,1294,3],[203,1302,9]],float)*.001
    points[:,0]*=side
    points[1]=coil[start]
    points[-2]=fan[end]
    points[-1]=fan[end]+[.003*side,.008,.006]
    if side<0:
        # The underside of the right blade is shallower.
        points[-1]=fan[end]+[-.0005,.002,-.001]
    wt=[];P=[];uv=[];faces=[]
    steps=6
    for k,c in enumerate(points):
        tangent=points[min(k+1,len(points)-1)]-points[max(k-1,0)]
        tangent/=np.linalg.norm(tangent)
        b=np.cross(tangent,[0,1,0])
        b/=np.linalg.norm(b)
        a=np.cross(b,tangent)
        radius=[.003,.004,.004,.0038,.0037,.0037,.0037,.0038,.004,.004,.002][k]
        if side<0 and k>=9:radius=.0028 if k==9 else .001
        s=np.clip((k-1)/8,0,1)
        w=cw[start]*(1-s)+fw[end]*s
        w[np.argsort(-w)[4:]]=0
        for j in range(steps):
            ang=j*np.pi*2/steps
            P.append(c+radius*(np.cos(ang)*a+np.sin(ang)*b))
            uv.append([.615+k*.004,.011+.003*np.cos(ang)])
            wt.append(w/w.sum())
            if k:
                i=(k-1)*steps+j
                h=(k-1)*steps+(j+1)%steps
                faces.extend([(i,h,h+steps),(i,h+steps,i+steps)])
    off=(len(points)-1)*steps
    for j in range(1,steps-1):
        faces.extend([(0,j+1,j),(off,off+j,off+j+1)])
    # Fit the two return paths independently. Apsaras lifts her knee to
    # the left sleeve in AttackSC and crosses the right arm on release.
    t=np.linspace(0,1,len(points))[:,None]
    ease=np.array([0,.22,.59,.92,1,1,.87,.6,.32,0,0])[:,None]
    if side>0:
        offsets=[2.6639,-2.7709,-1.835,.2159,-2.1109,-.0703,-.1965,1.8033,.3966,
                 .4276,-.5464,-.0044,2.9351,1.2653,-1.8125]
        first,last=[.3469,.2213,.0142,.0048],[.2745,.0808,0,0]
    else:
        offsets=[-.552,-.0849,.0967,-.2195,1.0055,-.2257,-.6997,.4411,-.4628,
                 -.0591,.0379,-.0069,-.749,-.1772,-.6376]
        first,last=[0,.0153,0,.0015],[.0085,.0912,0,.0019]
    a,b,c,d,e=np.array(offsets).reshape(5,3)
    s=np.clip(t*2.7-.3,0,1)
    u=np.clip(t*2.7-1.3,0,1)
    drift=ease*(a*(1-s)+b*(s-u)+c*u)
    drift[:4]+=np.array([1,.85,.4,.1])[:,None]*d
    drift[4:9]+=np.array([.36,.84,1,.63,.31])[:,None]*e
    P=np.array(P)+np.repeat(drift,steps,axis=0)*.001
    arm='Jnt_'+('L' if side>0 else 'R')+'_'
    groups=[bones.index(arm+n) for n in ['Arm1','Arm1Twist','Clavicle']]+[bones.index('Jnt_C_Spine2')]
    mix=np.repeat(ease*((1-t)*first+t*last),steps,axis=0)
    wt=np.array(wt)*(1-mix.sum(1,keepdims=True))
    wt[:,groups]+=mix
    np.put_along_axis(wt,np.argsort(-wt,axis=1)[:,4:],0,axis=1)
    wt/=wt.sum(1,keepdims=True)
    return np.array(P),np.array(wt),np.array(uv),np.array(faces),start,end


def close_fit(p,w,bones,sign,param):
    # Ease the tips toward the upper arm and let the outside blades turn with it.
    x=p[:,0]*sign
    s=np.clip((x-.189)/.104,0,1)
    s=s*s*(3-2*s)
    dx,dy,zscale,dz,back,arm,tw,cl,spine=param
    z=p[:,2]+.023
    q=p.copy()
    q[:,0]-=sign*s*dx*.001
    q[:,1]-=s*(dy+back*np.clip(-z/.125,0,1))*.001
    q[:,2]+=s*(dz*.001-zscale*z)
    prefix='Jnt_'+('R' if sign<0 else 'L')+'_'
    fields=[bones.index(prefix+k) for k in ['Arm1','Arm1Twist','Clavicle']]+[bones.index('Jnt_C_Spine2')]
    d=s[:,None]*np.array([arm,tw,cl,spine])
    weights=w*(1-d.sum(1)[:,None])
    weights[:,fields]+=d
    np.put_along_axis(weights,np.argsort(-weights,axis=1)[:,4:],0,axis=1)
    return q,weights/weights.sum(1)[:,None]

def right_fit(fan,fw,bones):
    return close_fit(fan,fw,bones,-1,[12.8253544,22.4551372,.19821936,-3.4896772,30.192,
                                     .5483696,.0407744,0.,.0003904])

def build(scene,root,wraps,dest):
    import bpy,bmesh,shutil
    from mathutils import Vector
    PERSONAL="Kalla • Original • CD_007_Dress"
    assert scene.resolve()!=dest.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(scene.resolve()),load_ui=False,use_scripts=False)
    coll=bpy.data.collections['Battle']
    ob=coll.objects[PERSONAL]
    if ob.get('fw_leaf_seat'):
        shutil.copyfile(scene,dest)
        return
    z=dict(np.load(wraps))
    parts=json.loads((root/'parts.json').read_text())
    x=dict(np.load(root/'4.0.npz'))
    bones=list(z['bones'])
    def weights(n,part):
        ii=np.array([bones.index(b) if b in bones else -1 for b in parts[part]['groups']])[n['i']]
        assert not ((ii<0)&(n['w']>0)).any()
        w=np.zeros((len(ii),len(bones)))
        np.add.at(w,(np.arange(len(ii))[:,None],ii),n['w'])
        return w
    def point(q):
        return Vector((float(q[0]),-float(q[2]),float(q[1])))
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    src=bm.verts.layers.int['fw_vertex']
    deform=bm.verts.layers.deform.verify()
    layer=bm.loops.layers.uv.active
    vs={v[src]:v for v in bm.verts}
    removed=np.concatenate([z['ids'+str(k)] for k in TAGS])
    assert len(set(removed))==580
    bmesh.ops.delete(bm,geom=[vs[i] for i in removed],context='VERTS')
    idx={s:i for i,s in enumerate(x['src'])}
    seq=np.array([idx[s] for s in z['src']])
    assert np.allclose(x['p'][seq],z['p'])
    fan=refit(x['p'][seq])
    fw=weights(x,4)[seq]
    original=fw.copy()
    fan,fw=right_fit(fan,fw,bones)
    # The existing pale back piece has three seams on the bodice.
    # Seat the lower edge of the fan on the two upper scrolls, copying
    # each scroll attachment's weights across both sides of the UV seam.
    for i,target in [(525,19860),(552,19770)]:
        at=x['p'][idx[target]]
        d=np.linalg.norm(fan-fan[i],axis=1)
        k=np.clip(1-d/.046,0,1)
        k=(k*k*(3-2*k))[:,None]
        fan+=k*(at-fan[i])
        fw=fw*(1-k)+weights(x,4)[idx[target]]*k
    for i,(s,q) in enumerate(zip(z['src'],fan)):
        vs[s].co=point(q)
        if np.allclose(fw[i],original[i],atol=1e-7):continue
        v=vs[s]
        v[deform].clear()
        keep=np.argsort(-fw[i])[:4]
        for k in keep:
            if fw[i,k]>0:
                v[deform][ob.vertex_groups[bones[k]].index]=float(fw[i,k]/fw[i,keep].sum())
    seq=np.array([idx[s] for s in z['coil']])
    coil=x['p'][seq]
    cw=weights(x,4)[seq]
    assert np.allclose(coil,z['arm_p'])
    for j,side in enumerate((-1,1)):
        p,w,uv,faces,base,end=support(side,coil,cw,fan,fw,bones)
        offset=j*66
        assert (w>0).sum(1).max()<=4
        # Reuse vacant source indices to keep valid vertex color references.
        vs2=[]
        for i,q in enumerate(p):
            v=bm.verts.new(point(q))
            v[src]=int(removed[offset+i])
            for k in np.flatnonzero(w[i]):
                group=ob.vertex_groups.get(bones[k]) or ob.vertex_groups.new(name=bones[k])
                v[deform][group.index]=float(w[i,k]/w[i].sum())
            vs2.append(v)
        for abc in faces:
            tri=bm.faces.new([vs2[i] for i in abc])
            tri.smooth=True
            for loop,i in zip(tri.loops,abc):
                loop[layer].uv=(uv[i,0],1-uv[i,1])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    ob['fw_leaf_seat']=1
    print('Totals',sum(len(o.data.vertices) for o in coll.objects if o.type=='MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=False)

if __name__=='__main__':
    build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
