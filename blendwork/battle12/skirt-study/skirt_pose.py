"""Pose a built CD_x06 (or CD_414a) bfres the way test_clearance.py does (survey Body, cloth settled with gsettle)
and save every shape's skinned positions per frame. argv: model bfres.zst, key (x06|414a), out npz, clip:frame..."""
import sys,numpy as np
sys.path.insert(0,'/home/claude/native12'); sys.path.insert(0,'/home/claude/blendwork')
from divine import B
import battle_fit12
import survey as s
B.bfres_shapes=B.bfres_shapes
path,k,out=sys.argv[1:4]; R={}
b=s.Body('CD_'+k,path)
for spec in sys.argv[4:]:
    fam,W,clip,frame=spec.split(':'); res=s.clipf([fam],W,clip); c,A,_=res
    Wm=b.pose(c,A,int(frame)); Wm=s.gsettle(b,Wm,s.gcols(b,Wm),[],pat='.')[0]
    skin=b.skin(Wm)
    for j,p in enumerate(skin): R[f'{spec}|{j}']=np.asarray(p,dtype='f')
    print('posed',spec,len(skin),flush=True)
np.savez(out,**R)
