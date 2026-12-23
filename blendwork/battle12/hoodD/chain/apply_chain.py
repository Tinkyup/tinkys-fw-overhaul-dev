"""Install the bent back chain (owner card 2026-12-23 05:53Z, "Bent version": p9.blend from chain2.py) on
Credna.blend's 'Credna • Original • CD_006_Dress' (the installed x06 robe, hood D).
Inputs: deliver195/native12/credna-chain/{p7,p9}.npz (dump.py of 'Credna • Hood revised' in p7.blend = installed
hood D, p9.blend = bent chain). Asserts: Credna.blend's robe equals p7 exactly (positions, weights, faces);
p9 differs from p7 only on the chain vertices (positions and weights, nothing else); the faces are the same.
Then it sets the p9 positions and weights of those vertices, rejoins points that coincide in the installed robe
(UV splits, spread at most 0.7 mm in p9) at their mean as apply_hood.py does, keeps at most 4 weights, saves in
place (the caller backs it up first). UVs, materials and fw_vertex stay. Idempotent: a robe already equal to the
result is left as it is."""
import bpy,numpy as np,json
B='/home/claude/deliver195/native12/credna-chain/'
H='Credna • Hood revised|'
X=bpy.data.objects['Credna • Original • CD_006_Dress']
p7=np.load(B+'p7.npz'); p9=np.load(B+'p9.npz')
P7=p7[H+'co'];W7=json.loads(str(p7[H+'w']));P9=p9[H+'co'];W9=json.loads(str(p9[H+'w']))
F=[list(p.vertices) for p in X.data.polygons]
assert F==json.loads(str(p7[H+'f']))==json.loads(str(p9[H+'f'])),'faces differ'
cur=np.array([v.co for v in X.data.vertices])
curw=[{X.vertex_groups[g.group].name:round(g.weight,6) for g in v.groups if g.weight>0} for v in X.data.vertices]
pos={}
for i,c in enumerate(P7): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
C=P9.copy();W=[dict(w) for w in W9]
for grp in pos.values():
    if len(grp)>1:
        assert np.abs(P9[grp]-P9[grp].mean(0)).max()<7e-4
        C[grp]=C[grp].mean(0)
        assert all(W9[i]==W9[grp[0]] for i in grp)
moved=np.linalg.norm(P9-P7,axis=1)>1e-6
assert all((W9[i]!=W7[i])<=moved[i] for i in range(len(W7))),'weights changed off the chain'
assert all(len(w)<=4 for w in W)
if np.abs(cur-C).max()<1e-6 and curw==[{k:round(v,6) for k,v in w.items()} for w in W]:
    print('CHAIN already installed');raise SystemExit
assert np.abs(cur-P7).max()<1e-6 and curw==W7,'Credna.blend robe is not the installed hood D'
rig=[o for o in bpy.data.collections['Battle'].objects if o.type=='ARMATURE'][0];bones=set(rig.data.bones.keys())
n=0
for i in np.flatnonzero(moved):
    i=int(i);assert W[i] and all(k in bones for k in W[i])
    X.data.vertices[i].co=C[i]
    for g in list(X.data.vertices[i].groups):X.vertex_groups[g.group].remove([i])
    for k,v in W[i].items():(X.vertex_groups.get(k) or X.vertex_groups.new(name=k)).add([i],v,'REPLACE')
    n+=1
X['fw_chain']='bent'
X.data.update()
after=np.array([v.co for v in X.data.vertices])
print('CHAIN set %d vertices, max move %.4f m, others unchanged: %s'%(n,np.linalg.norm(after-cur,axis=1).max(),bool(np.abs(after[~moved]-cur[~moved]).max()<1e-7)))
bpy.ops.wm.save_mainfile();print('CHAIN saved')
