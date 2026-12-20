"""Finish Credna's chest enamel and use the full class channels for his blue inlay."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))


def source(output):
    from battle_fit12 import archive, bntx, B
    from scipy.ndimage import label, binary_dilation
    def unpack(t):
        return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[1700:,:360,:3].astype(float)
    maps={t.name[-2:]:unpack(t) for t in bntx(archive('414a'))['texs'] if t.name.startswith(b'CD_')}
    col,cm,mu=(maps[n] for n in (b'BC',b'CM',b'MU'))
    yy,xx=np.indices(cm.shape[:2])
    # CD_414a separates the engraved plate, its metallic bevel and its
    # luminous piping on the class masks, even where that piping goes dark.
    r,g,b=mu.transpose(2,0,1)
    target=(cm[:,:,1]>120)&(xx<169)&(yy>29)&(yy<301)&(xx>11)&(yy>xx*.31+1)
    rim=target&(r>195)&(g<211)&(b<80)
    body=target&(r>183)&(b>100)
    amp=np.clip(col.mean(2)/215,.67,1.00)
    gold=(.23+.77*amp)[:,:,None]*np.array([255,200,107])
    white=(.48+.52*amp)[:,:,None]*np.array([247,243,242])
    # White wear plates across the middle. Their lower rim and the side
    # plates retain a gold stroke. Preserve the fastener and dark vents.
    inner=(xx>=75)&(xx<=166)&(yy>153)&(yy<296)&(cm[:,:,1]>120)&(r>137)&(b>90)
    body |= inner
    ring=target&(r<80)&(g>72)&(b<80)&(yy>161)&(xx>90)
    # Clear the old diagonal paint on the bridge and lower fasteners too.
    side=(yy>=62)&(yy<=330)&(xx>10)&(xx<321)&(cm[:,:,1]>100)
    body|=side&~rim
    rim|=ring
    rim|=side&(r<75)&(g>58)&(b<81)
    rim|=side&(xx>95)&(xx<146)&(yy>119)&(yy<171)
    rim|=side&(xx<46)&(yy>=291)
    rid,n=label(cm[:,:,0]>127)
    mark=rid[164,176]
    assert mark
    lit=rid==mark
    print('piping',lit.sum(), 'gold',rim.sum(), 'ivory',body.sum())
    assert 6000<lit.sum()<21000
    # Preserve an even blue with small changes in relief. Give the UV edges
    # enough padding to hold the same hue at the next mip level.
    fill=binary_dilation(lit,iterations=2)
    light=(182+np.clip((col.mean(2)-164)*.11,-5,11))[fill]
    paint=body|rim|fill
    packed=np.where(rim[:,:,None],gold,white)
    packed[fill]=np.array([74,92,146])*(.45+amp[fill,None]*.55)
    cy,cx=np.nonzero(paint)
    ey,ex=np.nonzero(fill)
    np.savez(output,cy=cy+1700,cx=cx,bc=packed[paint].clip(0,255).round().astype('u1'),
             ey=ey+1700,ex=ex,em=np.repeat(light[:,None],3,axis=1))


def apply(start,data,end):
    import bpy,shutil
    from kalla_silhouette import bake
    assert start.resolve()!=end.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    im=bpy.data.images['Credna_BC.png']
    if im.get('fw_white_plate'):
        shutil.copyfile(start,end)
        return
    z=np.load(data)
    bake(im,z['cy'],z['cx'],z['bc'])
    bake(bpy.data.images['Credna_EM.png'],z['ey'],z['ex'],z['em'])
    im['fw_white_plate']=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(end.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    if '--source' in sys.argv:source(Path(sys.argv[sys.argv.index('--source')+1]))
    else:apply(*(Path(n) for n in sys.argv[sys.argv.index('--')+1:]))
