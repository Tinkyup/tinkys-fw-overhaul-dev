from met import *
import scipy.spatial as ss
W0={}
def remap(key,cols,amt=1.):
    s=scene(key);b=s.b
    W0.setdefault(key,(b.W[1][0].copy(),b.W[1][1].copy()));ii,w=[x.copy() for x in W0[key]]
    if cols:
        P=b.sh[1][1];nm=[b.name[i] for i in b.sl];sk=np.array([bool(re.search('__Sk_[%s]'%cols,n)) for n in nm])
        f=sk[ii]*(w>0);a=(w*f).sum(1);v=np.nonzero(a>0)[0]
        co=s.coat;ck=np.array([bool(re.search('__(Mt|Rl|Rr)_',n)) for n in nm]);co=co[(w[co]*ck[ii[co]]).sum(1)>.6]
        d,q=ss.cKDTree(P[co]).query(P[v],k=8);D=np.zeros((len(v),len(nm)))
        for k in range(8):
            g=1/(d[:,k]+.01)
            for j in range(4):np.add.at(D,(np.arange(len(v)),ii[co[q[:,k]],j]),g*w[co[q[:,k]],j])
        D/=D.sum(1,keepdims=True);E=np.zeros_like(D)
        for j in range(4):np.add.at(E,(np.arange(len(v)),ii[v,j]),w[v,j]*(1-amt*f[v,j]))
        E+=D*(a[v]*amt)[:,None];o=np.argsort(-E,1)[:,:4];x=np.take_along_axis(E,o,1);ii[v]=o;w[v]=x/x.sum(1,keepdims=True)
        print('remap',len(v),'nearest coat cm',(d[:,0]*100).round(1).mean(),flush=True)
    b.W[1]=(ii,w)
def leg(r,l=.1):return {'Loc_L_Leg2Col':{'col':[r,.38,0.]},'Loc_R_Leg2Col':{'col':[r,-.38,0.]},'Jnt_L_Leg1':{'col':[l,.35]},'Jnt_R_Leg1':{'col':[l,-.35]}}
def job(a):
    tag,key,cols,o,cl=a;remap(key,cols);return tag,run((key,o,cl,4))
if __name__=='__main__':
    C=('AttackC','IdleDStart','IdleLoop');scene('x04');scene('v004')
    J=[('now','x04','',{},C),('vanilla','v004','',{},C),('remap345','x04','345',{},C),('leg.11','x04','',leg(.11,.12),C),('remap+leg.10','x04','345',leg(.10,.12),C),('remap+leg.13','x04','345',leg(.13,.13),C),('remap+leg.16','x04','345',leg(.16,.15),C),('remap2345+.13','x04','2345',leg(.13,.13),C)]
    with Pool(4) as p:
        for t,r in p.imap(job,J):show(t,r)
