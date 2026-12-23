"""After side2.py: the back-plate face under the banner's lower corner (Dress 8688: vertices 8753, 8748, 8751) sat a hair in front
of the reweighted banner at 999MA_W3_Charge 25 (white specks on the purple). Plate vertices within R of those three move in
along -normal by DEPTH, fading out at R (at least BODYMIN from the skin). Env OUT or saves in place. Idempotent (fw_plate_tuck2)."""
import bpy,numpy as np,os
from mathutils.kdtree import KDTree
R=float(os.environ.get('R','0.02')); DEPTH=float(os.environ.get('DEPTH','0.004')); BODYMIN=0.006; SEEDS=(8753,8748,8751)
O=bpy.data.objects; d=O['Credna • CD_414a_Dress']; b=O['Credna • CD_414a_Body']
if d.get('fw_plate_tuck2'): print('TUCK2 already'); raise SystemExit
kb=KDTree(len(b.data.vertices))
for v in b.data.vertices: kb.insert(v.co,v.index)
kb.balance()
S=[d.data.vertices[i].co.copy() for i in SEEDS]; moves=[]
for v in d.data.vertices:
    dist=min((v.co-s).length for s in S)
    if dist>=R: continue
    t=1-dist/R; a=t*t*(3-2*t); new=v.co-v.normal*DEPTH*a
    if kb.find(new)[2]<BODYMIN: continue
    moves.append((v.index,new))
for i,p in moves: d.data.vertices[i].co=p
d.data.update(); d['fw_plate_tuck2']=DEPTH; print('TUCK2 moved',len(moves),'plate vertices, up to %.1f mm'%(DEPTH*1000))
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'])
else: bpy.ops.wm.save_mainfile()
