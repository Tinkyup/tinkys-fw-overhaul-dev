"""Real contact between an outfit and its mount: every edge of the outfit against every face of the mount and its armour, and the other way round, in every mounted class
(all horse, ostrich, pegasus and wyvern armours and the elephant), at rest, riding and attacking. The pictures of solve_touch.py missed cloth that goes into a saddle without a hole
round it (owner, 2026-12-25, screenshots of CD_x06, CD_103 and CD_004).
contact(b, m) gives {armour: [(clip, frame, faces of the outfit that a mount goes through, where in the bind pose)]}. A cut of the mesh does not move what is left, so the same list on the normal outfit says
where the cloth has to end. python3 contact.py OUT.pkl [MODELS_DIR|-] CD_..."""
import os,sys,pickle
import numpy as np
from numba import njit
import tview
from tview import *
from fit import tuner
import mount_capes_table as MT
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','native12'))
from rider_outfits import RIDERS
from multiprocessing import Pool
P=plan();SEX={};CP={v[0]:k for k,v in RIDERS.items()}
for (q,_),v in P.items():SEX.setdefault(q,v[0])
HORSE=sorted({a for _,a in P})
for m_ in sorted({q for q,_ in P}):   # a class that the plan leaves out for an outfit: its own clips with that class's mount and weapon
    own=next(v for (q,_),v in P.items() if q==m_)
    for a_ in HORSE:
        if (m_,a_) not in P:
            o_=next((v for (q,b),v in P.items() if b==a_ and v[0]==own[0]),None)
            if o_:P[m_,a_]=(own[0],own[1],o_[2],o_[3],own[4])
ARMS=HORSE+list(tview.OTHER)
CLIPS=[(('IdleLoop',),(.05,.35,.65,.95)),(('RunLoop',),(.05,.2,.35,.5,.65,.8,.95)),(('AttackC','AttackSC','AttackMC'),(.1,.2,.3,.4,.5,.6,.7,.8,.9))]   # bows and tomes have no AttackC
LANCE=[a+'+W2' for a in('CD_290','CD_283')]   # the same classes with the lance, whose rest and thrust sit differently (owner's screenshots, 2026-12-30: Great Knight with lance and shield)
def tune(a):
    a=a.split('+')[0]
    if a in MCOL:return lambda m:(lambda c:tuner(*MT.CLASSES[c]) if c else None)(MT.BODIES.get(CP.get(m,m)))
    peg=a in MT.PEGASUS;S=MT.PEGASI if peg else MT.FLYERS;v=MT.WINGS if peg else MT.BROAD if a==MT.ELEPHANT else MT.AIR
    return lambda m:tuner(*v) if CP.get(m,m) in S else None
