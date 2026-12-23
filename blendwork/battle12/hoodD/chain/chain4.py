"""Credna chain, step 4 (owner aim "shells lie flat"; option 1 of my 2026-12-23 05:0xZ report): from the bent set
(p9), each upper shell (pieces 117+111 right, 118+112 left) turned as one rigid piece about its touching rim so its
face is parallel to the pauldron cloth under it, then moved along that surface's normal to rest GAP m off.
Strings and tassel tops near a shell follow its motion with a smooth falloff (SIGMA) so links stay joined; heart and
the rest of the string stay as in p9. Small lower shells are reported and turned the same way if they stand off
more than STANDOFF. Reads p9.blend, writes p11.blend, chain4.json."""
import bpy,numpy as np,json,os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
H='/home/claude/deliver195/native12/credna-hood/blender/'
GAP=float(os.environ.get('GAP','0.005')); SIGMA=float(os.environ.get('SIGMA','0.02')); STANDOFF=float(os.environ.get('STANDOFF','0.012'))
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']; C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
ext={k:np.ptp(Og[L==k],0).max() for k in np.unique(L)}
T=np.zeros(len(L),bool)
for k in np.unique(L):
    m=L==k; c=Og[m].mean(0)
    if c[2]<-0.12 and c[1]>0.88 and ext[k]<=0.3: T|=m
for k in (16,71,73): T&=~(L==k)
O=bpy.data.objects; rig=O['Rig • CD_414a_Credna']; N=O['Credna • Hood revised']
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update(); deps=bpy.context.evaluated_depsgraph_get()
ap=[];at=[];own=[]
for j,nm in enumerate(('Credna • Hood revised','Credna • CD_414a_Body','Credna • CD_414a_Dress','Credna • CD_414a_Keep','Credna • CD_414a_Add')):
    e=O[nm].evaluated_get(deps); me=e.to_mesh(); me.calc_loop_triangles(); o=len(ap)
    ap+=[e.matrix_world@v.co for v in me.vertices]; t=[tuple(o+i for i in x.vertices) for x in me.loop_triangles]
    if o==0: t=[x for x in t if not T[x[0]]]
    at+=t; own+=[j]*len(t); e.to_mesh_clear()
bvh=BVHTree.FromPolygons(ap,at); OWN=np.array(own); ONM=['hood','body','Dress','Keep','Add']
PN=np.array([v.co for v in N.data.vertices]); S=PN[T].copy(); idx=np.flatnonzero(T); lab=L[T]; S0=S.copy()
def back(p):
    r=bvh.ray_cast(Vector(p),Vector((0,-1,0)),0.3); return (r[3],np.array(r[1][:]),ONM[OWN[r[2]]]) if r[0] is not None else (np.nan,None,None)
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); c=a@b
    if s<1e-9: return np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K*((1-c)/s**2)
# piece links in the original set (for the link check) and in p9 (who touches whom)
V=(Og@C.T)[T]; ks=np.unique(lab); pairs=[]
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        dd,_=cKDTree(V[lab==b]).query(V[lab==a])
        if dd.min()<0.005: pairs.append((a,b,dd.min()))
