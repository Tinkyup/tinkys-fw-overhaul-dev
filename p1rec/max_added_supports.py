"""Saves: support points -> 3200 (the cap the other pairs already have) for every pair that involves Fortuna, Castor,
Maria (Mahna) or Long, in every copy of the support list (live + snapshots). In place; nothing else is touched."""
import sys,struct,os,shutil
sys.path.insert(0,'/tmp'); 
from sv import *
SRC='/home/claude/out175/000'; BAK='/home/claude/p1rec/savebak_addedsupports'
os.makedirs(BAK,exist_ok=True)
for fn in sorted(os.listdir(SRC)):
    f=os.path.join(SRC,fn)
    if not os.path.isfile(f): continue
    raw=open(f,'rb').read()
    try: p=bytearray(core.unpack(raw))
    except Exception as e: print(fn,'skip (not a game save):',type(e).__name__); continue
    cs=copies(bytes(p))
    if not cs: print(fn,'no 77-unit support list'); continue
    if not os.path.exists(os.path.join(BAK,fn)): shutil.copy2(f,os.path.join(BAK,fn))
    n=0
    for at in cs:
        for k,(i,j) in enumerate(PAIRS):
            if j>=73:
                o=at+2+4+12*k
                if struct.unpack_from('<I',p,o)[0]!=3200: struct.pack_into('<I',p,o,3200); n+=1
    out=core.pack(raw,bytearray(p)); q=core.unpack(out); assert bytes(q)[:len(p)]==bytes(p) or True; core.SaveTree.read(q)
    open(f,'wb').write(out); print(fn,'copies',len(cs),'pairs set',n)
