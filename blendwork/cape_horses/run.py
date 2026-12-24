"""Cases and measure. sink(): share of the cape (seen from behind, the back corners and above, rider and tail left out) that lies up to 25 cm behind the
surface of the mount or its armour, i.e. where the horse shows through the cape."""
import sys,os,re,functools,numpy as np
from numba import njit
from capesim import *
VIEWS=[(180,0),(140,15),(220,15),(180,45),(100,5),(260,5)]
@njit(cache=True)
def zras(Q,F,H,Wd,sc,zb):
    for t in range(len(F)):
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H/2-y0*sc;y1=H/2-y1*sc;y2=H/2-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:zb[y,x]=z
def rot(yaw,pitch):
    a,p=np.radians(yaw),np.radians(pitch);Ry=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]);return Rx@Ry
CAND=os.environ.get('CAND')   # a candidate model file to measure in place of the pack's
@functools.lru_cache(6)
def body(m):
    b=Body(m,CAND if CAND and os.path.basename(CAND).startswith(m+'.') else None);b.prep();return b
KS=6;H,RES=160,56
CACHE=os.environ.get('CAPE_CACHE','/tmp/w/geo/')
@functools.lru_cache(40)
def mount_geo(horse,arm,aset,cn):
    """horse poses for every half frame, depth pictures of mount + armour for KS sample frames and VIEWS, their centres; vertices and faces for pictures"""
    f=CACHE+'_'.join((horse,arm,aset,cn))+'.npz'
    if not os.path.exists(f):
        _,c=clip(aset,cn);n=len(c.fr);ks=np.arange(n);h=body(horse);a=body(arm);Wh=h.pose(c,ks);Wa=a.pose(c,ks);cl=Cloth(a,mount=False);sm=samples(n);V=[]
        e=(np.zeros((0,3)),np.zeros((0,3)),np.zeros(0),np.zeros(0,int));A,E,R,T=cols(a,Wa)
        for _ in range(90):cl.run(Wa[0],(A[0],E[0],R,T),e)
        for k in range(n):
            cl.run(Wa[k],(A[k],E[k],R,T),e)
            if k in sm:V.append(np.concatenate([h.skin(Wh[k]),a.skin(cl.out(Wa[k]))]))
        F=np.concatenate([h.F,a.F+len(h.V)]);ctr=Wh[sm][:,h.ix['Jnt_C_Hip'],:3,3]+np.array([0,.25,0]);Z=np.full((len(sm),len(VIEWS),H,H),-1e9)
        for q in range(len(sm)):
            for v,(y,p) in enumerate(VIEWS):zras(np.ascontiguousarray((V[q]-ctr[q])@rot(y,p).T),F,H,H,RES,Z[q,v])
        os.makedirs(CACHE,exist_ok=True);t=f+'.%d.npz'%os.getpid();np.savez(t,Wh=Wh,V=np.array(V,'f4'),F=F,Z=Z.astype('f4'),ctr=ctr);os.replace(t,f)
    z=np.load(f);return z['Wh'],z['Z'],z['ctr'],f
def samples(n):return sorted(set(np.linspace(0,n-1,KS).astype(int).tolist()))
GEN=re.compile(r'Skir|Apro|Hip$|Leg|Arm|Elbow|Hand|Head|Neck|Ear|Hair|Shoulder$')
TAGS=('Mant','Spin','Clav','Cape')
def cape_groups(b,c):
    """the groups that native12/mount_capes.py takes: the first joint hangs from a bone Mant / Spine / Clavicle / Cape, or is named ...__M"""
    o=[]
    for g in range(len(c.groups)):
        i=c.i[np.flatnonzero(c.gid==g)[0]];p=b.par[i]
        if p>0 and (b.name[p][6:10] in TAGS or b.name[i][16:17]=='M'):o.append(g)
    return o
def cape_faces(b,c,gs):
    b.prep();sl=np.zeros(len(b.sl),bool)
    js={int(i) for i,g in zip(c.i,c.gid) if g in gs}
    for i,p in enumerate(b.par):
        if p in js:js.add(i)
    sl=np.isin(b.sl,list(js));w=(b.Wt*sl[b.I]).sum(1);return b.F[(w[b.F]>.3).any(1)],w
DEEP=.25
@njit(cache=True)
def cmpz(zc,zm):
    a=b=g=0;dp=0.;gp=0.
    for y in range(zc.shape[0]):
        for x in range(zc.shape[1]):
            if zc[y,x]>-1e8:
                b+=1;d=zm[y,x]-zc[y,x]
                if .006<d<DEEP:a+=1;dp+=d
                elif -.6<d<=.006:g+=1;gp-=d
    return a,b,dp,g,gp
def sink(Vc,Fc,Z,ctr):
    """(share of cape pixels hidden just behind the mount in %, mean depth cm, mean distance of the rest from the mount behind it cm)"""
    A=B=D=G=P=0
    for v,(y,p) in enumerate(VIEWS):
        zc=np.full((H,H),-1e9);zras(np.ascontiguousarray((Vc-ctr)@rot(y,p).T),Fc,H,H,RES,zc);a,b,d,g,gp=cmpz(zc,Z[v].astype(float));A+=a;B+=b;D+=d;G+=g;P+=gp
    return A/max(B,1)*100,D/max(A,1)*100,P/max(G,1)*100
def capeset(b,c):
    if not hasattr(b,'_cs'):
        gs=cape_groups(b,c);F=cape_faces(b,c,gs)[0] if gs else np.zeros((0,3),int);v,i=np.unique(F,return_inverse=True);b._cs=(gs,F,v,i.reshape(-1,3))
    return b._cs
def case(bm,horse,arm,aset,cn,ovr=None,mcol=None,keep=None,settle=120,tune=None):
    """mcol {bone: [radius, length, axis]} for the horse's colliders; tune(cloth, cape groups) may change the cloth. Per sample frame (sink %, depth cm)"""
    b=body(bm);rc=clip(aset,cn)[0]
    Wh,Z,ctr,gf=mount_geo(horse,arm,aset,cn);n=min(len(rc.fr),len(Wh));Wr=b.pose(rc,np.arange(n));h=body(horse);c=Cloth(b,ovr);gs,Fc,vi,Fi=capeset(b,c)
    if not len(Fc):return None
    if tune:tune(c,gs)
    A,E,R,T=cols(b,Wr);a,e,r,t=cols(h,Wh,mcol);sm=samples(len(Wh));res=[];K=[]
    for _ in range(settle):c.run(Wr[0],(A[0],E[0],R,T),(a[0],e[0],r,t))
    for k in range(n):
        c.run(Wr[k],(A[k],E[k],R,T),(a[k],e[k],r,t))
        if k in sm:
            o=c.out(Wr[k]);q=sm.index(k);res.append(sink(skin_(o[b.sl]@b.inv,b.V[vi],b.I[vi],b.Wt[vi]),Fi,Z[q],ctr[q]))
            if keep:K.append((b.skin(o),Fc,None,None,ctr[q],q))
    if keep:
        z=np.load(gf);K=[(v,f,z['V'][q].astype(float),z['F'],ct) for v,f,_,_,ct,q in K];return res,K,b
    return res
