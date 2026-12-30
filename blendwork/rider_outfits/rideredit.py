"""Rider versions of outfits: a long skirt becomes riding trousers and coat-tails that follow the legs. Same vertices, textures and bones;
positions, normals, tangents and weights are rewritten in place, and the faces that would join the two legs are collapsed in every detail level.

Edit(m): shapes with their bind-pose vertices. pieces(): connected pieces of the full-detail mesh, numbered by size.
trousers(): wraps a skirt tube round both legs. swing(): scales a panel and turns it about its top, held by the hip.
save(): the new .bfres.zst (model name unchanged; mount_variant.rename does that for the pack)."""
import os,sys,re,struct
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../cape_horses'))
from run import *
import zstandard
import bfresw as B
Q=lambda d,o:struct.unpack_from('<Q',d,o)[0];U32=lambda d,o:struct.unpack_from('<I',d,o)[0];H16=lambda d,o:struct.unpack_from('<H',d,o)[0]
smooth=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def slots(d):
    """{shape: ({attribute: (format, offset, stride)}, vertices, [(offset, count, first) per detail level])}"""
    base=Q(d,Q(d,0xb0)+8);md=Q(d,0x28);sa=Q(d,md+0x28);o_={}
    for k in range(H16(d,md+0x6a)):
        o=sa+0x60*k;name=B.sstr(d,Q(d,o+8)).decode();v=Q(d,o+0x10);aa=Q(d,v+8);sta=Q(d,v+0x38);siz=Q(d,v+0x30);na,nb=d[v+0x4c],d[v+0x4d];nv=U32(d,v+0x50);p=base+U32(d,v+0x48);st=[];A={}
        for j in range(nb):st.append(p);p=(p+U32(d,siz+0x10*j)+7)&~7
        for j in range(na):
            a=aa+0x10*j;b=d[a+0xe];A[B.sstr(d,Q(d,a)).decode()]=(struct.unpack_from('>H',d,a+8)[0],st[b]+H16(d,a+0xc),U32(d,sta+0x10*b))
        m=Q(d,o+0x18);L=[]
        for j in range(5):
            e=m+56*j
            if U32(d,e+0x24)!=3 or U32(d,e+0x28)!=1:break
            L.append((base+U32(d,e+0x20),U32(d,e+0x2c),U32(d,e+0x30)))
        o_[name]=(A,nv,L)
    return o_
def raw(d,s,nv,n):
    f,o,st=s;return np.lib.stride_tricks.as_strided(np.frombuffer(d,np.uint8,offset=o),(nv,n),(st,1))
def unpack(x):
    v=x.copy().view('<u4').ravel();o=np.stack([(v>>(10*k))&1023 for k in range(3)],1).astype(int);o=np.where(o>511,o-1024,o)/511.;return o,v>>30
def pack(n,w):
    q=np.round(np.clip(n,-1,1)*511).astype(int)&1023;return (q[:,0]|q[:,1]<<10|q[:,2]<<20|(w.astype(int)<<30)).astype('<u4')
def vnormals(P,F):
    n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);o=np.zeros_like(P)
    for k in range(3):np.add.at(o,F[:,k],n)
    return o
# Outfits with a robe to the ground have no matrix for the legs. The matrices of cloth joints that only the robe's hem uses go to the leg bones: {outfit: {leg bone: cloth joint}}
MATRICES={'CD_102':{'Jnt_L_Leg1':'Jnt_C_ClothCD1__Sk_12','Jnt_R_Leg1':'Jnt_C_ClothCD1__Sk_22','Jnt_L_Leg2':'Jnt_C_ClothCD1__Sk_32','Jnt_R_Leg2':'Jnt_C_ClothCD1__Sk_42','Jnt_L_Foot':'Jnt_C_ClothCD1__Sk_52',
                    'Jnt_R_Foot':'Jnt_C_ClothCD1__Sk_62','Jnt_L_Toe':'Jnt_C_ClothCD1__Sk_72','Jnt_R_Toe':'Jnt_C_ClothCD1__Ap_02'},
          'CD_103':{'Jnt_L_Leg1':'Jnt_C_ClothCD2__Ib_22','Jnt_R_Leg1':'Jnt_C_ClothCD2__Ib_32'}}
