from rend import *
from multiprocessing import Pool
CL=('AttackC','IdleDLoop','IdleLoop','IdleStart','IdleDStart')
@njit(cache=True)
def zpass(S,H,Wd,zb,idb,ids):
    for t in range(len(S)):
        x0,y0,z0=S[t,0];x1,y1,z1=S[t,1];x2,y2,z2=S[t,2]
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(min(y0,y1,y2))),min(H-1,int(max(y0,y1,y2))+1)+1):
            for x in range(max(0,int(min(x0,x1,x2))),min(Wd-1,int(max(x0,x1,x2))+1)+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den
                if a<0 or b<0 or a+b>1:continue
                z=a*z0+b*z1+(1-a-b)*z2
                if z<zb[y,x]:zb[y,x]=z;idb[y,x]=ids[t]
_S={}
def scene(k):
    if k not in _S:
        s=_S[k]=Scene(k);P=s.b.sh[1][1];f=s.F[1][1];n=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);c=P[f].mean(1)
        out=(n*(c-np.c_[np.zeros(len(c)),c[:,1],np.full(len(c),.02)])).sum(1)>0
        # keep only the back/skirt part of the coat (not sleeves): weights on Mt/Rl/Rr/Spine
        nm=np.array([bool(re.search('__(Mt|Rl|Rr)_|Spine|Mant0',s.b.name[i])) for i in s.b.sl]);ii,w=s.b.W[1];bk=(w*nm[ii]).sum(1)[f].mean(1)>.5
        s.outer=np.where(out,1,2);s.outer[~bk]=3;s.ff=f
        s.in_=[(j,f) for j,f,k in s.F if k in(1,2,3)]
        s.clips={c:Clip(c) for c in CL}
    return _S[k]
def poke(s,W,yaws=(180,150,-150,120,-120),sc=150,N=300):
    q={j:s.b.skin(W,j) for j in(0,1,3)};co=q[1][s.ff];inn=np.concatenate([q[j][f] for j,f in s.in_])
    h=W[s.b.ix['Jnt_C_Hip']];fwd=np.degrees(np.arctan2(h[0,2],h[2,2]));tot=0
    for y in yaws:
        a=np.radians(fwd+y);R_=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]])
        r=[]
        for T,ids in((co,s.outer),(inn,np.ones(len(inn),int))):
            Q=(T-h[:3,3])@R_.T;S=np.stack([N/2+Q[...,0]*sc,N/2-Q[...,1]*sc,-Q[...,2]],-1);z=np.full((N,N),1e9);i=np.zeros((N,N),int);zpass(S,N,N,z,i,ids);r+=[z,i]
        tot+=((r[1]==1)&(r[2]<r[0])&(r[2]>r[0]-.3)).sum()
    return tot/len(yaws)*(100/sc)**2  # cm2
def run(a):
    key,ovr,clips,stp=a;s=scene(key);r={}
    for c in clips:
        A=s.clips[c];cl=Cloth(s.b,ovr);cl.run(s.b.pose(A,0),300);p=[];tip=[];fr=[]
        J={n:k for k,n in enumerate(cl.names)}
        for k in range(len(A.fr)):
            Wb=s.b.pose(A,k);W=cl.run(Wb)
            S=Wb[s.b.ix['Jnt_C_Spine1']];tip.append([(np.linalg.inv(S)@np.r_[cl.P[J[n]],1])[:3] for n in('Jnt_C_ClothCD1__Mt_03','Jnt_L_ClothCD1__Rl_03','Jnt_R_ClothCD1__Rr_03')])
            if k%stp==0:p.append(poke(s,W));fr.append(A.fr[k])
        t=np.array(tip);acc=np.linalg.norm(t[2:]-2*t[1:-1]+t[:-2],axis=2)
        r[c]=(np.mean(p),max(p),fr[int(np.argmax(p))],t.std(0).max(1).round(3).tolist(),float(acc.mean()*1000),float(acc.max()*1000),p)
    return r
def show(tag,r):print(tag,' | '.join(f'{c}: poke {v[0]:.0f}/{v[1]:.0f}@{v[2]:.0f} sway {[round(x*100) for x in v[3]]} jit {v[4]:.1f}/{v[5]:.0f}' for c,v in r.items()),flush=True)
