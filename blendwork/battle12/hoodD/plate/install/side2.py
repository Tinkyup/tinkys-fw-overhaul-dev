"""Generalised side.py (OBJ = object to fade, SRC = its name in cur.npz). After speck.py: the weight change (mkplate.py) stays on the back between the shoulder blades only. Plate vertices
fade back to their installed weights from |x| = X0 to X0+FADE (rest x); at the sides the plate already moved with the shoulder
pieces over it, and following the hood there pushed points out through it (Dress 9899 at 999MA_W3_Charge 25).
Weights from credna-plate/cur.npz. Env OUT or saves in place. Idempotent (fw_plate_side)."""
import bpy,numpy as np,os
X0=float(os.environ.get('X0','0.11')); FADE=float(os.environ.get('FADE','0.04'))
O=bpy.data.objects; n=os.environ.get('OBJ','Credna • CD_414a_Dress'); d=O[n] if n in O else O['Credna • Hood revised']; n0=os.environ.get('SRC',n)
if d.get('fw_side'): print('SIDE already'); raise SystemExit
c=np.load('/home/claude/deliver195/native12/credna-plate/cur.npz'); G=list(c[n0+'|G']); W=c[n0+'|W']; P0=c[n0+'|P']
DG={g.name:g for g in d.vertex_groups}; k=0
for v in d.data.vertices:
    t=min(1,max(0,(abs(P0[v.index,0])-X0)/FADE)); a=t*t*(3-2*t)
    if a==0: continue
    own={d.vertex_groups[g.group].name:g.weight for g in v.groups}; old={G[j]:float(W[v.index,j]) for j in np.flatnonzero(W[v.index]>1e-5)}
    if set(own)==set(old) and all(abs(own[q]-old[q])<1e-6 for q in old): continue
    m={q:(1-a)*own.get(q,0)+a*old.get(q,0) for q in set(own)|set(old)}
    top=sorted(m.items(),key=lambda x:-x[1])[:4]; s=sum(x for _,x in top); m={q:x/s for q,x in top if x/s>1e-5}; s=sum(m.values())
    for g in list(v.groups): d.vertex_groups[g.group].remove([v.index])
    for q,x in m.items():
        if q not in DG: DG[q]=d.vertex_groups.new(name=q)
        DG[q].add([v.index],x/s,'REPLACE')
    k+=1
d['fw_side']=X0; print('SIDE faded back',k,'vertices, |x| from %.2f to %.2f'%(X0,X0+FADE))
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'])
else: bpy.ops.wm.save_mainfile()