@njit(cache=True)
def hits(V,E,T,F,cell,lo,nx,ny,nz,head,nxt,item):
    """edges E of V against the faces F of T, filed in a grid: edge, share along it, face, its two shares"""
    I=[0];G=[0.];J=[0];U=[0.];O=[0.];D=[0.]
    for i in range(len(E)):
        a=V[E[i,0]];d=V[E[i,1]]-a;b=a+d
        x0=int((min(a[0],b[0])-lo[0])/cell);x1=int((max(a[0],b[0])-lo[0])/cell);y0=int((min(a[1],b[1])-lo[1])/cell);y1=int((max(a[1],b[1])-lo[1])/cell);z0=int((min(a[2],b[2])-lo[2])/cell);z1=int((max(a[2],b[2])-lo[2])/cell)
        if x1<0 or y1<0 or z1<0 or x0>=nx or y0>=ny or z0>=nz:continue
        for x in range(max(x0,0),min(x1,nx-1)+1):
            for y in range(max(y0,0),min(y1,ny-1)+1):
                for z in range(max(z0,0),min(z1,nz-1)+1):
                    k=head[(x*ny+y)*nz+z]
                    while k>=0:
                        t=item[k];k=nxt[k]
                        p=T[F[t,0]];u=T[F[t,1]]-p;v=T[F[t,2]]-p
                        h0=d[1]*v[2]-d[2]*v[1];h1=d[2]*v[0]-d[0]*v[2];h2=d[0]*v[1]-d[1]*v[0];q=u[0]*h0+u[1]*h1+u[2]*h2
                        if abs(q)<1e-14:continue
                        s0=a[0]-p[0];s1=a[1]-p[1];s2=a[2]-p[2];r=(s0*h0+s1*h1+s2*h2)/q
                        if r<0 or r>1:continue
                        c0=s1*u[2]-s2*u[1];c1=s2*u[0]-s0*u[2];c2=s0*u[1]-s1*u[0];w=(d[0]*c0+d[1]*c1+d[2]*c2)/q
                        if w<0 or r+w>1:continue
                        g=(v[0]*c0+v[1]*c1+v[2]*c2)/q
                        if 0<=g<=1:I.append(i);G.append(g);J.append(t);U.append(r);O.append(w);m0=u[1]*v[2]-u[2]*v[1];m1=u[2]*v[0]-u[0]*v[2];m2=u[0]*v[1]-u[1]*v[0];D.append(abs(d[0]*m0+d[1]*m1+d[2]*m2)/(np.sqrt(m0*m0+m1*m1+m2*m2)+1e-12)*min(g,1-g))
    return np.array(D)[1:],np.array(I)[1:],np.array(G)[1:],np.array(J)[1:],np.array(U)[1:],np.array(O)[1:]
@njit(cache=True)
def file(T,F,cell,lo,nx,ny,nz):
    n=0
    for t in range(len(F)):
        a=1
        for k,m in((0,nx),(1,ny),(2,nz)):
            p=T[F[t,0],k];q=T[F[t,1],k];r=T[F[t,2],k];i=max(int((min(p,q,r)-lo[k])/cell),0);j=min(int((max(p,q,r)-lo[k])/cell),m-1);a*=max(j-i+1,0)
        n+=a
    head=np.full(nx*ny*nz,-1);nxt=np.empty(n,np.int64);item=np.empty(n,np.int64);n=0
    for t in range(len(F)):
        I=np.zeros(3,np.int64);J=np.zeros(3,np.int64)
        for k,m in((0,nx),(1,ny),(2,nz)):
            p=T[F[t,0],k];q=T[F[t,1],k];r=T[F[t,2],k];I[k]=max(int((min(p,q,r)-lo[k])/cell),0);J[k]=min(int((max(p,q,r)-lo[k])/cell),m-1)
        for x in range(I[0],J[0]+1):
            for y in range(I[1],J[1]+1):
                for z in range(I[2],J[2]+1):c=(x*ny+y)*nz+z;item[n]=t;nxt[n]=head[c];head[c]=n;n+=1
    return head,nxt,item
