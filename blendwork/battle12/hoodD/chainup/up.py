"""Credna back chain raised (owner 2026-12-23 19:18Z "move up the back accessory a bit they can be tucked under the hood but
dont clip with the armor plates"). On the robe ROBE (default 'Credna • Hood revised'), rest pose: every chain vertex moves up by
DZ (shell side, |x| >= X1) blending to DZC at the centre (|x| <= X0), smoothstep. Depth follows the outer surface under the
chain (outfit Dress/Keep/Add, body, the robe's banner; not the hood): from 3 cm behind the vertex straight toward the body,
the first hit, before and after the lift; the change is averaged over chain neighbours within SM m (same position, same
move, so UV-split points stay joined) and capped at 2 cm. Then each upper shell set (disc, pin, lower shells, tassels) takes
the cloth weights at the point under the new disc centre (as chain5.py), the string links keep chain5's blend (p16_tval.npy)
from that set to Jnt_C_Spine2; heart, drop and beads in the middle stay on Jnt_C_Spine2. Left mirrors right.
Env OUT (save as) or in place; idempotent via fw_chain_up."""
exec(open('/home/claude/deliver195/native12/credna-up/common.py').read())
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import json
if N.get('fw_chain_up'): print('UP already',N['fw_chain_up']); raise SystemExit
DZ=float(os.environ.get('DZ','0.03')); DZC=float(os.environ.get('DZC',str(DZ))); X0=float(os.environ.get('X0','0.03')); X1=float(os.environ.get('X1','0.12')); SM=float(os.environ.get('SM','0.015'))
idx=np.flatnonzero(T)
ap=[];at=[]
for nm in NAMES[1:]:
    V,t=M0[nm]; o=len(ap); ap+=[Vector(p) for p in V]; at+=[tuple(o+i for i in x) for x in t]
V,_=M0[RN]; o=len(ap); ap+=[Vector(p) for p in V]; at+=[tuple(o+i for i in x) for x in STOLET]
own=[0]*(len(at)-len(STOLET))+[1]*len(STOLET)
U=BVHTree.FromPolygons(ap,at)
def under_y(p):
    r=U.ray_cast(Vector(p)+Vector((0,0.03,0)),Vector((0,-1,0)),0.25); return r[0].y if r[0] else np.nan
ax=np.abs(P0[:,0]); s=np.clip((ax-X0)/(X1-X0),0,1); s=s*s*(3-2*s); DZL=float(os.environ.get("DZL",str(DZ))); dz=DZC+(np.where(P0[:,0]<0,DZL,DZ)-DZC)*s  # DZL: lift of the left side (the hood's left corner sits lower)
y0=np.array([under_y(p) for p in P0]); y1=np.array([under_y(p+[0,0,z]) for p,z in zip(P0,dz)]); dy=y1-y0
ok=~np.isnan(dy); print('UP depth samples',ok.sum(),'of',len(dy))
SH={'R':(117,111),'L':(118,112)}; HANG={'R':(45,46,94,99,58,104,105,61,62,21,22,47),'L':(48,49,95,98,59,106,107,63,64,24,23,50)}
tval=np.load(H+'p16_tval.npy'); assert len(tval)==len(P0)
# rigid depth per group: each shell set from its disc's samples, the middle (heart, drop, centre beads) from its own;
# string links blend between them by chain5's tval (0 at the heart, 1 at the shell); left = mirror of right
CEN=np.abs(P0[:,0])<0.035
def gmean(m):
    v=dy[m]; v=v[np.isfinite(v)]; return float(np.median(v)) if len(v) else 0.0