moves=[]; rep={}; SNR=[None]
def turn(group,name):
    # lie flat on the nearest surface: fit a plane to the closest surface points under the shell face, turn the
    # shell's face plane onto it (rigid, about the face centre), then move along that plane's normal until the
    # closest shell vertex is GAP off. Repeated, as the closest points change when the shell moves.
    m=np.isin(lab,group); Q=S[m].copy(); face=(lab[m]==group[0]); Qs=Q.copy()
    gs=np.array([back(p)[0] for p in Q[face]]); n0=None; tot=np.eye(3)
    for it in range(6):
        F=Q[face]; fc=F.mean(0); U,s_,Vt=np.linalg.svd(F-fc); n=Vt[2]
        NP=np.array([bvh.find_nearest(Vector(p))[0][:] for p in F]); pc=NP.mean(0); U2,s2,Vt2=np.linalg.svd(NP-pc); sn=Vt2[2]
        if (fc-pc)@sn<0: sn=-sn
        if (fc-pc)@n<0: n=-n
        if n0 is None: n0=n.copy(); w0=what=ONM[OWN[bvh.find_nearest(Vector(fc))[2]]]
        R=rot(n,sn); Q=(Q-fc)@R.T+fc; tot=R@tot
        for _ in range(40):
            nr=min(bvh.find_nearest(Vector(p))[3] for p in (Q[face] if os.environ.get("FACEONLY") else Q))
            if abs(nr-GAP)<2e-4: break
            Q=Q-sn*(nr-GAP)*0.8
    TK=float(os.environ.get('TILTK','1'))
    if TK!=1:
        from scipy.spatial.transform import Rotation as Ro
        Rk=Ro.from_rotvec(Ro.from_matrix(tot).as_rotvec()*TK).as_matrix(); fc0=Qs[face].mean(0)
        Q=(Qs-fc0)@Rk.T+fc0; tot=Rk
        for _ in range(60):
            nr=min(bvh.find_nearest(Vector(p))[3] for p in (Q[face] if os.environ.get("FACEONLY") else Q))
            if abs(nr-GAP)<2e-4: break
            Q=Q-sn*(nr-GAP)*0.8
    ang=np.degrees(np.arccos(np.clip(abs(np.linalg.det(tot)) and (tot@n0)@n0,-1,1)))
    fn=np.array([bvh.find_nearest(Vector(p))[3] for p in Q[face]])
    fg2=np.array([back(p)[0] for p in Q[face]])
    rep[name]=dict(tilt_deg=float(ang),surface=w0,face_gap_before=[float(np.nanmin(gs)),float(np.nanmedian(gs)),float(np.nanmax(gs))],
                   face_to_nearest_after=[float(fn.min()),float(np.median(fn)),float(fn.max())],face_straight_back_after=[float(np.nanmin(fg2)),float(np.nanmedian(fg2)),float(np.nanmax(fg2))],closest_after=float(min(bvh.find_nearest(Vector(p))[3] for p in Q)))
    for kk in group: print("   piece %d closest to a surface %.4f, inside count %d"%(kk,min(bvh.find_nearest(Vector(p))[3] for p in Q[lab[m]==kk]),sum(1 for p in Q[lab[m]==kk] if (lambda r:(r[0] is not None and (Vector(r[0])-Vector(p)).dot(Vector(r[1]))>0))(bvh.find_nearest(Vector(p))))))
    print(name,rep[name])
    # the shell's total rigid motion, as R about the origin plus t
    Rt=tot; t=Q.mean(0)-Qs.mean(0)@Rt.T
    moves.append((m,Rt,np.zeros(3),t)); S[m]=Q; SNR[:]=[sn]
groups=[]
for a,b in ((117,111),(118,112)):
    groups.append(((a,b),'upper shell %s'%('right' if S[lab==a][:,0].mean()<0 else 'left')))
if os.environ.get('MIRROR','1')=='1':
    # turn the right shell, then give the left one the exact mirror image (x -> -x) so both sides match
    (gr,nr_),(gl,nl)=sorted(groups,key=lambda g:g[1]!='upper shell '+os.environ.get('FITSIDE','right') and 1 or 0)
    turn(gr,nr_); mr,Rr,_,tr_=moves[-1]
    ml=np.isin(lab,gl); M=np.diag([-1.,1,1])
    corr=cKDTree(S0[mr]*[-1,1,1]).query(S0[ml])[1]
    S[ml]=S[mr][corr]*[-1,1,1]
    Rl=M@Rr@M; tl=S[ml].mean(0)-S0[ml].mean(0)@Rl.T
    # both sides back off together (mirrored) until every vertex of both shells is at least MINC from any surface
    MINC=float(os.environ.get('MINC','0.003')); nrm=SNR[0]; push=0.0
    for _ in range(60):
        c_=min(min(bvh.find_nearest(Vector(p))[3] for p in S[mr]),min(bvh.find_nearest(Vector(p))[3] for p in S[ml]))
        if c_>=MINC: break
        S[mr]+=nrm*0.0005; S[ml]+=nrm*[-1,1,1]*0.0005; push+=0.0005
    tr_=tr_+nrm*push; moves[-1]=(mr,Rr,np.zeros(3),tr_); tl=tl+nrm*[-1,1,1]*push; moves.append((ml,Rl,np.zeros(3),tl))
    rep[nr_]['backed_off']=push; print('both shells backed off %.4f m to clear %.3f m'%(push,MINC))
    cl=np.array([bvh.find_nearest(Vector(p))[3] for p in S[ml]])
    rep[nl]=dict(mirror_of=nr_,closest_after=float(cl.min()),face_to_nearest_after=[float(x) for x in np.percentile([bvh.find_nearest(Vector(p))[3] for p in S[ml&(lab==gl[0])]],[0,50,100])])
    print(nl,rep[nl])
