from s6 import *
def wind(a):
    t,o,amp=a;s=scene('x04');b=s.b;A=s.clips['IdleLoop'];cl=Cloth(b,o);cl.run(b.pose(A,0),300);J={n:k for k,n in enumerate(cl.names)};ids=[J[n] for n in('Jnt_C_ClothCD1__Mt_03','Jnt_L_ClothCD1__Rl_03','Jnt_R_ClothCD1__Rr_03')];X=[]
    n=np.nonzero(cl.par>=0)[0]
    for k in range(600):
        w=amp/60*(.5+.5*np.sin(k/60*2*np.pi/2.3)*np.cos(k/60*2*np.pi/1.1+cl.P[n,1]*2)) # gusts from the front, 0..amp of gravity
        cl.V[n,2]+=w/(1-cl.damp[cl.gid[n]]);cl.run(b.pose(A,k%len(A.fr)));X.append(cl.P[ids].copy())
    X=np.array(X)[60:];return t,amp,(np.ptp(X,0).max(1)*100).round(1)
if __name__=='__main__':
    b=scene('x04').b;f=lambda l,p,r=.09:mg(leg(.16,.16),coat(b,rad=r,lim=l,par=p))
    L0={**W2,'Mt':{1:[15,70],2:[10,55],3:[10,55]}}
    V=[('now',{}),('chosen',f(W2,P3(.2,.03,.85))),('lim15/10',f(L0,P3(.2,.03,.85))),('d.12 k.02',f(W2,P3(.12,.02,.8))),('d.3',f(W2,P3(.3,.03,.85)))]
    with Pool(4) as p:
        for r in p.map(wind,[(t,o,a) for a in(.25,.6) for t,o in V]):print(*r)
