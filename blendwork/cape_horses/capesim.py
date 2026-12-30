"""Offline check of capes on horses: poses a rider and the mount from the game's clips, runs a port of the game's cloth step (131072 0xA68640, collision
0xA6B020 / 0xA69E40, colliders 0xA6A920) with the rider's own colliders (list 0) and the mount's (list 1), and measures how much of the cape is
hidden behind the mount and its armour. No wind, no bend from other parts, no body scale. Paths: CAPE_W (unpacked models, clips and tables)."""
import sys,os,re,struct,functools,numpy as np
from numba import njit
HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(os.path.dirname(HERE))+'/'
sys.path[:0]=[REPO+'capework',REPO+'p1rec',REPO+'animtool']
import skl,ud,bfresw as BW
import importlib.util
_s=importlib.util.spec_from_file_location('afk',REPO+'animtool/bfres.py');af=importlib.util.module_from_spec(_s);_s.loader.exec_module(af)
W_=os.environ.get('CAPE_W','/tmp/w/');ROOTS=[W_+'new/',W_+'B/',W_,W_+'R/']
def find(rel):
    for r in ROOTS:
        if os.path.exists(r+rel):return r+rel
    raise FileNotFoundError(rel)
def mpath(m):k=m[:2];n=m[3:];return find('Character/%s/%s/%s.bfres.zst'%(k,n,m))
def eul(e):
    x,y,z=np.moveaxis(np.asarray(e,float),-1,0);cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.moveaxis(np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]]),(0,1),(-2,-1))
class Clip:
    def __init__(s,F,d,step=.5):
        s.n=F.frames;s.fr=fr=np.arange(0,F.frames+.01,step);s.L={}
        for b in F.bones:
            v={};i=0;o=b.base_off
            if b.flags&8:i+=12
            if b.flags&16:
                for k in range(3):v[0x20+4*k]=struct.unpack_from('<f',d,o+i+4*k)[0]
                i+=16
            if b.flags&32:
                for k in range(3):v[0x10+4*k]=struct.unpack_from('<f',d,o+i+4*k)[0]
            v={k:np.full(len(fr),x) for k,x in v.items()}
            for c in b.curves:
                ft={0:('<%df',1),1:('<%dh',1/32.),2:('<%dB',1)}[c.ftype];t=np.array(struct.unpack_from(ft[0]%c.nkeys,d,c.frames_off))*ft[1]
                ch={0:'f',1:'h',2:'b'}[c.ktype];nc=4 if c.ctype==0 else 2 if c.ctype==1 else 1
                if c.ctype not in(0,1,2):continue
                k=np.array(struct.unpack_from('<%d%s'%(c.nkeys*nc,ch),d,c.keys_off),float).reshape(-1,nc)*c.scale;k[:,0]+=c.offset
                j=np.clip(np.searchsorted(t,fr,'right')-1,0,len(t)-1);x=np.clip(fr,t[0],t[-1]);nx=np.minimum(j+1,len(t)-1);u=np.where(nx>j,(x-t[j])/np.maximum(t[nx]-t[j],1e-9),0)
                v[c.target]=k[j,0]+k[j,1]*u if nc==2 else k[j,0]+u*(k[j,1]+u*(k[j,2]+u*k[j,3])) if nc==4 else k[j,0]
            s.L[b.name]=v
@functools.lru_cache(30)
def clip(aset,name):
    """aset 'AB_999MC_W1' -> (rider clip, mount clip or None)"""
    a,w=aset.rsplit('_',1);d=af.load(find('Animation/AB/%s/%s/%s_%s.bfres.zst'%(a[3:],w,aset,name)));F=af.fskas(d)
    return Clip(F[0],d),(Clip(F[1],d) if len(F)>1 else None)
