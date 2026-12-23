"""Credna chain, step 5 (owner 2026-12-23 07:26Z "They don't fit snug on the [pauldron]"): from the installed bent
set (p9), each upper shell (117+111 right, 118+112 left) is seated on the cloth straight under it (the hood over the
pauldron, or the outfit where the hood does not reach): moved and turned along the face normal and gently bent with a
quadratic field (rim outline and relief kept) so the back face is GAPLO..GAPHI m off the cloth, at least MIN for
every vertex. If the hood edge lies over the seated shell (hood cloth in front of a shell vertex), the shell slides
along the cloth, down, in 2 mm steps until clear. The left shell is the exact mirror of the right one.
Weights: each shell takes one weight set, the cloth's interpolated weights at the point under its centre (joints of
the robe palette only, at most 4). Its small lower shells and tassels take the same set and the shell's rigid motion.
String vertices blend from the shell set to Jnt_C_Spine2 by their distance from the shell (smooth, 0 at BLEND m),
so touching links carry nearly equal weights; the same falloff carries the shell's rigid motion to them.
Reads p9.blend, writes p13.blend, chain5.json."""
import bpy,numpy as np,json,os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.optimize import minimize
H='/home/claude/deliver195/native12/credna-hood/blender/'
GAPLO,GAPHI,MIN=0.002,0.005,float(os.environ.get('MIN','0.002')); TARGET=float(os.environ.get('TARGET','0.0035'))
BLEND=float(os.environ.get('BLEND','0.08')); BENDMAX=float(os.environ.get('BENDMAX','0.004')); TBLEND=float(os.environ.get('TBLEND','0.12')); OUT=os.environ.get('OUTB','p13')
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O['Credna • Hood revised']
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update(); deps=bpy.context.evaluated_depsgraph_get()
NAMES=('Credna • Hood revised','Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')
ap=[];at=[];own=[];tv=[]
for j,nm in enumerate(NAMES):
    e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles(); o=len(ap)
    ap+=[e.matrix_world@v.co for v in me.vertices]; t=[tuple(x.vertices) for x in me.loop_triangles]
    if j==0: t=[x for x in t if not T[x[0]]]
    at+=[tuple(o+i for i in x) for x in t]; own+=[j]*len(t); tv+=t; e.to_mesh_clear()
bvh=BVHTree.FromPolygons(ap,at); OWN=np.array(own); APN=np.array([p[:] for p in ap])
HOODT=[i for i in range(len(at)) if OWN[i]==0]; hb=BVHTree.FromPolygons(ap,[at[i] for i in HOODT])
palette=[g.name for g in N.vertex_groups]
def wts(obj,vi):
    o=O[obj]; return {o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[vi].groups if g.weight>0}
def surf_w(p,n):
    r=bvh.ray_cast(Vector(p),Vector(-n),0.3)
    if r[0] is None: r=bvh.find_nearest(Vector(p))
    ti=r[2]; obj=NAMES[OWN[ti]]; tri=tv[ti]; A=APN[list(at[ti])]
    # barycentric
    v0,v1=A[1]-A[0],A[2]-A[0]; v2=np.array(r[0][:])-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1; d20,d21=v2@v0,v2@v1
    den=d00*d11-d01*d01; b1=(d11*d20-d01*d21)/den; b2=(d00*d21-d01*d20)/den; bc=[1-b1-b2,b1,b2]
    W={}
    for b,vi in zip(bc,tri):
        for k,v in wts(obj,vi).items(): W[k]=W.get(k,0)+b*v
    W={k:v for k,v in W.items() if k in palette and v>1e-4}; W=dict(sorted(W.items(),key=lambda kv:-kv[1])[:4]); s=sum(W.values())
    return {k:v/s for k,v in W.items()},obj.split('•')[-1].strip(),float(r[3])
PN=np.array([v.co for v in N.data.vertices]); idx=np.flatnonzero(T); lab=L[T]; S0=PN[T].copy(); S=S0.copy()
rep={}
from scipy.spatial.transform import Rotation as Ro
LAM=float(os.environ.get('LAM','30'))
def gaps(P,n):
    return np.array([(lambda r:r[3] if r[0] is not None else np.nan)(bvh.ray_cast(Vector(p),Vector(-n),0.15)) for p in P])