dsh=0.5*(gmean(lab==117)+gmean(lab==118)); dce=gmean(CEN); dsh=float(np.clip(dsh,-0.02,0.02)); dce=float(np.clip(dce,-0.02,0.02))
dys=np.where(CEN,dce,dce*(1-tval)+dsh*tval)
dys[np.isin(lab,SH['R']+SH['L']+HANG['R']+HANG['L'])]=dsh
if os.environ.get('DSH'): dys[np.isin(lab,SH['R']+SH['L']+HANG['R']+HANG['L'])]=float(os.environ['DSH'])
print('UP depth: shell sets %.4f, middle %.4f m'%(dsh,dce))
S=P0+np.c_[np.zeros(len(P0)),dys,dz]
if os.environ.get('FIT')=='1':
    # rigid ride (FIT=1): each shell set (disc, cone, lower shells, tassels; per side) and the middle (heart, drop, centre
    # beads) take the rigid motion (rotation + translation, weighted least squares) that best keeps the points lying on the
    # surface under them (within FITR of it at rest) at their rest height over it after the lift; the string links of each
    # side blend between the middle's and their shell set's motion by tval
    FITR=float(os.environ.get('FITR','0.015'))
    L0=P0+np.c_[np.zeros(len(P0)),np.zeros(len(P0)),dz]; clr=P0[:,1]-y0; tgt=L0.copy(); tgt[:,1]=y1+clr
    good=np.isfinite(y1)&np.isfinite(y0)&(clr<FITR)&(clr>-0.005)
    def kabsch(m):
        mm=m&good; A=L0[mm]; Bt=tgt[mm]; ca=A.mean(0); cb=Bt.mean(0); Hm=(A-ca).T@(Bt-cb); Uu,_,Vt=np.linalg.svd(Hm); Dd=np.eye(3); Dd[2,2]=np.sign(np.linalg.det(Vt.T@Uu.T)); R=Vt.T@Dd@Uu.T
        f=lambda X:(X-ca)@R.T+cb; res=np.abs(f(A)-Bt)[:,1]; return f,mm.sum(),float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)))),float(res.max()) if len(res) else 0
    if os.environ.get('FIT2')=='1':
        # also: any point whose lifted spot lies under a surface that now stands within 3 cm behind it (the pauldron's
        # lower rim for the lower shells) targets 2 mm above that surface, weighted PW; two passes
        PW=float(os.environ.get('PW','3'))
        def kabsch(m,A,Bt,w):
            ca=(A*w[:,None]).sum(0)/w.sum(); cb=(Bt*w[:,None]).sum(0)/w.sum(); Hm=((A-ca)*w[:,None]).T@(Bt-cb); Uu,_,Vt=np.linalg.svd(Hm); Dd=np.eye(3); Dd[2,2]=np.sign(np.linalg.det(Vt.T@Uu.T)); R=Vt.T@Dd@Uu.T
            return (lambda X:(X-ca)@R.T+cb),float(np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1))))
        def fitgrp(m):
            f=lambda X:X; cur=L0[m].copy()
            for ps in range(3):
                yl=np.array([under_y(p) for p in cur]); A=L0[m]; Bt=cur.copy(); w=np.zeros(m.sum())
                ride=good[m]; Bt[ride,1]=yl[ride]+clr[m][ride]; w[ride]=1
                pushm=np.isfinite(yl)&(yl+0.002>cur[:,1])&~ride; Bt[pushm,1]=yl[pushm]+0.002; w[pushm]=PW
                free=~ride&~pushm; Bt[free]=cur[free]; w[free]=0.3
                f,ang=kabsch(m,A,Bt,w); cur=f(L0[m])
            return f,int(ride.sum()),int(pushm.sum()),ang
        fm,nr,npush,amid=fitgrp(CEN); S=L0.copy(); S[CEN]=fm(L0[CEN]); print('UP fit2 middle: ride %d push %d turn %.1f deg'%(nr,npush,amid))
        for sd in ('R','L'):
            grp=np.isin(lab,SH[sd]+HANG[sd]); fs,nr,npush,ang=fitgrp(grp); S[grp]=fs(L0[grp])
            st=(np.sign(P0[:,0])==(1 if sd=='R' else -1))&~grp&~CEN
            S[st]=L0[st]+tval[st,None]*(fs(L0[st])-L0[st])+(1-tval[st,None])*(fm(L0[st])-L0[st])
            print('UP fit2 shell set %s: ride %d push %d, turn %.1f deg, moved %.1f mm'%(sd,nr,npush,ang,np.linalg.norm(S[grp]-P0[grp],axis=1).mean()*1000))
    else:
      fm,nmid,amid,rmid=kabsch(CEN); S=L0.copy(); S[CEN]=fm(L0[CEN])
      for sd in ('R','L'):
        grp=np.isin(lab,SH[sd]+HANG[sd]); fs,ns,ang,rs=kabsch(grp); S[grp]=fs(L0[grp])
        st=(np.sign(P0[:,0])==(1 if sd=='R' else -1))&~grp&~CEN
        S[st]=L0[st]+tval[st,None]*(fs(L0[st])-L0[st])+(1-tval[st,None])*(fm(L0[st])-L0[st])
        print('UP fit shell set %s: %d surface points, turn %.1f deg, height residual max %.1f mm, moved %.1f mm'%(sd,ns,ang,rs*1000,np.linalg.norm(S[grp]-P0[grp],axis=1).mean()*1000))
      print('UP fit middle: %d surface points, turn %.1f deg, residual max %.1f mm'%(nmid,amid,rmid*1000))
    dys=S[:,1]-P0[:,1]
