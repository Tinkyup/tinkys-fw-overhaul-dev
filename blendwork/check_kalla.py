"""Blender static hair contact report for the native Kalla battle look.
Pass -- <path to CD_x07.bfres.zst> for a separate fit study.
Pass -- --stress for generic bow attacks instead of the four idle sets.
Pass -- --extended for a denser sweep of the 418FA bow idle transitions.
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
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stress='--stress' in args
if stress:args.remove('--stress')
extended='--extended' in args
if extended:args.remove('--extended')
assert not (stress and extended) and len(args)<=1
candidate=args[0] if args else stage/'Mods/romfs/Character/CD/x07/CD_x07.bfres.zst'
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
labels=[6499,2742,4862,3,2490,5725,5827,3702,2629,6763]
base=B.bfres_shapes(s.Body('CD_007').d)[1]
personal=base[3]
if len(f)==len(personal)-2504+np.isin(gr,labels).sum()-23+1792:
 personal=personal[parts(base[1],personal)!=209]
 assert len(personal)==len(base[3])-2504
start=len(personal)
assert np.allclose(uv[f[:start]],base[2][personal]*[1,.5],atol=.001)
refit=len(f)-start==np.isin(gr,labels).sum()-23+1792
if refit:
 gr[(gr==3)&(dp[df,1].max(1)>.85)&(dp[df,1].max(1)<.87)]=-1
else:
 labels.extend([1956,40,9975,1362,6911,3812])
gr=gr[np.isin(gr,labels)]
t=f[start:start+len(gr)]
assert set(gr)==set(labels) and (uv[t,1]>.499).all()
assert np.array_equal(b.sh[1][2],f)
groups=[t[gr==i] for i in labels]
if refit:
 labels.append('peplum')
 groups.append(f[start+len(gr):])
 for name,layer in [('skin',0),('train',3),('dress',1)]:
  _,q,faces,*_=b.sh[layer]
  surface=tree(q,faces[:start] if layer==1 else faces)
  count=[len(surface.overlap(tree(p,groups[i]))) for i in (3,-1)]
  print(name,'vs fan / peplum at rest',count)
  if layer!=1:assert not any(count)
  assert count[0]==0
def test(P,H):
 a=tree(np.vstack(H),np.vstack([shape[2]+sum(len(o) for o in H[:i]) for i,shape in enumerate(h.sh)]))
 hits=[len(a.overlap(tree(P[1],t))) if P[1][t,1].max()>=min(q[:,1].min() for q in H) else 0 for t in groups]
 if refit:
  train=tree(P[3],b.sh[3][2])
  hits.extend(len(train.overlap(tree(P[1],groups[j]))) for j in (3,-1))
  host=tree(np.vstack([P[0],P[1]]),np.vstack([b.sh[0][2],f[:start]+len(P[0])]))
  for item in groups[:2]:
   hits.append(len(host.overlap(tree(P[1],item))))
 return np.array(hits)
print('components',labels+(['train/fan','train/peplum','body/shoulder','body/jewel'] if refit else []))
rest=test([r[1] for r in b.sh],[r[1] for r in h.sh])
print('bind',rest)
if refit:
 assert not rest.any()
 host=tree(np.vstack([b.sh[0][1],p]),np.vstack([b.sh[0][2],f[:start]+len(b.sh[0][1])]))
 for item in groups[:2]:
  gap=min(host.find_nearest(x)[3] for x in p[np.unique(item)])
  print('fastener minimum gap in mm',gap*1000)
  assert gap<=.003
results=[]
families=['998FA','999FA'] if stress else ['418FA','312FA','318FA','338FA']
clips=['AttackS1','AttackS2','AttackSC'] if stress else ['IdleLoop','Attack1','Attack2','AttackC']
if extended:
 families=['418FA']
 clips=['IdleLoop','IdleStart','IdleDLoop','IdleDStart']
for family in families:
 key=(family,'W4')
 for clip in clips:
  c=s.clipf([key[0]],key[1],clip)
  if not c:continue
  d,A,_=c
  hits=[]
  for frame in range(0,A.frames,3 if extended else 12):
   def pose(o):
    w=o.pose(d,A,frame)
    return o.skin(s.gsettle(o,w,s.gcols(o,w),[],pat='.')[0])
   hits.append(test(pose(b),pose(h)))
  print(key,clip,len(hits),np.count_nonzero(hits,axis=0),flush=True)
  results.extend(hits)
assert len(results)>=(224 if extended else 108 if stress else 49)
print('all',len(results),np.count_nonzero(results,axis=0))
print('poses with hair touching the shoulder or jewel',sum(bool(r[:2].any()) for r in results))
if refit:
 assert not np.any(results), 'braid, train or ornament intersects its clearance surface'
