"""CD_093y: her own dress as it is (owner, 2026-12-28: "for nydine also keep existing design"), only shorter: the dark green hip skirt and under it the black one with its toothed, grey-edged, slanting hem;
the trousers with their zigzag cuffs, the knee plates, the coin belt and the front panel are her own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();bk=g.fabric(400,1200,700,1360,size=110)
    a.legs([1]);low=a.bycolour([0],lambda c,p:p[:,1].min()<.785 or len(p)==4 and p[:,1].max()<.81)   # the black skirt with its teeth
    c=[i for i in range(37,120) if (pc==i).any() and P[pc==i,1].min()>.85 and P[pc==i,1].max()<1.04 and np.abs(P[pc==i,0]).max()<.21 and not np.abs(P[pc==i,0]).max()<.053]   # coins and pendants
    f=[i for i in (33,34,63,64,81,85,92,93,94,95,96,102,103) if (pc==i).any()]
    g.e.cover(D,np.flatnonzero(low))   # the black skirt anew, close on the thighs: her own one, cut for standing, stood out over the lap like a shelf (critics, 2026-12-30)
    green=g.fabric(560,1330,700,1390,size=60) if 0 else bk.dyed((44,58,42));grey=bk.dyed((112,124,112));H,f_,b_,w_=a.short(.70,.06,.13,.05)
    def tabs(c):   # its teeth: tabs with a point, grey-edged, over the green of the trousers
        u=20.;z=[]
        for i in range(-2,12):
            b=u*i;z+=[(b+3.2,H+.066),(b+3.6,H+.024),(b+u/2,H+.007),(b+u-3.6,H+.024),(b+u-3.2,H+.066)]
        m=c.poly(z+[(330,H-.03),(-120,H-.03)]);c.put(m,green,up=.3);l=c.line(z,4.2);c.put(l,grey,up=.8,ao=.4,aomm=3);c.ink(l,.9,(40,46,42))
    a.skirt(bk,H,f_,b_,on=[],top=.985,flare=w_,lift=.003,ppm=620,decos=[tabs])
    a.asis([0],out=.006,y=.865)   # the dark green yoke fits the hips as on foot: laid on the skirt it stood off in two balls
    g.last=[*getattr(g,'last',[]),lambda:a.lap([14],y0=1.02,k=.62,tilt=.44,out=.022,narrow=0,mask=P[:,2]>0,on=[([i],1.) for i in f if P[pc==i,2].mean()>0])]   # the emblem whole over the lap
    g.ironed={}   # one line from the belt over the lap
