"""Restore Kalla's personal necklace and fronds and the complete Apsaras train."""
from pathlib import Path
import sys
import numpy as np

CLASS = 'Kalla • CD_419a_Dress'
PERSONAL = 'Kalla • Original • CD_007_Dress'


def shells(points, faces):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    weld = np.unique(points.round(5), axis=0, return_inverse=True)[1].ravel()
    a,b,c = weld[faces].T
    edges = np.r_[a,b,c], np.r_[b,c,a]
    graph = coo_matrix((np.ones(3*len(a)),edges),shape=(weld.max()+1,)*2)
    return connected_components(graph,directed=False)[1][weld]


def materials(klass, original, g, ids, collar):
    from battle_fit12 import B, bntx
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt

    def atlas(raw, suffix):
        t, = [v for v in bntx(raw)['texs'] if v.name.endswith(suffix)]
        return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[:,:,:3].astype('f4')

    def zones(raw, labels):
        # Pad into unused texels only. No edits on adjacent islands such
        # as the long feather train or the existing hip settings.
        _,_,uv,faces,_=B.bfres_shapes(raw)[1]
        canvas=Image.new('L',(2048,2048))
        draw=ImageDraw.Draw(canvas)
        for tri,tag in zip(uv[faces]*2048,labels[faces[:,0]],strict=True):
            draw.polygon(tri.ravel().tolist(),int(tag))
        labels=np.asarray(canvas)
        d,ix=distance_transform_edt(labels==0,return_indices=True)
        return np.where(d<=5,labels[tuple(ix)],0)

    gold=zones(original,1+collar.astype('u1'))==2
    y0,x0=np.nonzero(gold)
    original_gold=atlas(original,b'_BC')[gold]
    # Reuse the class weave, the woven border around the short skirt,
    # and the continuous fabric below it. Keep the personal waist belt.
    mid=(np.arange(len(g))>=20774)&(np.arange(len(g))<=21160)
    labels=np.select([g==g[2431],g==g[96],mid],[2,3,4],default=1)
    reg=zones(klass,labels)
    y,x=np.nonzero(reg>1)
    base=atlas(klass,b'_BC')[y,x]
    mask=atlas(klass,b'_CM')[y,x]
    # Protect class emission even if another island is within the padding.
    class_mask=atlas(klass,b'_EM').max(2)
    lit=class_mask[y,x]>0
    assert lit.sum()<len(y)*.001
    region=reg[y,x]
    strength=np.where(region==4,mask[:,0],mask[:,1])[:,None]/255
    dye=np.array([[.105,.43,.426],[.67,.94,.895],[.805,1.126,1.005]])[region-2]
    metal=np.array([1.095,1.073,.768])
    # The pale underskirt is plain like the donor. Retain woven detailing
    # wherever the class color mask gives way to the metal and edging.
    fabric=base*(dye*strength+metal*(1-strength))
    return dict(gold_y=y0,gold_x=x0,neck=original_gold.astype('u1'),
                class_y=np.nonzero(class_mask)[0],class_x=np.nonzero(class_mask)[1],
                unlit_y=y[~lit],unlit_x=x[~lit],
                fabric_y=y,fabric_x=x,cloth=fabric.round().clip(0,255).astype('u1'))


def bake(image, y, x, rgb, limit=None):
    assert image.packed_file and tuple(image.size)==(2048,2048)
    space=image.colorspace_settings.name
    image.colorspace_settings.name='Non-Color'
    pixels=np.empty((2048,2048,4),'f4')
    image.pixels.foreach_get(pixels.ravel())
    pixels[2047-y,x,:3]=rgb/255
    # The dark trim no longer dilutes the bright inlays. Match the
    # reference p90 after compression, keeping the personal train intact.
    if limit is not None and not image.get('fw_class_trim'):
        cy,cx=limit
        strong=pixels[2047-cy,cx,:3].max(1)>.4
        pixels[2047-cy[strong],cx[strong],:3]*=.965
        image['fw_class_trim']=True
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    image.pack()
    image.colorspace_settings.name=space
    image.filepath_raw='//textures/'+image.name
    for packed in image.packed_files:
        packed.filepath=image.filepath


