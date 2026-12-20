"""Keep Kalla's articulated train. Space the hanging foliage and isolate three motifs."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))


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
    # Keep the two petals bordering the front opening and one down the
    # back. Retain the tips, split, scallop width, animation and lining.
    keep=(x<=89)|((x>=549)&(x<=636))|(x>=1225)
    use=zone&~keep&(y>=1590)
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
    np.savez(output,x=x,y=y,rgb=rgb.round().clip(0,255).astype('u1'))


def apply(start,data,end):
    import bpy,shutil
    from kalla_silhouette import bake
    assert start.resolve()!=end.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    im=bpy.data.images['Kalla_BC.png']
    if im.get('fw_open_train'):
        shutil.copyfile(start,end)
        return
    z=np.load(data)
    bake(im,z['y'],z['x'],z['rgb'])
    bake(bpy.data.images['Kalla_EM.png'],z['y'],z['x'],np.zeros_like(z['rgb']))
    im['fw_open_train']=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(end.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:apply(*(Path(n) for n in sys.argv[sys.argv.index('--')+1:]))
