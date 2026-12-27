"""CD_106x: trousers fading from black to steel blue with the dark feathers of his coat's hem, a chain of its iron scales down the side; coat and blue tabard end over the thighs, his own plated boots"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();sc=[i for i in range(28,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].max()<.84 and P[pc==i][:,1].min()>.44 and np.ptp(P[pc==i][:,1])<.14];a.ready({D:[0,1,2]+sc});a.drop(sc);a.coat(0,.845,slim=.5,cut=False);[a.coat(i,.803,slim=.42,cut=False) for i in(1,2)]
    bk=g.fabric(1330,80,1540,200,size=110);st=g.fabric(1300,1160,1480,1240,size=80);iron=g.fabric(560,1300,760,1380,size=60);a.shift([i for i in range(pc.max()+1) if (pc==i).any() and .80<P[pc==i][:,1].min() and P[pc==i][:,1].max()<1.3 and np.abs(P[pc==i][:,0]).max()<.09 and P[pc==i][:,2].max()<-.10],0,-.028);a.shift([22],0,-.030);blue=g.fabric(480,700,800,1000,size=110)
    def feathers(c):
        for r,y in enumerate((.60,.56,.52)):
            n=9
            for i in range(-1,n+1):x=-90+360/n*(i+.5*(r%2));w=360/n*.42;c.groove(c.line([(x-w,y-.05),(x-w*.55,y),(x,y+.045),(x+w*.55,y),(x+w,y-.05)],1.2),.7,(26,34,56));c.groove(c.line([(x,y+.04),(x,y-.03)],1.),.5,(26,34,56))
    def chain(c):
        for y in np.arange(1.0,.66,-.058):
            q=[(90-14,y+.018),(90,y+.030),(90+14,y+.018),(90+11,y-.012),(90,y-.034),(90-11,y-.012)];m=c.poly(q);c.put(m,iron,up=1.8,ao=.6,aomm=4);c.ink(c.line(q,1.3,True),1.,dark(iron))
    p=a.pants('regular',bk,hem=.41,decos=[a.grad(st,.74,.55),feathers,chain,a.seam(270)],under=[8,9])
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==22)&(np.abs(q["P"][:,0])>.045));y0=q["P"][v,1].min();x=np.abs(q["P"][v,0]);q["P"][v,0]=np.sign(q["P"][v,0])*(.045+(x-.045)*.35);q["P"][v,1]=np.minimum(q["P"][v,1],1.06+(q["P"][v,1]-1.06)*.35);q["done"][v]=True
