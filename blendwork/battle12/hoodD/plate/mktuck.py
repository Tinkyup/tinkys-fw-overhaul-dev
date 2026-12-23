"""Tuck the white back plate's top under the hood: every 414a Dress vertex on the back (y > 0.03, z > 1.15) covered
by the hood (nearest hood-cloth point within 3 cm at rest, inner side) moves inward along the hood normal by
(GAPT - gap) * a, a = smoothstep(dist / RAMP), dist = rest distance to the nearest uncovered Dress vertex, so the
plate keeps its place where it comes out from under the hood. It keeps at least BODYMIN from the skin. Weights,
UVs and everything else stay. Reads the opened blend, writes OUTB.blend and tuck.json (index: new position)."""
import bpy,os,numpy as np,json
os.environ.setdefault('CLIP','414MA_W3_IdleLoop'); os.environ['BACK']='9,1.15,9'
GAPT=float(os.environ.get('GAPT','0.008')); RAMP=float(os.environ.get('RAMP','0.015')); BODYMIN=float(os.environ.get('BODYMIN','0.006'))
src=open('/home/claude/deliver195/native12/credna-snug/plate_sink.py',encoding='utf-8').read().split("clip=os.environ['CLIP']")[0]
exec(src)
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
nm='Credna • CD_414a_Dress'; o=O[nm]; P=ev(o)
Bo=O['Credna • CD_414a_Body']; BP=ev(Bo); Bo.data.calc_loop_triangles(); bb=BVHTree.FromPolygons([Vector(p) for p in BP],[tuple(t.vertices) for t in Bo.data.loop_triangles])
an={a[1]:a for a in ANC if a[0]==nm and a[5]<=0.03}
cov=np.zeros(len(P),bool); cov[list(an)]=True
dist,_=cKDTree(P[~cov]).query(P[cov]); out={}; mv=[]
mw=o.matrix_world; inv=mw.inverted()
for i,dd in zip(np.flatnonzero(cov),dist):
    _,_,ti,bc,s0,g=an[int(i)]
    if g>=GAPT: continue
    t=min(dd/RAMP,1.0); a=t*t*(3-2*t)
    if a<=0: continue
    A=V0[list(HT[ti])]; nrm=np.cross(A[1]-A[0],A[2]-A[0]); nrm/=np.linalg.norm(nrm); inward=nrm*s0  # from the hood toward the vertex side
    step=(GAPT-g)*a; p=P[i]+inward*step
    q=bb.find_nearest(Vector(p),0.2)
    if q[0] is not None and q[3]<BODYMIN: continue
    o.data.vertices[int(i)].co=inv@Vector(p); out[int(i)]=[float(x) for x in o.data.vertices[int(i)].co]; mv.append(step)
o.data.update()
print('TUCK moved %d vertices, max %.1f mm, mean %.1f mm'%(len(out),max(mv)*1000,np.mean(mv)*1000))
json.dump(out,open('/home/claude/deliver195/native12/credna-snug/tuck.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/deliver195/native12/credna-snug/'+os.environ.get('OUTB','p20')+'.blend',relative_remap=False); print('TUCK saved')