# the cone behind each upper shell (111/112: a rim of 12 points on the disc's back and one apex point 8.7 cm behind it,
# through the white back plate into the body) gets a flat back: the apex moves to APEX m behind the rim's centre
APEX=float(os.environ.get('APEX','0.002'))
for pc,dc in ((111,117),(112,118)):
    D=S[lab==dc]; c=D.mean(0); n=np.linalg.svd(D-c)[2][2]; n=n if n[1]>0 else -n
    ii=np.flatnonzero(lab==pc); a=(S[ii]-c)@n; ap_=ii[a<-0.02]; rim=ii[a>=-0.02]
    if len(ap_): S[ap_]=S[rim].mean(0)-n*APEX; print('UP cone %d: apex moved %.1f mm'%(pc,1000*np.linalg.norm(S[ap_]-(P0[ap_]+np.c_[np.zeros(len(ap_)),dys[ap_],dz[ap_]]),axis=1).max()))
NOPUSH=np.isin(lab,(111,112))
# rest clearance per piece to the surfaces under (min distance), before -> after
def mind(Pp):
    return np.array([U.find_nearest(Vector(p))[3] for p in Pp])
m0=mind(P0)
# push-out: where a vertex ends closer than MINC to the surfaces under (and closer than it was), a smooth field (radius RP,
# cosine falloff, max over sources, mirrored) moves the chain out along +y (away from the back) by the shortfall
MINC=float(os.environ.get('MINC','0')); RP=float(os.environ.get('RP','0.03')); push=np.zeros(len(S))
for it in range(6):
    m1=mind(S); need=np.clip(np.minimum(MINC,m0)-m1,0,None); need[NOPUSH]=0; need=np.maximum(need,need[cKDTree(P0*[-1,1,1]).query(P0)[1]])
    if MINC<=0 or need.max()<2e-4: break
    print("UP push round",it,{int(k):round(float(need[lab==k].max())*1000,1) for k in np.unique(lab[need>0])})
    src_=np.flatnonzero(need>0); d=np.linalg.norm(P0[:,None,:]-P0[src_][None],axis=2); w=np.where(d<RP,0.5*(1+np.cos(np.pi*d/RP)),0)
    nv=[]
    for j in src_:
        r=U.find_nearest(Vector(S[j])); v=np.array((Vector(S[j])-r[0])[:]); v=v/np.linalg.norm(v) if np.linalg.norm(v)>1e-9 else np.array(r[1][:]); nv.append(v)
    nv=np.array(nv); A_=w*(need[src_]*1.15+1e-4)[None]; jm=A_.argmax(1); f=A_.max(1)
    S+=f[:,None]*nv[jm]; push+=f
print('UP push-out: %d rounds, max %.1f mm, vertices moved %d'%(it,push.max()*1000,(push>1e-5).sum()))
# hood fit: where the hood lies over a raised shell, the shell set of that side moves in along the disc normal (toward the
# cloth under it) until the hood is HG m off every disc point under it, keeping CG m to the cloth behind; the string links of
# that side follow by chain5's tval. Each side on its own (the hood is not exactly symmetric).
HG=float(os.environ.get('HG','0.003')); CG=float(os.environ.get('CG','0.001'))
BH=BVHTree.FromPolygons([Vector(p) for p in M0[RN][0]],HOODT)
for sd,k in (('R',117),('L',118)):
    Dk=S[lab==k]; ck=Dk.mean(0); nk=np.linalg.svd(Dk-ck)[2][2]; nk=nk if nk[1]>0 else -nk
    gb=np.array([(lambda r:r[3] if r[0] else np.nan)(U.ray_cast(Vector(p),Vector(-nk),0.1)) for p in Dk])
    gf=np.array([(lambda r:r[3] if r[0] else np.nan)(BH.ray_cast(Vector(p),Vector(nk),0.1)) for p in Dk])
    if not np.isfinite(gf).any(): continue
    need=max(0.0,HG-np.nanmin(gf)); cap=max(0.0,np.nanmin(gb)-CG); s_=min(need,cap)
    grp=np.isin(lab,SH[sd]+HANG[sd]); side=(np.sign(P0[:,0])==(1 if sd=='R' else -1))&~grp&(tval>0)
    S[grp]-=nk*s_; S[side]-=tval[side,None]*nk*s_
    print('UP hood fit disc %d: hood gap min %.1f mm, cloth gap min %.1f mm, moved in %.1f mm%s'%(k,np.nanmin(gf)*1000,np.nanmin(gb)*1000,s_*1000,'' if s_>=need-1e-6 else ' (limited by the cloth)'))
