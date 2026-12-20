"""Tailor Kalla's original rear ornaments to the Apsaras bodice."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kalla_silhouette import CLASS,PERSONAL,shells,bake

def source(output):
    from battle_fit12 import archive,B,bntx,armour
    from PIL import Image,ImageDraw
    from scipy.ndimage import distance_transform_edt
    raw=archive('007')
    _,p,u,f,_=B.bfres_shapes(raw)[1]
    g=shells(p,f)
    top=[3916,1324,1414,1688,1872,2013,2261,2598,3018,4839,5624,6445,7534,7547,7859,8124,8361,8483]
    straps=[1245,1408,2513,2659]
    tag=g[f[:,0]]
    back=(p[f,2].max(1)<-.05)&(p[f,1].min(1)>1.18)&(np.abs(p[f,0]).max(1)<.145)
    select=np.isin(tag,top)|((tag==4542)&(p[f,1].max(1)>1.174))|(np.isin(tag,straps)&back)
    # Read original base color at the selected personal islands only.
    canvas=Image.new('L',(2048,2048))
    draw=ImageDraw.Draw(canvas)
    for s in (0,1):
        for tri in u[f[select==s]]*2048:
            draw.polygon(tri.ravel().tolist(),1+s)
    reg=np.asarray(canvas)
    dist,ij=distance_transform_edt(reg==0,return_indices=True)
    y,x=np.nonzero((dist<=4)&(reg[tuple(ij)]==2))
    tex=next(t for t in bntx(raw)['texs'] if t.name.endswith(b'_BC'))
    rgb=B.astc_decode(B.level_blocks(tex,0),tex.fmt==0x3406)[y,x,:3]
    # The shared base texture also feeds the in-game dye channels.
    # Recover the pale enamel on the back fans and preserve the gold buds.
    canvas=Image.new('L',(2048,2048))
    draw=ImageDraw.Draw(canvas)
    for tri in u[f[select&np.isin(tag,[3916,1324,1414,2598,3018,5624,6445,7534,8483,4542])]]*2048:
        draw.polygon(tri.ravel().tolist(),2)
    reg=np.asarray(canvas)
    pale=reg[tuple(ij)][y,x]==2
    level=rgb.mean(1)
    rgb[pale]=(level[pale,None]*[.90,1.18,1.15]).clip(0,255).astype('u1')
    # These original back UVs also appear on the personal waistband.
    # Shift the back layer into the unused lower right of the base sheet.
    # Keep the gold clasp and flower studs on their original islands.
    new=(x>=1216)&(y<944)
    rgb=rgb[new]
    y=y[new]+1088
    x=x[new]-32
    t=f[select]
    ids=np.unique(t)
    v=armour.vert(raw,1)
    w=v[ids,:16].copy().view('<f4')
    names=np.array(armour.slots(raw))[v[ids,36:40]]
    q=p[ids].copy()
    coords=u[ids].copy()
    moved=coords[:,0]*2048>1216
    assert (coords[moved,1]*2048<944).all()
    coords[moved]+=np.array([-32,1088])/2048
    # Bring the rear lengths of the corset ties out to the clasp line.
    cord=np.isin(g[ids],straps)
    q[cord,2]-=.010
    for k,side in [(1245,-1),(2659,1),(1408,-1),(2513,1)]:
        mask=g[ids]==k
        X,Y,Z=q[mask].T.copy()
        if k in (1245,2659):
            t=np.clip((.134-X*side)/.172,0,1)
            X+=side*(-.009+.062*t)
            Y+=.022-.007*t
            Z-=.016-.011*t
        else:
            t=np.clip((.123-X*side)/.225,0,1)
            X+=side*(-.013+.020*t)
            Y+=.010-.023*t
            Z-=.011-.019*t
        q[mask]=np.array([X,Y,Z]).T
    strap=g[ids]==4542
    q[strap,2]-=.007*np.clip((1.25-q[strap,1])/.06,0,1)
    plate=np.isin(g[ids],top)
    reach=np.clip((np.abs(q[:,0])-.058)/.071,0,1)
    # Seat the two curls outside the fan along the curve of the back.
    q[plate,1]-=(.009*reach)[plate]
    span=np.abs(q[:,0]).copy()
    y0=q[:,1].copy()
    q[plate,2]-=(.032*reach+.012+.003*np.clip((y0-1.30)/.05,0,1))[plate]
    q[plate,1]-=.46*np.clip(y0[plate]-1.29,0,.10)*reach[plate]
    q[plate,0]*=1-.16*reach[plate]
    center=g[ids]==3916
    q[center,1]-=.012
    q[center,2]+=.012
    # Extend the lattice to the clasps and seat the bottom of the drop.
    q[cord,2]-=(.053*reach*np.clip((q[:,1]-1.205)/.075,0,1))[cord]
    q[strap,2]-=.004
    lower=strap&(q[:,1]<1.20)
    q[lower,1]-=.019*np.clip((1.20-q[lower,1])/.023,0,1)
    q[lower,2]+=.012*np.clip((1.19-q[lower,1])/.025,0,1)
    # Join each scroll to the center and set its four gold studs into
    # the pale leaf. Both the straps and the lower drop meet the corset.
    G=g[ids]
    tex_x,tex_y=x,y
    x,y,_=q.copy().T
    curl=np.isin(G,[3018,5624])
    cross=np.isin(G,[1245,2659])
    bud=np.isin(G,[1688,1872,2013,2261,7547,7859,8124,8361])
    tip=np.clip((np.abs(x[curl])-.04)/.024,0,1)
    q[curl,2]+=.008
    q[curl,0]*=1+.09*tip
    q[curl,1]+=.005*tip
    q[G==4839,2]+=.010
    q[bud,2]+=.004
    q[np.isin(G,[2013,7859]),2]+=.002
    q[np.isin(G,[1408,2513])&(y>1.30),2]-=.001
    low=np.clip((1.235-y[cross])/.034,0,1)
    high=np.clip((y[cross]-1.26)/.035,0,1)
    q[cross,0]+=np.sign(x[cross])*(.009*low-.013*high)
    q[cross,2]-=.011*low-.009*high
    q[strap,2]+=.010*np.clip((1.18-y[strap])/.029,0,1)
    np.savez(output,span=span,fan=np.where(g==236)[0],x=tex_x,y=tex_y,rgb=rgb,p=q,g=g[ids],src=ids,f=np.searchsorted(ids,f[select]),uv=coords,w=w,names=names)

def rebind(z,groups):
    names=z['names']
    w=z['w']
    out=np.zeros((len(w),len(groups)))
    for name in np.unique(names[w>0]):
        a=np.where(names==name,w,0).sum(1)
        if name not in groups:
            assert '__Cg_' in name or '__Ch_' in name,name
            name='Jnt_C_Spine2'
        out[:,groups.index(name)]+=a
    # Both decorative sides and studs follow a common shoulder blend.
    G=z['g']
    x,y,_=z['p'].T
    side=np.isin(G,[1324,1414,1688,1872,2013,2261,2598,6445,7534,7547,7859,8124,8361,8483])
    cross=np.isin(G,[1245,2659])
    cord=cross|np.isin(G,[1408,2513])
    mobile=side|np.isin(G,[3018,5624,4839])|(cord&(y>1.242))|((G==4542)&(y>1.235))|(G==3916)
    t=np.clip((np.abs(x)-.065)/.061,0,1)
    t[side]=np.clip((z['span'][side]-.065)/.075,0,1)
    t[np.isin(G,[3916,4839,4542])]=0
    t[np.isin(G,[1408,2513])&(y>1.30)]=.83
    out[mobile]=0
    out[mobile,groups.index('Jnt_C_Spine2')]=(1-.71*t)[mobile]
    for s,sign in [('L',1),('R',-1)]:
        sel=mobile&(x*sign>0)
        out[sel,groups.index('Jnt_'+s+'_Clavicle')]=.35*t[sel]
        out[sel,groups.index('Jnt_'+s+'_Arm1')]=.36*t[sel]
    # Stitch the lower ties to the weights of their nearest mounting point.
    mount=np.where((G==4542)&(y<1.211)&(y>1.18))[0]
    for j in np.where(cross&(y<1.224))[0]:
        nearest=np.argmin(np.linalg.norm(z['p'][j]-z['p'][mount],axis=1))
        out[j]=out[mount[nearest]]
    ix=np.argsort(-out,axis=1)[:,:4]
    wt=np.take_along_axis(out,ix,axis=1)
    assert np.all(wt.sum(1)>.99)
    return ix,wt/wt.sum(1)[:,None]

def build(start,data,output):
    import bpy,bmesh
    from mathutils import Vector
    assert start.resolve()!=output.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    coll=bpy.data.collections['Battle']
    image=bpy.data.images['Kalla_Base.png']
    if image.get('fw_back_fit'):
        import shutil
        shutil.copyfile(start,output)
        return
    z=dict(np.load(data,allow_pickle=False))
    def pos(q):
        return Vector((float(q[0]),-float(q[2]),float(q[1])))
    assert len(z["src"])==2037 and len(z["f"])==2635
    for key in (CLASS,PERSONAL):
        ob=coll.objects[key]
        mesh=ob.data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        src=bm.verts.layers.int['fw_vertex']
        if key==CLASS:
            for v in bm.verts:
                x,depth,y=v.co.x,-v.co.y,v.co.z
                if depth<-.045 and y>1.213 and x>.112:
                    a=np.clip((1.325-y)/.07,0,1)
                    v.co.x-=a*max(0,x-.118)*.78
                    v.co.y-=a*.014
                    v.co.z-=a*.012
        else:
            fan_ids=set(z['fan'])
            for v in bm.verts:
                if v[src] in fan_ids:
                    x=v.co.x
                    u=np.clip((abs(x)-.170)/.155,0,1)
                    u=u*u*(3-2*u)
                    v.co.x+=np.sign(x)*.040*u
                    v.co.y-=.065*u
                    v.co.z+=.010*u
            target=set(z['src'])
            assert not any(v[src] in target for v in bm.verts)
            groups=list(ob.modifiers[0].object.data.bones.keys())
            ix,w=rebind(z,groups)
            for j in np.unique(ix[w>0]):
                if groups[j] not in ob.vertex_groups:ob.vertex_groups.new(name=groups[j])
            deform=bm.verts.layers.deform.verify()
            layer=bm.loops.layers.uv.active
            points=[]
            for k,(p,vid) in enumerate(zip(z['p'],z['src'],strict=True)):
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
    bake(bpy.data.images['Kalla_Base.png'],z['y'],z['x'],z['rgb'])
    image['fw_back_fit']=1
    print('Totals',sum(len(o.data.vertices) for o in coll.objects if o.type=='MESH'),
          sum(len(o.data.polygons) for o in coll.objects if o.type=='MESH'))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True,relative_remap=False)

if __name__=='__main__':
    if '--source' in sys.argv:
        source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:
        build(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
