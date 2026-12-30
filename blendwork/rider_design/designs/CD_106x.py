"""CD_106x: his own coat fading from black to steel, with its chains of iron scales, and the blue tabard with its iron lance, only shorter, falling from the shoulders as on foot; trousers fading like it with a chain of the scales down the side, his own plated boots"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    bk=g.fabric(1330,80,1540,200,size=110);st=g.fabric(1300,1160,1480,1240,size=80);iron=g.fabric(560,1300,760,1380,size=60);blue=g.fabric(330,560,440,1000,size=110).dyed(k=.72)
    def feathers(c):
        for r,y in enumerate((.60,.56,.52)):
            n=9
            for i in range(-1,n+1):x=-90+360/n*(i+.5*(r%2));w=360/n*.42;c.groove(c.line([(x-w,y-.05),(x-w*.55,y),(x,y+.045),(x+w*.55,y),(x+w,y-.05)],1.2),.7,(26,34,56));c.groove(c.line([(x,y+.04),(x,y-.03)],1.),.5,(26,34,56))
    def scale(c,x,y,k=1.,w=14):
        q=[(x-w*k,y+.018*k),(x,y+.030*k),(x+w*k,y+.018*k),(x+w*.8*k,y-.012*k),(x,y-.034*k),(x-w*.8*k,y-.012*k)];m=c.poly(q);c.put(m,iron,up=1.8,ao=.6,aomm=4);c.ink(c.line(q,1.3,True),1.,dark(iron))
    def chain(c):
        for y in np.arange(1.0,.66,-.058):scale(c,90,y)
    p=a.pants('regular',bk,hem=.41,decos=[a.grad(st,.74,.55),feathers,chain,a.seam(270)],under=[8,9])
    s=[i for i in range(23,pc.max()+1) if (pc==i).any() and i not in(76,77,78) and P[pc==i,1].max()<1.08 and np.abs(P[pc==i,0]).max()<.40 and np.ptp(P[pc==i],0).max()<.2];lo=[i for i in s if P[pc==i,1].min()<.72];a.drop(lo)
    a.mine(bk,([0],dict(y0=1.04,low=.69,fold=True,wide=.24)),([1,2],dict(y0=1.04,low=.72,fold=True,out=.006)),H=.70,front=.13,back=.12,flare=.10)
    a.drop([i for i in s if P[pc==i,1].min()<.80 and P[pc==i,2].mean()>0])   # the end of the chain crumpled at the bent hip
    a.follow([i for i in s if i not in lo],1,size=1.);a.follow([i for i in s if i not in lo and P[pc==i,0].mean()>0],2,size=1.)
    a.rigid([76],size=.40,turn=-20,move=(0,.050,.026),bone={'Jnt_C_Hip':1.})
    a.ownside([8,9])
    g.ironed={}   # one line from the belt over the lap
