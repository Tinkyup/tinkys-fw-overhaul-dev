"""Match Blade sandal ties and illuminate the sun inside its gold rim."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from kalla_silhouette import bake


def fit(start, output):
    assert start.resolve()!=output.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(start.resolve()),load_ui=False,use_scripts=False)
    em=bpy.data.images['Mars_EM.png']
    if em.get('fw_unlit_ties'):
        import shutil
        shutil.copyfile(start,output)
        return
    # Both feet share the three tie islands. Leave the striped platform,
    # which has a separate class mask near the top of the sheet, intact.
    region=np.zeros((2048,2048),bool)
    region[1208:1258,32:258]=True
    region[1308:1352,200:314]=True
    region[1352:1361,200:267]=True
    y,x=np.nonzero(region)
    bake(em,y,x,np.zeros((len(x),3),'u1'))
    # The raised rays and inset gem share the front UVs. Derive their
    # boundary from the gold against the navy ground, inside the bezel.
    back=bpy.data.images['Mars_Base.png']
    space=back.colorspace_settings.name
    back.colorspace_settings.name='Non-Color'
    px=np.empty((2048,2048,4),'f4')
    back.pixels.foreach_get(px.ravel())
    back.colorspace_settings.name=space
    yy,xx=np.ogrid[:2048,:2048]
    r=np.hypot(xx-946.5,yy-1402.5)
    red,green,blue=px[::-1,:,:3].transpose(2,0,1)
    y,x=np.nonzero((r<34)|((r<114)&(red>blue+.035)&(red>.27)))
    assert 22600<len(y)<35000,len(y)
    # Keep the relief and the inner bevel legible under the sword color.
    value=np.clip(65+green[y,x]*125,92,188)
    value[r[y,x]<30]=195
    bake(bpy.data.images['Mars_Base_EM.png'],y,x,np.repeat(value[:,None],3,axis=1))
    em['fw_unlit_ties']=1
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output.resolve()),compress=True,relative_remap=False)


if __name__=='__main__':
    fit(*(Path(s) for s in sys.argv[sys.argv.index('--')+1:]))
