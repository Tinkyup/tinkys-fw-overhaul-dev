"""Experiment, not used by any build step. python3 untangle.py FILE CD_xxx [OUT] : layers of cloth stay in their order in every riding pose. What lies outside in the bind pose (skirt over shorts over skin, belt over skirt) is watched through the
clips of several mounted classes, cloth settled as in the game; where an inner layer comes through, the outer one moves out by what is missing, smoothly over 1 to 2 cm, and what still fails draws the
inner one in where it is covered. Only positions change (all detail levels)."""
import os,sys,struct
import numpy as np,zstandard
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../rider_outfits',HERE+'/../../native12',HERE+'/../../p1rec',HERE+'/../../capework']
import contact as CO,tview
from tview import rider,mounted
from rideredit import slots
import re
POSES=(('CD_290','IdleLoop',(.3,)),('CD_290','RunLoop',(.2,.6)),('CD_290','Attack1',(.3,.45,.7)),('CD_286','IdleLoop',(.3,)),('CD_283','RunLoop',(.1,.6)),('CD_276','RunLoop',(.35,)))
GAP=.0018;LEG=re.compile('Hip|Leg|Knee|Spine1|Cloth|Skirt|Cape|Mant');ARM=re.compile('Arm|Hand|Finger|Wrist|Thumb|Elbow|Shoulder|Head|Neck')
def comps(V,F):
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    _,ix=np.unique(V.round(5),axis=0,return_inverse=True);ix=ix.ravel();f=ix[F];k=ix.max()+1;return connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(k,k)))[1][ix]
def vn(V,F,ix):
    x=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros((ix.max()+1,3))
    for c in range(3):np.add.at(N,ix[F[:,c]],x)
    N=N[ix];return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def run(path,m,out,rounds=3,log=print):
    b=rider(m,path);seen=[]
    sk=b.skin
    def grab(W):seen.append(np.array(W));return sk(W)
    b.skin=grab
    for arm,cn,fr in POSES:
        tview.TUNE_FOR=CO.tune(arm)
        try:mounted(b,m,CO.P,arm,cn,list(fr))
        except Exception as x:log(m,arm,cn,'no clip',repr(x)[:60])
    b.skin=sk;b.prep();V0=b.V.copy();F=b.F[(b.F[:,0]!=b.F[:,1])&(b.F[:,1]!=b.F[:,2])&(b.F[:,0]!=b.F[:,2])];nm=np.array([bool(LEG.search(b.name[j])) for j in b.sl]);ar=np.array([bool(ARM.search(b.name[j])) for j in b.sl])
    lw=(b.Wt*nm[b.I]).sum(1);aw=(b.Wt*ar[b.I]).sum(1);used=np.zeros(len(V0),bool);used[F]=True;zone=used&(lw>.4)&(aw<.2)&(V0[:,1]>.42)&(V0[:,1]<1.22)
    A=[W[b.sl]@b.inv for W in seen];cp=comps(V0,F);_,ix=np.unique(np.c_[V0.round(5)],axis=0,return_inverse=True);ix=ix.ravel()
    # outward side of every sheet
    N0=vn(V0,F,ix);side=np.where(V0[:,0]>=0,1,-1);J=np.stack([b.W0[b.ix['Jnt_L_'+k]][:3,3] for k in('Foot','Leg2','Leg1')]);t=np.clip((V0[:,1]-.80)/.10,0,1);cx=side*np.interp(V0[:,1],J[:,1],J[:,0])*(1-t);cz=np.interp(V0[:,1],J[:,1],J[:,2])*(1-t);rad=np.stack([V0[:,0]-cx,0*cx,V0[:,2]-cz],1);rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-9)
    # normals of sheets: per face corner welding would mix front and back at the rims only
    outw=zone&((N0*rad).sum(1)>.25);v=np.flatnonzero(outw)
    if len(v)<50:return 0
    fo=F[outw[F].all(1)];ctr=V0[fo].mean(1);ids,c=np.unique(cp[v],return_counts=True);big=ids[c>25]
    body=np.concatenate([np.full(k,'Body' in n) for n,k in [(n,len(p)) for n,p,_,_ in b.sh]]) if hasattr(b,'sh') else np.zeros(len(V0),bool)
    def layer(i):f=fo[cp[fo[:,0]]==i];return f
    # order in the bind pose
    OK={}
    def _over(a,c,sg):
        d,k=cKDTree(V0[c]).query(V0[a],6);h=((V0[a][:,None]-V0[c][k])*N0[c][k]).sum(2).mean(1)*sg;return h>0
    pairs=[];LV={i:v[cp[v]==i] for i in big};T0={i:cKDTree(V0[LV[i]]) for i in big}
    for i in big:
        for j in big:
            if i==j:continue
            a=LV[i];d,k=T0[j].query(V0[a],distance_upper_bound=.03);z=np.isfinite(d)
            if z.sum()<12:continue
            q=LV[j][k[z]];al=(N0[a[z]]*N0[q]).sum(1)>.4;s=((V0[a[z]]-V0[q])*N0[q]).sum(1)
            if al.sum()<12:continue
            s=s[al];
            if np.median(s)>.0012 and (s>0).mean()>.6:   # i lies over j; where the two cross (a sash over and under a belt) only where it does so in the bind pose
                al_=(s>0).mean()>.9;pairs.append((i,j));OK[i,j]=None if al_ else (_over(LV[i],LV[j],1),_over(LV[j],LV[i],-1))
    rig={}
    for i in big:
        x=V0[(cp==i)&used]
        if np.linalg.norm(np.ptp(x,axis=0))<.17:n=N0[LV[i]].mean(0);rig[i]=n/max(np.linalg.norm(n),1e-9)
    P=V0.copy();tot=[];best=None
    for r in range(rounds):
        D=np.zeros(len(P));In=np.zeros(len(P));worst=0;cnt=0
        for M in A:
            X=np.einsum('nk,nkij->nij',b.Wt,M[b.I]);Q=np.einsum('nij,nj->ni',X[:,:3,:3],P)+X[:,:3,3];N=vn(Q,F,ix)
            tr={}
            for i,j in pairs:
                a,c=LV[i],LV[j]
                for k in(i,j):
                    if k not in tr:tr[k]=cKDTree(Q[LV[k]])
                # points of the inner layer in front of the outer one
                d,k=tr[i].query(Q[c],distance_upper_bound=.022);z=np.flatnonzero(np.isfinite(d));q=a[k[z]];x=Q[c[z]]-Q[q];s=(x*N[q]).sum(1);lat=np.linalg.norm(x-s[:,None]*N[q],axis=1);bad=(s>-GAP)&(lat<.010)&((N[q]*N[c[z]]).sum(1)>.2)&(True if OK[i,j] is None else OK[i,j][1][z]);z,q,s=z[bad],q[bad],s[bad]+GAP
                np.maximum.at(D,q,s);np.maximum.at(In,c[z],s);cnt+=int((s>GAP+.0005).sum());worst=max(worst,s.max() if len(s) else 0)
                d,k=tr[j].query(Q[a],distance_upper_bound=.022);z=np.flatnonzero(np.isfinite(d));q=c[k[z]];x=Q[a[z]]-Q[q];s=(x*N[q]).sum(1);lat=np.linalg.norm(x-s[:,None]*N[q],axis=1);bad=(s<GAP)&(lat<.010)&((N[q]*N[a[z]]).sum(1)>.2)&(True if OK[i,j] is None else OK[i,j][0][z]);z,s=z[bad],GAP-s[bad]
                np.maximum.at(D,a[z],s)
        tot.append((cnt,round(worst*1000,1)))
        if not cnt:break
        sm=np.isin(cp,list(rig));D=np.minimum(D,np.where(sm,.012,np.maximum(.005-np.linalg.norm(P-V0,axis=1),0)));last=r==rounds-1;   # wide cloth and plates give way a little and over a wide stretch, small things as much as they need
        W_=In if last else D;W_=np.minimum(W_,.004) if last else W_
        # spread: a hill of 1.5 cm round every raised point, the same for front, back and rim of the sheet
        mv=np.flatnonzero(W_>1e-5);move=np.zeros((len(P),3))
        for i in np.unique(cp[mv]):
            s_=mv[cp[mv]==i];al=np.flatnonzero((cp==i)&used);t_=cKDTree(P[s_]);d,k=t_.query(P[al],min(60,len(s_)),distance_upper_bound=.09);d=d.reshape(len(al),-1);k=np.minimum(k.reshape(len(al),-1),len(s_)-1);w=np.where(np.isfinite(d),W_[s_[k]]*np.exp(-(np.where(np.isfinite(d),d,1)/.040)**2),0);h=w.max(1);n=(N0[s_[k]]*np.maximum(w,1e-12)[:,:,None]).sum(1);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            if i in rig:h=np.full(len(al),0. if last else np.percentile(W_[al][outw[al]],85) if outw[al].any() else 0.);n=np.broadcast_to(rig[i],(len(al),3))   # a buckle, a pendant, a plate moves as a whole
            u,ui=np.unique(ix[al],return_inverse=True);hh=np.zeros(len(u));np.maximum.at(hh,ui,h);move[al]=n*hh[ui][:,None]
        P=P+(-move if last else move)
    delta=P-V0
    # all detail levels: the coarser ones follow the nearest point of the finest
    d=bytearray(zstandard.ZstdDecompressor().decompress(open(path,'rb').read(),max_output_size=1<<28));S=slots(bytes(d));o=0;mvd=np.flatnonzero(np.abs(delta).max(1)>1e-6)
    if len(mvd):
        for n,p,f,at in b.sh:
            k=len(p);A_,nv,L=S[n];assert nv==k,(n,nv,k);x=delta[o:o+k].copy();u=used[o:o+k]
            if A_['_p0'][0]==0x518 and np.abs(x).max()>1e-6:
                rest=np.flatnonzero(~u)
                if len(rest):t_=cKDTree(V0[o:o+k][u]);dd,j=t_.query(V0[o:o+k][rest]);x[rest]=np.where((dd<.02)[:,None],x[np.flatnonzero(u)[j]],0)
                off,st=A_['_p0'][1:3];y=(V0[o:o+k]+x).astype('<f4');z=np.lib.stride_tricks.as_strided(np.frombuffer(d,np.uint8,offset=off),(k,st),(st,1))
                for i in np.flatnonzero(np.abs(x).max(1)>1e-6):d[off+st*i:off+st*i+12]=y[i].tobytes()
            o+=k
    open(out,'wb').write(zstandard.ZstdCompressor(level=5).compress(bytes(d)));log(m,'layers',len(pairs),'points through (count, worst mm) per round',tot,'moved',len(mvd),flush=True);return tot
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else sys.argv[1])
