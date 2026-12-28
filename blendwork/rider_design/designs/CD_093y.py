"""CD_093y: nothing new (owner, 2026-12-28: "for nydine also keep existing design"): the dark green hip skirt and under it the black one with its toothed, grey-edged hem, cut slanting as before and short
enough for the saddle; the trousers with their zigzag cuffs, the knee plates, the coin belt and the front panel are her own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.045)))
    gr=g.fabric(560,860,700,1000,size=60).dyed((34,54,32));bk=g.fabric(400,1200,700,1360,size=110);ed=g.fabric(24,1300,160,1314,size=10);over=[i for i in np.unique(pc) if (lambda k:P[k,1].min()>.78 and P[k,1].max()<1.21 and np.abs(P[k,0]).max()<.26)(pc==i) and i not in(0,1)]
    a.legs([1]);tooth=lambda x:np.clip(1.5-np.abs((np.asarray(x)/12.857+.5)%1-.5)*6.2,0,1)   # 28 teeth round the hem
    def side(sd,lo):   # longer over the right thigh, shorter over the left, as the outfit has it
        L=lambda x:lo+(.785-lo)*np.cos(np.radians(np.asarray(x)))**2+.115*np.exp(-((180-np.asarray(x))/50)**2)*0+(.095*np.clip((np.asarray(x)-120)/60,0,1)**2)
        h=lambda x:L(x)-(.012+.014*np.clip((np.abs(np.asarray(x))-40)/40,0,1))*tooth(x)
        def edge(c):
            x=np.arange(-3,184,.5);l=c.line(np.c_[x,h(np.abs(x))+.002],8);c.put(l,ed,up=.8);c.ink(c.line(np.c_[x,h(np.abs(x))+.0065],1.),1.,(20,22,18))
        return h,edge
    for sd,lo,n in((-1,.700,'right'),(1,.755,'left')):
        h,edge=side(sd,lo);a.skirt(bk,h,top=1.05,name='skirt black '+n,side=(sd,),on=[(D,1)],flare=.13,lift=.008,level=True,pleats=56,depth=0.,decos=[a.pleats(14,1.0,.80,(12,14,12)),edge])
    for sd,lo in((-1,.835),(1,.885)):
        q=lambda x,lo=lo:lo+(.862-lo)*np.cos(np.radians(np.asarray(x)))**2+.055*np.clip((np.asarray(x)-120)/60,0,1)**2
        def hem(c,q=q):x=np.arange(-3,184,1.);c.put(c.line(np.c_[x,q(np.abs(x))+.002],5),bk);c.groove(c.line(np.c_[x,q(np.abs(x))+.010],1.4),.6,(10,16,10))
        a.skirt(gr,q,top=1.11,name='skirt green '+str(sd),side=(sd,),on=[(D,1)],over=over,flare=.14,lift=.011,level=True,decos=[hem])
