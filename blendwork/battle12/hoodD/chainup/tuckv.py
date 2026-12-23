"""Dress vertices VS (and every vertex at the same spot) move TK m toward the body (-y). Idempotent via fw_tuckv."""
import bpy,numpy as np,os
D=bpy.data.objects['Credna • CD_414a_Dress']
if D.get('fw_tuckv'): print('TUCK already'); raise SystemExit
me=D.data; P=np.array([v.co[:] for v in me.vertices]); TK=float(os.environ.get('TK','0.0025')); n=0
for v in map(int,os.environ['VS'].split(',')):
    for i in np.flatnonzero(np.linalg.norm(P-P[v],axis=1)<1e-6): me.vertices[int(i)].co.y-=TK; n+=1
me.update(); D['fw_tuckv']=os.environ['VS']; print('TUCK moved',n,'vertices by %.1f mm'%(TK*1000))
bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'],relative_remap=False)