# tilt fit (TILT=1): the disc and its back cone turn about the disc's lowest rim point (where the lower shells hang), around
# the horizontal axis in the disc plane, so the upper rim goes in under the hood. The angle (0..TMAX deg, 0.5 deg steps) is the
# one that leaves the most room: the smaller of (hood gap - HG) over disc points under the hood and (cloth gap - CG) over all
# disc points, along the turned normal. Lower shells, tassels and links stay.
from scipy.spatial.transform import Rotation as Ro
# seat (SEAT=1): the raised shell set of each side (disc, cone, lower shells, tassels) moves out along the disc normal in
# 0.5 mm steps until none of its triangles cuts the surfaces under it (outfit, body, banner; not the hood) and it is at
# least SG m off them; the string links of that side follow by tval
if os.environ.get('SEAT')=='1':
    SG=float(os.environ.get('SG','0.0005')); RP2=float(os.environ.get('RP2','0.04'))
    gidx_=np.full(len(T),-1); gidx_[np.flatnonzero(T)]=np.arange(T.sum())
    ALLT=[tuple(gidx_[v] for v in x) for x in M0[RN][1] if T[x[0]]]
    def piece_tris(m):
        li=np.flatnonzero(m); remap={j:n for n,j in enumerate(li)}; return li,[tuple(remap[v] for v in x) for x in ALLT if all(m[v] for v in x)]
    for sd,k in (('R',117),('L',118)):
        Dk=S[lab==k]; ck=Dk.mean(0); nk=np.linalg.svd(Dk-ck)[2][2]; nk=nk if nk[1]>0 else -nk
        movable=np.isin(lab,HANG[sd])|((np.sign(P0[:,0])==(1 if sd=='R' else -1))&~np.isin(lab,SH[sd]+HANG[sd])&(tval>0))
        tot=np.zeros(len(S))
        for rnd in range(4):
            need={}
            for j in np.unique(lab[movable]):
                m=lab==j; li,tl=piece_tris(m)
                if not tl: continue
                for s_ in np.arange(0,0.0151,0.0005):
                    Q=S[li]+nk*s_; B=BVHTree.FromPolygons([Vector(p) for p in Q],tl)
                    if len(B.overlap(U))==0 and min(U.find_nearest(Vector(p))[3] for p in Q)>=SG: break
                if s_>0: need[int(j)]=s_
            if not need: break
            f=np.zeros(len(S))
            for j,s_ in need.items():
                d=cKDTree(S[lab==j]).query(S)[0]; w=np.where(d<RP2,0.5*(1+np.cos(np.pi*d/RP2)),0); f=np.maximum(f,(s_+0.0003)*w)
            f[~movable]=0; S+=f[:,None]*nk; tot+=f
            print('UP seat side %s round %d: pieces pushed %s mm'%(sd,rnd,{j:round(v*1000,1) for j,v in need.items()}))
        print('UP seat side %s: lower shells, tassels and links moved out up to %.1f mm'%(sd,tot.max()*1000))