class Body:
    def __init__(s,m,path=None):
        s.m=m;d=s.d=skl.load(path or mpath(m));B,_,_=skl.bones(d);s.B=B;s.name=[b['name'] for b in B];s.ix={n:i for i,n in enumerate(s.name)};N=len(B)
        s.par=[b['parent'] if b['parent']!=65535 else -1 for b in B];s.loc=np.tile(np.eye(4),(N,1,1))
        for i,b in enumerate(B):
            if (b['flags']>>12)&7:s.loc[i,:3,:3]=eul(b['r'][:3])
            else:
                x,y,z,w=b['r'];s.loc[i,:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
            s.loc[i,:3,3]=b['t']
        s.U={b['name']:{n:v for n,t,v,_ in ud.userdata(d,b['off'])} for b in B}
        a=d.find(b'FSKL');Q=lambda o:struct.unpack_from('<Q',d,o)[0];ns,nr=struct.unpack_from('<HH',d,a+58)[0],struct.unpack_from('<H',d,a+60)[0]
        s.ns=ns;s.sl=np.frombuffer(d,'<u2',ns+nr,Q(a+24)).astype(int)
        W0=s.fk(s.loc[None])[0];s.W0=W0;inv=np.tile(np.eye(4),(ns+nr,1,1))
        if ns:inv[:ns,:3]=np.frombuffer(d,'<f4',12*ns,Q(a+32)).reshape(ns,3,4)
        s.inv=inv;s.bad=np.abs(inv[:ns]@W0[s.sl[:ns]]-np.eye(4)).max() if ns else 0
        s.sh=[]
        for n,P,uv,f,at in BW.bfres_shapes(bytes(d)):
            if 'hadow' in n:continue
            fmt,ii=at['_i0'][0],at['_i0'][1] if '_i0' in at else None
            s.sh.append((n,np.asarray(P,float),np.asarray(f),at))
    def fk(s,loc):
        W=np.empty_like(loc)
        for i,p in enumerate(s.par):W[:,i]=loc[:,i] if p<0 else W[:,p]@loc[:,i]
        return W
    def pose(s,c,ks):
        loc=np.tile(s.loc,(len(ks),1,1,1))
        for i,n in enumerate(s.name):
            v=c.L.get(n) if c else None
            if not v:continue
            if any(t in v for t in(0x20,0x24,0x28)):loc[:,i,:3,:3]=eul(np.stack([v[t][ks] if t in v else np.zeros(len(ks)) for t in(0x20,0x24,0x28)],-1))
            for a,t in enumerate((0x10,0x14,0x18)):
                if t in v:loc[:,i,a,3]=v[t][ks]
        return s.fk(loc)
    def prep(s):
        """concatenated vertices, slots, weights, faces"""
        if hasattr(s,'V'):return
        V,I,Wt,F,o=[],[],[],[],0
        for n,P,f,at in s.sh:
            ii,w=skinw(at,len(P));V.append(P);I.append(ii);Wt.append(w);F.append(f+o);o+=len(P)
        s.V,s.I,s.Wt,s.F=np.concatenate(V),np.concatenate(I),np.concatenate(Wt),np.concatenate(F)
    def skin(s,W):
        s.prep();A=W[s.sl]@s.inv;return skin_(A,s.V,s.I,s.Wt)
def skinw(at,n):
    ii=at['_i0'][1];fi=at['_i0'][0];k=min(ii.shape[1],4);ii=np.asarray(ii)[:,:4].astype(int)
    if '_w0' not in at or fi in(0x2,0x202,0x302):
        r=np.zeros((n,4),int);r[:,0]=ii[:,0];w=np.zeros((n,4));w[:,0]=1;return r,w
    f,b=at['_w0'];b=np.ascontiguousarray(b)
    if f in(0x519,0x518,0x517,0x516):w=b[:,:{0x519:16,0x518:12,0x517:8,0x516:4}[f]].copy().view('<f4').astype(float)
    elif f==0x515:w=b[:,:8].copy().view('<f2').astype(float)
    elif f in(0x10b,0x109,0x102):w=b[:,:{0x10b:4,0x109:2,0x102:1}[f]]/255.
    elif f in(0x115,0x112):w=b[:,:{0x115:8,0x112:4}[f]].copy().view('<u2')/65535.
    else:raise ValueError(hex(f))
    w=w.reshape(n,-1);w=np.pad(w,((0,0),(0,max(0,ii.shape[1]-w.shape[1]))))[:,:max(ii.shape[1],w.shape[1])];ii=np.where(w[:,:ii.shape[1]]>0,ii,0)
    r=np.zeros((n,4),int);q=np.zeros((n,4));r[:,:ii.shape[1]]=ii;q[:,:w.shape[1]]=w;return r,q
@njit(cache=True)
def skin_(A,V,I,W):
    o=np.zeros((len(V),3))
    for n in range(len(V)):
        x,y,z=V[n]
        for k in range(4):
            w=W[n,k]
            if w==0:continue
            a=A[I[n,k]]
            for r in range(3):o[n,r]+=w*(a[r,0]*x+a[r,1]*y+a[r,2]*z+a[r,3])
    return o
@njit(cache=True)
def hit(P,V,j,p,left,capj,rad,fric,CA,CB,CR,c):
    rr=CR[c]+rad
    if capj:
        for side in range(2):
            q=p if side==0 else left
            if q<0:continue
            a0=CA[c];u=CB[c]-CA[c];o=P[q].copy();w=P[j]-o;r=a0-o;A_=(u*u).sum();b=(u*w).sum();cc=(w*w).sum();e=(w*r).sum();f=(u*r).sum();den=A_*cc-b*b
            if den<1e-7:sc=0.;tc=0.;pc=a0;qc=o
            else:
                sc=min(1.,max(0.,(b*e-cc*f)/den));tc=min(1.,max(0.,(A_*e-b*f)/den));pc=a0+u*sc;qc=o+w*tc
            m=qc-pc;l=(m*m).sum()
            if 0<l<rr*rr:
                l=np.sqrt(l);nv=m/l;k=nv*(rr-l);P[q]+=k;P[j]+=k;dv=P[j]-V[j];dv=dv-dv*(k*dv).sum() if side==0 else dv-nv*(nv*dv).sum();P[j]-=dv*fric
    else:
        a0=CA[c];u=CB[c]-CA[c];l=(u*u).sum();t=0. if l<1e-9 else min(1.,max(0.,((P[j]-a0)*u).sum()/l));pc=a0+u*t;m=P[j]-pc;l=(m*m).sum()
        if 0<l<rr*rr:
            l=np.sqrt(l);nv=m/l;P[j]+=nv*(rr-l);dv=P[j]-V[j];dv=dv-nv*(nv*dv).sum();P[j]-=dv*fric
@njit(cache=True)
def step(P,V,W,par,gp,gid,rad,cap,yl,ylo,yhi,zl,zlo,zhi,damp,stiff,grav,fric,fol,ctag,nocol,mnt,CA,CB,CR,CT,MA,MB,MR,MT,left):
    n=len(P);last=np.zeros(3)
    for j in range(n):
        g=gid[j]
        if par[j]<0:
            V[j]=P[j];P[j]=W[j,:3,3];last=P[j]-V[j];continue
        p=par[j];s=last*fol[g];pos=P[j]+s;prev=V[j]+s;V[j]=pos;v=(pos-prev)*(1-damp[g]);v[1]-=grav[g]/60.;pos=pos+v
        if gp[j]>=0:d0=P[p]-P[gp[j]]
        else:d0=W[p,:3,0].copy()
        l=np.sqrt((d0*d0).sum());d0=d0/l if l>0 else np.array([0.,1.,0.])
        d1=pos-P[p];l=np.sqrt((d1*d1).sum());d1=d1/l if l>0 else np.array([0.,1.,0.])
        L=np.sqrt(((W[j,:3,3]-W[p,:3,3])**2).sum());d=(d0*stiff[g]+d1*(1-stiff[g]))*L
        for t in range(2):
            if (yl[j] if t==0 else zl[j]):
                X=W[p,:3,0];A=W[p,:3,1] if t==0 else W[p,:3,2];Nn=W[p,:3,2] if t==0 else W[p,:3,1];lo,hi=(ylo[j],yhi[j]) if t==0 else (zlo[j],zhi[j])
                nn=Nn*(d*Nn).sum();e=d-nn;l=np.sqrt((e*e).sum())
                if l>1e-9:
                    a=np.degrees(np.arcsin(min(1.,max(-1.,(e*A).sum()/l))));a=np.radians(min(hi,max(lo,a)));d=nn+l*(np.sin(a)*A+np.cos(a)*X)
        P[j]=P[p]+d
        for c in range(0 if nocol[g] else len(CA)):
            if not CT[c]&ctag[g]:hit(P,V,j,p,left[j],cap[j],rad[j],fric[g],CA,CB,CR,c)
        if mnt[g]:
            for c in range(len(MA)):
                if not MT[c]&ctag[g]:hit(P,V,j,p,left[j],cap[j],rad[j],fric[g],MA,MB,MR,c)
    for j in range(n):
        if par[j]<0:continue
        p=par[j];L=np.sqrt(((W[j,:3,3]-W[p,:3,3])**2).sum());d=P[j]-P[p];l=np.sqrt((d*d).sum())
        if l>0:P[j]=P[p]+d*(L/l)
AX={0:(0,1),1:(0,-1),2:(1,1),3:(1,-1),4:(2,1),5:(2,-1)}
def cols(b,W,ovr=None):
    """colliders of a model in pose W (4x4 per bone, one pose or many): start, end, radius, tag"""
    if not hasattr(b,'_c'):b._c=[(i,n,list(b.U[n]['col']),b.U[n].get('col_tag',[0])[0]) for i,n in enumerate(b.name) if 'col' in b.U[n]]
    n=len(b._c);W=np.asarray(W);A=np.zeros(W.shape[:-3]+(n,3));E=A.copy();R=np.zeros(n);T=np.zeros(n,int)
    for q,(i,m,c,t) in enumerate(b._c):
        c=list((ovr or {}).get(m,c));ax,sg=AX[int(c[2]) if len(c)>2 else 0];p=W[...,i,:3,3];A[...,q,:]=p;E[...,q,:]=p+W[...,i,:3,ax]*sg*(c[1] if len(c)>1 else 0);R[q]=c[0];T[q]=t
    return A,E,R,T
SKIRT=re.compile('Jnt_._(Skir|Apro)')
class Cloth:
    def __init__(s,b,ovr=None,mount=True):
        """ovr {bone: {record: value or None}} on top of the file's cloth records; mount: apply the pack's mount_cloth_lite switch"""
        U={k:dict(v) for k,v in b.U.items()}
        for k,v in (ovr or {}).items():
            for a,x in v.items():
                if x is None:U[k].pop(a,None)
                else:U[k][a]=x
        js=[]
        for i,n in enumerate(b.name):
            m=re.search(r'^(.*__[A-Za-z]+_)([0-9a-z])([0-9a-z])$',n)
            if m and 'Tail' not in n:js.append((m[1],int(m[3],36),int(m[2],36),i))
        s.groups=sorted({j[0] for j in js});js.sort(key=lambda j:(s.groups.index(j[0]),j[1],j[2]));key={(g,r,c):k for k,(g,r,c,i) in enumerate(js)}
        s.i=np.array([j[3] for j in js],int);s.names=[b.name[i] for i in s.i];s.b=b
        s.par=np.array([key.get((g,r-1,c),-1) for g,r,c,i in js],int);s.gp=np.array([s.par[p] if p>=0 else -1 for p in s.par],int)
        s.left=np.array([key.get((g,r,c-1),-1) if r>0 else -1 for g,r,c,i in js],int);s.gid=np.array([s.groups.index(j[0]) for j in js],int);G=len(s.groups)
        f=lambda i,k,d:U[b.name[i]].get(k,d)
        s.rad=np.array([f(i,'cloth_radius',[.04])[0] or .04 for i in s.i],float);s.cap=np.array([f(i,'cloth_use_capsule',[0])[0]>0 for i in s.i],bool)
        s.yl=np.array([f(i,'cloth_y_limited',[0])[0]>0 for i in s.i],bool);s.zl=np.array([f(i,'cloth_z_limited',[0])[0]>0 for i in s.i],bool)
        Y=np.array([f(i,'cloth_y_angle',[0.,0.])[:2] for i in s.i],float).reshape(-1,2);Z=np.array([f(i,'cloth_z_angle',[0.,0.])[:2] for i in s.i],float).reshape(-1,2)
        s.ylo,s.yhi,s.zlo,s.zhi=[np.ascontiguousarray(x) for x in(Y[:,0],Y[:,1],Z[:,0],Z[:,1])]
        s.damp=np.full(G,.5);s.stiff=np.full(G,.05);s.grav=np.ones(G);s.fric=np.zeros(G);s.fol=np.zeros(G);s.ctag=np.zeros(G,int);s.nocol=np.zeros(G,bool);s.mnt=np.zeros(G,bool);s.anc=['']*G
        for i,g in zip(s.i,s.gid):
            c=f(i,'cloth_param',None)
            if c:s.damp[g],s.stiff[g]=c[:2];s.grav[g]=c[2] if len(c)>2 else s.grav[g]
            c=f(i,'cloth_param2',None)
            if c:
                s.fol[g]=c[0];s.fric[g]=c[1] if len(c)>1 else s.fric[g]
                if len(c)>2 and c[2]>0:s.mnt[g]=True
            c=f(i,'cloth_tag',None)
            if c:s.ctag[g]=c[0]
            if f(i,'cloth_flag',[0])[0]:s.nocol[g]=True
        for g in range(G):
            x=b.par[s.i[np.flatnonzero(s.gid==g)[0]]];a=[]
            while x>=0:a.append(b.name[x]);x=b.par[x]
            s.anc[g]='/'.join(a[:4])
            if mount and not s.nocol[g] and not any(SKIRT.search(q) for q in a):s.mnt[g]=True
            k=np.flatnonzero(s.gid==g)[0]
            if s.ctag[g]==3 and s.ylo[k]==-60 and s.yhi[k]==45:s.mnt[g]=False   # capes cut for the saddle (rider_design/falls.py): mount_capes.py keeps them off the mount's colliders, which reach 13 cm into the air above the saddle
        s.mnt&=~s.nocol   # cloth_flag: no collision at all
        s.P=None
    def run(s,W,C,M):
        w=W[s.i]
        if s.P is None:s.P=w[:,:3,3].copy();s.V=s.P.copy()
        step(s.P,s.V,w,s.par,s.gp,s.gid,s.rad,s.cap,s.yl,s.ylo,s.yhi,s.zl,s.zlo,s.zhi,s.damp,s.stiff,s.grav,s.fric,s.fol,s.ctag,s.nocol,s.mnt,*C,*M,s.left)
    def out(s,W):
        o=W.copy()
        for k,i in enumerate(s.i):o[i][:3,3]=s.P[k]
        for k,i in enumerate(s.i):
            if s.par[k]>=0:
                a=s.i[s.par[k]];d=s.P[k]-s.P[s.par[k]];x=d/max(np.linalg.norm(d),1e-9)
                if s.first[k]:
                    z=np.cross(x,o[a][:3,1]);z/=max(np.linalg.norm(z),1e-9);o[a][:3,0]=x;o[a][:3,2]=z;o[a][:3,1]=np.cross(z,x)
        for k,i in enumerate(s.i):
            if s.leaf[k] and s.par[k]>=0:a=s.i[s.par[k]];o[i][:3,:3]=o[a][:3,:3]@s.b.loc[i][:3,:3]
        cl=set(s.i.tolist())
        for i,p in enumerate(s.b.par):
            if p in cl and i not in cl:o[i]=o[p]@s.b.loc[i];cl.add(i)
        return o
    @property
    def first(s):return np.ones(len(s.i),bool)
    @property
    def leaf(s):
        if not hasattr(s,'_l'):s._l=np.array([not (s.par==k).any() for k in range(len(s.i))])
        return s._l