def source(output):
    from battle_fit12 import archive, B, armour
    klass = archive('419a')
    _,p,_,f,_ = B.bfres_shapes(klass)[1]
    g = shells(p,f)
    # The wing, collar and cape form one shell. The studs and pauldron
    # have their own islands. The bodice and breast ornament stay intact.
    remove = np.isin(g,g[[69,0,861,19569,19549,19559,19579,19589,19599]])
    train = g==g[45]
    assert train[f[:,0]].sum()==3307
    original = archive('007')
    _,q,uv,t,_ = B.bfres_shapes(original)[1]
    ids = shells(q,t)
    fan = ids==ids[5236]
    collar = np.isin(ids,ids[[6951,2293,20732,20650,2427,13322,15076]])
    tris = t[(fan|collar)[t[:,0]]]
    keep = np.unique(tris)
    assert fan[keep].sum()==1554 and collar[keep].sum()==775
    v = armour.vert(original,1)
    w = v[keep,:16].copy().view('<f4')
    names = np.array(armour.slots(original))[v[keep,36:40]]
    np.savez(output,remove=remove,train=train,stock=p,src=keep,p=q[keep],
             uv=uv[keep],f=np.searchsorted(keep,tris),leaf=fan[keep],bones=names,w=w,
             band=np.isin(ids[keep],ids[[6951,2427]]),clasp=ids[keep]==ids[2427],
             **materials(klass,original,g,ids,collar))


def rebind(z,groups):
    # The original costume and the Apsaras rig share the neck, shoulder
    # and upper arm pivots. Map the personal secondary joints onto those
    # pivots without changing either rig or animation.
    p=z['p']
    names=z['bones']
    weights=z['w']
    out=np.zeros((len(p),len(groups)))
    for name in np.unique(names[weights>0]):
        w=np.where(names==name,weights,0).sum(1)
        if str(name) in groups and name not in ('Jnt_C_Mant0','Jnt_R_CapeBack0','Jnt_L_CapeBack0'):
            out[:,groups.index(name)]+=w
        elif '__Na_' in name:
            out[:,groups.index('Jnt_C_Spine2')]+=w
        else:
            assert np.all(z['leaf'][w>0]),name
            x=np.abs(p[:,0])
            shoulder=np.clip((x-.045)/.115,0,1)
            arm=.70*np.clip((x-.115)/.115,0,1)
            out[:,groups.index('Jnt_C_Spine2')]+=w*(1-shoulder)
            for side,select in [('L',p[:,0]>0),('R',p[:,0]<=0)]:
                out[:,groups.index('Jnt_'+side+'_Clavicle')]+=w*select*(shoulder-arm)
                out[:,groups.index('Jnt_'+side+'_Arm1')]+=w*select*arm
    # Let the leaf tips follow the arms on the high draw. Keep each
    # root coupled to the back clasp through the spine.
    x=np.abs(p[:,0])
    u=np.clip((x-.195)/.07,0,1)*z['leaf']
    out*=1-u[:,None]
    arm=np.clip((x-.125)/.094,0,1)
    for side,select in [('L',p[:,0]>0),('R',p[:,0]<=0)]:
        out[:,groups.index('Jnt_'+side+'_Clavicle')]+=u*select*(1-arm)
        out[:,groups.index('Jnt_'+side+'_Arm1')]+=u*select*arm
    # Distribute the draw across the upper arm and back. Without the
    # back influence the extended leaves sweep into the raised leg.
    bend=np.clip((x-.135)/.15,0,1)
    bend=.23*bend*bend*(3-2*bend)*z['leaf']
    out*=1-bend[:,None]
    out[:,groups.index('Jnt_C_Spine1')]+=bend
    # Stay within the four influences per vertex of the native mesh.
    for side in ('L','R'):
        arm=groups.index('Jnt_'+side+'_Arm1')
        for suffix in ('Arm1Twist','Arm2'):
            j=groups.index('Jnt_'+side+'_'+suffix)
            sel=(np.count_nonzero(out,axis=1)>4)&z['leaf']
            out[sel,arm]+=out[sel,j]
            out[sel,j]=0
    ix=np.argsort(-out,axis=1)[:,:4]
    w=np.take_along_axis(out,ix,axis=1)
    assert (w.sum(1)>.90).all()
    return ix,w/w.sum(1)[:,None]


