"""Back plate / body under the hood follow the hood (owner 2026-12-23 15:19Z "there is slight clipping of the back
plate into the hood"). The hood's back is weighted to Jnt_C_Spine2 alone; the 414a outfit's white back plate and the
skin under it also carry the clavicles and Arm1Twist, so in arm swings they slide out through the hood rim.
Every 414a Dress / Body vertex on the back (y > 0.03, z > 1.15) whose nearest hood-cloth point (chain excluded) is
within GAP at rest, on the inner side, takes a blend of its own weights and the hood's interpolated weights at that
point: a = smoothstep(dist / RAMP), dist = rest distance to the nearest vertex of the same object that is not covered
(so nothing changes where the piece comes out from under the hood). At most 4 weights, renormalised. Positions,
UVs and everything else stay. Reads the opened blend (p16j), writes OUTB.blend and plate_w.json (the new weights)."""
import bpy,os,numpy as np,json,collections
os.environ.setdefault('CLIP','414MA_W3_IdleLoop'); os.environ['BACK']='9,1.15,9'
GAP=float(os.environ.get('GAP','0.03')); RAMP=float(os.environ.get('RAMP','0.03')); OBJS=os.environ.get('OBJS','Dress,Body').split(',')
src=open('/home/claude/deliver195/native12/credna-snug/plate_sink.py',encoding='utf-8').read().split("clip=os.environ['CLIP']")[0]
exec(src)
from scipy.spatial import cKDTree
def wv(o,i): return {o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[i].groups if g.weight>0}
res={}
for short in OBJS:
    nm='Credna • CD_414a_'+short; o=O[nm]; P=ev(o)
    an={a[1]:a for a in ANC if a[0]==nm and a[5]<=GAP}
    cov=np.zeros(len(P),bool); cov[list(an)]=True
    if cov.all() or not cov.any(): continue
    dist,_=cKDTree(P[~cov]).query(P[cov]); ids=np.flatnonzero(cov)
    out={}
    for i,dd in zip(ids,dist):
        _,_,ti,bc,_,_=an[int(i)]; t=min(dd/RAMP,1.0); a=t*t*(3-2*t)
        if a<=0: continue
        hw=collections.Counter()
        for b,vi in zip(bc,HT[ti]):
            for k,v in wv(N,vi).items(): hw[k]+=b*v
        own=wv(o,int(i)); mix=collections.Counter()
        for k,v in own.items(): mix[k]+=(1-a)*v
        for k,v in hw.items(): mix[k]+=a*v
        top=dict(sorted(mix.items(),key=lambda x:-x[1])[:4]); s=sum(top.values()); top={k:round(v/s,6) for k,v in top.items() if v/s>1e-4}
        out[int(i)]=top
        for g in list(o.data.vertices[int(i)].groups): o.vertex_groups[g.group].remove([int(i)])
        for k,v in top.items(): (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([int(i)],v,'REPLACE')
    res[short]=out; print('PLATEW',short,'covered',int(cov.sum()),'reweighted',len(out),'full',sum(1 for i,dd in zip(ids,dist) if dd>=RAMP))
json.dump(res,open('/home/claude/deliver195/native12/credna-snug/plate_w.json','w'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/deliver195/native12/credna-snug/'+os.environ.get('OUTB','p17')+'.blend',relative_remap=False); print('PLATEW saved')
