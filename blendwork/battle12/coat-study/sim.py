import sys,re,struct,io,contextlib,numpy as np
from numba import njit
R='/home/user/tinkys-fw-overhaul-dev/'
import sys;sys.path.append(R)
sys.path[:0]=['/tmp/w/stub',R+'p1rec',R+'capework',R+'native12',R+'animtool']
import skl,bfresw as B,armour
import importlib.util
sp=importlib.util.spec_from_file_location('afk',R+'animtool/bfres.py');af=importlib.util.module_from_spec(sp);sp.loader.exec_module(af)
from cmp_paths import F as PATH
exec(open(R+'capework/ud.py').read().split("if __name__")[0].replace("sys.path.insert(0,'/home/claude/capework')",""))
ANIM="/mnt/user-data/uploads/Fire Emblem Fortune's Weave/updates/131072/romfs/Animation/AB/420MA/W1/AB_420MA_W1_%s.bfres.zst"
def eul(x,y,z):
    cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def M(R_,t):
    m=np.eye(4);m[:3,:3]=R_;m[:3,3]=t;return m
class Clip:
    def __init__(s,name):
        d=af.load(ANIM%name);F=af.fskas(d)[0];s.n=F.frames;s.L={}
        from fractions import Fraction
        fr=np.arange(0,F.frames+.01,.5);s.fr=fr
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
                ft={0:('<%df',1),1:('<%dh',1/32.),2:('<%dB',1)}[c.ftype]
                t=np.array(struct.unpack_from(ft[0]%c.nkeys,d,c.frames_off))*ft[1]
                ch={0:'f',1:'h',2:'b'}[c.ktype];nc=4 if c.ctype==0 else 2 if c.ctype==1 else 1
                assert c.ctype in(0,1,2),c.ctype
                k=np.array(struct.unpack_from('<%d%s'%(c.nkeys*nc,ch),d,c.keys_off),float).reshape(-1,nc)*c.scale;k[:,0]+=c.offset
                j=np.clip(np.searchsorted(t,fr,'right')-1,0,len(t)-1);x=np.clip(fr,t[0],t[-1])
                nx=np.minimum(j+1,len(t)-1);u=np.where(nx>j,(x-t[j])/np.maximum(t[nx]-t[j],1e-9),0)
                if nc==2:val=k[j,0]+k[j,1]*u
                elif nc==4:val=k[j,0]+u*(k[j,1]+u*(k[j,2]+u*k[j,3]))
                else:val=k[j,0]
                v[c.target]=val
            s.L[b.name]=(b.flags,v)
class Body:
    def __init__(s,path):
        s.d=skl.load(path);s.B,_,_=skl.bones(s.d);s.name=[b['name'] for b in s.B];s.ix={n:i for i,n in enumerate(s.name)}
        s.par=[b['parent'] if b['parent']!=65535 else -1 for b in s.B]
        s.loc=[M(eul(*b['r'][:3]) if not(b['flags']>>12&7)==0 else s.q(b['r']),b['t']) for b in s.B]
        s.W0=s.fk(s.loc);s.inv=[np.linalg.inv(m) for m in s.W0]
        s.sl=[s.ix[n] for n in armour.slots(bytes(s.d))]
        s.sh=B.bfres_shapes(bytes(s.d));s.W=[]
        for n,P,uv,f,a in s.sh:
            c=int({'Body':4}.get('x',4));ii=a['_i0'][1][:,:4].astype(int)
            w=np.ascontiguousarray(a['_w0'][1][:,:16]).view('<f4').astype(float) if a['_w0'][0]==0x519 else None
            s.W.append((ii,w))
        s.U={b['name']:{n:v for n,t,v,_ in userdata(s.d,b['off'])} for b in s.B}
    def q(s,r):
        x,y,z,w=r;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def fk(s,loc):
        W=[]
        for i,p in enumerate(s.par):W.append(loc[i] if p<0 else W[p]@loc[i])
        return W
    def pose(s,clip,k):
        loc=list(s.loc)
        for i,n in enumerate(s.name):
            if n in clip.L:
                fl,v=clip.L[n];m=loc[i].copy();g=lambda t:v[t][k] if t in v else None
                if 0x20 in v or 0x24 in v or 0x28 in v:m[:3,:3]=eul(*[g(t) if t in v else 0 for t in(0x20,0x24,0x28)])
                for a,t in enumerate((0x10,0x14,0x18)):
                    if t in v:m[a,3]=v[t][k]
                loc[i]=m
        return s.fk(loc)
    def skin(s,W,j,ids=None):
        A=np.array([W[b]@s.inv[b] for b in s.sl]);P=s.sh[j][1];ii,w=s.W[j]
        if ids is not None:P,ii,w=P[ids],ii[ids],w[ids]
        return np.einsum('nk,nkij,nj->ni',w,A[ii][:,:,:3],np.c_[P,np.ones(len(P))])
