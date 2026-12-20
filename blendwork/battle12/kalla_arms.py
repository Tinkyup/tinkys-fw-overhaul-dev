"""Reseat both fans and rebuild the three front bands on each arm."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))

PARAMS=[
    (1,'L',(63.8871,-8.18913,66.11565,.581865,2.23048,.143282,0,.27044,79.8915)),
    (-1,'R',(64.21924,9.06869,-80.32204,.352783,10.85592,0,.020704,.1542,-.72462))]


def source(root,motion,output):
    import json
    from battle_fit12 import B,archive
    from kalla_silhouette import shells
    raw=archive('007')
    _,p,uv,f,_=B.bfres_shapes(raw)[1]
    g=shells(p,f)
    a=np.load(root/'4.0.npz')
    groups=json.loads((root/'parts.json').read_text())[4]['groups']
    bones=list(np.load(motion)['bones'])
    F=a['f']
    face=F[g[a['src'][F[:,0]]]==g[5236]]
    seq=np.unique(face)
    vid=a['src'][seq]
    assert len(vid)==1554
    orig=p[vid]
    fan=a['p'][seq]
    X=np.abs(orig[:,0])
    sw=np.sign(fan[:,0])
    u=np.clip((X-.188)/.087,0,1)
    u=u*u*(3-2*u)
    q=fan.copy()
    weights=np.zeros((len(vid),len(bones)))
    idx=np.array([bones.index(b) if b in bones else -1 for b in groups])[a['i'][seq]]
    np.add.at(weights,(np.arange(len(vid))[:,None],idx),a['w'][seq])
    for sign,side,control in PARAMS:
        drop,dx,dz,rate,top,low,cl,twist,back=control
        m=sw==sign
        v=np.clip((1.41-orig[:,1])/.135,0,1)
        w=u*(.12+.88*v)
        q[m,1]-=(drop*w+u*top*(1-v))[m]*.001
        q[m,0]+=(dx*u*sw)[m]*.001
        q[m,2]+=(dz*u+back*u*np.clip(-orig[:,2]/.16,0,1))[m]*.001
        b=(np.clip((X-.19)/.10,0,1)*rate)*m
        weights*=1-b[:,None]
        for joint,val in [('C_Spine1',low),(side+'_Clavicle',cl),
                          (side+'_Arm1Twist',twist),(side+'_Arm1',1-low-cl-twist)]:
            weights[:,bones.index('Jnt_'+joint)]+=b*val
    i=np.argsort(-weights,axis=1)[:,:4]
    w=np.take_along_axis(weights,i,axis=1)
    # Keep the personal band's vertex flags without recycling the IDs
    # already in use by the rear straps.
    extra={}
    for tag in [2513,2659,3113,1408,1245,1075]:
        side=1 if tag>2000 else -1
        sel=(g==tag)&(p[:,0]*side>.075)&(p[:,2]>-.02)&(p[:,1]>1.21)&~np.isin(np.arange(len(p)),a['src'])
        ids=np.flatnonzero(sel)[:66]
        assert len(ids)==66,(tag,len(ids))
        extra['ids'+str(tag)]=ids
    np.savez(output,p=q,i=i,w=w/w.sum(1)[:,None],src=vid,bones=bones,
             faces=np.searchsorted(seq,face),**extra)


def unit(x):
    return x/np.linalg.norm(x)


def build(start,data,output):
    import bpy,bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from kalla_silhouette import PERSONAL,CLASS
    assert start.resolve()!=output.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    coll=bpy.data.collections['Battle']
    image=bpy.data.images['Kalla_Base.png']
    if image.get('fw_arm_fit'):
        import shutil
        shutil.copyfile(start,output)
        return
    z=dict(np.load(data))
    def pos(q):
        return Vector((float(q[0]),-float(q[2]),float(q[1])))
    ob=coll.objects[PERSONAL]
    names=list(ob.modifiers[0].object.data.bones.keys())
    mesh=ob.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    src=bm.verts.layers.int['fw_vertex']
    deform=bm.verts.layers.deform.verify()
    layer=bm.loops.layers.uv.active
    vs={v[src]:v for v in bm.verts}
    def assign(v,w):
        v[deform].clear()
        top=np.argsort(-w)[:4]
        for j in top:
            if w[j]<1e-7:continue
            if names[j] not in ob.vertex_groups:ob.vertex_groups.new(name=names[j])
            v[deform][ob.vertex_groups[names[j]].index]=float(w[j]/w[top].sum())
    for k,s in enumerate(z['src']):
        v=vs[s]
        v.co=pos(z['p'][k])
        wt=np.zeros(len(names))
        for name,weight in zip(z['bones'][z['i'][k]],z['w'][k]):
            if weight>0:wt[names.index(name)]+=weight
        assign(v,wt)

    def ref(o):
        p=np.array([(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices])
        wt=np.zeros((len(p),len(names)))
        for v in o.data.vertices:
            for g in v.groups:
                if g.weight>0:wt[v.index,names.index(o.vertex_groups[g.group].name)]=g.weight
        return p,np.array([f.vertices[:] for f in o.data.polygons]),wt
    def bind(p,f,w):
        tr=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
        def point(at):
            hit,_,j,d=tr.find_nearest(at)
            ix=f[j]
            alpha=np.linalg.lstsq(np.c_[p[ix],np.ones(3)].T,np.r_[hit,1],rcond=None)[0]
            if abs(at[0])<.14:
                # Lock the first ring to a skinning vertex on the dress.
                v=np.linalg.norm(p-np.array(at),axis=1).argmin()
                return p[v],w[v]
            return np.array(hit),alpha@w[ix]
        return point
    chest=bind(*ref(coll.objects[CLASS]))
    wt=np.zeros((len(z['p']),len(names)))
    for j,k in enumerate(z['bones']):
        v=np.where(z['i']==j,z['w'],0).sum(1)
        if v.max()>0:wt[:,names.index(k)]=v
    fan=bind(z['p'],z['faces'],wt)
    middle={}
    for sign in (-1,1):
        for k,label in enumerate(([2513,2659,3113] if sign>0 else [1408,1245,1075])):
            first=([.117,1.334-k*.023,.024+k*.010] if sign>0 else [-.060-k*.023,1.276-k*.016,.125+k*.003])
            last=([.209,.196,.187][k]*sign,1.348-.019*k,[.016,.036,.027][k]) if sign>0 else [[-.202,1.347,-.035],[-.191,1.321,.002],[-.206,1.299,.031]][k]
            a,wa=chest(first)
            b,wb=fan(last)
            if k==1:middle[sign]=(wa,wb)
            print('band',label,np.rint(a*1000),np.rint(b*1000))
            ctrl=np.array([a, [sign*.133,1.35-k*.025,.069+k*.009],
                           [sign*.174,1.345-k*.021,.036+k*.011], b])
            if sign<0:
                ctrl[1]=[-.104-k*.009,1.318-k*.024,.127+k*.011]
                ctrl[2]=[-.174,1.367-k*.024,.084+k*.011]
                if k==2:
                    ctrl[1]+=[-.01087,.00525,.00386]
                    ctrl[2]+=[-.00788,.00346,.00153]
            t=np.linspace(0,1,11)
            curve=np.c_[(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3]@ctrl
            ids=z['ids'+str(label)]
            rings=[]
            for n,(u,c,d) in enumerate(zip(t,curve,np.gradient(curve,axis=0))):
                normal=unit(np.cross(d,[0,0,1]))
                binormal=unit(np.cross(d,normal))
                ring=[]
                for j in range(6):
                    ang=j*np.pi/3
                    v=bm.verts.new(pos(c+.0028*(normal*np.cos(ang)+binormal*np.sin(ang))))
                    v[src]=int(ids[6*n+j])
                    weights=(1-u)*wa+u*wb
                    if k==2 and sign<0:
                        x,y=middle[sign]
                        rate=min(1,4*u,4*(1-u))
                        weights=(1-rate)*weights+rate*((1-u)*x+u*y)
                    assign(v,weights)
                    ring.append(v)
                rings.append(ring)
            for n in range(10):
                for j in range(6):
                    for corners in [[(n,j),(n,j+1),(n+1,j)],[(n+1,j),(n,j+1),(n+1,j+1)]]:
                        tri=bm.faces.new([rings[r][s%6] for r,s in corners])
                        tri.smooth=True
                        for loop,(r,s) in zip(tri.loops,corners):
                            loop[layer].uv=((1240+.18*r)/2048,1-(1144+.26*s)/2048)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    image['fw_arm_fit']=1
    print('Totals',sum(len(o.data.vertices) for o in coll.objects if o.type=='MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:source(*(Path(s) for s in sys.argv[sys.argv.index('--source')+1:]))
    else:build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
