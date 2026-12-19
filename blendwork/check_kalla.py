"""Blender contact checks for the native Kalla battle look.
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
def bind_hair(body,hair):
    # HR_007 skips the neck and look joints. Rebuild its missing parent
    # chain in the body bind frame, retaining local offsets below the head.
    import struct
    previous=hair.W0
    rest={}
    for n in hair.NM:
        parent=hair.par[n]
        if n in body.W0 and n.startswith('Jnt_'):
            rest[n]=body.W0[n]
        elif parent is None:
            rest[n]=previous[n]
        else:
            rest[n]=rest[parent]@np.linalg.inv(previous[parent])@previous[n]
    start=struct.unpack_from('<Q',hair.d,hair.d.index(b'FSKL')+32)[0]
    inv=np.frombuffer(hair.d,'<f4',hair.ns*12,start).reshape(-1,3,4)
    for i,j in enumerate(hair.mtb[:hair.ns]):
        n=hair.NM[j]
        assert np.allclose(np.linalg.inv(rest[n])[:3],inv[i],atol=1e-5),n
    hair.W0=rest

def attached_hair(body,hair,pose):
    # HR_007 omits Loc_C_Trans and the neck/look chain. Use body joint
    # displacement in bind space, preserving each hair joint's own axes.
    w={}
    for n in hair.NM:
        parent=hair.par[n]
        if n in pose and n.startswith('Jnt_'):
            w[n]=pose[n]@np.linalg.inv(body.W0[n])@hair.W0[n]
        elif parent is None:
            w[n]=hair.W0[n]
        else:
            w[n]=w[parent]@np.linalg.inv(hair.W0[parent])@hair.W0[n]
    for n in ('Jnt_C_Spine2','Jnt_C_Head','Jnt_L_Clavicle'):
        assert np.allclose(w[n]@np.linalg.inv(hair.W0[n]),pose[n]@np.linalg.inv(body.W0[n]))
    return w


bind_hair(b,h)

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
_,dp,duv,df,_=B.bfres_shapes(don.d)[1]
gr=parts(dp,df)
labels=[6499,2742,4862,3,2490,5725,5827,3702,2629,6763]
base=B.bfres_shapes(s.Body('CD_007').d)[1]
personal=base[3]
# Identify the cut by face count, then independently verify every surviving UV.
sprigs=[404,470,575,607,626,690,911,7396,7485,7569,7580,7644,7700,7706,
        7362,1268,2659,4415,5614,6115,6853]
panel_count=int(np.isin(gr,labels).sum())-23+1792
# The fitted right wing replaces the 636-face left pauldron. Identify
# the packed variant by count and independently verify every donor UV.
delta=len(f)-(len(base[3])-5892+panel_count+320-636+453+13)
wing=delta in (0,540)
quill=delta==540
if wing:
 collar=gr==253
 islands=parts(np.c_[duv,np.zeros(len(duv))],df[collar])
 gr[collar]=-1
 gr[np.flatnonzero(collar)[np.isin(islands,[6455,7295,7357,7461,7601,8458,
                          9720,10705,11275,11395,11426,11684])]]=253
 assert (gr==253).sum()==453
 labels[0]=253
 panel_count+=453+13-636+delta
mounted=len(f)==len(base[3])-5892+panel_count+320
if mounted:panel_count+=320
for removed,ids in [(2504,[209]),(5892,[209]+sprigs)]:
 if len(f)==len(base[3])-removed+panel_count:
  personal=base[3][~np.isin(parts(base[1],base[3]),ids)]
  assert len(personal)==len(base[3])-removed
  break
start=len(personal)
assert np.allclose(uv[f[:start]],base[2][personal]*[1,.5],atol=.001)
refit=len(f)-start==panel_count
if refit:
 gr[(gr==3)&(dp[df,1].max(1)>.85)&(dp[df,1].max(1)<.87)]=-1
 fan_uv=duv[df[gr==3]]*[1,.5]+[0,.5]
else:
 labels.extend([1956,40,9975,1362,6911,3812])
if wing:
 wing_uv=duv[df[gr==253]]*[1,.5]+[0,.5]
gr=gr[np.isin(gr,labels)]
if wing:gr=np.r_[gr,np.full(13,253)]
t=f[start:start+len(gr)]
assert set(gr)==set(labels) and (uv[t,1]>.499).all()
assert np.array_equal(b.sh[1][2],f)
groups=[t[gr==i] for i in labels]
if refit:
 assert np.allclose(uv[groups[3]],fan_uv,atol=.001), 'fan triangle order changed'
 labels.append('peplum')
 if mounted:
  pad=f[start+len(gr):-1792]
  if quill:
   pad,clasp=pad[:320],pad[320:]
   qid=np.unique(clasp)
   assert len(qid)==272 and len(clasp)==540
   shell=tree(p,clasp)
   assert not any(not set(clasp[i]).intersection(clasp[j]) for i,j in shell.overlap(shell))
   assert not np.intersect1d(qid,np.unique(pad)).size
   edges=np.stack([clasp,np.roll(clasp,1,1)],axis=2).reshape(-1,2)
   assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
   assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
   assert {b.NM[b.mtb[i]] for i in b.sh[1][3][qid].ravel()}=={'Jnt_R_Arm1Twist'}
   fit=[]
  anchors=np.unique(pad)
  assert len(pad)==320 and len(anchors)==162
  if wing:
   assert np.allclose(uv[groups[0][:-13]],wing_uv,atol=.001)
   _,ids=np.unique(np.round(p*100000),axis=0,return_inverse=True)
   faces=ids.ravel()[groups[0]]
   edges=np.stack([faces,np.roll(faces,1,1)],axis=2).reshape(-1,2)
   assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
   assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
  assert {b.NM[b.mtb[i]] for i in b.sh[1][3][np.unique(groups[0])].ravel()}=={('Jnt_R_' if wing else 'Jnt_L_')+'Arm1Twist'}
  ends=anchors[:160].reshape(10,16)
  gaps=[]
 groups.append(f[-1792:])
 assert len(groups[-1])==1792
 # Two separate sheets at the rear hip. The original thin bright shard
 # was visible from one quarter view even with all external pairs clear.
 seam=groups[3][1739:1740]
 lining=groups[3][3184:3187]
 assert len(lining)==3 and not np.intersect1d(seam,lining).size
checks=['hair/'+str(i) for i in labels]
if refit:
 checks+=['train/fan','train/peplum','body/shoulder','body/jewel',
          'dress/peplum','dress/fan','fan/peplum','skin/peplum','skin/fan','rear seam/lining']
 if mounted:
  target_name='wing' if wing else 'leaf'
  checks+=['pad/arm','pad/dress','pad/'+target_name,'pad/hair','arm gap',target_name+' gap']
  if quill:
   checks+=['quill/'+name for name in ('skin','dress','wing','pin','hair','attachment','arm')]
def test(P,H):
 a=tree(np.vstack(H),np.vstack([shape[2]+sum(len(o) for o in H[:i]) for i,shape in enumerate(h.sh)]))
 hits=[len(a.overlap(tree(P[1],t))) if P[1][t,1].max()>=min(q[:,1].min() for q in H) else 0 for t in groups]
 if refit:
  train=tree(P[3],b.sh[3][2])
  fan,belt=[tree(P[1],groups[j]) for j in (3,-1)]
  hits.extend(len(train.overlap(layer)) for layer in (fan,belt))
  host=tree(np.vstack([P[0],P[1]]),np.vstack([b.sh[0][2],f[:start]+len(P[0])]))
  for item in groups[:2]:
   hits.append(len(host.overlap(tree(P[1],item))))
  skin=tree(P[0],b.sh[0][2])
  dress=tree(P[1],f[:start])
  hits.extend(len(x.overlap(y)) for x,y in [(dress,belt),(dress,fan),(fan,belt),
              (skin,belt),(skin,fan),(tree(P[1],seam),tree(P[1],lining))])
  if mounted:
   support=tree(P[1],pad)
   leaf=tree(P[1],groups[0])
   hits.extend(len(support.overlap(x)) for x in (skin,dress,leaf,a))
   # The full contact rings must stay seated during the animation.
   row=[max(target.find_nearest(v)[3] for v in P[1][ends[ring]]) for target,ring in [(skin,1),(leaf,8)]]
   gaps.append(row)
   hits.extend(int(distance>.003) for distance in row)
   if quill:
    fitting=tree(P[1],clasp)
    hits.extend(len(fitting.overlap(x)) for x in (skin,dress,leaf,support,a))
    # The lip spans three points along the underside of the gold stem.
    # Measure both ends of the foot too. A single near vertex can pivot.
    contact=[max(target.find_nearest(v)[3] for v in P[1][qid[indices]])
             for target,indices in ((leaf,[14,15,16]),(skin,[121,122]))]
    fit.append(contact)
    hits.extend(int(distance>.003) for distance in contact)
 assert len(hits)==len(checks)
 return np.array(hits)
def failures(row):
 return {name:int(count) for name,count in zip(checks,row) if count}
print('components',checks)
rest=test([r[1] for r in b.sh],[r[1] for r in h.sh])
print('bind',rest)
if quill:print('quill bind mm',np.array(fit)*1000)
if refit:
 assert not rest.any(), ('rest triangle pairs',failures(rest))
 host=tree(np.vstack([b.sh[0][1],p]),np.vstack([b.sh[0][2],f[:start]+len(b.sh[0][1])]))
 for item in ([pad,groups[1]] if mounted else groups[:2]):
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
  if not c:
   assert not (stress or extended or clip=='IdleLoop'), ('missing required animation',key,clip)
   continue
  d,A,_=c
  hits=[]
  for frame in range(0,A.frames,3 if extended else 12):
   def settle(o,w):
    return o.skin(s.gsettle(o,w,s.gcols(o,w),[],pat='.')[0])
   w=b.pose(d,A,frame)
   contacts=test(settle(b,w),settle(h,attached_hair(b,h,w)))
   if contacts.any():print(family,clip,frame,failures(contacts))
   hits.append(contacts)
  print(key,clip,len(hits),np.count_nonzero(hits,axis=0),flush=True)
  results.extend(hits)
assert len(results)>=(224 if extended else 108 if stress else 49)
print('all',len(results),np.count_nonzero(results,axis=0))
if quill:print("maximum quill gaps mm at wing and arm",np.max(fit,axis=0)*1000)
if mounted:print('maximum support gaps mm at arm and',target_name,np.max(gaps,axis=0)*1000)
print('poses with hair touching the shoulder or jewel',sum(bool(r[:2].any()) for r in results))
if refit:
 assert not np.any(results), ('poses with contacts',failures(np.count_nonzero(results,axis=0)))