def segseg(p1,q1,p2,q2):
    pass
@njit(cache=True)
def step(P,V,W,par,gp,gid,has,rad,cap,yl,ylo,yhi,zl,zlo,zhi,damp,stiff,grav,fric,fol,ctag,CA,CB,CR,CT,left,hp,hr,dt,nocol):
    n=len(P);last=np.zeros(3)
    for j in range(n):
        g=gid[j]
        if par[j]<0:
            old=P[j].copy();V[j]=P[j];P[j]=W[j,:3,3];last=P[j]-V[j]
            continue
        p=par[j];s=last*fol[g]
        pos=P[j]+s;prev=V[j]+s;V[j]=pos
        v=(pos-prev)*(1-damp[g]);v[1]-=grav[g]/60.
        pos=pos+v*dt
        if gp[j]>=0:d0=P[p]-P[gp[j]]
        else:d0=W[p,:3,0].copy()
        l=np.sqrt((d0*d0).sum());d0=d0/l if l>0 else np.array([0.,1.,0.])
        d1=pos-P[p];l=np.sqrt((d1*d1).sum());d1=d1/l if l>0 else np.array([0.,1.,0.])
        L=np.sqrt(((W[j,:3,3]-W[p,:3,3])**2).sum())
        d=(d0*stiff[g]+d1*(1-stiff[g]))*L
        for t in range(2):
            if (yl[j] if t==0 else zl[j]):
                X=W[p,:3,0];A=W[p,:3,1] if t==0 else W[p,:3,2];Nn=W[p,:3,2] if t==0 else W[p,:3,1]
                lo,hi=(ylo[j],yhi[j]) if t==0 else (zlo[j],zhi[j])
                nn=Nn*(d*Nn).sum();e=d-nn;l=np.sqrt((e*e).sum())
                if l>1e-9:
                    a=np.degrees(np.arcsin(min(1.,max(-1.,(e*A).sum()/l))));a=min(hi,max(lo,a));a=np.radians(a)
                    d=nn+l*(np.sin(a)*A+np.cos(a)*X)
        P[j]=P[p]+d
        if nocol:continue
        for c in range(len(CA)):
            if CT[c]&ctag[g]:continue
            rr=CR[c]+rad[j]
            if cap[j]:
                for side in range(2):
                    q=p if side==0 else left[j]
                    if q<0:continue
                    a0=CA[c];u=CB[c]-CA[c];o=P[q].copy();w=P[j]-o;r=a0-o
                    A_=(u*u).sum();b=(u*w).sum();cc=(w*w).sum();e=(w*r).sum();f=(u*r).sum();den=A_*cc-b*b
                    if abs(den)<1e-9:sc=0.;tc=0.;pc=a0;qc=o
                    else:
                        sc=min(1.,max(0.,(b*e-cc*f)/den));tc=min(1.,max(0.,(A_*e-b*f)/den))
                        pc=a0+u*sc;qc=o+w*tc
                    m=qc-pc;l=(m*m).sum()
                    if l<rr*rr and l>0:
                        l=np.sqrt(l);nv=m/l;k=nv*(rr-l);P[q]+=k;P[j]+=k
                        dv=P[j]-V[j];dv=dv-dv*(k*dv).sum();P[j]-=dv*fric[g]
            else:
                a0=CA[c];u=CB[c]-CA[c];l=(u*u).sum();t=0. if l<1e-9 else min(1.,max(0.,((P[j]-a0)*u).sum()/l))
                pc=a0+u*t;m=P[j]-pc;l=(m*m).sum()
                if 0<l<rr*rr:
                    l=np.sqrt(l);nv=m/l;P[j]+=nv*(rr-l);dv=P[j]-V[j];dv=dv-dv*(nv*dv).sum();P[j]-=dv*fric[g]
    for j in range(n):
        if par[j]<0:continue
        p=par[j];L=np.sqrt(((W[j,:3,3]-W[p,:3,3])**2).sum());d=P[j]-P[p];l=np.sqrt((d*d).sum())
        if l>0:P[j]=P[p]+d*(L/l)
