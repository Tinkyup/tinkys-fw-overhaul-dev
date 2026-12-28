"""CD_106x: trousers fading from black to steel blue with the dark feathers of his coat's hem, a chain of its iron scales down the side, his own plated boots; the coat goes on below the waist as a short skirt fading to steel, with
a belt of his iron at the waist, the blue tabard, its iron lance and the two chains of scales"""
from atelier import *
import re
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc();low=[i for i in range(3,pc.max()+1) if (pc==i).any() and P[pc==i][:,1].min()>.44 and P[pc==i][:,1].max()<1.05 and np.abs(P[pc==i][:,0]).max()<.40];a.ready({D:[0,1,2]+low});a.drop(low);g.e.cover(D,np.flatnonzero(np.isin(pc,[0,1,2])&(P[:,1]<np.where(P[:,2]<0,1.022,1.0))))
    X=q['P'];v=np.flatnonzero(np.isin(pc,[0,1,2])&(q['drop']!=9)&(X[:,1]<1.34)&(np.abs(X[:,0])<.32));t=np.clip((1.34-X[v,1])/.27,0,1);t=t*t*(3-2*t);e=np.hypot(X[v,0]/.172,X[v,2]/.142);k=1-t*.9*np.clip(1-1/np.maximum(e,1e-6),0,1);X[v,0]*=k;X[v,2]*=k;q['done'][v]=True   # the coat is gathered under a belt of his iron
    bk=g.fabric(1330,80,1540,200,size=110);st=g.fabric(1300,1160,1480,1240,size=80);iron=g.fabric(560,1300,760,1380,size=60);blue=g.fabric(330,560,440,1000,size=110).dyed(k=.72);H=.785
    def feathers(c):
        for r,y in enumerate((.60,.56,.52)):
            n=9
            for i in range(-1,n+1):x=-90+360/n*(i+.5*(r%2));w=360/n*.42;c.groove(c.line([(x-w,y-.05),(x-w*.55,y),(x,y+.045),(x+w*.55,y),(x+w,y-.05)],1.2),.7,(26,34,56));c.groove(c.line([(x,y+.04),(x,y-.03)],1.),.5,(26,34,56))
    def scale(c,x,y,k=1.,w=14):
        q=[(x-w*k,y+.018*k),(x,y+.030*k),(x+w*k,y+.018*k),(x+w*.8*k,y-.012*k),(x,y-.034*k),(x-w*.8*k,y-.012*k)];m=c.poly(q);c.put(m,iron,up=1.8,ao=.6,aomm=4);c.ink(c.line(q,1.3,True),1.,dark(iron))
    def chain(c):
        for y in np.arange(1.0,.66,-.058):scale(c,90,y)
    p=a.pants('regular',bk,hem=.41,decos=[a.grad(st,.74,.55),feathers,chain,a.seam(270)],under=[8,9])
    def coat(c):
        for x0 in(0,180):
            m=c.poly([(x0-9,1.2),(x0+9,1.2),(x0+11,H-.1),(x0-11,H-.1)]);c.put(m,blue,up=-.4);c.ink(m,1.6,(12,14,24))
            l=[(x0,1.03),(x0+3.4,.975),(x0+2.2,.90),(x0+4.6,.875),(x0,.80+(.05 if x0 else 0)),(x0-4.6,.875),(x0-2.2,.90),(x0-3.4,.975)];m=c.poly(l);c.put(m,iron,up=1.8,ao=.6,aomm=4);c.ink(c.line(l,1.3,True),1.,dark(iron))
        for x in(28,152):
            for y in np.arange(1.0,H+.03,-.043):scale(c,x,y,.72,7.5)
        for i in range(30):
            x=-90+12*(i+.5)
            if min(abs((x-z+180)%360-180) for z in(0,180))>15:c.groove(c.line([(x-6,H-.03),(x-3.5,H+.02),(x,H+.05),(x+3.5,H+.02),(x+6,H-.03)],1.2),.7,(24,32,52))
    a.skirt(bk,H,on=[(D,0),(D,1),(D,2)],top=1.045,front=.06,back=.13,flare=.13,lift=.004,decos=[a.grad(st,H+.13,H+.0,.8),coat])
    def belt(c):
        for y in(1.049,1.003):r=c.line([(-20,y),(200,y)],4);c.put(r,iron.dyed(k=1.15),up=1.2);c.ink(r,1.,(14,14,20))
        for x in range(0,181,20):l=[(x-6.5,1.026),(x,1.044),(x+6.5,1.026),(x,1.008)];m=c.poly(l);c.put(m,iron.dyed(k=1.1),up=1.8,ao=.6,aomm=4);c.ink(c.line(l,1.2,True),1.,dark(iron))
    b=a.skirt(bk,lambda x:.998+0*x,on=[(D,0),(D,1),(D,2)],top=1.054,flare=0.,lift=.012,name='belt',decos=[belt])
    a.waist([p for p in g.parts if p.name.startswith(('skirt','belt'))],y0=.98,y1=1.05)
    sp=next(b for b in g.e.pal if re.fullmatch('Jnt_C_Spine1?',b));v=np.flatnonzero(np.isin(pc,[0,1,2])&(q['drop']!=9)&(P[:,1]<1.16)&(np.abs(P[:,0])<.30));t=1-.85*np.clip((X[v,1]-.98)/.07,0,1);u=pc[v]==0;X[v,2]-=np.where(u&(X[v,2]>.03),.010*np.clip((1.16-X[v,1])/.05,0,1),0);g.hang(D,v,{'Jnt_C_Hip':t,sp:1-t});q['done'][v]=True   # held by the belt: his cloth joints blew the front out over it
    a.ownside([8,9])