def matrices(m):
    """the model with those matrices given to the leg bones: index list, inverse matrices, the bones' own number and the shapes' lists of bones"""
    b=Body(m);d=b.d;a=d.find(b'FSKL');lst,inv,arr=Q(d,a+24),Q(d,a+32),Q(d,a+16)
    for new,old in MATRICES[m].items():
        i,j=b.ix[new],b.ix[old];k=list(b.sl[:b.ns]).index(j);assert i not in b.sl and H16(d,arr+0x60*i+0x2c)==65535 and H16(d,arr+0x60*j+0x2c)==k
        struct.pack_into('<H',d,lst+2*k,i);struct.pack_into('<12f',d,inv+48*k,*np.linalg.inv(b.W0[i])[:3].ravel());struct.pack_into('<H',d,arr+0x60*i+0x2c,k);struct.pack_into('<H',d,arr+0x60*j+0x2c,65535)
        md=Q(d,0x28);sa=Q(d,md+0x28)
        for q in range(H16(d,md+0x6a)):
            o=sa+0x60*q;p,n=Q(d,o+0x20),H16(d,o+0x58);l=list(struct.unpack_from('<%dH'%n,d,p));assert max(l)<len(b.name)
            if j in l:l=sorted(i if x==j else x for x in l);struct.pack_into('<%dH'%n,d,p,*l)
    out='/tmp/%s.matrices.zst'%m;open(out,'wb').write(zstandard.ZstdCompressor(level=1).compress(bytes(d)));assert Body(m,out).bad<1e-4;return out
def kept_once(f):
    """the pieces of a shape do not change: worked out once"""
    def g(s,n):
        c=s.__dict__.setdefault('_'+f.__name__,{})
        if n not in c:c[n]=f(s,n);c[n].setflags(write=False)
        return c[n]
    g.__doc__=f.__doc__;return g
