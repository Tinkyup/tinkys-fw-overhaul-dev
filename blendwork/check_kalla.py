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
low_flowers=[79,84,230,357,574,783,1063,1331,1127,1633,1629]
cape_cut=len(base[3])+panel_count-636+1420+2452-len(f)
caped=cape_cut in (9012,10174)
if caped:
 labels[0]=-253
 panel_count+=2452+1420-636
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
applique=[1141,1217,1411,1561,1680,1880,2144,2481,3192,3939,4529,5166,6010,
          6020,6273,6473,6654,6753]
for removed,ids in [(10174,[2,43,162,209]+sprigs+applique+low_flowers),
                    (9012,[2,43,162,209]+sprigs+applique),(2504,[209]),(5892,[209]+sprigs)]:
 if len(f)==len(base[3])-removed+panel_count:
  blocks=parts(base[1],base[3])
  keep=~np.isin(blocks,ids)
  personal=base[3][keep]
  assert len(personal)==len(base[3])-removed
  break
start=len(personal)
assert np.allclose(uv[f[:start]],base[2][personal]*[1,.5],atol=.001)
if cape_cut==10174:
 # The silk uses a doubled UV seam. Weld by position to test both rims.
 pool=B.Q(b.d,B.Q(b.d,0xb0)+8)
 shape=B.Q(b.d,B.Q(b.d,40)+40)+96*3
 silk=B.bfres_shapes(b.d)[3][1]
 for lod,(expected,width) in enumerate([(2816,64),(2816,64),(2016,56),(1536,48),(768,32)]):
  mesh=B.Q(b.d,shape+24)+56*lod
  count=B.I(b.d,mesh+44)
  assert count==expected*3
  tri=np.frombuffer(b.d,'<u2',count,pool+B.I(b.d,mesh+32)).astype(int).reshape(-1,3)
  q=silk[B.I(b.d,mesh+48):][:tri.max()+1]
  assert np.isfinite(q).all() and q[:,1].min()>.60
  panels=len(q)-4*(width+1)
  outer,inner=np.split(q[:panels],2)
  assert np.allclose(np.linalg.norm(outer-inner,axis=1),.0018,atol=1e-6)
  v=B.Q(b.d,shape+16)
  assert B.I(b.d,B.Q(b.d,v+56))==48
  raw=np.frombuffer(b.d,'u1',len(q)*48,pool+B.I(b.d,v+72)+48*B.I(b.d,mesh+48)).reshape(-1,48)
  tex=raw[:,40:44].view('<f2').astype(float)
  assert np.all(abs(np.linalg.det(tex[tri[:,1:]]-tex[tri[:,:1]]))>1e-10), ('UV collapse',lod)
  joints=raw[:,np.r_[0:16,36:40]]
  assert np.array_equal(*np.split(joints[:panels],2))
  ends=np.arange(panels).reshape(2,-1,width+1)[:,[0,-1]].transpose(1,0,2).ravel()
  assert np.array_equal(raw[ends,:28],raw[panels:,:28])
  assert np.array_equal(joints[ends],joints[panels:])
  for rim in np.split(raw[panels:,28:36],2):
   assert np.array_equal(*np.split(rim,2)), ('inverted rim frame',lod)
  weld=np.unique(np.rint(q*1e6),axis=0,return_inverse=True)[1].ravel()[tri]
  edges=np.stack((weld,np.roll(weld,-1,axis=1)),axis=-1).reshape(-1,2)
  assert np.all(edges[:,0]!=edges[:,1])
  assert len(np.unique(edges,axis=0))==len(edges)
  assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
  shell=tree(q,tri)
  for i,j in shell.overlap(shell):
   assert set(weld[i]).intersection(weld[j]),('underskirt self contact',lod,i,j)
 spray=f[:start][blocks[keep]==761]
 leaf=tree(p,spray)
 weld=np.unique(np.rint(p*1e5),axis=0,return_inverse=True)[1].ravel()[spray]
 for i,j in leaf.overlap(leaf):
  assert set(weld[i]).intersection(weld[j]),('leaf through leaf',i,j)
 rear_leaves=f[:start][np.isin(blocks[keep],[761,3313,4748,2024,5858,1318,6766])]
 for key in (3313,4748,2024,5858,1318,6766):
  stud=f[:start][blocks[keep]==key]
  assert not leaf.overlap(tree(p,stud)),('inset stud',key)
  assert min(leaf.find_nearest(v)[3] for v in p[np.unique(stud)])<.003,('loose stud',key)
 print('Five closed underskirt meshes and six rear studs checked')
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
assert set(gr)==set(labels[1:] if caped else labels) and (uv[t,1]>.499).all()
assert np.array_equal(b.sh[1][2],f)
groups=[t[gr==i] for i in labels]
if caped:
 sleeve=f[start+len(gr):-1792-2452]
 cape=f[-1792-2452:-1792-596]
 band=f[-1792-596:-1792]
 groups[0]=cape
 assert len(sleeve)==1420
 shirt=df[parts(dp,df)==40]
 shirt=shirt[~np.isin(shirt,np.unique(shirt)[[292,450]]).any(1)]
 assert np.allclose(uv[sleeve[:568]],duv[shirt]*[1,.5]+[0,.5],atol=.001)
 _,cp,cu,ct,_=B.bfres_shapes(don.d)[2]
 cg=parts(cp,ct)
 bell=ct[cg==3]
 idx=parts(np.c_[cu,np.zeros(len(cu))],bell)
 axis=(1.220-cp[:,0]-cp[:,1])*2**-.5
 crop=(axis[bell].min(1)>.280)&(cp[bell,2].min(1)>-.12)
 faces=np.vstack([bell[~np.isin(idx,[1,2])|crop],ct[cg==59]])
 assert len(faces)==834
 assert np.allclose(uv[sleeve[568:-18]],cu[faces]*[1,.5]+[0,.5],atol=.001)
 if cape_cut==10174:
  # The gilt cuff return used to sample one point on all 18 triangles.
  # Check the strip after packing, including the half-float UV rounding.
  shape=B.Q(b.d,B.Q(b.d,40)+40)+96
  for lod in range(5):
   mesh=B.Q(b.d,shape+24)+56*lod
   tri=np.frombuffer(b.d,'<u2',B.I(b.d,mesh+44),pool+B.I(b.d,mesh+32)).astype(int).reshape(-1,3)
   bridge=tri[-1792-2452-18:-1792-2452]+B.I(b.d,mesh+48)
   pixels=uv[bridge].astype(float)*2048
   assert np.all((pixels>=[184,1052])&(pixels<=[267,1060])), ('cuff trim',lod)
   assert np.all(np.linalg.det(pixels[:,1:]-pixels[:,:1])<0), ('cuff UV winding',lod)
 collar=df[parts(dp,df)==253]
 gi=parts(np.c_[duv,np.zeros(len(duv))],collar)
 shell=collar[np.isin(gi,[6238,6449,6456,6473,9346,12185,12800,12852,
                         6455,7295,7357,7461,7601,8458,9720,10705,11275,11395,11426,11684])]
 assert np.allclose(uv[cape[:1825]],duv[shell]*[1,.5]+[0,.5],atol=.001)
 # Check seams in position space across the UV splits and new lining.
 _,weld=np.unique(np.rint(p*100000),axis=0,return_inverse=True)
 shell=weld.ravel()[cape]
 edges=np.stack([shell,np.roll(shell,1,1)],axis=2).reshape(-1,2)
 assert len(np.unique(edges,axis=0))==len(edges)
 assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
 # The original stepped wing has overlapping relief. Check the two
 # new lining closures and the sewn vent independently of that carving.
 surface=tree(p,cape)
 revised={1340,1823,*range(1825,len(cape))}
 for i,j in surface.overlap(surface):
  if i<j and (i in revised or j in revised):
   assert set(shell[i]).intersection(shell[j]), ('lining through shell',i,j)
 # Test both sides of the back seam instead of accepting any near point.
 tips=np.unique(cape)
 tips=tips[(abs(p[tips,0])<1e-6)&(abs(p[tips,1]-1.293)<.001)]
 assert len(tips)==4 and len(np.unique(p[tips],axis=0))==2
 anchor=f[:start][blocks[keep]==3696]
 assert len(anchor)>0
 # The band meets the two necklace beads and catches the centre seam.
 fasteners=[f[:start][blocks[keep]==part] for part in [3089,5110]]
 band_ids=np.unique(band)
 def nearest_mark(xyz):
  dist=np.linalg.norm(p[band_ids]-xyz,axis=1)
  assert dist.min()<1.e-6
  return band_ids[dist.argmin()]
 eyelets=[nearest_mark([x,1.338,-.0932]) for x in [-.0654,.0654]]
 catch=nearest_mark([0,1.2932,-.1261])
 band_faces=weld.ravel()[band]
 edges=np.stack([band_faces,np.roll(band_faces,1,1)],axis=2).reshape(-1,2)
 assert len(np.unique(edges,axis=0))==len(edges)
 assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
 seating=[]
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
checks=['hair/'+('cape' if i==-253 else str(i)) for i in labels]
if refit:
 checks+=['train/fan','train/peplum','body/cape' if caped else 'body/shoulder','body/jewel',
          'dress/peplum','dress/fan','fan/peplum','skin/peplum','skin/fan','rear seam/lining']
 if cape_cut==10174:
  checks+=['train/skin','leaves/skin','leaves/peplum','leaves/cape','leaves/sleeve']
 if mounted:
  target_name='wing' if wing else 'leaf'
  checks+=['pad/arm','pad/dress','pad/'+target_name,'pad/hair','arm gap',target_name+' gap']
  if quill:
   checks+=['quill/'+name for name in ('skin','dress','wing','pin','hair','attachment','arm')]
 if caped:
  checks+=['sleeve/'+name for name in ('skin','dress','cape','hair','fan','train','belt','jewel')]
  checks+=['band/'+j for j in ('skin','dress','cape','hair','arm')]
  checks+=['band/self','seam gap','right bead gap','left bead gap','band to cape gap']
  checks+=['cape/'+name for name in ('fan','train','belt','jewel')]
