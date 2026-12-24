from s6 import *
from v3 import frames
PATH['new']='/tmp/w/CD_x04.new.bfres.zst'
CLS=('AttackC','IdleDStart','IdleLoop','IdleDLoop','IdleStart')
def met1(a):
    k,c=a;return k,c,run((k,{},(c,),4))
def skin(a):
    # skin of the legs showing in front of the garments (coat left out), eight directions
    k,c=a;s=scene(k);b=s.b;A=s.clips[c];cl=Cloth(b,{});cl.run(b.pose(A,0),300);tot=[]
    for i in range(len(A.fr)):
        Wk=cl.run(b.pose(A,i))
        if i%20:continue
        T=[b.skin(Wk,j)[f] for j,f in s.in_];I=np.concatenate([np.full(len(t),1 if n==0 else 2) for n,t in enumerate(T)]);T=np.concatenate(T);h=Wk[b.ix['Jnt_C_Hip']];n=0
        for y in range(0,360,45):
            a_=np.radians(y);R_=np.array([[np.cos(a_),0,-np.sin(a_)],[0,1,0],[np.sin(a_),0,np.cos(a_)]]);Q=(T-h[:3,3])@R_.T;S=np.stack([110+Q[...,0]*110,40-Q[...,1]*110,-Q[...,2]],-1);z=np.full((160,220),1e9);d=np.zeros((160,220),int);zpass(S,160,220,z,d,I);n+=(d[30:120]==1).sum()
        tot.append(n/8/1.21)
    return k,c,np.mean(tot),max(tot)
def pic(a):
    k,c,fr=a;return frames(k,c,fr,yaws=(180,125),sz=560,sc=280)
if __name__=='__main__':
    with Pool(4) as p:
        m=p.map_async(met1,[(k,c) for c in CLS for k in('x04','new','v004')],1);k=p.map_async(skin,[(k,c) for c in CLS[:2] for k in('x04','new')],1)
        g=[p.map_async(pic,[(k,c,f) for k in('x04','new')],1) for c,f in(('AttackC',(76.,144.,200.)),('IdleDStart',(32.,)))]
        for a in m.get():show(a[0],a[2])
        for a in k.get():print('skin cm2',a)
        import pickle;pickle.dump([x.get() for x in g],open('pics.pkl','wb'))
