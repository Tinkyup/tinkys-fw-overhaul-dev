"""python3 clearlegs.py FILE CD_xxx OUT : the skirt lies on the legs, never in them, in every riding pose.
The riding skirt hangs on the game's eight skirt joints, the shorts, stockings and skin under it go with the thigh. In the run and in the blow the thigh came through the cloth in dark patches with ragged edges (Buccar, Dante, Goliath;
2026-12-30). The finished outfit is watched through the game's own clips, cloth settled as in the game; where legs or legwear come through, the whole thickness of the skirt (cloth, lining, borders and what is sewn on it) moves out by what is
missing, spread softly over a hand's breadth so that no bump shows. Belts, plates and everything that does not hang on the skirt joints stay as they are. Only places change, in every detail level."""
import os,sys,struct,re
import numpy as np,zstandard
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../rider_outfits',HERE+'/../../native12',HERE+'/../../p1rec',HERE+'/../../capework']
import contact as CO,tview
from tview import rider,mounted
from rideredit import slots
from untangle import comps,vn
POSES=(('CD_290','IdleLoop',(.3,.7)),('CD_290','RunLoop',(.05,.2,.4,.6,.8)),('CD_290','Attack1',(.2,.35,.45,.6,.8)),('CD_283','RunLoop',(.1,.35,.6,.85)),('CD_276','Attack1',(.3,.5,.7)))
GAP=.0025;REACH=.035
def run(path,m,out,rounds=4,log=print,cap=.024,soft=.028,cloth=None):
    """cloth: places of the skirt's points, for the men, whose skirt hangs on the hip and the thighs like the game's own (Lysander) and can't be told by its joints"""
    b=rider(m,path);seen=[];sk=b.skin
    def grab(W):seen.append(np.array(W));return sk(W)
    b.skin=grab
    for arm,cn,fr in POSES:
        tview.TUNE_FOR=CO.tune(arm)
        try:mounted(b,m,CO.P,arm,cn,list(fr))
        except Exception as x:log(m,arm,cn,'no clip',repr(x)[:60])
    tview.TUNE_FOR=lambda m:None;b.skin=sk;b.prep();V0=b.V.copy();F=b.F[(b.F[:,0]!=b.F[:,1])&(b.F[:,1]!=b.F[:,2])&(b.F[:,0]!=b.F[:,2])];nm=[b.name[j] for j in b.sl]
    sh=lambda p:(b.Wt*np.array([bool(re.search(p,x)) for x in nm])[b.I]).sum(1)
    skw,leg,arm=sh('Jnt_C_Skirt[A-H]'),sh('Leg|Knee|Hip'),sh('Arm|Hand|Finger|Wrist|Thumb|Shoulder|Head|Neck')
    used=np.zeros(len(V0),bool);used[F]=True;cp=comps(V0,F);n=cp.max()+1;c=np.bincount(cp[used],minlength=n);mean=np.bincount(cp[used],skw[used],n)/np.maximum(c,1);Q_=mean>.12;own=np.zeros(len(V0),bool)
    if cloth is not None and len(cloth):
        cloth,legs=cloth;kd=lambda X,r:cKDTree(np.asarray(X,float)).query(V0,distance_upper_bound=r)[0]<r;nr=kd(cloth,.0004)&used&~kd(legs,.0004);z=np.bincount(cp[used],nr[used],n)/np.maximum(c,1);own=nr&(V0[:,1]<1.02);Q_=Q_|(z>.60)
    S=used&(Q_[cp]|own)&(arm<.05)&(V0[:,1]<1.15)
    I=used&(mean[cp]<.02)&(~np.zeros(len(V0),bool) if cloth is None else kd(legs,.0004))&~Q_[cp]&~own&(leg>.85)&(V0[:,1]<1.02)&(V0[:,1]>.45)
    lt=np.zeros(n);np.maximum.at(lt,cp[I],V0[I,1]);sp=np.zeros(n);lo=np.full(n,9.);np.minimum.at(lo,cp[I],V0[I,1]);I&=(lt-lo)[cp]>.10   # legs, shorts, stockings: not the studs and buckles
    if cloth is not None:
        log('  cloth points',len(cloth),'found',int(nr.sum()),'S',int(S.sum()),'I',int(I.sum()))
    if S.sum()<(30 if cloth is not None else 200) or I.sum()<50:log(m,'no skirt on the skirt joints');return None
    A=[W[b.sl]@b.inv for W in seen];_,ix=np.unique(V0.round(5),axis=0,return_inverse=True);ix=ix.ravel();N0=vn(V0,F,ix);side=np.where(V0[:,0]>=0,1,-1)
    ctr=np.array([0,0,0.]);rad=V0*[1,0,1];rad/=np.maximum(np.linalg.norm(rad,axis=1,keepdims=True),1e-9);f=F[S[F].all(1)&(((N0*rad).sum(1)>.05)[F]).all(1)];o=np.unique(f);inn=np.flatnonzero(I)
    if len(o)<(15 if cloth is not None else 100):log(m,'skirt has few outward faces',len(o));return None
    # the outermost sheet of the skirt only decides nothing: every outward sheet is looked at, the innermost needs the most
    P=V0.copy();tot=[];H=np.zeros(len(P));Xs=[]
    for M in A:
        T=np.einsum('nk,nkij->nij',b.Wt,M[b.I]);Xs.append(T)
    fr=np.unique(np.r_[o,inn])
    for r in range(rounds):
        D=np.zeros(len(P));cnt=0;worst=0.
        for T in Xs:
            Q=np.einsum('nij,nj->ni',T[:,:3,:3],P)+T[:,:3,3];x=np.cross(Q[f[:,1]]-Q[f[:,0]],Q[f[:,2]]-Q[f[:,0]]);N=np.zeros((ix.max()+1,3))
            for k in range(3):np.add.at(N,ix[f[:,k]],x)
            N=N[ix];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);NI=vn(Q,F,ix)
            C=Q[f].mean(1);fn=x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);t=cKDTree(C);d,k=t.query(Q[inn],k=6,distance_upper_bound=REACH+.02)
            for c_ in range(6):
                z=np.flatnonzero(np.isfinite(d[:,c_]))
                if not len(z):continue
                fk=k[z,c_];tr=f[fk];p=Q[inn[z]];s=((p-Q[tr[:,0]])*fn[fk]).sum(1);foot=p-s[:,None]*fn[fk];a,b_,e=Q[tr[:,0]],Q[tr[:,1]],Q[tr[:,2]];v0,v1,v2=b_-a,e-a,foot-a;d00,d01,d11,d20,d21=[(i*j).sum(1) for i,j in((v0,v0),(v0,v1),(v1,v1),(v2,v0),(v2,v1))];den=np.maximum(d00*d11-d01*d01,1e-14);v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den
                bad=(v>-.15)&(w>-.15)&(v+w<1.15)&(s>-GAP)&(s<REACH)&((NI[inn[z]]*fn[fk]).sum(1)>.15)
                if bad.any():
                    q=s[bad]+GAP
                    for j in range(3):np.maximum.at(D,tr[bad][:,j],q)
                    cnt+=int((q>GAP+.0005).sum());worst=max(worst,float(s[bad].max()))
        tot.append((cnt,round(worst*1000,1)))
        if not cnt:break
        D=np.minimum(D,np.maximum(cap-H,0));mv=np.flatnonzero(D>1e-5)
        if not len(mv):break
        al=np.flatnonzero(S);t_=cKDTree(P[mv]);K=min(60,len(mv));d,k=t_.query(P[al],K,distance_upper_bound=.09);d=d.reshape(len(al),-1);k=np.minimum(k.reshape(len(al),-1),len(mv)-1);g=np.exp(-(np.where(np.isfinite(d),d,9)/soft)**2);w=D[mv[k]]*g;h=w.max(1);nn=(N0[mv[k]]*g[:,:,None]).sum(1)
        nn[:,1]*=.35;nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);u,ui=np.unique(ix[al],return_inverse=True);hh=np.zeros(len(u));np.maximum.at(hh,ui,h);h=hh[ui]
        # evened over the neighbours, so that the raised places have no edge
        q_=cKDTree(P[al]).query(P[al],24)[1];h=np.maximum(h*.6,h[q_].mean(1));P[al]+=nn*h[:,None];H[al]+=h
    delta=P-V0;d=bytearray(zstandard.ZstdDecompressor().decompress(open(path,'rb').read(),max_output_size=1<<28));SL=slots(bytes(d));o_=0;mvd=np.flatnonzero(H>1e-6)
    al=np.flatnonzero(S)
    for n_,p,f_,at in b.sh:
        k=len(p);A_,nv,L=SL[n_];assert nv==k;x=delta[o_:o_+k].copy();u=S[o_:o_+k]
        if 'hadow' not in n_ and A_['_p0'][0]==0x518 and len(mvd) and u.any():
            un=np.flatnonzero(~used[o_:o_+k])   # the points of the coarser levels go with the finest level's nearest
            if len(un):dd,j=cKDTree(V0[o_:o_+k][u]).query(V0[o_:o_+k][un]);x[un]=np.where((dd<.02)[:,None],delta[o_:o_+k][np.flatnonzero(u)[j]],0)
            off,st=A_['_p0'][1:3];y=(V0[o_:o_+k]+x).astype('<f4')
            for i in np.flatnonzero(np.abs(x).max(1)>1e-6):d[off+st*i:off+st*i+12]=y[i].tobytes()
        o_+=k
    open(out,'wb').write(zstandard.ZstdCompressor(level=5).compress(bytes(d)));log(m,'legs through the skirt (count, worst mm) per round',tot,'moved',len(mvd),'at most %.0f mm'%(H.max()*1000),flush=True);return tot
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else sys.argv[1])