pbS=rig.pose.bones['Jnt_C_Spine2']; RbS=np.array(rig.matrix_world.to_3x3())@np.array(pbS.matrix.to_3x3())@np.linalg.inv(np.array(pbS.bone.matrix_local.to_3x3()))
VIEWS=[Vector(RbS@np.array([np.sin(a)*np.cos(np.radians(el)),np.cos(a)*np.cos(np.radians(el)),np.sin(np.radians(el))])) for a in np.radians([0,40,-40,20,-20]) for el in (15,30,0)]
def hood_behind_or_over(P,n):
    # hood cloth between a shell vertex and a viewer behind (as chainsink's shellhood, plus more angles), both sides
    k=0
    for Pm in (P,P*[-1,1,1]):
        for p in Pm:
            for dv in VIEWS:
                if hb.ray_cast(Vector(p)+dv*0.001,dv,0.5)[0] is not None: k+=1; break
    return k
def seat(grp):
    disc,pin=grp; m=np.isin(lab,grp); md=lab==disc; mp=lab==pin
    D=S0[md]; c=D.mean(0); U,s_,Vt=np.linalg.svd(D-c); n=Vt[2]; n=n if n[1]>0 else -n; e1=Vt[0]; e2=np.cross(n,e1)
    w0=(D-c)@n; backv=w0<0
    down=np.array([0,0,-1.]); down=down-n*(down@n); down/=np.linalg.norm(down); outw=np.cross(n,down); outw*=np.sign(outw[0]*c[0])
    def place(x,off):
        R=Ro.from_rotvec(x[0]*e1+x[1]*e2).as_matrix(); nn=R@n; cc=c+down*off[0]+outw*off[1]-nn*x[2]
        P=(D-c)@R.T+cc; uu=(P-cc)@(R@e1); vv=(P-cc)@(R@e2)
        bendf=x[3]*uu*uu+x[4]*uu*vv+x[5]*vv*vv; P=P-nn[None]*bendf[:,None]
        return P,R,nn,cc,bendf
    def opt(off):
        def cost(x):
            P,R,nn,cc,bf=place(x,off); g=gaps(P,nn)
            if np.isnan(g[backv]).any(): return 1e3
            pen=np.clip(MIN-np.nanmin(g),0,None)*1e3+np.clip(np.abs(bf).max()-BENDMAX,0,None)*1e3
            return float(((g[backv]-TARGET)**2).sum())+LAM*float((bf**2).mean())+pen
        g0=gaps(D+down*off[0]+outw*off[1],n)[backv]; x0=np.zeros(6); x0[2]=np.nanmedian(g0)-TARGET if not np.isnan(g0).all() else 0
        best_r=None
        for st in (x0,np.r_[0.2,0,x0[2],0,0,0],np.r_[-0.2,0,x0[2],0,0,0],np.r_[0,0.2,x0[2],0,0,0],np.r_[0,-0.2,x0[2],0,0,0]):
            r=minimize(cost,st,method='Powell',options={'maxiter':6000,'xtol':1e-5,'ftol':1e-10})
            if best_r is None or r.fun<best_r.fun: best_r=r
        return best_r
    # hood check on a quick seat (no tilt/bend) over a grid of offsets: down 0..30 mm, outward -10..30 mm
    grid=[(d_,o_) for d_ in np.arange(0,0.031,0.004) for o_ in np.arange(-0.01,0.031,0.004)]
    quick=[]
    for off in grid:
        g0=gaps(D+down*off[0]+outw*off[1],n)
        if np.isnan(g0[backv]).any(): continue
        P=D+down*off[0]+outw*off[1]-n*(np.nanmin(g0)-MIN); quick.append((hood_behind_or_over(P,n),float(np.hypot(*off)),off))
    if os.environ.get('OFF'): quick=[(0,0,tuple(float(v) for v in os.environ['OFF'].split(',')))]
    quick.sort(key=lambda q:(q[0]>0,q[1])); print('  quick hood-clear offsets',[(round(q[2][0],3),round(q[2][1],3)) for q in quick if q[0]==0][:12],flush=True)
    best=None
    for hq,dist_,off in quick[:int(os.environ.get('NTRY','5'))]:
        r=opt(off); P,R,nn,cc,bf=place(r.x,off); g=gaps(P,nn); hk=hood_behind_or_over(P,nn)
        cand=(hk,float(np.nanmax(g[backv])),off,r.x,P,R,nn,cc,bf,g)
        print('  off down %.3f out %.3f hood %d cost %.3g gaps back %.4f..%.4f bend %.4f'%(off[0],off[1],hk,r.fun,np.nanmin(g[backv]),np.nanmax(g[backv]),np.abs(bf).max()),flush=True)
        if best is None or (hk>0,cand[1])<(best[0]>0,best[1]): best=cand
    hk,_,slide,x,P,R,nn,cc,bf,g=best
    new=np.zeros((m.sum(),3)); sub=np.flatnonzero(m); di=np.isin(sub,np.flatnonzero(md))
    new[di]=P
    # pin: rigid with the disc, its part behind the disc shortened so its tip stays on the cloth
    Q=(S0[mp]-c)@R.T+cc; wq=(Q-cc)@nn; avail=float(np.nanmedian(g[backv]))-MIN; depth=-wq.min()
    if depth>avail: Q=Q-nn[None]*((np.where(wq<0,wq*(avail/depth),wq)-wq)[:,None])
    new[~di]=Q
    t=cc-c@R.T
    return m,new,R,t,dict(slide_down_m=float(slide[0]),slide_out_m=float(slide[1]),bend_m=float(np.abs(bf).max()),tilt_deg=float(np.degrees(np.linalg.norm(x[:2]))),
        hood_behind_or_over=int(hk),back_face_gap=[float(np.nanmin(g[backv])),float(np.nanmedian(g[backv])),float(np.nanmax(g[backv]))],
        all_min_gap=float(np.nanmin(g)),pin_shortened=float(max(0,depth-avail)),move_m=float(np.linalg.norm(new.mean(0)-S0[m].mean(0))),
        surface=surf_w(P.mean(0),nn)[1],weights=surf_w(P.mean(0),nn)[0])
