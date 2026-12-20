"""Unify Kalla's class train and inlay one CD_007 rose at the waist."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))


def waist_sample():
    # Unused personal sheet space. Keep the small gold clasp clear of
    # neighbouring UV islands and give its inlay enough pixels for ASTC.
    y,x=np.mgrid[1184:1472,96:416]
    return y,x,1388+(y+.5-1328)/6,1026.25+(x+.5-256)/6


def source(output):
    from battle_fit12 import B,archive,bntx
    from kalla_silhouette import shells
    from PIL import Image,ImageDraw
    from scipy.ndimage import distance_transform_edt
    raw=archive('419a')
    _,p,uv,f,_=B.bfres_shapes(raw)[1]
    g=shells(p,f)
    train=g==g[45]
    assert train[f[:,0]].sum()==3307
    canvas=Image.new('L',(2048,2048))
    draw=ImageDraw.Draw(canvas)
    for face in f:
        draw.polygon((uv[face]*2048).ravel().tolist(),2 if train[face[0]] else 1)
    labels=np.asarray(canvas)
    d,ix=distance_transform_edt(labels==0,return_indices=True)
    zone=(d<5)&(labels[tuple(ix)]==2)
    y,x=np.indices(zone.shape)
    # Preserve the lining and keep one continuous, unlit pattern on the train.
    use=zone&(x<1290)&(y>=1590)
    y,x=np.nonzero(use)
    def sample(ch):
        t,=[t for t in bntx(raw)['texs'] if t.name.endswith(ch)]
        return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[y,x,:3].astype(float)
    bc=sample(b'_BC')
    cm=sample(b'_CM')
    assert sample(b'_EM').max()<10
    # The stock woven vein is a quieter outline than a separate bright
    # emblem on every petal. Cool its tone to match the pale upper layer.
    fabric=np.clip(.55+.45*(bc.mean(1)/228),.76,1.025)
    u=np.clip((y-1700)/335,0,1)
    u=(u*u*(3-2*u))[:,None]
    cloth=(1-u)*np.array([138.,198.,188.])+u*np.array([229.,241.,222.])
    trim=(1-u)*np.array([102.,166.,158.])+u*np.array([165.,204.,183.])
    weight=(cm[:,1]/255)[:,None]
    rgb=(cloth*weight+trim*(1-weight))*fabric[:,None]
    assert len(y)>200000
    from scipy.ndimage import map_coordinates,binary_fill_holes,binary_dilation
    personal=archive('007')
    t,=[t for t in bntx(personal)['texs'] if t.name.endswith(b'_BC')]
    bc=B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[:,:,:3].astype(float)
    yy,xx,v,u=waist_sample()
    dx=u-1026.25
    hx=1142+dx*3.40
    hy=28+(v-1379.6+abs(dx)*.54*np.clip((1402-v)/20,0,1))*6.95
    def sample_at(y,x):
        return np.stack([map_coordinates(channel,[y,x],order=1) for channel in bc.transpose(2,0,1)],-1)
    rose=sample_at(hy,hx)
    r,g,b=rose.transpose(2,0,1)
    inside=(r>g+14)&(r>b+7)&(b>g+3)&(hx>1086)&(hx<1199)&(hy>22)&(hy<170)
    ink=binary_dilation(binary_fill_holes(inside),iterations=2)
    assert 6500<ink.sum()<23000,ink.sum()
    rose[ink&~inside]=[98,34,57]
    np.savez(output,x=x,y=y,rgb=rgb.round().clip(0,255).astype('u1'),
             wy=yy,wx=xx,v=v,u=u,rose=rose.round().clip(0,255).astype('u1'),ink=ink)


def apply(start,data,end):
    import bpy,shutil
    from kalla_silhouette import bake
    assert start.resolve()!=end.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    im=bpy.data.images['Kalla_BC.png']
    if im.get('fw_waist_heart'):
        shutil.copyfile(start,end)
        return
    z=np.load(data)
    bake(im,z['y'],z['x'],z['rgb'])
    bake(bpy.data.images['Kalla_EM.png'],z['y'],z['x'],np.zeros_like(z['rgb']))
    from kalla_silhouette import PERSONAL
    base=bpy.data.images['Kalla_Base.png']
    arr=np.empty((2048,2048,4),'f4')
    space=base.colorspace_settings.name
    base.colorspace_settings.name='Non-Color'
    base.pixels.foreach_get(arr.ravel())
    base.colorspace_settings.name=space
    patch=arr[2047-z['v'].astype(int),z['u'].astype(int),:3]*255
    patch[z['ink']]=z['rose'][z['ink']]
    bake(base,z['wy'],z['wx'],patch)
    mesh=bpy.data.collections['Battle'].objects[PERSONAL].data
    ids=mesh.attributes['fw_vertex'].data
    uv=mesh.uv_layers.active.data
    changed=set()
    for loop in mesh.loops:
        src=ids[loop.vertex_index].value
        if 6229<=src<=6266:
            u,v=uv[loop.index].uv
            assert 1006<u*2048<1047 and 1370<(1-v)*2048<1407
            uv[loop.index].uv=((256+(u*2048-1026.25)*6)/2048,1-(1328+((1-v)*2048-1388)*6)/2048)
            changed.add(src)
    assert len(changed)==38
    im['fw_waist_heart']=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(end.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:apply(*(Path(n) for n in sys.argv[sys.argv.index('--')+1:]))
