"""Apply hood D onto Credna.blend's 'Credna • Original • CD_006_Dress' (the installed x06 robe).
Run 1 (DUMP=1, on p6_h.blend): writes hoodD.json (positions, weights of 'Credna • Hood revised', the x06 positions
and faces there). Run 2 (on Credna.blend): asserts same x06 positions and faces, sets positions and weights,
checks every weight names a rig bone, saves in place (the caller backs it up first). UVs, materials, fw_vertex stay."""
import bpy, numpy as np, json, os
J='/home/claude/deliver195/native12/credna-hood/blender/hoodD.json'
X=bpy.data.objects['Credna • Original • CD_006_Dress']
if os.environ.get('DUMP'):
    S=bpy.data.objects['Credna • Hood revised']
    json.dump(dict(co=[list(v.co) for v in S.data.vertices],x06=[list(v.co) for v in X.data.vertices],
                   faces=[list(p.vertices) for p in S.data.polygons],
                   w=[{S.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0} for v in S.data.vertices]),open(J,'w'))
    print('APPLY dumped'); raise SystemExit
d=json.load(open(J)); T=X
P0=np.array([v.co for v in T.data.vertices])
assert len(d['co'])==len(T.data.vertices)==2350 and np.abs(P0-np.array(d['x06'])).max()<1e-6,'x06 differs'
assert d['faces']==[list(p.vertices) for p in T.data.polygons],'faces differ'
rig=[o for o in bpy.data.collections['Battle'].objects if o.type=='ARMATURE'][0]; bones=set(rig.data.bones.keys())
# prepare.check_hood rules: at most 4 weights, one weight set per position (UV splits), and the hood corners
# seated against the chain and stole (its anchor source ids) on Jnt_C_Spine2 alone.
ANCH={450,451,504,505,3342,3345,3353,3354,3356,3430,3431,3432,3433,3436,5758,5759,5760,5761,5762,5767,5770,5772,5774,5775,5779,5920,5921,5922,5923,5924,5929,5932,5934,5936,5937,5941}
src=[a.value for a in T.data.attributes['fw_vertex'].data]
def top4(w):
    w=dict(sorted(w.items(),key=lambda x:-x[1])[:4]); s=sum(w.values()); return {k:round(v/s,6) for k,v in w.items()}
W=[top4(w) for w in d['w']]
# Vertices that coincide in x06 (UV splits) are one point: give them their mean hood D position and one weight set.
TOP={545,546,586,587,3441,3442,3445,3447,3516,3517,3520,3522}
C=np.array(d['co']); pos={}
for i,c in enumerate(d['x06']): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
na=0; split=0
for grp in pos.values():
    if len(grp)>1 and np.abs(C[grp]-C[grp].mean(0)).max()>1e-6: split+=1
    C[grp]=C[grp].mean(0)
    if any(src[i] in ANCH or src[i] in TOP for i in grp):
        for i in grp: W[i]={'Jnt_C_Spine2':1.0}
        na+=len(grp)
    else:
        for i in grp: W[i]=W[grp[0]]
d['co']=C.tolist()
print('APPLY rejoined split points',split,'; anchor and stole-top verts on Spine2',na)
d['w']=W
print('APPLY anchor verts on Spine2',na)
used=set()
for i,(c,w) in enumerate(zip(d['co'],d['w'])):
    assert w and all(n in bones for n in w),(i,w)
    used|=set(w); T.data.vertices[i].co=c
    for g in list(T.data.vertices[i].groups): T.vertex_groups[g.group].remove([i])
    for n,x in w.items(): (T.vertex_groups.get(n) or T.vertex_groups.new(name=n)).add([i],x,'REPLACE')
T['fw_hood']='D'
T.data.update()
P1=np.array([v.co for v in T.data.vertices])
print('APPLY moved verts',int((np.linalg.norm(P1-P0,axis=1)>1e-6).sum()),'max %.4f'%np.linalg.norm(P1-P0,axis=1).max(),'bones used',sorted(used))
bpy.ops.wm.save_mainfile()
print('APPLY saved')
