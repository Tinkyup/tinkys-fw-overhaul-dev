"""Pictures of a designed outfit with everything the game file holds: full-size colour picture, normal picture (folds, seams, reliefs), metal and cloth, standing or on its mount.
python3 view.py OUT.jpg stand|ARMOUR spec... : spec = CD_003 (the game's own) or CD_003:FILE. Options by environment: VS (yaw,pitch;...), SC (pixels per metre), WD, H, OFF (x,y,z of the centre from the hip), CLIP, FR"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../rider_outfits']
_a=sys.argv[:];sys.argv=['x','/tmp/x']
import contact as CO
from tview import *
import tview,bntxtex as X
from rideredit import slots,raw,unpack
sys.argv=_a
@njit(cache=True)
def ras3(Q,F,UV,mat,bc,nm,mu,col,H,Wd,sc,zb,img,N,T,sg,idb):
    th,tw=bc.shape[:2];th//=max(1,mat.max()+1)   # the pictures of the other materials stand below the first one
    for t in range(len(F)):
        if mat[t]==-2:continue
        i,j,k=F[t];x0,y0,z0=Q[i];x1,y1,z1=Q[j];x2,y2,z2=Q[k]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H/2-y0*sc;y1=H/2-y1*sc;y2=H/2-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if den>-1e-9:continue   # seen from behind: the game does not draw it
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z<=zb[y,x]:continue
                zb[y,x]=z;idb[y,x]=mat[t];n=np.empty(3);tt=np.empty(3)
                for q in range(3):n[q]=a*N[i,q]+b*N[j,q]+c*N[k,q];tt[q]=a*T[i,q]+b*T[j,q]+c*T[k,q]
                n/=np.sqrt((n*n).sum())+1e-9;me=0.;ro=.7
                if mat[t]<0:p0,p1,p2=col
                else:
                    u=a*UV[i,0]+b*UV[j,0]+c*UV[k,0];v=a*UV[i,1]+b*UV[j,1]+c*UV[k,1];iy=int((v%1.)*th)%th+mat[t]*th;ix=int((u%1.)*tw)%tw;p0=float(bc[iy,ix,0]);p1=float(bc[iy,ix,1]);p2=float(bc[iy,ix,2]);me=mu[iy,ix,0]/255.;ro=mu[iy,ix,1]/255.
                    nx=nm[iy,ix,0]/127.5-1;ny=nm[iy,ix,3]/127.5-1;tt-=n*(tt*n).sum();tt/=np.sqrt((tt*tt).sum())+1e-9;s=sg[i]
                    bb=np.array([n[1]*tt[2]-n[2]*tt[1],n[2]*tt[0]-n[0]*tt[2],n[0]*tt[1]-n[1]*tt[0]])*s;nz=np.sqrt(max(1-nx*nx-ny*ny,.05));n=tt*nx+bb*ny+n*nz;n/=np.sqrt((n*n).sum())+1e-9
                d=n[0]*-.35+n[1]*.45+n[2]*.82;d=max(0.,d);w=min(max((d-.30)/.35,0.),1.);w=w*w*(3-2*w);sh=.60+.28*w+.30*d
                hx=n[0]*-.18+n[1]*.24+n[2]*.954;sp=max(0.,hx)**(60. if me>.5 else 14.)*(.75 if me>.5 else .10*(1-ro))
                if me>.5:sh*=.80+.30*max(0.,n[1]*.6+n[2]*.4)
                img[y,x,0]=min(255.,p0*sh+sp*(p0*.6+70));img[y,x,1]=min(255.,p1*sh+sp*(p1*.6+70));img[y,x,2]=min(255.,p2*sh+sp*(p2*.6+70))
def outfit(m,path=None):
    b=rider(m,path);d=bytes(b.d);_,t=X.textures(path or mpath(m));ALSO={'Mat_CDAcc':('DA_','CDAcc_'),'Mat_Acc':('CDAcc_','DA_'),'Mat_DressAcc':('CDAcc_','DA_'),'Mat_CDJewel':('DJ_',),'Mat_Prop':('EvilArm_',),'Mat_Dress_Mant':(m+'_Mant_',)};use=[m+'_']
    S_=slots(d);T=[];g=[];mt=[]
    for n,k in b.parts:A,nv,_=S_[n];q,w=unpack(np.ascontiguousarray(raw(d,A['_t0'],nv,4)));T.append(q);g.append(np.where(w==3,-1.,1.));e=n.split('__')[-1];o=next((q[:-2] for z in ALSO.get(e,()) for q in t if q.startswith(z) and q.endswith('_BC')),None);use+=[o] if o and o not in use else [];mt.append(np.full(k,0 if e in('Mat_Dress','Mat_Far') else -2 if 'Gradation' in e else use.index(o) if o else -1))
    flat=lambda u,c:np.broadcast_to(np.uint8([127,127,255,255] if c=='NM' else [0,179,255,255]),X.rgb(t[u+'BC']).shape);p=[[X.rgb(t[u+c]) if u+c in t else flat(u,c) for u in use] for c in('BC','NM','MU')];h,w=p[0][0].shape[:2]
    b.pic=[np.ascontiguousarray(np.concatenate([x if x.shape[:2]==(h,w) else x[np.arange(h)*x.shape[0]//h][:,np.arange(w)*x.shape[1]//w] for x in l])) for l in p]
    b.T0=np.concatenate(T);b.sg=np.concatenate(g);b.mat=np.concatenate(mt);b.shp=np.concatenate([np.full(k,i) for i,(n,k) in enumerate(b.parts)])
    if os.environ.get('HIDE'):   # shapes left out, or shape/height range of the bind pose: PartsA
        for i,(n,k) in enumerate(b.parts):
            if os.environ['HIDE'] in n:b.mat[b.shp==i]=-2
    if os.environ.get('LAY'):   # every connected piece in a colour of its own, to see which layer comes through which; new parts and pieces of the outfit alike
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        b.prep();e_=np.zeros(len(b.V));e_[b.F.ravel()]=np.repeat(b.shp,3)[:3*len(b.F)] if len(b.shp)==len(b.F) else 0;ix=np.unique(np.c_[b.V.round(5),e_],axis=0,return_inverse=True)[1].ravel();f=ix[b.F];l=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(ix.max()+1,)*2),False)[1][ix]
        n=l.max()+1;c=np.random.RandomState(3).randint(40,250,(n,1,3)).astype(np.uint8);b.pic=[np.ascontiguousarray(c),np.full((n,1,4),127,np.uint8),np.ascontiguousarray(np.uint8(np.broadcast_to([0,179,255,255],(n,1,4))))];lf=l[b.F[:,0]]
        b.mat=np.where(b.mat[:len(b.F)]==-2,-2,lf) if len(b.mat)>=len(b.F) else lf;b.lay=_names(m,b.V,l)   # its name: the piece of the original it is, + for a new part
    if os.environ.get('PIECES'):   # pieces of the original left out: 0,6,Ma:0
        from rideredit import Edit
        from scipy.spatial import cKDTree
        e=Edit(m,None);P=[];K=[];b.prep()
        for n,q in e.sh.items():
            if 'hadow' in n or not len(q['P0']):continue
            c=n[len(m)+1:].split('__')[0];c={'Dress':'','Body':'B'}.get(c,c[:2]+':');P.append(q['P0']);K+=[c+str(x) for x in e.pieces(n)]
        j=cKDTree(np.concatenate(P)).query(b.V)[1];b.mat[np.isin(np.array(K)[j[b.F[:,0]]],os.environ['PIECES'].split(','))]=-2
    sk=b.skin;b.recT={}
    def skin_(W):
        V=sk(W);r=b.rec.pop(id(V),None);v=b.V;n_=dict(b.rec);b.V=v+b.T0*1e-3
        try:V2=sk(W)
        finally:b.V=v
        b.rec=n_
        if r is not None:b.rec[id(V)]=r
        b.recT[id(V)]=(V,(V2-V)*1e3);return V
    b.skin=skin_;return b
def _names(m,V,l):
    """what each connected piece of a new model was in the original: letter of the shape and number of the piece (Edit.pieces), + where it is new"""
    from rideredit import Edit
    from scipy.spatial import cKDTree
    e=Edit(m,None);P=[];K=[]
    for n,q in e.sh.items():
        if 'hadow' in n or not len(q['P0']):continue
        pc=e.pieces(n);a=n[len(m)+1:].split('__')[0];a={'Dress':'','Body':'B'}.get(a,a[:2]+':');P.append(q['P0']);K+=[a+str(x) for x in pc]
    T=cKDTree(np.concatenate(P));K=np.array(K);d,j=T.query(V);o={}
    for i in np.unique(l):
        k=l==i;g=d[k]<.03
        if g.mean()<.6:o[i]='+';continue
        u,c=np.unique(K[j[k][g]],return_counts=True);o[i]=str(u[c.argmax()])+('' if np.median(d[k])<.012 else '~')
    return o
def shot(b,V,mount,ctr,yaw,pit,H=800,Wd=560,sc=470,N=None,T=None,ink=5):
    R=rot(yaw,pit).T;K=2;z=np.full((H*K,Wd*K),-1e9);im=np.zeros((H*K,Wd*K,3));im[:]=(58,62,70);ib=np.full(z.shape,-9)
    c=np.ascontiguousarray;N=b.rec[id(V)][1] if N is None else N;T=b.recT[id(V)][1] if T is None else T
    ras3(c((V-ctr)@R),b.F.astype(np.int64),b.UV.astype(float),b.mat.astype(np.int64),*b.pic,SKIN,H*K,Wd*K,float(sc*K),z,im,c(N@R),c(T@R),b.sg,ib)
    if mount is not None and not os.environ.get('NOMOUNT'):
        Vm,Fm=mount;q=np.zeros((1,1,4),np.uint8);ras3(c((Vm-ctr)@R),Fm.astype(np.int64),np.zeros((len(Vm),2)),np.full(len(Fm),-1),q,q,q,np.array([126,134,146.]),H*K,Wd*K,float(sc*K),z,im,c(normals(Vm,Fm)@R),c(np.ones((len(Vm),3))),np.ones(len(Vm)),ib)
    if ink:
        d=np.zeros(z.shape,bool);t=ink/1000
        for ax in(0,1):q=np.diff(z,2,axis=ax);k=np.abs(q)>t;sl=[slice(None)]*2;sl[ax]=slice(1,-1);d[tuple(sl)]|=k&(z[tuple(sl)]>-1e8)
        im[d]*=.25
    I=Image.fromarray(im.astype(np.uint8)).resize((Wd,H),Image.BOX)
    if getattr(b,'lay',None):
        from PIL import ImageDraw
        D=ImageDraw.Draw(I)
        for i in np.unique(ib):
            if i<0 or (ib==i).sum()<240:continue
            y,x=np.nonzero(ib==i);k=np.argmin((y-y.mean())**2+(x-x.mean())**2);D.text((x[k]//K-5,y[k]//K-5),b.lay.get(i,'?'),fill=(0,0,0),stroke_width=1,stroke_fill=(255,255,255))
    return np.asarray(I)
def stand(b):
    V=b.skin(b.W0);return V,None,b.W0[b.ix['Jnt_C_Hip'],:3,3]
def ride(b,m,arm,cn='IdleLoop',fr=.35):
    tview.TUNE_FOR=(lambda m:None) if os.environ.get("NOTUNE") else CO.tune(arm);V,M,c=mounted(b,m,CO.P,arm,cn,[fr])[0];return V,M,c
def sheet(b,X_,views,off,**k):
    V,M,c=X_;return np.concatenate([shot(b,V,M,c+np.array(off),y,p,**k) for y,p in views],1)
E_=os.environ.get
def one(a):
    how,s=a;m,_,p=s.partition(':');b=outfit(m,p or None);x=stand(b) if how=='stand' else ride(b,m,how,E_('CLIP','IdleLoop'),float(E_('FR','.35')))
    vs=[tuple(map(float,v.split(','))) for v in E_('VS','35,6;90,4;-50,8;155,12').split(';')]
    return label(sheet(b,x,vs,tuple(map(float,E_('OFF','0,-.1,.03').split(','))),H=int(E_('H','800')),Wd=int(E_('WD','520')),sc=float(E_('SC','450'))),s.split('/')[-1]+' '+how)
if __name__=='__main__':
    A=[(h,s) for s in sys.argv[3:] for h in sys.argv[2].split(',')]
    if len(A)>1:
        with Pool(4) as p:r=p.map(one,A,1)
    else:r=[one(A[0])]
    Image.fromarray(np.concatenate(r)).save(sys.argv[1],quality=90)
