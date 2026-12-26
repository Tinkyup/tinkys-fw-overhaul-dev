"""The last step of an outfit whose skirt is laid round the legs: the cloth behind the hip sits in the saddle, in front of its raised back, as on the game's own mounted outfits. A full skirt, a fur or a
sash reached through that back, and the saddle showed as spots in the cloth. Every column of cloth behind the hip is pressed towards the body as far as its outermost layer needs, all layers in proportion,
so that none comes through another; above the saddle's back the cloth gets its fullness back over a hand's breadth.
python3 settle.py DIR CD_...   works on DIR/CD_xxx.zst in place"""
import os,sys
import numpy as np
from scipy.ndimage import gaussian_filter,minimum_filter,maximum_filter
import tview
from wrap import _depth,upper
ARMS=('CD_290','CD_276','CD_288','CD_285','CD_283')
X0,Y0,SC,NX,NY=-.3,.78,250,150,100   # the map: 4 mm a point
def back(m,b,arms=ARMS):
    """how far back cloth can go in the hip's own space, by height and side: the front of the saddle's back"""
    from contact import P,tune,armours
    sk,h,o=b.skin,b.ix['Jnt_C_Hip'],np.full((NY,NX),-9.);b.skin=lambda W:W.copy();I=np.linalg.inv(b.W0[h])
    for a in arms:
        if a not in armours(m):continue
        tview.TUNE_FOR=tune(a)
        for cn,fr in(('IdleLoop',[.1,.6]),('RunLoop',[.3])):
            try:S=tview.mounted(b,m,P,a,cn,fr,settle=1)
            except AttributeError:continue   # this class has no such clip for the unit
            for W,(T,F),_ in S:
                A=np.linalg.inv(W[h]@I);T=T@A[:3,:3].T+A[:3,3]
                k=(T[F][:,:,2].min(1)<-.05)&(T[F][:,:,2].min(1)>-.30)&(np.cross(T[F[:,1]]-T[F[:,0]],T[F[:,2]]-T[F[:,0]])[:,2]>0);z,_=_depth(np.c_[(T[:,0]-X0)*SC,(T[:,1]-Y0)*SC,T[:,2]+10],F[k],250,4*NX,0,NY);o=np.maximum(o,np.where(z>0,z-10,-9)[:,:NX])
    b.skin=sk;return o
def settle(m,path,gap=.006,inner=-.05,low=.86,say=True,least=-.095):
    from rideredit import Edit
    b=tview.rider(m,path);e=Edit(m,path);L=back(m,b);y=Y0+(np.arange(NY)+.5)/SC;ok=(L>-.30)&(y[:,None]>low);L=np.where(ok,np.minimum(L+gap,least),-9.)
    names=[n for n in e.sh if 'hadow' not in n];g=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2);g=(g+1/3)/5;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];O=np.full((NY,NX),9.);K={}
    for n in names:
        q=e.sh[n];P=q['P'];k=((e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb|Clavicle')<.3) if 'Body' in n else (e.on(n,'Hip|Leg1|Cloth|Skirt')>.5))&(upper(e,n)<.3)&(P[:,2]<.02)&(P[:,1]<1.25)&(P[:,1]>.78);z_=e.pieces(n);m_=min(len(z_),len(P));c_=np.bincount(z_[:m_]);h_=(P[:m_,2]<-.05)&(P[:m_,1]>.78)&(P[:m_,1]<1.25);r_=np.bincount(z_[:m_],k[:m_]&h_,minlength=len(c_))/np.maximum(np.bincount(z_[:m_],h_,minlength=len(c_)),1);k[:m_]=(r_>.5)[z_[:m_]]&(P[:m_,2]<.02)&(P[:m_,1]<1.25)&(P[:m_,1]>.78);K[n]=k;f=e.faces(n,0);f=f[k[f].all(1)]
        if len(f) and 'Body' not in n:p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);j,i=((p[:,1]-Y0)*SC).astype(int),((p[:,0]-X0)*SC).astype(int);u=(j>=0)&(j<NY)&(i>=0)&(i<NX);np.minimum.at(O,(j[u],i[u]),p[u,2])
    O=minimum_filter(O,(5,5));s=np.where((L>-5)&(O<L),(inner-L)/np.maximum(inner-O,1e-3),1.);s0=s.min();need=s.copy()
    s=minimum_filter(s,(3,3))
    for ax,per in((0,5.),(1,9.)):   # runs out over a hand's breadth upwards and to the sides: no ledge above the saddle
        t=s.copy()
        for d in range(1,40):
            for g_ in((d,) if ax==0 else(d,-d)):r=np.ones_like(s);z=slice(max(g_,0),None) if g_>0 else slice(None,g_);w=slice(None,-g_) if g_>0 else slice(-g_,None);r[(z,) if ax==0 else(slice(None),z)]=s[(w,) if ax==0 else(slice(None),w)];t=np.minimum(t,r+d/SC*per)
        s=t
    s=np.minimum(gaussian_filter(s,(3,3)),need)
    c=0
    for n,k in K.items():
        q=e.sh[n];P=q['P'];v=np.flatnonzero(k&(P[:,2]<inner));q['done'][:]=False
        if not len(v):continue
        fy=np.clip((P[v,1]-Y0)*SC-.5,0,NY-1.001);fx=np.clip((P[v,0]-X0)*SC-.5,0,NX-1.001);j,i=fy.astype(int),fx.astype(int);a,h=fy-j,fx-i;t=(s[j,i]*(1-h)+s[j,i+1]*h)*(1-a)+(s[j+1,i]*(1-h)+s[j+1,i+1]*h)*a;t=np.where(P[v,1]<Y0,1,t);z=inner+(P[v,2]-inner)*t;w=np.abs(z-P[v,2])>1e-5
        P[v[w],2]=z[w];q['done'][v[w]]=True;c+=w.sum()
    if say:print(m,'behind the hip pressed to %.2f, %d vertices'%(s0,c))
    if c:e.save(path)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.starmap(settle,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