# Test the actual arrow case and fletching in the animated socket frame.
# The bow class keys this locator independently of the hip.
with_case='Loc_FanMount' in b.NM
if with_case:
 case_path='Character/W/W4_017_Qv/W4_017_Qv.bfres.zst'
 path=next(Path(r)/case_path for r in (s.MOD,s.RR) if (Path(r)/case_path).exists())
 _,qpoints,_,qfaces,_=next(t for t in B.bfres_shapes(s.AB2.load(str(path))) if 'Shadow' not in t[0])
 assert len(qfaces)==1978 and b.par['Loc_C_Quiver']=='Loc_FanMount'
 checks+=['quiver/'+x for x in ('fan','peplum','train','dress','skin','sleeve','cape')]
def test(P,H,pose):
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
  if cape_cut==10174:
   hits.append(len(train.overlap(skin)))
   row_leaves=tree(P[1],rear_leaves)
   hits.extend(len(row_leaves.overlap(target)) for target in
               (skin,belt,tree(P[1],groups[0]),tree(P[1],sleeve)))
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
  if caped:
   arm=tree(P[1],sleeve)
   back=tree(P[1],cape)
   layers=(fan,train,belt,tree(P[1],groups[1]))
   hits.extend(len(arm.overlap(x)) for x in (skin,dress,back,a,*layers))
   trim=tree(P[1],band)
   hits.extend(len(trim.overlap(layer)) for layer in (skin,dress,back,a,arm))
   anchor_tree=tree(P[1],anchor)
   hits.append(sum(i<j and not set(band_faces[i]).intersection(band_faces[j])
                   for i,j in trim.overlap(trim)))
   gaps_now=[max(anchor_tree.find_nearest(q)[3] for q in P[1][tips])]
   gaps_now.extend(tree(P[1],target).find_nearest(P[1][pin])[3]
                   for target,pin in zip(fasteners,eyelets))
   gaps_now.append(back.find_nearest(P[1][catch])[3])
   seating.append(gaps_now)
   hits.extend(int(gap>.003) for gap in gaps_now)
   hits.extend(len(back.overlap(x)) for x in layers)
 if with_case:
  matrix=pose['Loc_C_Quiver']
  case=tree(qpoints@matrix[:3,:3].T+matrix[:3,3],qfaces)
  hits.extend(len(case.overlap(layer)) for layer in (fan,belt,train,dress,skin,arm,back))
 assert len(hits)==len(checks)
 return np.array(hits)
