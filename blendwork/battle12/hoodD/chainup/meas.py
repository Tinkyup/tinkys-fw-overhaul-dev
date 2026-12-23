"""Credna chain vs its neighbours in motion (env CLIPS comma list or REST, EVERY default 1; the blend opened). Per frame, posed,
the chain's triangles are tested for intersection (BVHTree.overlap) with:
 white = the white armour plates of the back plate (CD_414a_Dress faces whose Credna_BC colour is white, white.npz, with rest
   centre behind the body y>0.08, 1.20<z<1.50, |x|<0.25);
 hood = the hood cloth (robe triangles whose points are all in prepare.check_hood's hood spans);
 banner = the rest of the robe (stole/banner, chain excluded);
 belt = faces at belt level behind the body (Dress/Add/Keep with rest centre y>0.06, z<1.17), against the tassel pieces only.
A crossing pair: the chain triangle cuts the other surface. Its depth = the smaller of the two sides' largest distances of the
chain triangle's points to the other triangle's plane (how far the chain pokes through). Per surface: frames with any crossing,
largest depth, pieces involved; and the closest chain-to-surface distance over the clip (min clear). Heart under hood: heart/drop
points hidden by hood cloth seen from behind (Spine2 frame, 0/+-30 deg, 15 deg up). Links: largest opening of chain piece pairs
that touch at rest (closer than 5 mm), as chaingap5.py. One MEAS line per clip."""
exec(open('/home/claude/deliver195/native12/credna-up/common.py').read())
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
import json
WH=np.load('/home/claude/deliver195/native12/credna-up/white.npz')['white']
Dv,Dt=M0['Credna • CD_414a_Dress']; Dc=Dv[np.array(Dt)].mean(1)
WSEL=WH&(Dc[:,1]>0.08)&(Dc[:,2]>1.2)&(Dc[:,2]<1.5)&(np.abs(Dc[:,0])<0.25)
WT=[t for t,s in zip(Dt,WSEL) if s]
PT=[t for t,s,w in zip(Dt,(np.abs(Dc[:,0])>0.11)&(Dc[:,2]>1.30),WH) if s and not w]
BT=M0['Credna • CD_414a_Body'][1]
BSEL={}
for nm in ('Credna • CD_414a_Dress','Credna • CD_414a_Add','Credna • CD_414a_Keep'):
    V,t=M0[nm]; c=V[np.array(t)].mean(1); BSEL[nm]=[x for x,s in zip(t,(c[:,1]>0.06)&(c[:,2]<1.17)) if s]
TASSP=(45,46,48,49,58,59,104,105,106,107,61,62,63,64,21,22,23,24,47,50,94,95,98,99)
HEARTP=(57,82,83,96,97,44,108)
gidx=np.full(len(T),-1); gidx[np.flatnonzero(T)]=np.arange(T.sum())
CT=[t for t in M0[RN][1] if T[t[0]]]; CTl=np.array([lab[gidx[t[0]]] for t in CT]); CTT=[t for t,l in zip(CT,CTl) if l in TASSP]; CTTl=[l for l in CTl if l in TASSP]
HEART=np.isin(lab,HEARTP)
pairs=[]; ks=np.unique(lab)
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        d,_=cKDTree(P0[lab==b]).query(P0[lab==a])
        if d.min()<0.005: pairs.append((a,b,d.min()))
def cross(Pc,ct,ctl,Ps,st_):
    A=BVHTree.FromPolygons([Vector(p) for p in Pc],ct); B=BVHTree.FromPolygons([Vector(p) for p in Ps],st_)
    ov=A.overlap(B); dep=0.0; pcs=set()
    for i,j in ov:
        Q=Ps[list(st_[j])]; n=np.cross(Q[1]-Q[0],Q[2]-Q[0]); nn=np.linalg.norm(n)
        if nn<1e-12: continue
        n/=nn; d=(Pc[list(ct[i])]-Q[0])@n; dep=max(dep,min(d.max(),-d.min())); pcs.add(int(ctl[i]))
    mc=min(B.find_nearest(Vector(p))[3] if B.find_nearest(Vector(p))[0] is not None else 9 for p in Pc[np.unique(np.array(ct).ravel())][::3])
    return len(ov),dep,pcs,mc
out=[]
for clip in os.environ['CLIPS'].split(','):
    if clip=='REST': Zn=1
    else: Z=np.load(H+'clips/'+clip+'.npz'); JI={n:i for i,n in enumerate(Z['joints'])}; Zn=len(Z['names'])
    S={k:dict(f=0,dep=0.0,pcs={},mc=9.0) for k in ('white','hood','banner','belt','pauldron','body')}; fr=0; hh=0; hhm=0; link=-1; linkf=None
    for f in range(0,Zn,int(os.environ.get('EVERY','1'))):
        if clip=='REST': rest()
        else: pose(Z['D'][f].astype(float),JI)
        M=meshes(); RVp=M[RN][0]; P=RVp[T]; fr+=1; Dp=M['Credna • CD_414a_Dress'][0]
        ap=[];at=[]
        for nm,sel in BSEL.items():
            V,_=M[nm]; o=len(ap); ap+=list(V); at+=[tuple(o+i for i in x) for x in sel]
        for key,(ct,ctl,Ps,st_) in dict(white=(CT,CTl,Dp,WT),hood=(CT,CTl,RVp,HOODT),banner=(CT,CTl,RVp,STOLET),belt=(CTT,CTTl,np.array(ap),at),pauldron=(CT,CTl,Dp,PT),body=(CT,CTl,M['Credna • CD_414a_Body'][0],BT)).items():
            n,dep,pcs,mc=cross(RVp,ct,ctl,Ps,st_); s=S[key]; s['mc']=min(s['mc'],mc)
            if n:
                s['f']+=1; s['dep']=max(s['dep'],dep)
                for k in pcs: s['pcs'][k]=s['pcs'].get(k,0)+1
        BH=BVHTree.FromPolygons([Vector(p) for p in RVp],HOODT)
        pb=rig.pose.bones['Jnt_C_Spine2']; Rb=np.array(rig.matrix_world.to_3x3())@np.array(pb.matrix.to_3x3())@np.linalg.inv(np.array(pb.bone.matrix_local.to_3x3()))
        h=0
        for az in (0,30,-30):
            a=np.radians(az); dv=Vector(Rb@np.array([np.sin(a)*np.cos(np.radians(15)),np.cos(a)*np.cos(np.radians(15)),np.sin(np.radians(15))]))
            h+=sum(1 for p in P[HEART][::2] if BH.ray_cast(Vector(p)+dv*0.001,dv,0.5)[0] is not None)
        if h: hh+=1; hhm=max(hhm,h)
        for a,b,d0 in pairs:
            d,_=cKDTree(P[lab==b]).query(P[lab==a]); o_=d.min()-d0
            if o_>link: link=float(o_); linkf=(f,int(a),int(b))
    r=dict(blend=os.path.basename(bpy.data.filepath),clip=clip,frames=fr,heart_under_hood=hh,heart_max=hhm,link_mm=link*1000,link_at=linkf,**{k:dict(frames=v['f'],depth_mm=v['dep']*1000,minclear_mm=v['mc']*1000,pieces=dict(sorted(v['pcs'].items(),key=lambda kv:-kv[1])[:8])) for k,v in S.items()})
    print('MEAS '+json.dumps(r),flush=True)