mr,newr,Rr,tr,rep['right']=seat((117,111)); print('right',rep['right'])
ml=np.isin(lab,(118,112)); corr=cKDTree(S0[mr]*[-1,1,1]).query(S0[ml]); assert corr[0].max()<1e-3,corr[0].max()
M=np.diag([-1.,1,1]); newl=newr[corr[1]]*[-1,1,1]; Rl=M@Rr@M; tl=tr*[-1,1,1]
Wl={k.replace('_R_','_L_') if '_R_' in k else (k.replace('_L_','_R_') if '_L_' in k else k):v for k,v in rep['right']['weights'].items()}
rep['left']=dict(mirror_of='right',weights=Wl)
S[mr]=newr; S[ml]=newl
SNRM={'R':Rr@np.linalg.svd(S0[lab==117]-S0[lab==117].mean(0))[2][2]*np.sign((Rr@np.linalg.svd(S0[lab==117]-S0[lab==117].mean(0))[2][2])[1])}
SNRM['L']=SNRM['R']*[-1,1,1]
side={'R':S0[:,0]>0.0,'L':S0[:,0]<0.0}
SH={'R':(117,111),'L':(118,112)}; HANG={'R':(45,46,94,99,58,104,105,61,62,21,22,47),'L':(48,49,95,98,59,106,107,63,64,24,23,50)}
for sd,Rm,tm,Wm in (('R',Rr,tr,rep['right']['weights']),('L',Rl,tl,Wl)):
    h=np.isin(lab,HANG[sd]); ms=np.isin(lab,SH[sd]); d,_=cKDTree(S0[ms]).query(S0[h]); tt=np.clip(1-d/TBLEND,0,1); tt=tt*tt*(3-2*tt)
    S[h]=S0[h]+tt[:,None]*((S0[h]@Rm.T+tm)-S0[h])
PUSHCAP=float(os.environ.get('PUSHCAP','0.005'))
def clear_piece():
    # a moved piece that ends closer than MIN to a surface (or closer than it was at rest) is pushed off along the
    # surface normal, at most PUSHCAP; mirrored pairs get the same push, mirrored, so left and right stay equal
    out={}; cen={int(k):S0[lab==k].mean(0) for k in np.unique(lab)}
    def pushv(k):
        mk=lab==k; Q=S[mk].copy(); tot=np.zeros(3)
        n0=min(bvh.find_nearest(Vector(p))[3] for p in S0[mk]); want=min(MIN,n0)
        for _ in range(25):
            rs=[bvh.find_nearest(Vector(p)) for p in Q]; j=int(np.argmin([r[3] for r in rs])); d=rs[j][3]
            if d>=want-1e-5 or np.linalg.norm(tot)>=PUSHCAP: break
            nv=np.array(rs[j][1][:])
            if (Q[j]-np.array(rs[j][0][:]))@nv<0: nv=-nv
            st=nv*(want-d+2e-4); Q+=st; tot+=st
        n=np.linalg.norm(tot); return tot*(min(1,PUSHCAP/n) if n>0 else 0)
    done=set()
    for k in sorted(cen):
        if k in done or np.isin(k,SH['R']+SH['L']): continue
        mk=lab==k
        if np.abs(S[mk]-S0[mk]).max()<1e-7: continue
        km=min(cen,key=lambda j:np.linalg.norm(cen[j]-cen[k]*[-1,1,1]))
        if np.linalg.norm(cen[km]-cen[k]*[-1,1,1])>0.003 or km==k: km=None
        v=pushv(k); vm=pushv(km)*[-1,1,1] if km is not None else np.zeros(3)
        v=v if np.linalg.norm(v)>=np.linalg.norm(vm) else vm
        S[mk]+=v; done.add(k)
        if km is not None: S[lab==km]+=v*[-1,1,1]; done.add(km)
        if np.linalg.norm(v)>0: out[int(k)]=round(float(np.linalg.norm(v))*1000,2)
    return out
