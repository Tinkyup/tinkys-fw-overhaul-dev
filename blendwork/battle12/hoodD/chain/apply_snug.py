"""Install the snug shells (owner card 2026-12-23 11:43Z "Install the snug shells": p16.blend from snug/chain5.py,
each upper shell seated 2 to 9 mm on the pauldron cloth with the cloth's weights, links blended to Jnt_C_Spine2) on
Credna.blend's 'Credna • Original • CD_006_Dress' (the installed x06 robe, hood D with the bent chain).
Inputs: deliver195/native12/credna-chain/{p7,p9}.npz and deliver195/native12/credna-snug/p16.npz (dump.py of
'Credna • Hood revised' in p7 = hood D, p9 = bent chain, p16 = snug shells). Asserts: Credna.blend's robe is the
installed bent chain (p9 with its UV splits rejoined, as apply_chain.py left it); p16 differs from p9 only on chain
vertices (positions and weights); the faces are the same. Then it sets the p16 positions and weights of the moved
or reweighted vertices, rejoins points that coincide in the installed robe (UV splits) at their mean, keeps at most
4 weights and saves in place (the caller backs it up first). UVs, materials and fw_vertex stay. Idempotent."""
import bpy,numpy as np,json
B='/home/claude/deliver195/native12/credna-chain/'
H='Credna • Hood revised|'
X=bpy.data.objects['Credna • Original • CD_006_Dress']
p7=np.load(B+'p7.npz'); p9=np.load(B+'p9.npz'); p16=np.load('/home/claude/deliver195/native12/credna-snug/p16.npz')
P7=p7[H+'co'];P9=p9[H+'co'];W9=json.loads(str(p9[H+'w']));P16=p16[H+'co'];W16=json.loads(str(p16[H+'w']))
F=[list(p.vertices) for p in X.data.polygons]
assert F==json.loads(str(p7[H+'f']))==json.loads(str(p9[H+'f']))==json.loads(str(p16[H+'f'])),'faces differ'
cur=np.array([v.co for v in X.data.vertices])
curw=[{X.vertex_groups[g.group].name:round(g.weight,6) for g in v.groups if g.weight>0} for v in X.data.vertices]
pos={}
for i,c in enumerate(P7): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
def rejoin(P,Wv,lim):
    Q=P.copy();s=0
    for grp in pos.values():
        if len(grp)>1:
            s=max(s,np.abs(P[grp]-P[grp].mean(0)).max());Q[grp]=P[grp].mean(0)
            assert all(Wv[i]==Wv[grp[0]] for i in grp)
    assert s<lim,s
    return Q,s
C9,_=rejoin(P9,W9,7e-4);C,spread=rejoin(P16,W16,2.5e-3);W=[{k:v for k,v in w.items() if v>0} for w in W16]
chain=np.linalg.norm(P9-P7,axis=1)>1e-6
moved=(np.linalg.norm(C-C9,axis=1)>1e-6)|np.array([W16[i]!=W9[i] for i in range(len(W9))])
assert not (moved&~chain).any(),'snug set changes a vertex off the chain'
print('CHAIN snug: %d vertices change, UV-split spread in p16 at most %.2f mm'%(moved.sum(),spread*1000))
assert all(len(w)<=4 for w in W)
if np.abs(cur-C).max()<1e-6 and curw==[{k:round(v,6) for k,v in w.items()} for w in W]:
    print('CHAIN already installed');raise SystemExit
assert np.abs(cur-C9).max()<1e-6 and curw==W9,'Credna.blend robe is not the installed bent chain'
rig=[o for o in bpy.data.collections['Battle'].objects if o.type=='ARMATURE'][0];bones=set(rig.data.bones.keys())
n=0
for i in np.flatnonzero(moved):
    i=int(i);assert W[i] and all(k in bones for k in W[i])
    X.data.vertices[i].co=C[i]
    for g in list(X.data.vertices[i].groups):X.vertex_groups[g.group].remove([i])
    for k,v in W[i].items():(X.vertex_groups.get(k) or X.vertex_groups.new(name=k)).add([i],v,'REPLACE')
    n+=1
X['fw_chain']='snug'
X.data.update()
after=np.array([v.co for v in X.data.vertices])
print('CHAIN set %d vertices, max move %.4f m, others unchanged: %s'%(n,np.linalg.norm(after-cur,axis=1).max(),bool(np.abs(after[~moved]-cur[~moved]).max()<1e-7)))
bpy.ops.wm.save_mainfile();print('CHAIN saved')