def fitted(z):
    p=z['p'].copy()
    x=np.abs(p[:,0])
    leaf=z['leaf']
    # Clear the bodice at the shoulder and taper back into the clasp.
    p[leaf,2]-=(.032*np.clip((-p[:,2]-.010)/.04,0,1)+.010*np.clip((x-.225)/.02,0,1))[leaf]
    p[leaf,1]+=(.010*np.clip((x-.18)/.032,0,1)*np.clip((.377-x)/.09,0,1))[leaf]
    band=z['band']
    p[band,1]+=.009*np.clip((.065-p[band,2])/.06,0,1)
    fall=np.clip((.087-x)/.06,0,1)
    fall=fall*fall*(3-2*fall)
    delta=np.clip(.028+(p[:,1]-1.266)*.48,.025,.069)
    p[leaf,2]+=(delta*fall*np.clip((-p[:,2]-.04)/.065,0,1)*.998)[leaf]
    u=np.clip((x-.135)/.15,0,1)
    u=u*u*(3-2*u)*leaf
    p[:,0]-=.040*u*np.sign(p[:,0])
    p[:,1]+=.080*u
    p[:,2]+=.022*u
    # Taper the lift above the lowest tips so the crown lies at the shoulder.
    p[:,1]-=.070*u*np.clip((z['p'][:,1]-1.27)/.12,0,1)
    return p


def build(start,data,output):
    import bpy,bmesh
    from mathutils import Vector
    assert start.resolve()!=output.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    coll=bpy.data.collections['Battle']
    z=np.load(data,allow_pickle=False)
    def pos(q):
        return Vector((float(q[0]),-float(q[2]),float(q[1])))
    if bpy.data.images['Kalla_EM.png'].get('fw_class_trim'):
        # Already fitted. Verify source IDs before copying to avoid
        # repacking PNGs or reordering the vertex groups on a second pass.
        import shutil
        dress=coll.objects[CLASS].data
        ids=np.array([v.value for v in dress.attributes['fw_vertex'].data])
        assert not z['remove'][ids].any()
        mask=z['train'][ids]
        co=np.array([(v.co.x,v.co.z,-v.co.y) for v in dress.vertices])
        assert mask.sum()==2558 and np.array_equal(co[mask],z['stock'][ids[mask]])
        base=coll.objects[PERSONAL].data
        index={v.value:i for i,v in enumerate(base.attributes['fw_vertex'].data)}
        co=np.array([(v.co.x,v.co.z,-v.co.y) for v in base.vertices])
        assert np.allclose(co[[index[j] for j in z['src']]],fitted(z),atol=1e-6)
        shutil.copyfile(start,output)
        return
    for key in (CLASS,PERSONAL):
        ob=coll.objects[key]
        mesh=ob.data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        src=bm.verts.layers.int['fw_vertex']
        if key==CLASS:
            remove=z['remove']
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if remove[v[src]]],context='VERTS')
            train=z['train']
            stock=z['stock']
            panel=[v for v in bm.verts if train[v[src]]]
            assert len(panel)==2558
            for v in panel:
                v.co=pos(stock[v[src]])
        else:
            target=set(z['src'])
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[src] in target],context='VERTS')
            groups=list(ob.modifiers[0].object.data.bones.keys())
            ix,w=rebind(z,groups)
            for j in np.unique(ix[w>0]):
                if groups[j] not in ob.vertex_groups:ob.vertex_groups.new(name=groups[j])
            deform=bm.verts.layers.deform.verify()
            layer=bm.loops.layers.uv.active
            points=[]
            for k,(p,vid) in enumerate(zip(fitted(z),z['src'],strict=True)):
                v=bm.verts.new(pos(p))
                v[src]=int(vid)
                for j,a in zip(ix[k],w[k],strict=True):
                    if a>0:v[deform][ob.vertex_groups[groups[j]].index]=float(a)
                points.append(v)
            uv=z['uv']
            for tri in z['f']:
                f=bm.faces.new([points[j] for j in tri])
                f.smooth=True
                for loop,j in zip(f.loops,tri,strict=True):
                    loop[layer].uv=(float(uv[j,0]),1-float(uv[j,1]))
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert not mesh.validate()
    bake(bpy.data.images['Kalla_BC.png'],z['fabric_y'],z['fabric_x'],z['cloth'])
    # Remove ghost diamonds and the luminous stripe from the plain class fabric.
    bake(bpy.data.images['Kalla_EM.png'],z['unlit_y'],z['unlit_x'],0.0,(z['class_y'],z['class_x']))
    bake(bpy.data.images['Kalla_Base.png'],z['gold_y'],z['gold_x'],z['neck'])
    print('Totals',sum(len(o.data.vertices) for o in coll.objects if o.type=='MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:
        source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:
        build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