HEART=(57,82,83)
fixedset=np.isin(lab,SH['R']+SH['L']+HANG['R']+HANG['L'])
# string: falloff from each shell (distance at rest to the shell set)
W=[None]*len(S); tval=np.zeros(len(S))
for sd,Rm,tm,Wm in (('R',Rr,tr,rep['right']['weights']),('L',Rl,tl,Wl)):
    ms=np.isin(lab,SH[sd]); d,_=cKDTree(S0[ms]).query(S0)
    dh,_=cKDTree(S0[np.isin(lab,HEART)]).query(S0); tt=np.clip(dh/(d+dh+1e-9),0,1)**float(os.environ.get("TPOW","1")) if os.environ.get("RATIO","1")=="1" else np.clip(1-d/BLEND,0,1); tt=tt*tt*(3-2*tt); sel=(~fixedset)&(~np.isin(lab,HEART))&(np.sign(S0[:,0])==(1 if sd=='R' else -1))&(tt>0)
    S[sel]=S0[sel]+tt[sel,None]*((S0[sel]@Rm.T+tm)-S0[sel]); tval[sel]=tt[sel]
    for i in np.flatnonzero(sel): W[i]={**{k:v*tt[i] for k,v in Wm.items()}}; W[i]['Jnt_C_Spine2']=W[i].get('Jnt_C_Spine2',0)+(1-tt[i])
    for i in np.flatnonzero(np.isin(lab,SH[sd]+HANG[sd])): W[i]=dict(Wm)
    if os.environ.get('PERVERT')=='1':
        # option: each shell vertex takes the cloth's weights straight under it (the shell then bends with the cloth)
        nn_=SNRM[sd]
        for i in np.flatnonzero(np.isin(lab,SH[sd])): W[i]=surf_w(S[i],nn_)[0]
for i in range(len(S)):
    if W[i] is None: W[i]={'Jnt_C_Spine2':1.0}
    W[i]=dict(sorted(W[i].items(),key=lambda kv:-kv[1])[:4]); s=sum(W[i].values()); W[i]={k:v/s for k,v in W[i].items()}
rep['motion_share_cut']=clear_piece()
# report: clearances of everything moved, link gaps at rest against p9
ks=np.unique(lab); pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        dd,_=cKDTree(S0[lab==b]).query(S0[lab==a])
        if dd.min()<0.005: pairs.append((a,b,dd.min()))
lg=max(abs(cKDTree(S[lab==b]).query(S[lab==a])[0].min()-d0) for a,b,d0 in pairs)
near=np.array([bvh.find_nearest(Vector(p))[3] for p in S])
rep.update(blend=BLEND,tblend=TBLEND,bendmax=BENDMAX,rest_link_gap_change=float(lg),closest_any=float(near.min()),
  closest_tassels=float(near[np.isin(lab,HANG['R']+HANG['L'])].min()),moved_string_vertices=int((tval>0).sum()))
print({k:v for k,v in rep.items() if k not in ('right','left')})
me=N.data
for i,p,w in zip(idx,S,W):
    i=int(i); me.vertices[i].co=p
    for g in list(me.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for k,v in w.items(): (N.vertex_groups.get(k) or N.vertex_groups.new(name=k)).add([i],v,'REPLACE')
me.update(); np.save(H+OUT+'_tval.npy',tval)
json.dump(rep,open(H+'chain5_'+OUT+'.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=H+OUT+'.blend',relative_remap=False); print('saved',OUT)