# seat 2 (SEAT=2): each raised shell set turns as one piece about the disc's top point, around the horizontal axis in the
# disc plane, so its lower part (disc bottom, lower shells) comes out over the pauldron's lower rim while the top stays in
# under the hood; the tassels then turn back by the same angle about their top so they hang as before. The angle is the
# smallest (0.5 deg steps, up to TMAX2) where the set cuts nothing (outfit, body, banner, hood, white plates) and keeps SG2
# off them; the string links of that side follow the set's turn by tval.
if os.environ.get('SEAT')=='2':
    SG2=float(os.environ.get('SG2','0.001')); TMAX2=float(os.environ.get('TMAX2','25'))
    WHm=np.load('/home/claude/deliver195/native12/credna-up/white.npz')['white']; Dv_,Dt_=M0['Credna • CD_414a_Dress']
    BWt=BVHTree.FromPolygons([Vector(p) for p in Dv_],[x for x,w in zip(Dt_,WHm) if w])
    gx2=np.full(len(T),-1); gx2[np.flatnonzero(T)]=np.arange(T.sum()); ALL2=[tuple(gx2[v] for v in x) for x in M0[RN][1] if T[x[0]]]
    TASS={'R':(58,104,105,61,62,21,22,47),'L':(59,106,107,63,64,24,23,50)}
    for sd,k in (('R',117),('L',118)):
        grp=np.isin(lab,SH[sd]+HANG[sd]); li=np.flatnonzero(grp); remap={j:n for n,j in enumerate(li)}; tl=[tuple(remap[v] for v in x) for x in ALL2 if all(grp[v] for v in x)]
        tas=np.isin(lab[li],TASS[sd])
        Dk=S[lab==k]; ck=Dk.mean(0); nk=np.linalg.svd(Dk-ck)[2][2]; nk=nk if nk[1]>0 else -nk
        piv=Dk[np.argmax(Dk[:,2])]; bot=Dk[np.argmin(Dk[:,2])]; ax=np.cross(nk,[0,0,1.]); ax/=np.linalg.norm(ax)
        if np.cross(ax,bot-piv)@nk<0: ax=-ax
        Q0=S[li].copy(); att=Q0[tas][np.argmax(Q0[tas][:,2])]
        def place(th):
            R=Ro.from_rotvec(ax*np.radians(th)).as_matrix(); Q=(Q0-piv)@R.T+piv
            a2=(att-piv)@R.T+piv; Q[tas]=(Q[tas]-a2)@R+a2
            return Q,R
        pick=None; log=[]
        for th in np.arange(0,TMAX2+0.01,0.5):
            Q,R=place(th); B=BVHTree.FromPolygons([Vector(p) for p in Q],tl)
            uo=len(B.overlap(U)); ho=len(B.overlap(BH)); wo=len(B.overlap(BWt)); md_=min(U.find_nearest(Vector(p))[3] for p in Q)
            log.append((th,uo,ho,wo))
            if uo==0 and ho==0 and wo==0 and md_>=SG2: pick=(th,Q,R); break
        if pick is None:
            th=min(log,key=lambda r:(r[1]+r[2]+r[3],r[0]))[0]; Q,R=place(th); pick=(th,Q,R); print('UP seat2 side %s: no clean angle; least crossings at %.1f deg %s'%(sd,th,[r for r in log if r[0]==th]))
        th,Q,R=pick; S[li]=Q
        st=(np.sign(P0[:,0])==(1 if sd=='R' else -1))&~grp&~(np.abs(P0[:,0])<0.035)&(tval>0)
        S[st]=S[st]+tval[st,None]*(((S[st]-piv)@R.T+piv)-S[st])
        print('UP seat2 side %s: turned %.1f deg about the disc top; disc bottom out %.1f mm'%(sd,th,1000*((((bot-piv)@R.T+piv)-bot)@nk)))
