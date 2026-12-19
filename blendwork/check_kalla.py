"""Blender static hair contact report for the native Kalla battle look.
Pass -- <path to CD_x07.bfres.zst> for a separate fit study.
The solver approximates weighted tips and type 2 capsules. Only found clips count.
"""
import sys
sys.path.insert(0,'/home/claude/blendwork')
import survey as s
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
work=Path("/home/claude/deliver195/native12")
stage=work/(work/'latest.txt').read_text().strip()
candidate=sys.argv[-1] if '--' in sys.argv else stage/'Mods/romfs/Character/CD/x07/CD_x07.bfres.zst'
b=s.Body('CD_x07',str(candidate))
h=s.Body('HR_007')
for body in (b,h):
 assert not body.skip, body.skip
 for n,u in s.udm(body).items():
  if u.get('cloth_use_mass_param',[0])[0]:u['cloth_use_mass_param']=[0]
  if len(u.get('col',[]))>2 and u['col'][2]==2:u['col'][2]=0
def tree(p,t):
 return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
import importlib.util
spec=importlib.util.spec_from_file_location('model_bfres','/home/claude/p1rec/bfresw.py')
B=importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
_,p,uv,f,_=B.bfres_shapes(b.d)[1]
# Partition the actual donor triangles by connectivity, preserving the order of the LOD 0 patch.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def parts(p,t):
 u,inv=np.unique(np.rint(p*10000),axis=0,return_inverse=True)
 tri=inv.ravel()[t]
 _,g=connected_components(coo_matrix((np.ones(t.size),(tri.ravel(),np.roll(tri,1,1).ravel())),shape=(len(u),len(u))),directed=False)
 return g[tri[:,0]]
don=s.Body('CD_419a')
_,dp,_,df,_=B.bfres_shapes(don.d)[1]
gr=parts(dp,df)
labels=[6499,2742,4862,3,1956,40,9975,1362,6911,3812,2490,5725,5827,3702,2629,6763]
gr=gr[np.isin(gr,labels)]
t=f[-len(gr):]
assert set(gr)==set(labels) and (uv[t,1]>.499).all()
assert np.array_equal(b.sh[1][2],f)
groups=[t[gr==i] for i in labels]
def test(P,H):
 a=tree(np.vstack(H),np.vstack([shape[2]+sum(len(o) for o in H[:i]) for i,shape in enumerate(h.sh)]))
 return np.array([len(a.overlap(tree(P[1],t))) if P[1][t,1].max()>=min(q[:,1].min() for q in H) else 0 for t in groups])
print('components',labels)
print('bind',test([r[1] for r in b.sh],[r[1] for r in h.sh]))
results=[]
for key in [('418FA','W4'),('312FA','W4'),('318FA','W4'),('338FA','W4')]:
 for clip in ['IdleLoop','Attack1','Attack2','AttackC']:
  c=s.clipf([key[0]],key[1],clip)
  if not c:continue
  d,A,_=c
  hits=[]
  for frame in range(0,A.frames,12):
   def pose(o):
    w=o.pose(d,A,frame)
    return o.skin(s.gsettle(o,w,s.gcols(o,w),[],pat='.')[0])
   hits.append(test(pose(b),pose(h)))
  print(key,clip,len(hits),np.count_nonzero(hits,axis=0),flush=True)
  results.extend(hits)
assert len(results)>=49
print('all',len(results),np.count_nonzero(results,axis=0))
print('poses with hair touching the shoulder or jewel',sum(bool(r[:2].any()) for r in results))