def edges(F):
    e=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[0,2]]],1).astype(np.int64);n=int(e.max())+1;u,j,i=np.unique(e[:,0]*n+e[:,1],return_index=True,return_inverse=True);return np.c_[u//n,u%n],i.ravel().reshape(3,-1).T,j%len(F)
def cross(V,F,T,G,B,cell=.03,FE=None):
    """where the mesh (T,G) goes through (V,F): the faces, and the places B (the outfit's own points in the bind pose) of every crossing: (faces, points, how far the edge goes on past the other surface, its shorter end)"""
    none=(np.zeros(0,np.int64),np.zeros((0,3)),np.zeros(0))
    if not len(G):return none
    lo=V[F].reshape(-1,3).min(0)-1e-3;hi=V[F].reshape(-1,3).max(0)+1e-3;X=T[G];k=((X.min(1)<hi)&(X.max(1)>lo)).all(1);G=G[k]
    if not len(G):return none
    n=np.maximum(((hi-lo)/cell).astype(int)+1,1);E,ei,own=FE or edges(F);dd,i,g,_,_,_=hits(V,E,T,G,cell,lo,*n,*file(T,G,cell,lo,*n));f=[own[i]];q=[dd];p=[B[E[i,0]]*(1-g[:,None])+B[E[i,1]]*g[:,None]]
    D=edges(G)[0];X=T[D];D=D[((X.min(1)<hi)&(X.max(1)>lo)).all(1)]
    if len(D):dd,_,_,t,r,w=hits(T,D,V,F,cell,lo,*n,*file(V,F,cell,lo,*n));f.append(t);q.append(dd);p.append(B[F[t,0]]*(1-r-w)[:,None]+B[F[t,1]]*r[:,None]+B[F[t,2]]*w[:,None])
    return np.concatenate(f),np.concatenate(p),np.concatenate(q)
CACHE=os.environ.get('POSE_CACHE','/tmp/w/pose/')
def simulate(b,m,arm,settle=150):
    """the same as tview.mounted for all clips, kept on disk: the cloth's joints do not depend on the mesh, so one run serves every version of an outfit.
    -> [(clip, frame, matrices of the skin's slots, hip, mount file)]"""
    import hashlib   # the joints' places and cloth values belong to the key: capes hung anew were measured with the old joints (2026-12-30)
    f=f'{CACHE}{m}.{arm}.'+hashlib.md5(np.asarray(b.loc).astype('f4').tobytes()+np.asarray(b.sl).tobytes()+np.asarray(b.inv).astype('f4').tobytes()+repr([(n,sorted((k,str(v)) for k,v in u.items())) for n,u in sorted(b.U.items())]).encode()).hexdigest()[:10]+'.pkl'
    if os.path.exists(f):return pickle.load(open(f,'rb'))
    base=arm.split('+')[0];sex,a,w,horse,u=P[m,base] if (m,base) in P else (lambda k:(k[0],tview.OTHER[base][0][k[0]!='男'],tview.OTHER[base][2],tview.OTHER[base][1],[]))(next(v for (q,_),v in P.items() if q==m));o=[]
    arm,_,w2=arm.partition('+');w=w2 or w;tu=tune(arm)(m);h=body(horse or arm);ar=body(arm);A_=aset(a+'_'+w,'IdleLoop') if 0 else None
    for cs,fr in CLIPS:
        for cn in cs:
            try:s=aset(a+'_'+w,cn);rc,mc=clip(s,cn);break
            except (AttributeError,FileNotFoundError,TypeError):s=None
        if s is None:o.append((cs[0],None,'no clip here'));continue
        n=min(len(rc.fr),len(mc.fr));ks=np.arange(n);c=Cloth(b);gs=cape_groups(b,c)
        if tu:tu(c,gs)
        W=b.pose(rc,ks);Wh=h.pose(mc,ks);Wa=ar.pose(mc,ks);ca=Cloth(ar,mount=False);e=(np.zeros((0,3)),np.zeros((0,3)),np.zeros(0),np.zeros(0,int))
        A,E,R,T=cols(b,W);x,y,r,t=cols(h,Wh,MCOL.get(arm) if tu else None);p,q,rr,tt=cols(ar,Wa);want={int(z*(n-1)):z for z in fr};k0=settle;h.prep();ar.prep();F=np.concatenate([h.F,ar.F+len(h.V)])
        for k in [0]*settle+list(range(max(want)+1)):
            c.run(W[k],(A[k],E[k],R,T),(x[k],y[k],r,t));ca.run(Wa[k],(p[k],q[k],rr,tt),e)
            if k0>0:k0-=1;continue
            if k in want:
                g=f"{CACHE}mount.{arm}.{a}_{w}.{cn}.{k}.npz"
                if not os.path.exists(g):
                    V=np.concatenate([h.skin(Wh[k]),ar.skin(ca.out(Wa[k]))]).astype('f4');d=V-W[k][b.ix['Jnt_C_Hip'],:3,3];z=((np.abs(d)<[.75,1.,1.1])[F]).all(2).any(1);u_,i_=np.unique(F[z],return_inverse=True);tmp=f'{g}.{os.getpid()}.npz';np.savez(tmp,V=V[u_],F=i_.reshape(-1,3).astype('i4'));os.replace(tmp,g)
                o.append((cn,want[k],(c.out(W[k])[b.sl]@b.inv)[:,:3].astype('f4'),W[k][b.ix['Jnt_C_Hip'],:3,3].copy(),g))
    os.makedirs(CACHE,exist_ok=True);pickle.dump(o,open(f+'.%d'%os.getpid(),'wb'));os.replace(f+'.%d'%os.getpid(),f);return o
def armours(m):return [a for a in ARMS if (m,a) in P or a in tview.OTHER and not (a in('CD_280','CD_296','CD_294') and SEX.get(m)=='男')]
def faces(b):
    f=b.F;return np.flatnonzero(np.linalg.norm(np.cross(b.V[f[:,1]]-b.V[f[:,0]],b.V[f[:,2]]-b.V[f[:,0]]),axis=1)>1e-10)
def posed(b,A):
    A=np.concatenate([A,np.tile([[[0,0,0,1]]],(len(A),1,1))],1).astype(float);return skin_(A,b.V.astype(float),b.I,b.Wt)
def loose(b):
    from solve_touch import sheets
    if not hasattr(b,'_soft'):b._soft=sheets(b)[1]
    return b._soft
def contact(b,m,arms=None,sim=None,soft=True):
    """sim: the body that the cloth is simulated on, when there is no run on disk"""
    o={};k=faces(b)
    if soft:k=k[~loose(b)[k]]   # not the legs, skin and hands: sitting and holding
    F=b.F[k].astype(np.int64);FE=edges(F)
    for a in arms or armours(m):
        r=[]
        for x in simulate(sim or b,m,a):
            if x[1] is None:r.append(x);continue
            z=np.load(x[4]);f,p,d=cross(posed(b,x[2]),F,z['V'].astype(float),z['F'].astype(np.int64),b.V,FE=FE);r.append((x[0],x[1],k[f].astype('i4'),p.astype('f4'),d))
        o[a]=r
    return o
KINDS=('Idle','Run','Attack')
def pack(r):
    """the crossings of one armour as whole numbers: face, height in the bind pose (cm), direction there (5 degrees, 0 = back), clip"""
    o=[np.zeros(0,np.int64)]
    for x in r:
        if x[1] is None or not len(x[2]):continue
        k=next(i for i,q in enumerate(KINDS) if x[0].startswith(q));p=x[3];y=np.clip(np.ceil(p[:,1]*100),0,249).astype(np.int64);a=((np.degrees(np.arctan2(p[:,0],p[:,2]))+180)/5).astype(np.int64)%72;o.append(np.unique((((x[2].astype(np.int64)*250+y)*72+a)*3+k)*4+np.digitize(x[4],(.003,.006,.012))))
    return np.unique(np.concatenate(o))
def unpack(c):
    """-> face, height (m), direction (degrees, 0 = front), clip, depth class (0: under 3 mm, 1: 6, 2: 12, 3: more)"""
    d=c%4;c=c//4;k=c%3;c=c//3;a=c%72;c=c//72;return c//250,(c%250)/100,a*5-177.5,k,d
def one(x):
    d,m,a=x
    try:return m,a,pack(contact(Body_(m,None if d=='-' else f'{d}/{m}.zst'),m,[a])[a])
    except Exception:
        import traceback;return m,a,traceback.format_exc()[-300:]
def Body_(m,p,c={}):
    if (m,p) not in c:c.clear();b=Body(m,p);b.prep();c[m,p]=b
    return c[m,p]
if __name__=='__main__':
    out,d,*L=sys.argv[1:];R={};os.makedirs(CACHE,exist_ok=True)
    with Pool(4) as p:
        for m,a,r in p.imap(one,[(d,m,a) for m in L for a in armours(m)],2):
            R.setdefault(m,{})[a]=r
            if isinstance(r,str):print(m,a,r,flush=True)
            if len(R[m])==len(armours(m)):pickle.dump(R,open(out,'wb'))
    pickle.dump(R,open(out,'wb'))