class Cloth:
    def __init__(s,b,ovr={},skip=()):
        U={k:dict(v) for k,v in b.U.items()}
        for k,v in ovr.items():U[k].update(v)
        js=[]
        for i,n in enumerate(b.name):
            m=re.search(r'^(.*Cloth.*__[A-Za-z]+_)(\d+)$',n)
            if m:
                a=m[2];col,row=(int(a[0]),int(a[1]) if a[1].isdigit() else ord(a[1])-0x57) 
                js.append((m[1],row,col,i))
        s.groups=sorted({j[0] for j in js});js.sort(key=lambda j:(s.groups.index(j[0]),j[1],j[2]))
        key={(g,r,c):k for k,(g,r,c,i) in enumerate(js)}
        n=len(js);s.i=np.array([j[3] for j in js]);s.names=[b.name[i] for i in s.i]
        s.par=np.array([key.get((g,r-1,c),-1) for g,r,c,i in js]);s.gp=np.array([s.par[p] if p>=0 else -1 for p in s.par])
        s.left=np.array([key.get((g,r,c-1),-1) if r>0 else -1 for g,r,c,i in js])
        s.gid=np.array([s.groups.index(j[0]) for j in js])
        f=lambda i,k,d:U[b.name[i]].get(k,d)
        s.rad=np.array([f(i,'cloth_radius',[.04])[0] or .04 for i in s.i]);s.cap=np.array([f(i,'cloth_use_capsule',[0])[0]>0 for i in s.i])
        s.yl=np.array([f(i,'cloth_y_limited',[0])[0]>0 for i in s.i]);s.zl=np.array([f(i,'cloth_z_limited',[0])[0]>0 for i in s.i])
        Y=np.array([f(i,'cloth_y_angle',[0.,0.])[:2] for i in s.i],float);Z=np.array([f(i,'cloth_z_angle',[0.,0.])[:2] for i in s.i],float)
        s.ylo,s.yhi,s.zlo,s.zhi=Y[:,0].copy(),Y[:,1].copy(),Z[:,0].copy(),Z[:,1].copy()
        G=len(s.groups);s.damp=np.full(G,.5);s.stiff=np.full(G,.05);s.grav=np.ones(G);s.fric=np.zeros(G);s.fol=np.zeros(G);s.ctag=np.zeros(G,int)
        for i,g in zip(s.i,s.gid):
            c=f(i,'cloth_param',None)
            if c:s.damp[g],s.stiff[g]=c[:2];s.grav[g]=c[2] if len(c)>2 else s.grav[g]
            c=f(i,'cloth_param2',None)
            if c:s.fol[g]=c[0];s.fric[g]=c[1] if len(c)>1 else s.fric[g]
            c=f(i,'cloth_tag',None)
            if c:s.ctag[g]=c[0]
        s.col=[(i,U[n]['col'][0],U[n]['col'][1],U[n].get('col_tag',[0])[0]) for i,n in enumerate(b.name) if 'col' in U[n]]
        s.b=b;s.P=None
    def run(s,W,steps=1):
        w=np.array([W[i] for i in s.i]);CA=np.array([W[i][:3,3] for i,_,_,_ in s.col]);CB=np.array([W[i][:3,3]+W[i][:3,0]*l for i,r,l,_ in s.col])
        if s.P is None:s.P=w[:,:3,3].copy();s.V=s.P.copy()
        for _ in range(steps):
            step(s.P,s.V,w,s.par,s.gp,s.gid,s.par,s.rad,s.cap,s.yl,s.ylo,s.yhi,s.zl,s.zlo,s.zhi,s.damp,s.stiff,s.grav,s.fric,s.fol,s.ctag,CA,CB,np.array([c[1] for c in s.col]),np.array([c[3] for c in s.col]),s.left,s.par,s.rad,1.,False)
        out=[m.copy() for m in W]
        for k,i in enumerate(s.i):out[i][:3,3]=s.P[k]
        for k,i in enumerate(s.i):
            if s.par[k]>=0:
                a=s.i[s.par[k]];d=s.P[k]-s.P[s.par[k]];x=d/max(np.linalg.norm(d),1e-9);z=np.cross(x,out[a][:3,1]);z/=max(np.linalg.norm(z),1e-9)
                out[a][:3,0]=x;out[a][:3,2]=z;out[a][:3,1]=np.cross(z,x)
        for k,i in enumerate(s.i): # tips follow their parent's turn
            if s.par[k]>=0 and not (s.par==k).any():
                a=s.i[s.par[k]];out[i][:3,:3]=out[a][:3,:3]@s.b.loc[i][:3,:3]
        cl=set(s.i.tolist())
        for i,p in enumerate(s.b.par): # non-cloth children of cloth joints
            if p in cl and i not in cl:out[i]=out[p]@s.b.loc[i];cl.add(i)
        return out