if os.environ.get('TILT')=='1':
    TMAX=float(os.environ.get('TMAX','20')); WG=float(os.environ.get('WG','0.003'))
    for sd,k,pc in (('R',117,111),('L',118,112)):
        md=lab==k; mc=lab==pc; Dk=S[md]; ck=Dk.mean(0); nk=np.linalg.svd(Dk-ck)[2][2]; nk=nk if nk[1]>0 else -nk
        piv=Dk[np.argmin(Dk[:,2])]; ax=np.cross(nk,[0,0,1.]); ax/=np.linalg.norm(ax)
        top=Dk[np.argmax(Dk[:,2])]
        if np.cross(ax,top-piv)@nk>0: ax=-ax
        gidx=np.full(len(T),-1); gidx[np.flatnonzero(T)]=np.arange(T.sum())
        tris=[tuple(gidx[list(x)]) for x in M0[RN][1] if T[x[0]] and lab[gidx[x[0]]] in (k,pc)]
        WHm=np.load('/home/claude/deliver195/native12/credna-up/white.npz')['white']; Dv_,Dt_=M0['Credna • CD_414a_Dress']
        BWt=BVHTree.FromPolygons([Vector(p) for p in Dv_],[x for x,w in zip(Dt_,WHm) if w])
        sel=md|mc; Q0=S[sel]; li=np.flatnonzero(sel); remap={j:n for n,j in enumerate(li)}; tl=[tuple(remap[j] for j in x) for x in tris]
        def trial(th):
            R=Ro.from_rotvec(ax*np.radians(th)).as_matrix(); Q=(Q0-piv)@R.T+piv
            B=BVHTree.FromPolygons([Vector(p) for p in Q],tl)
            ho=len(B.overlap(BH)); wo=len(B.overlap(BWt)); uo=len(B.overlap(U))
            hd=min(BH.find_nearest(Vector(p))[3] for p in Q); wd=min(BWt.find_nearest(Vector(p))[3] for p in Q)
            return ho,wo,hd,wd,R,uo
        res=[(th,)+trial(th) for th in np.arange(0,TMAX+0.01,0.5)]; u0_=res[0][6]; res=[r for r in res if r[6]<=u0_]
        ok=[r for r in res if r[1]==0 and r[2]==0 and r[3]>=HG and r[4]>=WG]
        pick=ok[0] if ok else max([r for r in res if r[2]==0] or res,key=lambda r:(r[1]==0,r[3]))
        th,ho,wo,hd,wd,R,uo=pick
        S[sel]=(Q0-piv)@R.T+piv
        print('UP tilt disc %d: %.1f deg, hood crossings %d, white crossings %d, hood clearance %.1f mm, white clearance %.1f mm%s'%(k,th,ho,wo,hd*1000,wd*1000,'' if ok else ' (no angle meets HG/WG)'))
m1=mind(S)
print('UP rest clearance per piece (mm) before->after:',' '.join('%d:%.1f>%.1f'%(k,m0[lab==k].min()*1000,m1[lab==k].min()*1000) for k in np.unique(lab)))
WH=np.load('/home/claude/deliver195/native12/credna-up/white.npz')['white']; Dv,Dtt=M0['Credna • CD_414a_Dress']
BW=BVHTree.FromPolygons([Vector(p) for p in Dv],[t for t,w in zip(Dtt,WH) if w]); BH=BVHTree.FromPolygons([Vector(p) for p in M0[RN][0]],HOODT)
def dmin(B,Pp): return min(B.find_nearest(Vector(p))[3] for p in Pp)
print('UP white plates, min distance per piece (mm) before->after:',' '.join('%d:%.1f>%.1f'%(k,dmin(BW,P0[lab==k])*1000,dmin(BW,S[lab==k])*1000) for k in np.unique(lab) if dmin(BW,S[lab==k])<0.012 or dmin(BW,P0[lab==k])<0.012))
print('UP hood, min distance per piece (mm) before->after:',' '.join('%d:%.1f>%.1f'%(k,dmin(BH,P0[lab==k])*1000,dmin(BH,S[lab==k])*1000) for k in np.unique(lab) if dmin(BH,S[lab==k])<0.008))
def under_hood(Pp):
    return sum(1 for p in Pp if BH.ray_cast(Vector(p)+Vector((0,0.0005,0)),Vector((0,1,0)),0.2)[0] is not None)
for k in (117,118):
    Dk=S[lab==k]; ck=Dk.mean(0); nk=np.linalg.svd(Dk-ck)[2][2]; nk=nk if nk[1]>0 else -nk
    gb=np.array([(lambda r:r[3] if r[0] else np.nan)(U.ray_cast(Vector(p),Vector(-nk),0.1)) for p in Dk])
    gf=np.array([(lambda r:r[3] if r[0] else np.nan)(BH.ray_cast(Vector(p),Vector(nk),0.1)) for p in Dk])
    cov=np.isfinite(gf)
    print('UP disc %d: cloth behind min %.1f mm; hood over %d of %d points, hood gap min %.1f mm; room (cloth+hood gap) min %.1f mm'%(k,np.nanmin(gb)*1000,cov.sum(),len(Dk),(np.nanmin(gf)*1000 if cov.any() else -1),(np.nanmin((gb+gf)[cov])*1000 if cov.any() else -1)))
