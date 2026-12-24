from s5 import *
def P3(d,k,g):return {'Mt':[d,k],'Rl':[d,k,g],'Rr':[d,k,g]}
W2={'Mt':{1:[5,70],2:[-10,55],3:[-10,55]},'Rl':W['Rl'],'Rr':W['Rr']}
def flow(a):
    tag,o,c=a;s=scene('x04');b=s.b;A=s.clips[c];cl=Cloth(b,o);cl.run(b.pose(A,0),300);J={n:k for k,n in enumerate(cl.names)};X=[]
    ch=[[J[f'Jnt_{p}_ClothCD1__{q}_0{r}'] for r in range(4)] for p,q in(('C','Mt'),('L','Rl'),('R','Rr'))]
    for k in range(len(A.fr)):
        cl.run(b.pose(A,k));X.append([[cl.P[i].copy() for i in h] for h in ch])
    X=np.array(X);d=np.diff(X,axis=2);d/=np.linalg.norm(d,axis=3,keepdims=True);be=np.degrees(np.arccos(np.clip((d[:,:,1:]*d[:,:,:-1]).sum(3),-1,1)))
    st=np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(3),-1,1)))
    return f'{tag:18s} {c:10s} bend std {be.std(0).mean(1).round(1)} mean {be.mean((0,2)).round(0)} max step deg {st.max((0,2)).round(0)} mean step {st.mean((0,2)).round(2)} late jitter {st[-60:].max():.2f}'
if __name__=='__main__':
    b=scene('x04').b;L=leg(.16,.16);C=lambda d,k,g:mg(L,coat(b,rad=.09,lim=W2,par=P3(d,k,g)))
    V=[('now',{}),('d.3',C(.3,.03,.85)),('d.2',C(.2,.03,.85)),('d.12',C(.12,.02,.85))]
    with Pool(4) as p:
        for r in p.map(flow,[(t,o,c) for c in('AttackC','IdleDStart','IdleLoop') for t,o in V]):print(r)