SPLIT={('CD_145','Dress'):(0,lambda p:p[:,1].min()<.25 and p[:,1].max()>.98 and np.abs(p[:,0]).max()<.16)}
class Edit:
    def __init__(s,m,path=None):
        s.m=m;s.path=path;s.b=Body(m,path or (matrices(m) if m in MATRICES else None));s.d=s.b.d;s.S=slots(bytes(s.d));b=s.b;s.X={n:b.W0[i][:3,3] for n,i in b.ix.items()};s.pal={}
        for i,x in enumerate(b.sl[:b.ns]):s.pal.setdefault(b.name[x],i)
        s.names={i:x for x,i in s.pal.items()};s.sh={}
        for n,P,uv,F,at in B.bfres_shapes(bytes(s.d)):
            I,W=skinw(at,len(P));s.sh[n]=dict(P=P.copy(),P0=P.copy(),F=F,uv=uv,I=I.copy(),W=W.copy(),drop=np.zeros(len(P),int),done=np.zeros(len(P),bool),bone=np.array(b.name)[b.sl])
    def named(s,n):
        """the shapes meant by the name n: those whose own name ends with it, else has it, else those with a material of that name. n in the full name is not enough:
        CD_x04_PartsA__Mat_Dress has Dress in it, and the piece numbers of CD_x04_Dress then hit its scabbard"""
        a=[m for m in s.sh if 'hadow' not in m]
        for f in(lambda m:m.split('__')[0].endswith(n),lambda m:n in m.split('__')[0]+'__',lambda m:n in m):
            r=[m for m in a if f(m)]
            if r:return r
        return []
    @kept_once
    def pieces(s,n):
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components
        q=s.sh[n];_,ix=np.unique(q['P0'].round(5),axis=0,return_inverse=True);ix=ix.ravel();f=ix[q['F']];k=ix.max()+1
        l=connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(k,k)))[1];l=l[ix];c=np.bincount(l[q['F'][:,0]],minlength=l.max()+1);r=np.empty(len(c),int);r[np.argsort(-c,kind='stable')]=np.arange(len(c));r=r[l];L=s.S[n][2]
        if (s.m,n[len(s.m)+1:].split('__')[0]) in SPLIT:   # a panel sewn to the skirt, with a picture of its own: a piece by itself, number 99
            i,hold=SPLIT[s.m,n[len(s.m)+1:].split('__')[0]];F_=q['F'];c_=connected_components(sp.coo_matrix((np.ones(2*len(F_)),(np.r_[F_[:,0],F_[:,1]],np.r_[F_[:,1],F_[:,2]])),shape=(len(r),len(r))))[1]
            for j in np.unique(c_[F_[:,0]]):
                v=np.flatnonzero(c_==j)
                if r[v[0]]==i and hold(q['P0'][v]):r[v]=-2
            r[r>98]+=1;r[r==-2]=99
        if len(L)>1:   # the coarser levels: the piece their nearest vertex of the full mesh belongs to
            from scipy.spatial import cKDTree
            a=L[1][2];f0=np.unique(q['F']);f0=f0[f0<a];r[a:]=r[f0][cKDTree(q['P0'][f0]).query(q['P0'][a:])[1]]
        return r
    @kept_once
    def lodpieces(s,n):
        """connected pieces of every detail level, each level's its own numbers"""
        import scipy.sparse as sp
        from scipy.sparse.csgraph import connected_components
        P=s.sh[n]['P0'];L=s.S[n][2];lv=np.zeros(len(P));f=[]
        for off,cnt,first in L:f.append(np.frombuffer(bytes(s.d[off:off+2*cnt]),'<u2').reshape(-1,3).astype(int)+first);lv[first:]=first
        f=np.concatenate(f);ix=np.unique(np.c_[P.round(5),lv],axis=0,return_inverse=True)[1].ravel();f=ix[f];k=ix.max()+1
        return connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(k,k)))[1][ix]
    def on(s,n,pat):
        """share of each vertex on the bones that match"""
        q=s.sh[n];return (q['W']*np.array([bool(re.search(pat,x)) for x in q['bone']])[q['I']]).sum(1)
    def _have(s,w):
        """a joint that this mesh may not use hands its share to the next one above it (Michaela's gown has no Leg1Twist)"""
        o={}
        for k,x in w.items():
            if k not in s.pal and k+'Twist' in s.pal:k=k+'Twist'   # the thigh's own joint: its twist joint turns with it (CD_091: half of the thigh stayed on the hip and the knee was torn, 2026-12-30)
            while k not in s.pal and k in s.b.ix:k=s.b.name[s.b.par[s.b.ix[k]]]
            o[k]=o[k]+x if k in o else x
        return o
    def weigh(s,n,v,w):
        """w {bone: weight per vertex}; the four heaviest stay"""
        q=s.sh[n]
        for k in [k for k in w if k not in s.pal and k+'Twist' in s.pal]:w={**{x:y for x,y in w.items() if x!=k},k+'Twist':w.get(k+'Twist',0)+w[k]}   # an outfit without the thigh's own joint has its twist joint
        w=s._have(w);K=list(w);M=np.stack([np.broadcast_to(w[k],(len(v),)) for k in K],1);o=np.argsort(-M,1)[:,:4];W=np.take_along_axis(M,o,1);I=np.array([s.pal[k] for k in K])[o]
        if W.shape[1]<4:W=np.pad(W,((0,0),(0,4-W.shape[1])));I=np.pad(I,((0,0),(0,4-I.shape[1])))
        q['W'][v]=W/W.sum(1,keepdims=True);q['I'][v]=np.where(W>0,I,0);q['done'][v]=True
    def trousers(s,n,v,ymap,radius,span=(0,360),flat=.75,crotch=(.84,.97),knee=.07,shin=True,zc=None,hang=0.,out=0.,split=.45,slit=None,sheet=None,seam=False,lift=0.,lining=.007):
        """skirt vertices v -> two legs. ymap (heights old, heights new); radius (heights new, radii); span: angles round the leg, 0 = inside front, 180 = outside back... ;
        flat: how far the inside may reach; hang: length that falls beside the thigh, out: how far its hem stands off; split: how far down the seat stays whole (0 waist..1 crotch); shin: weights go on to the lower leg;
        sheet (degrees from the front, heights, lining?): per vertex, the cloth laid out flat, for a skirt with pleats, used in place of its shape;
        slit (side, heights old, its two edges in degrees from the front at those heights, where they meet[, overlap in degrees, 2]): sewn up; with overlap 0 the two edges are flush and their rims flat;
        flat may be (heights new, values); seam: the inside seam runs exactly along the edge between the two sides, at every height;
        zc: z of the skirt's axis, or (heights old, values); lining: how far the inside layer lies in; lift: added to the radius (per vertex, for ornaments on the cloth); slit side 0 = both sides"""
        q=s.sh[n];P=q['P'];p=P[v].copy();x,y,z=p.T;zc=(z.min()+z.max())/2 if zc is None else np.interp(y,*zc) if isinstance(zc,tuple) else zc;zc=np.broadcast_to(zc,y.shape);side=np.where(x>=0,1,-1);ang=np.degrees(np.arctan2(np.abs(x),(z-zc)))
        if sheet:ang,y=np.array(sheet[0],float),np.array(sheet[1],float)
        y1=np.where(y>ymap[0][-1],y-ymap[0][-1]+ymap[1][-1],np.interp(y,*ymap));t=smooth(y1,crotch[1],crotch[0]);r=np.interp(y1,*radius)+lift;nn=vnormals(q['P0'],q['F']);_,ix=np.unique(q['P0'].round(5),axis=0,return_inverse=True);nn=nn[v]
        inner=(nn[:,0]*x+nn[:,2]*(z-zc))<0
        if sheet:inner=np.asarray(sheet[2])
        if slit and len(slit)>5:inner&=(nn[:,0]*x+nn[:,2]*(z-zc))<-.3*np.linalg.norm(nn,axis=1)*np.hypot(x,z-zc)
        r=r-lining*inner   # the lining stays inside
        if slit:
            sd,h,lo,hi,mid=slit[:5];ov=slit[5] if len(slit)>5 else 2;k=(side==sd)|(sd==0);lo,hi=np.interp(y,h,lo),np.interp(y,h,hi);u=np.where(ang<(lo+hi)/2,np.minimum(ang/lo,1)*(mid+ov),mid-ov+np.maximum(ang-hi,0)/(180-hi)*(180+ov-mid));ang=np.where(k&(y<h[-1]-.01),u,ang)
            if not ov:   # the rim itself
                x_=np.degrees(np.arctan2(np.abs(x),z-zc));rim=k&(y<h[-1]-.01)&(np.minimum(np.abs(x_-lo),np.abs(x_-hi))<2.5);ang=np.where(rim,mid,ang);q['rim']=np.zeros(len(P),bool);q['rim'][v[rim]]=True
                m=np.radians(mid);rr=np.interp(y[rim],*[np.sort(y[rim]),np.hypot(x,z-zc)[rim][np.argsort(y[rim])]]);p[rim,0]=side[rim]*rr*np.sin(m);p[rim,2]=zc[rim]+rr*np.cos(m)
        a=np.empty(len(v))
        for sd in(1,-1):
            k=side==sd;lo,hi=[np.percentile(ang[k&(y<np.median(y))],e) for e in(1,99)];a[k]=np.interp(ang[k],[lo,hi],span)
        if seam:   # the vertices next to the other side are the seam; the rest is spread between them height by height
            S1=np.zeros(len(P));S1[v]=side;f=q['F'][np.isin(q['F'],v).all(1)];f=f[np.abs(S1[f].sum(1))<3];bd=np.isin(v,f)
            for sd in(1,-1):
                k=side==sd;E_=[]
                for g,pc_ in((bd&k&(ang<90),1),(bd&k&(ang>90),99)):o=np.argsort(y[g]);E_.append(np.interp(y[k],y[g][o],ang[g][o]) if g.any() else np.percentile(ang[k&(y<np.median(y))],pc_))   # a cloth open on one side has a seam on the other only
                u=np.clip((ang[k]-E_[0])/(E_[1]-E_[0]),0,1);u=np.where(bd[k]&((ang[k]>90)|(bd&k&(ang<90)).any()),(ang[k]>90)*1.,u);a[k]=span[0]+u*(span[1]-span[0])
        # 0 = towards the front inner seam, 90 = front, 180 = outside, 270 = back, 360 = inner seam again
        th=np.radians(a);L1,L2,L3=[s.X['Jnt_L_'+e] for e in('Leg1','Leg2','Foot')];cx=np.interp(y1,[L3[1],L2[1],L1[1]],[L3[0],L2[0],L1[0]]);cz=np.interp(y1,[L3[1],L2[1],L1[1]],[L3[2],L2[2],L1[2]])
        c=-np.cos(th);flat=np.interp(y1,*flat) if isinstance(flat,tuple) else flat;nx=cx+r*np.where(c<0,c*flat,c);nz=cz+r*np.sin(th);
        if hang:   # past the outside the cloth falls straight down beside the thigh (backwards in the standing pose)
            h=np.clip((a-180)/(span[1]-180),0,1)*hang*smooth(y1,crotch[1],crotch[0]-.12);k=a>180;nx=np.where(k,cx+r+out*h/hang,nx);nz=np.where(k,cz-h,nz)
        N=np.stack([side*nx,y1,nz],1);P[v]=p*(1-t[:,None])+N*t[:,None];P[v,1]=y1
        up=smooth(y1,.80,.95);dn=smooth(y1,L2[1]+knee,L2[1]-knee)*(1. if shin else 0.);w={'Jnt_C_Hip':up}
        for sd,e in((1,'L'),(-1,'R')):
            k=side==sd;w[next(j for j in('Jnt_%s_Leg1Twist'%e,'Jnt_%s_Leg1'%e,'Jnt_%s_Hip'%e) if j in s.pal)]=k*(1-up)*(1-dn);w['Jnt_%s_Leg2'%e]=k*(1-up)*dn
        top=y1>crotch[1]+.02   # the waistband keeps its own weights
        s.weigh(n,v[~top],{a_:np.asarray(b_)[~top] for a_,b_ in w.items()});q['drop'][v]=np.where(t>split,side,0)
        q['done'][v]=True;return t
    def swing(s,n,v,pivot,scale,turn,bone='Jnt_C_Hip',lift=0.,bend=0.):
        """panel v: scaled about the pivot, then turned forward (+) or back (-) by turn degrees; bend: more turn towards the tip"""
        q=s.sh[n];pv=np.array(pivot);d=(q['P0'][v]-pv)*np.array(scale);k=d[:,1]<0;l=np.where(k,-d[:,1],0);m=max(l.max(),1e-6);a=np.radians(turn+bend*l/m)*smooth(l,0,.04)
        y,z=d[:,1].copy(),d[:,2].copy();d[:,1]=y*np.cos(a)+z*np.sin(a);d[:,2]=z*np.cos(a)-y*np.sin(a);q['P'][v]=pv+d+[0,lift,0];s.weigh(n,v,{bone:np.ones(len(v))})
    def follow(s,n,v,src):
        """an ornament v moves as one with the nearest vertex of the cloth src it sits on"""
        q=s.sh[n];d=((q['P0'][v][:,None]-q['P0'][src][None])**2).sum(2);i,j=np.unravel_index(d.argmin(),d.shape);j=src[j]
        q['P'][v]=q['P0'][v]+q['P'][j]-q['P0'][j];q['W'][v]=q['W'][j];q['I'][v]=q['I'][j];q['done'][v]=True
    def cling(s,n,v,src):
        """cloth v goes with the cloth src under it, vertex by vertex"""
        from scipy.spatial import cKDTree
        q=s.sh[n];j=src[cKDTree(q['P0'][src]).query(q['P0'][v])[1]];q['P'][v]=q['P0'][v]+q['P'][j]-q['P0'][j];q['W'][v]=q['W'][j];q['I'][v]=q['I'][j];q['done'][v]=True
    def paint(s,n,v,uv):
        """vertices v take another place on the texture"""
        q=s.sh[n];q['uv']=q['uv'].copy();q['uv'][v]=uv;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),v)
    def hide(s,n,v):
        q=s.sh[n];q['drop'][v]=9;q['done'][v]=True
    def cover(s,n,v):
        """the faces whose corners are all in v go; the ones at the edge stay whole"""
        q=s.sh[n];C=np.zeros(len(q['P0']),bool);C[v]=True;f=np.concatenate([np.frombuffer(bytes(s.d[o:o+2*c]),'<u2').reshape(-1,3).astype(int)+a for o,c,a in s.S[n][2]]);g=C[f].all(1);w=np.setdiff1d(f[g],f[~g]);q['drop'][w]=9;q['done'][w]=True
    def tuck(s,n,v,over,gap=.012,low=.45,reach=.09,cover=None):
        """cloth v stays under the cloth over where that lies on it: at least gap inside it, and with the weights it has there, so that no pose
        brings v through. Looks along rays from the leg's axis; only above the height low and where v is at most reach outside over;
        cover: the shape over belongs to, when it is another one"""
        q=s.sh[n];P=q['P'];c_=s.sh[cover or n];Pc=c_['P'];L1,L2=[s.X['Jnt_L_'+e] for e in('Leg1','Leg2')]
        def polar(p,sd):
            cx,cz=[np.interp(p[:,1],[L2[1],L1[1]],[L2[i],L1[i]]) for i in(0,2)];x=p[:,0]*sd-cx;z=p[:,2]-cz;return np.hypot(x,z),np.degrees(np.arctan2(x,z))%360
        f=c_['F'][np.isin(c_['F'],over).all(1)&s.keep(c_,c_['F'])];u=np.stack(np.meshgrid(*[np.arange(13)/12]*2),-1).reshape(-1,2);u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)]
        S_=np.einsum('ij,fjk->fik',u,Pc[f]).reshape(-1,3);near=f[:,None,:].repeat(len(u),1).reshape(-1,3)[np.arange(len(S_)),np.tile(u.argmax(1),len(f))];n_=0
        for sd in(1,-1):
            k=S_[:,0]*sd>-.01;R,A=polar(S_[k],sd);j=near[k];iy=(S_[k,1]*100).round().astype(int);ia=(A/5).astype(int)%72;G=np.full((160,72),9.);G[:]=9;J=np.zeros((160,72),int)
            o=np.argsort(-R);G[iy[o],ia[o]]=R[o];J[iy[o],ia[o]]=j[o]
            w=v[(P[v,0]*sd>=0)&(P[v,1]>low)];r,a=polar(P[w],sd);wy=(P[w,1]*100).round().astype(int);wa=(a/5).astype(int)%72
            C=np.stack([G[wy+dy,(wa+da)%72] for dy in(-1,0,1) for da in(-1,0,1)],1);b=C.argmin(1);m=C.min(1)-gap;h=(G[wy,wa]<9)&(r>m-.004)&(r<m+reach)
            w,r,m,b,wy,wa=[x[h] for x in(w,r,m,b,wy,wa)];jj=J[wy+b//3-1,(wa+b%3-1)%72];m=np.minimum(np.maximum(m,.03),r)
            cx,cz=[np.interp(P[w,1],[L2[1],L1[1]],[L2[i],L1[i]]) for i in(0,2)];g=m/np.maximum(r,1e-6);P[w,0]=sd*(cx+(P[w,0]*sd-cx)*g);P[w,2]=cz+(P[w,2]-cz)*g
            q['W'][w]=c_['W'][jj];q['I'][w]=c_['I'][jj];q['done'][w]=True;n_+=len(w)
        return n_
    def boots(s,n,donor,shape,pieces,box):
        """the boots of another outfit for the same body (pieces of its shape), in the places of vertices and faces of shape n that went; box: their picture, a part of this outfit's own"""
        o=Edit(donor);dn=o.named(shape)[0];dq=o.sh[dn];q=s.sh[n];C=np.isin(o.pieces(dn),pieces);A=q.setdefault('add',{});nv=q.setdefault('newn',{});src=q.setdefault('newsrc',{});q['uv']=q['uv'].copy();LD=o.S[dn][2]
        assert all(np.abs(o.X['Jnt_L_'+j]-s.X['Jnt_L_'+j]).max()<1e-3 for j in('Leg2','Foot','Toe'));NN=vnormals(dq['P0'],np.concatenate([o.faces(dn,l) for l in range(len(LD))]));NN/=np.maximum(np.linalg.norm(NN,axis=1,keepdims=True),1e-9)
        P=dq['P0'];lo,hi=P[C].min(0),P[C].max(0);x0,y0,x1,y1=box;L=s.S[n][2];alln=np.zeros(s.S[n][1],bool)
        for l in range(len(L)):alln[s.faces(n,l)[s.kept(n,l)]]=True;alln[np.array(A.get(l,[]),int).reshape(-1)]=True
        alln[np.fromiter(nv,int,len(nv))]=True
        _,i1,i2=np.unique(P.round(4),axis=0,return_index=True,return_inverse=True);same=i1[i2.ravel()];X=np.zeros((len(P),3));np.add.at(X,same,NN);NN=(X/np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-9))[same]   # one vertex a point: the picture is laid on anew
        for l in range(len(L)):
            end=L[l+1][2] if l+1<len(L) else s.S[n][1];fr=np.arange(L[l][2],end);fr=fr[~alln[fr]];room=int((~s.kept(n,l)).sum())-len(A.get(l,[]))
            for g in range(min(l,len(LD)-1),len(LD)):   # the finest level of the boots that there is room for
                f=o.faces(dn,g);f=f[C[f].all(1)];f=same[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];u=np.unique(f)
                if len(f) and len(u)<=len(fr) and len(f)<=room:break
            else:print(s.m,'level',l,'no room for the boots',len(u),len(fr),len(f),room);continue
            t=fr[:len(u)];m=np.full(len(P),-1);m[u]=t;q['P'][t]=P[u];z=np.zeros((len(u),4),int);names=dq['bone'][dq['I'][u]];w=dq['W'][u].copy()
            for i in range(len(u)):
                for j in range(4):
                    if w[i,j]>0:
                        if names[i,j] in s.pal:z[i,j]=s.pal[names[i,j]]
                        else:k_=re.sub('Leg1Twist|Hip$','Leg1',names[i,j]);z[i,j]=s.pal[k_ if k_ in s.pal else 'Jnt_%s_Leg2'%names[i,j][4]]
            q['I'][t]=z;q['W'][t]=w/w.sum(1,keepdims=True);r=(P[u]-lo)/(hi-lo);q['uv'][t]=np.c_[x0+(x1-x0)*r[:,2],y1-(y1-y0)*r[:,1]]
            near=np.flatnonzero(alln);near=near[(near>=L[l][2])&(near<end)][0]
            for a,b in zip(t,u):nv[int(a)]=NN[b];src[int(a)]=int(near)
            q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),t).astype(int);q['drop'][t]=9;q['done'][t]=True
            if 'hold' in q:q['hold'][t]=False
            A[l]=[tuple(int(y) for y in x) for x in m[f]]+list(A.get(l,[]));alln[t]=True;print(s.m,'boots level',l,'from',g,len(u),'vertices')
    def shadow(s,n):
        """the shadow mesh goes with the nearest vertex of shape n"""
        from scipy.spatial import cKDTree
        q=s.sh[n];sn=next(k for k in s.sh if 'hadow' in k and 'Parts' not in k);sq=s.sh[sn];dd,i=cKDTree(q['P0']).query(sq['P0']);v=np.flatnonzero(q['done'][i]&(dd<.05))
        sq['P'][v]=sq['P0'][v]+(q['P'][i]-q['P0'][i])[v];sq['W'][v]=q['W'][i][v];sq['I'][v]=q['I'][i][v];sq['drop'][v]=q['drop'][i][v];sq['done'][v]=True
    def save(s,out):
        d=bytearray(s.d);n_=0
        for n,q in s.sh.items():
            v=np.flatnonzero(q['done'])
            if not len(v):continue
            A,nv,L=s.S[n];assert A['_p0'][0]==0x518;P=q['P'];F=q['F'];buf=np.frombuffer(d,np.uint8)
            _,ix=np.unique(np.c_[q['P0'].round(5),P.round(5)],axis=0,return_inverse=True);ix=ix.ravel();FA=[s.faces(n,l) for l in range(len(L))];g=np.concatenate([s.kept(n,l) for l in range(len(L))]);F=np.concatenate(FA)
            back=np.zeros(len(F),bool);_,j_,c_=np.unique(np.sort(ix[F],1),axis=0,return_inverse=True,return_counts=True);tw=np.flatnonzero(c_[j_.ravel()]>1)   # an edge closed from inside with the same points: faces in both directions, whose normals cancel out
            if len(tw):o_=unpack(np.ascontiguousarray(raw(d,A['_n0'],nv,4)))[0];t_=q['P0'][F[tw]];back[tw]=(np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])*o_[F[tw]].sum(1)).sum(1)<0
            f_=F[~back] if 'rim' not in q else F[~back&~q['rim'][F].all(1)];N0,N1=vnormals(q['P0'],f_),vnormals(P,F[g&~back])
            for N in(N0,N1):S_=np.zeros((ix.max()+1,3));np.add.at(S_,ix,N);N[:]=S_[ix];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
            if q.get('xf'):   # where a lining went, the edge of the cloth no longer turns inside: start from the cloth's own normal there
                o0=unpack(np.ascontiguousarray(raw(d,A['_n0'],nv,4)))[0];o0=o0/np.maximum(np.linalg.norm(o0,axis=1,keepdims=True),1e-9);e_=((N0*o0).sum(1)<.9)&(np.linalg.norm(N1,axis=1)>.5);N0[e_]=o0[e_]
            for a in('_n0','_t0'):
                x=raw(d,A[a],nv,4);old,w=unpack(np.ascontiguousarray(x));new=old.copy()
                ax=np.cross(N0,N1);sn=np.linalg.norm(ax,axis=1);cs=(N0*N1).sum(1);ax/=np.maximum(sn,1e-9)[:,None]
                new_=q.get('newn',{})
                r=old*cs[:,None]+np.cross(ax,old)*sn[:,None]+ax*((ax*old).sum(1)*(1-cs))[:,None];new[v]=r[v];new/=np.maximum(np.linalg.norm(new,axis=1,keepdims=True),1e-9)
                for i,g_ in new_.items():   # vertices put to new use: their own normal, any tangent across it
                    if a=='_n0':new[i]=g_
                    else:x_=np.cross(g_,[0,1,.01]);new[i]=x_/max(np.linalg.norm(x_),1e-9)
                if 'same' in q:new[q['same']]=old[q['same']]   # moved as a whole: the shading stays the artist's
                pk=pack(new,w)
                for i in v:struct.pack_into('<I',d,A[a][1]+A[a][2]*int(i),int(pk[i]))
            if A.get('_w0',(0,))[0] in(0x519,0x518,0x517,0x115,0x112,0x109):   # a shape on one bone keeps its vertices; only its faces can go
                fi,fw=A['_i0'][0],A['_w0'][0];ni={0x30b:4,0x309:2}[fi];nw={0x519:4,0x518:3,0x517:2,0x115:4,0x112:2,0x109:2}[fw]
                W,I=q['W'],q['I'];k=min(ni,nw);o=np.argsort(-W,1)[:,:k];w=np.take_along_axis(W,o,1);w=w/w.sum(1,keepdims=True);I=np.take_along_axis(I,o,1);I=np.where(w>0,I,0)
                for i in v:
                    i=int(i);struct.pack_into('<3f',d,A['_p0'][1]+A['_p0'][2]*i,*P[i]);struct.pack_into('<%dB'%k,d,A['_i0'][1]+A['_i0'][2]*i,*[int(x) for x in I[i]])
                    if fw==0x112:a_=int(round(w[i][0]*65535));struct.pack_into('<2H',d,A['_w0'][1]+A['_w0'][2]*i,a_,65535-a_)   # two weights as whole numbers: these shapes were left out before 2026-12-25, without a word
                    elif fw==0x115:
                        a_=[int(round(x*65535)) for x in w[i]]+[0]*(4-k);a_[0]+=65535-sum(a_);struct.pack_into('<4H',d,A['_w0'][1]+A['_w0'][2]*i,*a_)
                    elif fw==0x109:a_=int(round(w[i][0]*255));struct.pack_into('<2B',d,A['_w0'][1]+A['_w0'][2]*i,a_,255-a_)
                    else:struct.pack_into('<%df'%k,d,A['_w0'][1]+A['_w0'][2]*i,*w[i])
            elif q.get('rigid'):
                for i in v:struct.pack_into('<3f',d,A['_p0'][1]+A['_p0'][2]*int(i),*P[int(i)])
            elif '_w0' in A:raise SystemExit('%s: weights in a format that is not written: %x'%(n,A['_w0'][0]))
            for a,(f,o,st) in A.items():   # and everything else as at the vertex whose colour they take
                if a[:2] in('_c','_u') and a!='_u0':
                    z_={0x515:4,0x10b:4,0x512:4,0x112:4,0x212:4,0x517:8,0x20b:4}[f]
                    for i,j in q.get('newsrc',{}).items():d[o+st*i:o+st*i+z_]=d[o+st*j:o+st*j+z_]
            if 'uvs' in q:
                f,o,st=A['_u0'];g=dict([(0x512,lambda x:x.astype('<f2')),(0x112,lambda x:np.round(x*65535).astype('<u2')),(0x212,lambda x:np.round(x*32767).astype('<i2')),(0x517,lambda x:x.astype('<f4'))])[f]
                for i in q['uvs']:b_=g(q['uv'][i]).tobytes();d[o+st*int(i):o+st*int(i)+len(b_)]=b_
            for l_,(off,cnt,first) in enumerate(L):
                f=np.frombuffer(bytes(d[off:off+2*cnt]),'<u2').reshape(-1,3).copy();x=~s.kept(n,l_);f[x]=f[x][:,:1];add=q.get('add',{}).get(l_,[]);free=np.flatnonzero(x)
                add=np.array(add).reshape(-1,3)   # seam faces take the places of the faces that went
                if len(add):
                    k_=min(len(add),len(free));f[free[:k_]]=add[:k_]-first
                    if k_<len(add):print(n,'level',l_,'no room for',len(add)-k_,'seam faces')
                d[off:off+2*cnt]=f.tobytes();n_+=int(x.sum())
        os.makedirs(os.path.dirname(out),exist_ok=True);open(out,'wb').write(zstandard.ZstdCompressor(level=12).compress(bytes(d)));return n_
    def faces(s,n,l):
        off,cnt,first=s.S[n][2][l];return np.frombuffer(bytes(s.d[off:off+2*cnt]),'<u2').reshape(-1,3).astype(int)+first
    def kept(s,n,l):
        """which faces of a detail level stay"""
        q=s.sh[n];k=s.keep(q,s.faces(n,l));x=q.get('xf',{}).get(l);k=k if x is None else k&~x;k=k|q['hold'][s.faces(n,l)].all(1) if 'hold' in q else k;return k&~q['one'][l] if l in q.get('one',{}) else k   # hold: what stays in any case (peplum.py); one: but not the back of a sash
    def lose(s,n,l,x):
        """faces x (a mask) of a detail level go"""
        q=s.sh[n].setdefault('xf',{});q[l]=q[l]|x if l in q else x.copy();s.sh[n]['done'][np.unique(s.faces(n,l)[x])]=True
    def keep(s,q,f):
        D=q['drop'][f];return ~((D==1).any(1)&(D==-1).any(1))&~(D==9).any(1)