print('UP upper shell vertices with hood cloth straight behind them: before %d, after %d of %d'%(under_hood(P0[np.isin(lab,(117,118))]),under_hood(S[np.isin(lab,(117,118))]),np.isin(lab,(117,118)).sum()))
# mirror (MIRROR=1): the left half of the chain (x<0) takes the mirrored motion of the right half: each left point moves by
# the mirror of its nearest right partner's displacement (partners from the rest positions mirrored; the game's own chain
# is mirror-exact except inside the tassels 104-107, up to 10.8 mm). The centre line (|x|<0.1 mm) keeps x.
if os.environ.get('MIRROR')=='1':
    Rm=P0[:,0]>1e-4; Lm=P0[:,0]<-1e-4; ri=np.flatnonzero(Rm)
    dd,jj=cKDTree(P0[Rm]*[-1,1,1]).query(P0[Lm]); pr=ri[jj]
    S[Lm]=P0[Lm]+(S[pr]-P0[pr])*[-1,1,1]
    Cm=~Rm&~Lm; S[Cm,0]=P0[Cm,0]
    print('UP mirror: %d left points take the right side motion (partner gap median %.2f, max %.1f mm)'%(Lm.sum(),1000*np.median(dd),1000*dd.max()))
    for a_,b_ in ((117,118),(45,48),(104,106),(105,107),(58,59),(47,50)):
        A_=S[lab==a_]; B_=S[lab==b_]; print('UP mirror check pieces %d/%d: centre heights %.4f/%.4f, lowest %.4f/%.4f, centre depth %.4f/%.4f m'%(a_,b_,A_[:,2].mean(),B_[:,2].mean(),A_[:,2].min(),B_[:,2].min(),A_[:,1].mean(),B_[:,1].mean()))
# rest crossings of the chain with the surfaces (BVH overlap), per piece
gx=np.full(len(T),-1); gx[np.flatnonzero(T)]=np.arange(T.sum()); CTr=[tuple(gx[v] for v in x) for x in M0[RN][1] if T[x[0]]]
def rcross(P_,B_):
    A_=BVHTree.FromPolygons([Vector(p) for p in P_],CTr); import collections; c=collections.Counter(int(lab[CTr[i][0]]) for i,j in A_.overlap(B_)); return dict(c)
for nm_,B_ in (('outfit/body/banner',U),('hood',BH),('white plates',BW)):
    print('UP rest crossings with %s: installed %s, now %s'%(nm_,rcross(P0,B_),rcross(S,B_)))
# weights
palette=[g.name for g in N.vertex_groups]
TV=[(nm,M0[nm][0],M0[nm][1]) for nm in NAMES[1:]]
ap2=[];at2=[];src=[]
for nm,Vv,t in TV:
    o=len(ap2); ap2+=[Vector(p) for p in Vv]; at2+=[tuple(o+i for i in x) for x in t]; src+=[(nm,x) for x in t]
B2=BVHTree.FromPolygons(ap2,at2); APN=np.array([p[:] for p in ap2])
def wts(obj,vi):
    o=O[obj]; return {o.vertex_groups[g.group].name:g.weight for g in o.data.vertices[vi].groups if g.weight>0}
def surf_w(p,n):
    r=B2.ray_cast(Vector(p),Vector(-n),0.3)
    if r[0] is None: r=B2.find_nearest(Vector(p))
    ti=r[2]; obj,tri=src[ti]; A=APN[list(at2[ti])]
    v0,v1=A[1]-A[0],A[2]-A[0]; v2=np.array(r[0][:])-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1; d20,d21=v2@v0,v2@v1
    den=d00*d11-d01*d01; b1=(d11*d20-d01*d21)/den; b2=(d00*d21-d01*d20)/den
    Wd={}
    for b,vi in zip([1-b1-b2,b1,b2],tri):
        for k,v in wts(obj,vi).items(): Wd[k]=Wd.get(k,0)+b*v
    Wd={k:v for k,v in Wd.items() if k in palette and v>1e-4}; Wd=dict(sorted(Wd.items(),key=lambda kv:-kv[1])[:4]); sm=sum(Wd.values())
    return {k:v/sm for k,v in Wd.items()},obj.split('•')[-1].strip(),float(r[3])
