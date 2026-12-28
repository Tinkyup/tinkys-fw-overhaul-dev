"""Textured pictures of an outfit, standing (bind pose) or on its mount, with its own colours; the head and the class textures are not loaded.
rider(m, path=None) gives a Body; standing(b) and mounted(b, m, P, arm, clip, frames) give (vertices, body, mount)."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../cape_horses'))
import legs
from legs import *
import bntxtex as X
from PIL import Image,ImageDraw,ImageFont
SKIN=np.array([214,170,146.])
def texture(b,cache={}):
    k=b.path
    if k not in cache:
        d,t=X.textures(k);n=[x for x in t if x.endswith('_BC')];cache[k]={x:X.rgb(t[x])[::2,::2,:3].astype(np.uint8) for x in n}
    return cache[k]
def rider(m,path=None):
    b=Body(m,path);b.path=path or mpath(m);b.prep()
    U,S,o=[],[],0
    for n,p,uv,f,at in X.B.bfres_shapes(bytes(b.d)):
        if 'hadow' in n:continue
        U.append(uv if uv is not None else np.zeros((len(p),2)));S.append((n,len(f)))
    b.UV=np.concatenate(U);b.parts=S;T=texture(b)
    from rideredit import slots,raw,unpack   # shaded with the model's own normals, as the game does it
    S_=slots(bytes(b.d));N0=np.concatenate([unpack(np.ascontiguousarray(raw(b.d,S_[n][0]['_n0'],S_[n][1],4)))[0] for n,_ in S]);sk=b.skin;b.rec={}
    def skin(W):
        V=sk(W);v=b.V;b.V=v+N0*1e-3
        try:b.rec[id(V)]=(V,(sk(W)-V)*1e3)
        finally:b.V=v
        return V
    if len(N0)==len(b.V):b.skin=skin
    b.tid=np.concatenate([np.full(k,-2 if 'Gradation' in n else -1 if ('Body' in n or not T) else 0) for n,k in S]);b.tex=T.get(m+'_BC') if m+'_BC' in T else next((v for k,v in T.items() if 'Acc' not in k),np.zeros((1,1,3),np.uint8))
    return b
@njit(cache=True)
def ras(Q,F,UV,tid,tex,col,H,Wd,sc,oy,zb,img,N):
    th,tw=tex.shape[:2]
    for t in range(len(F)):
        if tid[t]==-2:continue   # a layer of shade on the skin, which has a picture of its own
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H*oy-y0*sc;y1=H*oy-y1*sc;y2=H*oy-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:
                    zb[y,x]=z;n0=0.;n1=0.;n2=0.
                    i,j,k=F[t]
                    n0=a*N[i,0]+b*N[j,0]+c*N[k,0];n1=a*N[i,1]+b*N[j,1]+c*N[k,1];n2=a*N[i,2]+b*N[j,2]+c*N[k,2];l=np.sqrt(n0*n0+n1*n1+n2*n2)+1e-9
                    if n2<0:n0,n1,n2=-n0,-n1,-n2
                    sh=.45+.75*max(0.,(n0*-.35+n1*.45+n2*.82)/l)
                    if tid[t]<0:p0,p1,p2=col
                    else:
                        u=a*UV[i,0]+b*UV[j,0]+c*UV[k,0];v=a*UV[i,1]+b*UV[j,1]+c*UV[k,1];q=tex[int((v%1.)*th)%th,int((u%1.)*tw)%tw];p0,p1,p2=float(q[0]),float(q[1]),float(q[2])
                    g=1.25
                    img[y,x,0]=min(255.,p0*sh*g);img[y,x,1]=min(255.,p1*sh*g);img[y,x,2]=min(255.,p2*sh*g)
# the other mounts: {armour: ((clip set for men, women), mount, weapon)}
OTHER={'CD_277':(('AB_999MG','AB_999FG'),'BD_270a','W1'),'CD_281':(('AB_999MG','AB_999FG'),'BD_271a','W1'),'CD_287':(('AB_999MG','AB_999FG'),'BD_272b','W1'),'CD_280':((None,'AB_999FE'),'BD_273a','W1'),'CD_296':((None,'AB_999FE'),'BD_273b','W1'),
    'CD_294':((None,'AB_404FE'),'BD_274a','W1'),'CD_286':(('AB_999MF','AB_999FF'),'BD_275a','W1'),'CD_295':(('AB_999MF','AB_999FF'),'BD_275c','W1'),'CD_284':(('AB_999MI','AB_999FI'),None,'W0')}
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);o=np.zeros_like(V)
    for k in range(3):np.add.at(o,F[:,k],n)
    _,i=np.unique(V.round(4),axis=0,return_inverse=True);i=i.ravel();s=np.zeros((i.max()+1,3));np.add.at(s,i,o);o=s[i];return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-12)
def picture(V,b,mount,ctr,yaw,pit,H=560,Wd=520,sc=300,oy=.5):
    R=rot(yaw,pit).T;S=2;zb=np.full((H*S,Wd*S),-1e9);im=np.zeros((H*S,Wd*S,3));im[:]=(58,62,70)
    Q_=(V-ctr)@R;F_=b.F;T_=b.tid
    if os.environ.get('CULL'):k_=np.cross(np.c_[(Q_[F_[:,1]]-Q_[F_[:,0]])[:,:2],np.zeros(len(F_))],np.c_[(Q_[F_[:,2]]-Q_[F_[:,0]])[:,:2],np.zeros(len(F_))])[:,2]*float(os.environ['CULL'])>0;F_,T_=F_[k_],T_[k_]   # 1: only what faces the eye, as the game draws cloth
    ras(np.ascontiguousarray(Q_),np.ascontiguousarray(F_),b.UV,np.ascontiguousarray(T_),b.tex,SKIN,H*S,Wd*S,sc*S,oy,zb,im,np.ascontiguousarray((b.rec[id(V)][1] if id(V) in getattr(b,'rec',{}) else normals(V,b.F))@R))
    if mount is not None:
        Vm,Fm=mount;ras(np.ascontiguousarray((Vm-ctr)@R),Fm,np.zeros((len(Vm),2)),np.full(len(Fm),-1),b.tex,np.array([150,122,84.]),H*S,Wd*S,sc*S,oy,zb,im,np.ascontiguousarray(normals(Vm,Fm)@R))
    if os.environ.get('INK'):   # dark lines where one surface ends in front of another, as the game draws them: folds and steps show as they do there
        d=np.zeros(zb.shape,bool);t=float(os.environ['INK'])/1000
        for ax in(0,1):
            z=np.diff(zb,2,axis=ax);k=np.abs(z)>t;sl=[slice(None)]*2;sl[ax]=slice(1,-1);d[tuple(sl)]|=k&(zb[tuple(sl)]>-1e8)
        im[d]*=.12
    return np.asarray(Image.fromarray(im.astype(np.uint8)).resize((Wd,H),Image.BOX))
def mounted(b,m,P,arm,cn,frames,settle=150):
    """[(vertices, (mount vertices, faces), centre)] at the frames (share of the clip), cloth settled and run through the clip"""
    sex,a,w,horse,u=P[m,arm] if (m,arm) in P else (lambda k:(k[0],OTHER[arm][0][k[0]!='男'],OTHER[arm][2],OTHER[arm][1],[]))(next(v for (q,_),v in P.items() if q==m));w=os.environ.get('WPN',w);s=aset(a+'_'+w,cn);rc,mc_=clip(s,cn);n=min(len(rc.fr),len(mc_.fr));ks=np.arange(n);tu=TUNE_FOR(m);c=Cloth(b);gs=cape_groups(b,c)
    if tu:tu(c,gs)
    h=body(horse or arm);ar=body(arm);W=b.pose(rc,ks);Wh=h.pose(mc_,ks);Wa=ar.pose(mc_,ks);ca=Cloth(ar,mount=False);e=(np.zeros((0,3)),np.zeros((0,3)),np.zeros(0),np.zeros(0,int))
    A,E,R,T=cols(b,W);x,y,r,t=cols(h,Wh,MCOL.get(arm) if tu else None);p,q,rr,tt=cols(ar,Wa);o=[];want={int(f*(n-1)) for f in frames}
    for k in [0]*settle+list(range(n)):
        c.run(W[k],(A[k],E[k],R,T),(x[k],y[k],r,t));ca.run(Wa[k],(p[k],q[k],rr,tt),e)
        if settle>0:settle-=1;continue
        if k in want:
            Vm=np.concatenate([h.skin(Wh[k]),ar.skin(ca.out(Wa[k]))]);F=np.concatenate([h.F,ar.F+len(h.V)]);o.append((b.skin(c.out(W[k])),(Vm,F),W[k][b.ix['Jnt_C_Hip'],:3,3]))
    return o
def label(im,t,size=22):
    i=Image.fromarray(im);ImageDraw.Draw(i).text((12,8),t,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=(245,245,245));return np.asarray(i)
