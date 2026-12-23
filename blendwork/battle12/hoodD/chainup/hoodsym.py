"""Hood made left/right symmetric (owner 2026-12-23 19:48Z "i dont wanna lopsided"). The original CD_006 hood's back is an
exact mirror (pairs within 0.1 mm); the revised hood is not (my fit). Each left hood vertex (x<0) with an exact mirror
partner in the original takes the mirror of its right partner's position and weights (L/R group names swapped), fully
where y >= Y1 (behind), fading to its own (smoothstep) by y <= Y0 (toward the face, where the hair is not symmetric).
SIDE=L mirrors the left onto the right instead. Env ROBE, Y0 (default -0.06), Y1 (0.0), OUT. Idempotent via fw_hood_sym."""
exec(open('/home/claude/deliver195/native12/credna-up/common.py').read())
import json
from scipy.spatial import cKDTree
if N.get('fw_hood_sym'): print('HSYM already',N['fw_hood_sym']); raise SystemExit
Y0=float(os.environ.get('Y0','-0.06')); Y1=float(os.environ.get('Y1','0.0')); SIDE=os.environ.get('SIDE','R')
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float); Pg=Og@C.T; Pr=M0[RN][0].copy()
hv=np.flatnonzero(HOODV&~T); tr=cKDTree(Pg[hv]); d,j=tr.query(Pg[hv]*[-1,1,1]); part=hv[j]; exact=d<1e-4
sg=1 if SIDE=='R' else -1
dst=hv[exact&(Pg[hv,0]*sg<-1e-4)]; srcv=part[exact&(Pg[hv,0]*sg<-1e-4)]
# where the installed hood is lopsided, by region
gap=np.linalg.norm(Pr[dst]-Pr[srcv]*[-1,1,1],axis=1)
for nm,m in (('back y>0.06',Pr[dst,1]>0.06),('side -0.02<y<0.06',(Pr[dst,1]>-0.02)&(Pr[dst,1]<=0.06)),('front y<-0.02',Pr[dst,1]<=-0.02)):
    print('HSYM installed mirror gap %s: %d verts, median %.1f p95 %.1f max %.1f mm'%((nm,m.sum())+tuple(1000*np.percentile(gap[m],[50,95,100]))) if m.sum() else nm)
gor=np.linalg.norm(Pg[dst]-Pg[srcv]*[-1,1,1],axis=1).max(); print('HSYM original mirror gap of these pairs max %.2f mm'%(gor*1000))
# lower corners: lowest back hood point near the shells, each side
for s in (1,-1):
    m=(HOODV&~T)&(Pr[:,1]>0.05)&(Pr[:,0]*s>0.10)&(Pr[:,0]*s<0.22); i=np.flatnonzero(m)[np.argmin(Pr[m][:,2])]; print('HSYM installed lower corner',('R' if s>0 else 'L'),np.round(Pr[i],4))
y=Pr[dst,1]; w=np.clip((y-Y0)/(Y1-Y0),0,1); w=w*w*(3-2*w)
sw=lambda k:k.replace('_R_','_X_').replace('_L_','_R_').replace('_X_','_L_')
me=N.data; names={g.index:g.name for g in N.vertex_groups}
Wsrc=[{sw(names[g.group]):g.weight for g in me.vertices[int(s_)].groups if g.weight>0} for s_ in srcv]
moved=0
for i,s_,ww,Ws in zip(dst,srcv,w,Wsrc):
    if ww<=0: continue
    i=int(i); p=(1-ww)*Pr[i]+ww*(Pr[s_]*[-1,1,1]); Wo={names[g.group]:g.weight for g in me.vertices[i].groups if g.weight>0}
    Wn={k:(1-ww)*Wo.get(k,0)+ww*Ws.get(k,0) for k in set(Wo)|set(Ws)}; Wn=dict(sorted(Wn.items(),key=lambda kv:-kv[1])[:4]); sm=sum(Wn.values()); Wn={k:v/sm for k,v in Wn.items() if v/sm>1e-5}
    if np.linalg.norm(p-Pr[i])>1e-6 or set(Wn)!=set(Wo) or any(abs(Wn[k]-Wo[k])>1e-5 for k in Wn): moved+=1
    me.vertices[i].co=p
    for g in list(me.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for k,v in Wn.items(): (N.vertex_groups.get(k) or N.vertex_groups.new(name=k)).add([i],v,'REPLACE')
me.update(); Pn=np.array([v.co[:] for v in me.vertices])@np.array(N.matrix_world.to_3x3()).T+np.array(N.matrix_world.translation)
g2=np.linalg.norm(Pn[dst]-Pn[srcv]*[-1,1,1],axis=1)
print('HSYM changed %d of %d mirrored hood vertices (%d with partners), moved max %.1f mm; back mirror gap now max %.2f mm'%(moved,len(dst),exact.sum(),1000*np.linalg.norm(Pn-Pr,axis=1).max(),1000*g2[Pn[dst,1]>=Y1].max()))
for s in (1,-1):
    m=(HOODV&~T)&(Pn[:,1]>0.05)&(Pn[:,0]*s>0.10)&(Pn[:,0]*s<0.22); i=np.flatnonzero(m)[np.argmin(Pn[m][:,2])]; print('HSYM new lower corner',('R' if s>0 else 'L'),np.round(Pn[i],4))
N['fw_hood_sym']=json.dumps(dict(SIDE=SIDE,Y0=Y0,Y1=Y1))
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'],relative_remap=False)
else: bpy.ops.wm.save_mainfile()