def failures(row):
 return {name:int(count) for name,count in zip(checks,row) if count}
print('components',checks)
rest=test([r[1] for r in b.sh],[r[1] for r in h.sh],b.W0)
print('bind',rest)
if quill:print('quill bind mm',np.array(fit)*1000)
if refit:
 assert not rest.any(), ('rest triangle pairs',failures(rest))
 host=tree(np.vstack([b.sh[0][1],p]),np.vstack([b.sh[0][2],f[:start]+len(b.sh[0][1])]))
 for item in ([pad,groups[1]] if mounted else groups[:2]+([sleeve] if caped else [])):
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
   contacts=test(settle(b,w),settle(h,attached_hair(b,h,w)),w)
   if contacts.any():print(family,clip,frame,failures(contacts))
   hits.append(contacts)
  print(key,clip,len(hits),np.count_nonzero(hits,axis=0),flush=True)
  results.extend(hits)
assert len(results)>=(224 if extended else 108 if stress else 49)
print('all',len(results),np.count_nonzero(results,axis=0))
if caped:print('max mm seam, right bead, left bead, band to cape',np.max(seating,axis=0)*1000)
if quill:print("maximum quill gaps mm at wing and arm",np.max(fit,axis=0)*1000)
if mounted:print('maximum support gaps mm at arm and',target_name,np.max(gaps,axis=0)*1000)
print('poses with hair touching the shoulder or jewel',sum(bool(r[:2].any()) for r in results))
if refit:
 assert not np.any(results), ('poses with contacts',failures(np.count_nonzero(results,axis=0)))