else:
    for grp,nm in groups: turn(grp,nm)
# small lower shells: report, turn if standing off
for a in (98,99,45,46,48,49,94,95):
    m=lab==a; g=np.nanmedian([back(p)[0] for p in S[m]]); print('small piece %d gap behind median %.4f'%(a,g))
# strings/tassel tops follow each shell with a smooth falloff; shells and heart excluded
fixed=np.isin(lab,(117,118,111,112,83,57))
for m,R,piv,t in moves:
    d,_=cKDTree(S0[m]).query(S0[~fixed]); w=np.exp(-(d/SIGMA)**2)[:,None]
    P=S0[~fixed]; tgt=(P-piv)@R.T+piv+t
    S[~fixed]=S[~fixed]+w*(tgt-P)
lg=0; worstpair=None
for a,b,d0 in pairs:
    dd=abs(cKDTree(S[lab==b]).query(S[lab==a])[0].min()-d0)
    if dd>lg: lg,worstpair=dd,(int(a),int(b))
print('largest link-gap change against the original %.5f m (pieces %s)'%(lg,worstpair))
mir=0
for kk in ks:
    m=lab==kk; cc=S[m].mean(0)
    for kb in ks:
        mb=lab==kb; cb=S[mb].mean(0)
        if kb!=kk and abs(S0[m].mean(0)[0]+S0[mb].mean(0)[0])<2e-3 and abs(cc[0])>0.01 and np.linalg.norm(S0[m].mean(0)[[1,2]]-S0[mb].mean(0)[[1,2]])<0.003: mir=max(mir,np.abs(cc[[1,2]]-cb[[1,2]]).max(),abs(cc[0]+cb[0]))
print('mirrored piece pairs: largest left/right difference %.5f m'%mir)
nearall=np.array([bvh.find_nearest(Vector(p))[3] for p in S]); print('closest any chain vertex to a surface %.4f m'%nearall.min())
for kk,nm in ((83,'heart'),(57,'heart back'),(117,'upper shell'),(98,'small shell'),(45,'small bar'),(104,'long tassel'),(58,'short tassel'),(21,'string')):
    m=lab==kk; g=[back(p) for p in S[m]]; gg=np.array([x[0] for x in g]); wh={x[2] for x in g if x[2]}
    print('part %-12s piece %3d: off the surface behind min %.4f median %.4f (on %s); nearest %.4f'%(nm,kk,np.nanmin(gg) if (~np.isnan(gg)).any() else np.nan,np.nanmedian(gg) if (~np.isnan(gg)).any() else np.nan,','.join(sorted(wh)) or 'nothing straight behind',nearall[m].min()))
me=N.data
for i,p in zip(idx,S): me.vertices[int(i)].co=p
me.update()
rep.update(link_gap=float(lg),mirror=float(mir),gap=GAP,sigma=SIGMA)
json.dump(rep,open(H+os.environ.get('OUTB','chain4').replace('p1','chain4_p1')+'.json','w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=H+os.environ.get('OUTB','p11')+'.blend',relative_remap=False); print('saved p11.blend')