D=S[lab==117]; c=D.mean(0); n=np.linalg.svd(D-c)[2][2]; n=n if n[1]>0 else -n
Wr,surf,gap=surf_w(c,n)
HOODW=float(os.environ.get('HOODW','0'))
if HOODW>0:
    # the shell under the hood corner rides partly with the hood: its set mixes in the hood cloth's weights at the hood point
    # nearest the disc's upper rim (HOODW share), so in motion it stays between the pauldron cloth and the hood
    rimp=D[np.argmax(D[:,2])]; q,_,ti,_=BH.find_nearest(Vector(rimp)); A=M0[RN][0][list(HOODT[ti])]
    v0,v1=A[1]-A[0],A[2]-A[0]; v2=np.array(q[:])-A[0]; d00,d01,d11=v0@v0,v0@v1,v1@v1; den=d00*d11-d01*d01
    b1=(d11*(v2@v0)-d01*(v2@v1))/den; b2=(d00*(v2@v1)-d01*(v2@v0))/den; Wh={}
    for b,vi in zip([1-b1-b2,b1,b2],HOODT[ti]):
        for g in N.data.vertices[vi].groups:
            if g.weight>0: nm_=N.vertex_groups[g.group].name; Wh[nm_]=Wh.get(nm_,0)+b*g.weight
    print('UP hood weights at the corner',{k:round(v,3) for k,v in Wh.items()})
    Wm_={k:(1-HOODW)*Wr.get(k,0)+HOODW*Wh.get(k,0) for k in set(Wr)|set(Wh)}; Wm_=dict(sorted(Wm_.items(),key=lambda kv:-kv[1])[:4]); sm=sum(Wm_.values()); Wr={k:v/sm for k,v in Wm_.items()}
Wl={k.replace('_R_','_L_') if '_R_' in k else (k.replace('_L_','_R_') if '_L_' in k else k):v for k,v in Wr.items()}
print('UP shell weights at the new disc centre',{k:round(v,3) for k,v in Wr.items()},'on',surf,'gap %.4f'%gap)
W=[None]*len(S)
for sd,Wm in (('R',Wr),('L',Wl)):
    sideok=np.sign(P0[:,0])==(1 if sd=='R' else -1)
    for i in np.flatnonzero(np.isin(lab,SH[sd]+HANG[sd])): W[i]=dict(Wm)
    for i in np.flatnonzero(sideok&(tval>0)&~np.isin(lab,SH[sd]+HANG[sd])):
        W[i]={k:v*tval[i] for k,v in Wm.items()}; W[i]['Jnt_C_Spine2']=W[i].get('Jnt_C_Spine2',0)+(1-tval[i])
for i in range(len(S)):
    if W[i] is None: W[i]={'Jnt_C_Spine2':1.0}
    W[i]=dict(sorted(W[i].items(),key=lambda kv:-kv[1])[:4]); sm=sum(W[i].values()); W[i]={k:v/sm for k,v in W[i].items() if v/sm>1e-5}
# old weights for comparison
oldW=[{N.vertex_groups[g.group].name:g.weight for g in N.data.vertices[int(i)].groups if g.weight>0} for i in idx]
Wo={N.vertex_groups[g.group].name:g.weight for g in N.data.vertices[int(idx[np.flatnonzero(lab==117)[0]])].groups if g.weight>0}
ex=0
for i in np.flatnonzero((P0[:,0]>0)&(tval>0)&~np.isin(lab,SH['R']+HANG['R'])):
    pr={k:v*tval[i] for k,v in Wo.items()}; pr['Jnt_C_Spine2']=pr.get('Jnt_C_Spine2',0)+(1-tval[i]); a_=oldW[i]
    ex=max(ex,max(abs(pr.get(k,0)-a_.get(k,0)) for k in set(pr)|set(a_)))
print('UP check: installed string weights = tval blend of the installed shell set, max diff %.2e'%ex)
chg=sum(1 for a,b in zip(oldW,W) if set(a)!=set(b) or any(abs(a[k]-b[k])>1e-4 for k in a))
mir=cKDTree(S*[-1,1,1]).query(S)[0].max()
print('UP dz %.3f..%.3f, dy %.4f..%.4f m, weights changed %d of %d, mirror error %.2e'%(dz.min(),dz.max(),dys.min(),dys.max(),chg,len(S),mir))
me=N.data
for i,p,w in zip(idx,S,W):
    i=int(i); me.vertices[i].co=p
    for g in list(me.vertices[i].groups): N.vertex_groups[g.group].remove([i])
    for k,v in w.items(): (N.vertex_groups.get(k) or N.vertex_groups.new(name=k)).add([i],v,'REPLACE')
me.update(); N["fw_chain_up"]=json.dumps(dict(DZ=DZ,DZL=DZL,DZC=DZC,X0=X0,X1=X1,SM=SM))
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'],relative_remap=False)
else: bpy.ops.wm.save_mainfile()
print('UP saved')
