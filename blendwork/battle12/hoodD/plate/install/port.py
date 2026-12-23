"""Port the back-plate fix (study blend credna-snug/p21.blend) into Credna.blend: the hood's back weights follow the outfit under
it (220 robe vertices), the white back plate under the hood follows the hood (Dress weights) and its top is tucked under the hood
(214 Dress vertices moved, up to 10.4 mm). Asserts Credna.blend is the installed state (= p16j) first; idempotent."""
import bpy,numpy as np,sys
D='/home/claude/deliver195/native12/credna-plate/'
a,b=np.load(D+'p16j.npz'),np.load(D+'p21.npz')
PAIRS={'Credna • Original • CD_006_Dress':'Credna • Hood revised','Credna • CD_414a_Dress':'Credna • CD_414a_Dress'}
def state(o):
    P=np.array([v.co[:] for v in o.data.vertices]); G=[g.name for g in o.vertex_groups]; W={}
    for v in o.data.vertices:
        for g in v.groups:
            if g.weight>1e-5: W[(v.index,G[g.group])]=g.weight
    return P,W
def ref(z,m):
    P=z[m+'|P']; G=list(z[m+'|G']); M=z[m+'|W']; ii,jj=np.nonzero(M>1e-5)  # weights under 1e-5 (four of 1.8e-7 to 1.5e-6 at verts 2108, 2110 in p16j) are dropped
    return P,{(int(i),G[j]):float(M[i,j]) for i,j in zip(ii,jj)}
def same(s,r):
    return np.abs(s[0]-r[0]).max()<1e-6 and set(s[1])==set(r[1]) and all(abs(s[1][k]-r[1][k])<1e-6 for k in r[1])
done=0
for n,m in PAIRS.items():
    o=bpy.data.objects[n]; assert o.data.shape_keys is None,n
    s=state(o); r0,r1=ref(a,m),ref(b,m)
    if same(s,r1): print('PORT already',n); continue
    if not same(s,r0):
        X=set(s[1])^set(r0[1]); print('DIFF',np.abs(s[0]-r0[0]).max(),len(X),list(X)[:4],[(k,s[1].get(k),r0[1].get(k)) for k in list(X)[:4]],max([abs(s[1][k]-r0[1][k]) for k in set(s[1])&set(r0[1])]))
    assert same(s,r0),('not the installed state',n)
    P,W=r1; moved=np.flatnonzero(np.abs(P-s[0]).max(1)>0)
    for i in moved: o.data.vertices[i].co=P[i]
    verts={i for i,_ in set(W)^set(s[1])}|{i for k,i in [(k,k[0]) for k in W if k in s[1] and abs(W[k]-s[1][k])>0]}
    for g in {g for _,g in W}:
        if g not in o.vertex_groups: o.vertex_groups.new(name=g)
    VG={g.name:g for g in o.vertex_groups}
    for i in sorted(verts):
        for g in VG.values(): g.remove([i])
        for (j,gn),w in W.items():
            if j==i: VG[gn].add([i],w,'REPLACE')
    o.data.update(); assert same(state(o),r1),n
    print('PORT',n,'moved',len(moved),'reweighted',len(verts)); done+=1
if done: bpy.ops.wm.save_mainfile(); print('PORT saved')
