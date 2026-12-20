"""Fit the original CD_007 foliage and its six native shoulder cords."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))

PARAMS=[
    (1,'L',(-44.557266,61.410913,7.869145,10.772970,.009183,.006937,.001095,.155973,.090688)),
    (-1,'R',(-33.788224,60.075169,-4.371252,.018839,.193337,.043169,.140018,.087689,.129181))]


def source(root,motion,output):
    import json
    from battle_fit12 import B,archive,armour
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
    def blend(lo,hi):
        t=np.clip((X-lo)/(hi-lo),0,1)[:,None]
        return t*t*(3-2*t)

    # Use the personal positions and skinning from CD_007. Apsaras
    # has no Ba through Bk frond chains. Transfer their influence
    # to the twist joint that already drives the same leaf.
    rawv=armour.vert(raw,1)
    wt=rawv[vid,:16].copy().view('<f4')
    donor=np.array(armour.slots(raw))[rawv[vid,36:40]]
    own=np.zeros((len(vid),len(bones)))
    for name in np.unique(donor[wt>0]):
        joint=str(name)
        if 'ClothCD1' in name or 'CapeBack' in name or 'Mant0' in name:
            joint='Jnt_'+name[4]+'_Arm1Twist' if name[4]!='C' else 'Jnt_C_Spine2'
        own[:,bones.index(joint)]+=np.where(donor==name,wt,0).sum(1)
    # Retain the rear attachment to the fitted clasp and blend to the
    # personal leaves towards the arm. Use the pre-band export as input.
    root_w=np.zeros_like(own)
    idx=np.array([bones.index(b) if b in bones else -1 for b in groups])[a['i'][seq]]
    np.add.at(root_w,(np.arange(len(vid))[:,None],idx),a['w'][seq])
    t=blend(.166,.211)
    q=fan*(1-t)+orig*t
    weights=root_w*(1-t)+own*t
    # Keep the inner edge anchored in the draw. Ease the outside of
    # each fan clear of the raised knee and the opposite hand.
    for sign,side,control in PARAMS:
        dx,dy,dz,back,arm,cl,sp,s1,tw=control
        m=(sw==sign)&(X>.126)
        shift=blend(.18,.269)[m]
        bend=blend(.18,.26)[m]
        curve=np.clip((-q[m,2:3]+.02)/.18,0,1)
        base_y=q[m,1:2].copy()
        q[m]+=shift*np.array([sign*dx,dy,dz])*.001
        q[m,1:2]+=shift*(.010*curve-.036*np.clip((base_y-1.246)/.142,0,1))
        q[m,2:3]+=bend*curve*back*.001
        joints=[bones.index('Jnt_'+n) for n in (side+'_Arm1Twist',side+'_Arm1',side+'_Clavicle','C_Spine2','C_Spine1')]
        rates=bend*np.array([tw,arm,cl,sp,s1])
        w=weights[m][:,joints]*(1-rates.sum(1,keepdims=True))+rates
        weights[m]=0
        weights[np.ix_(m,joints)]=w
    i=np.argsort(-weights,axis=1)[:,:4]
    w=np.take_along_axis(weights,i,axis=1)
    # Identify the six generated tubes in the previous scene for removal.
    extra={}
    bodice=np.load(root/'1.0.npz')
    chest_groups=json.loads((root/'parts.json').read_text())[1]['groups']
    for tag in [2513,2659,3113,1408,1245,1075]:
        side=1 if tag>2000 else -1
        sel=(g==tag)&(p[:,0]*side>.075)&(p[:,2]>-.02)&(p[:,1]>1.21)&~np.isin(np.arange(len(p)),a['src'])
        ids=np.flatnonzero(sel)[:66]
        assert len(ids)==66,(tag,len(ids))
        extra['old'+str(tag)]=ids
        # Use the original tubes from front to back, leaving the rear
        # cross ties in their existing islands. U follows each strand.
        lo,hi={2513:(1346,1533),1408:(1346,1551),2659:(1476,1667),
               1245:(1487,1667),3113:(1334,1556),1075:(1492,1710)}[tag]
        mask=(g==tag)&(uv[:,0]*2048>=lo)&(uv[:,0]*2048<=hi)
        tri=f[mask[f].all(1)]
        tri=tri[~np.isin(tri,a['src']).all(1)]
        hit=np.unique(tri)
        assert not np.isin(hit,a['src']).any()
        assert len(hit)>44
        extra['ids'+str(tag)]=hit
        extra['tri'+str(tag)]=tri
        extra['p'+str(tag)]=p[hit]
        extra['uv'+str(tag)]=uv[hit]
        extra['weights'+str(tag)]=rawv[hit,:16].copy().view('<f4')
        extra['names'+str(tag)]=np.array(armour.slots(raw))[rawv[hit,36:40]]
        # Turn each tube behind the arm. Tuck its end against the skin
        # or bodice, independent of the more distant back ornaments.
        def anchor(ring,points,indices,weights,groups):
            P=extra['p'+str(tag)]
            center=P[ring].mean(0)
            goal=center.copy()
            if tag==1408 and center[2]>0:
                goal[:]=[-.004,1.256,.100]
            elif tag==1245 and center[2]>0:
                goal[:]=[-.075,1.266,.118]
            j=np.linalg.norm(points-goal,axis=1).argmin()
            print(tag,'anchor',center.round(3),points[j].round(3))
            P[ring]+=points[j]-center
            if tag in (1075,3113):
                P[ring,2]-=.003
            extra['weights'+str(tag)][ring]=weights[j]
            extra['names'+str(tag)][ring]=np.array(groups)[indices[j]]
        Xuv=uv[hit,0]*2048
        # Follow the smaller class arm while preserving the three donor
        # cross sections, the turning points and their original weighting.
        P=extra['p'+str(tag)]
        x=np.abs(P[:,0])
        fall=np.clip((x-.108)/.042,0,1)*np.clip((.100-P[:,2])/.052,0,1)
        P[:,0]-=side*.005*fall
        P[:,1]-=.006*fall
        P[:,2]-=.008*fall*np.clip((P[:,2]+.024)/.048,-.25,1)
        rear=abs(Xuv-(Xuv.min() if tag in (2513,1408,3113) else Xuv.max()))<3
        if tag in (3113,1075):
            anchor(rear,bodice['p'],bodice['i'],bodice['w'],chest_groups)
        else:
            body=np.load(root/'0.0.npz')
            bg=json.loads((root/'parts.json').read_text())[0]['groups']
            anchor(rear,body['p'],body['i'],body['w'],bg)
        pick=abs(Xuv-(Xuv.max() if tag in (2513,1408,3113) else Xuv.min()))<3
        assert pick.sum()==7
        anchor(pick,bodice['p'],bodice['i'],bodice['w'],chest_groups)
        # A 2 mm adjustment at the return clears the upper arm coil
        # during AttackS1 18. Leave the visible wrap on the arm intact.
        if tag==1075:
            extra['p1075'][(Xuv>1505)&(Xuv<1515),0]-=.002
            extra['p1075'][Xuv>1685,2]+=.003
            extra['p1075'][(Xuv>1505)&(Xuv<1540)]+=[.002,-.002,0]
        print(tag,len(hit),len(tri),np.round(p[hit].min(0),3),np.round(p[hit].max(0),3))
    # Seat the inner rims of the leaves on the three turns of each
    # wrap. Keep coincident vertices together at texture seams.
    roots=[('2513',1369,784,.025),('1408',1369,258,.025),
           ('2659',1630,781,.012),('1245',1629,255,.012),
           ('3113',1445,639,.019),('1075',1600,114,.019)]
    Q=q.copy()
    for tag,coord,n,radius in roots:
        ids=np.flatnonzero(abs(extra['uv'+tag][:,0]*2048-coord)<2.6)
        assert len(ids)==7,(tag,len(ids))
        target=extra['p'+tag][ids].mean(0)
        effect=np.clip(1-np.linalg.norm(Q-Q[n],axis=1)/radius,0,1)
        effect=effect*effect*(3-2*effect)
        q+=(target-q[n])*effect[:,None]
        wt=np.zeros(len(bones))
        for key,val in zip(extra['names'+tag][ids[0]],extra['weights'+tag][ids[0]]):
            if val:wt[bones.index(key)]+=val
        weights=weights*(1-effect[:,None])+wt*effect[:,None]
    i=np.argsort(-weights,axis=1)[:,:4]
    w=np.take_along_axis(weights,i,axis=1)
    # Only shift the final leaf tip to clear the original arm coil.
    ease=np.clip(1-np.linalg.norm(q-[-.317,1.264,.020],axis=1)/.087,0,1)
    q+=ease[:,None]*np.array([-.002,0,.002])
    coil=np.unique(f[np.isin(g[f[:,0]],[183,9247])])
    assert len(coil)==374
    extra.update(coil=coil,arm_p=p[coil],arm_w=rawv[coil,:16].copy().view('<f4'),
                 arm_b=np.array(armour.slots(raw))[rawv[coil,36:40]])
    np.savez(output,p=q,i=i,w=w/w.sum(1)[:,None],src=vid,bones=bones,
             faces=np.searchsorted(seq,face),**extra)


def build(start,data,output):
    import bpy,bmesh
    from mathutils import Vector
    from kalla_silhouette import PERSONAL
    assert start.resolve()!=output.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    coll=bpy.data.collections['Battle']
    image=bpy.data.images['Kalla_Base.png']
    if image.get('fw_base_fronds'):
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

    for k,s in enumerate(z['coil']):
        v=vs[s]
        v.co=pos(z['arm_p'][k])
        wt=np.zeros(len(names))
        for joint,val in zip(z['arm_b'][k],z['arm_w'][k]):
            if val:wt[names.index(joint)]+=val
        assign(v,wt)

    # Exchange the previous generated curves for the original strips.
    layer=bm.loops.layers.uv.active
    tags=['2513','2659','3113','1408','1245','1075']
    old=[vs[s] for tag in tags for s in z['old'+tag]]
    bmesh.ops.delete(bm,geom=old,context='VERTS')
    for tag in tags:
        lookup={}
        coords={}
        for k,s in enumerate(z['ids'+tag]):
            v=bm.verts.new(pos(z['p'+tag][k]))
            v[src]=int(s)
            wt=np.zeros(len(names))
            for joint,value in zip(z['names'+tag][k],z['weights'+tag][k]):
                if value:wt[names.index(joint)]+=value
            assign(v,wt)
            lookup[s]=v
            u,vv=z['uv'+tag][k]*2048
            # Same dark plum as the rear ties on the personal sheet.
            coords[s]=((1240+(u-1350)*.008)/2048,1-(1144+(vv-50)*.012)/2048)
        for abc in z['tri'+tag]:
            tri=bm.faces.new([lookup[s] for s in abc])
            tri.smooth=True
            for loop,s in zip(tri.loops,abc):
                loop[layer].uv=coords[s]
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()
    image['fw_base_fronds']=1
    print('Totals',sum(len(o.data.vertices) for o in coll.objects if o.type=='MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:source(*(Path(s) for s in sys.argv[sys.argv.index('--source')+1:]))
    else:build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
