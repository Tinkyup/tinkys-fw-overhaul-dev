"""test_clearance.py for CD_x06 only, on a given x06 bfres (argv: label, bfres.zst). Collect with system Python, overlap in Blender."""
import sys,os,shutil,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,'/home/claude/native12')
import test_clearance as T
lbl,src=sys.argv[1:3]
tmp=Path('/home/claude/blendwork/battle12/skirt-study/tc_'+lbl); (tmp/'npz').mkdir(parents=True,exist_ok=True)
m=tmp/'Mods/romfs/Character/CD/x06'; m.mkdir(parents=True,exist_ok=True); shutil.copy(src,m/'CD_x06.bfres.zst')
T.collect(tmp/'Mods',tmp/'npz','x06')
code=open('/home/claude/native12/test_clearance.py').read().replace("for k in ('004','x04','414a','x06'):","for k in ('x06',):",1)
open(tmp/'tcx.py','w').write(code)
subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P',str(tmp/'tcx.py'),'--',str(tmp/'npz')],check=False)
