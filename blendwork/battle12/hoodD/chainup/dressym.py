"""Outfit plate under the hood made symmetric to match the mirrored hood (hoodsym.py). The plate fix (credna-plate: mkplate,
mktuck, speck, side2) changed Dress vertices under the hood per side, to follow that side's hood. With the hood's left now the
mirror of its right, each left Dress vertex (x<0) whose position or weights the plate fix changed, or whose right partner's
it changed, takes the mirror of its right partner's current position and weights (L/R names swapped). Partners: exact
mirrors (<0.1 mm) in the Dress before the plate fix (BEFORE npz from credna-plate/dump.py of credna-plate/before/Credna.blend).
Idempotent via fw_dress_sym."""
import bpy,numpy as np,os,json
from scipy.spatial import cKDTree
O=bpy.data.objects; D=O['Credna • CD_414a_Dress']
if D.get('fw_dress_sym'): print('DSYM already'); raise SystemExit
Z=np.load(os.environ['BEFORE']); nm='Credna • CD_414a_Dress'; Pb=Z[nm+'|P']; Gb=list(Z[nm+'|G']); Wb=Z[nm+'|W']
me=D.data; Pc=np.array([v.co[:] for v in me.vertices]); names=[g.name for g in D.vertex_groups]
def W(i): return {names[g.group]:g.weight for g in me.vertices[i].groups if g.weight>0}
def Wbef(i): return {Gb[k]:float(Wb[i,k]) for k in np.flatnonzero(Wb[i]>0)}
assert len(Pb)==len(Pc)
def changed(i):
    a,b=W(i),Wbef(i); return np.linalg.norm(Pc[i]-Pb[i])>1e-6 or set(a)!=set(b) or any(abs(a[k]-b[k])>1e-5 for k in a)
L=np.flatnonzero(Pb[:,0]<-1e-4); d,j=cKDTree(Pb).query(Pb[L]*[-1,1,1]); ok=d<1e-4; L=L[ok]; R=j[ok]
print('DSYM left vertices with exact partners %d of %d'%(ok.sum(),len(ok)))
sw=lambda k:k.replace('_R_','_X_').replace('_L_','_R_').replace('_X_','_L_')
n=0; gap=[]
for i,r in zip(L,R):
    i=int(i); r=int(r)
    if not (changed(i) or changed(r)): continue
    p=Pc[r]*[-1,1,1]; gap.append(np.linalg.norm(p-Pc[i])); Wn={sw(k):v for k,v in W(r).items()}
    me.vertices[i].co=p
    for g in list(me.vertices[i].groups): D.vertex_groups[g.group].remove([i])
    for k,v in Wn.items(): (D.vertex_groups.get(k) or D.vertex_groups.new(name=k)).add([i],v,'REPLACE')
    n+=1
me.update(); print('DSYM left vertices set to their right partner: %d, moved max %.1f mm'%(n,1000*max(gap) if gap else 0))
for v in (10816,11226,11225,11231,11233): print('DSYM vertex',v,'before-fix',np.round(Pb[v],4),'now',np.round(np.array(me.vertices[v].co[:]),4))
D['fw_dress_sym']=json.dumps(dict(n=n))
bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'],relative_remap=False)
