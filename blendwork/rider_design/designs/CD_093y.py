"""CD_093y: her own dress as it is (owner, 2026-12-28: "for nydine also keep existing design"), only shorter: the dark green hip skirt and under it the black one with its toothed, grey-edged, slanting hem;
the trousers with their zigzag cuffs, the knee plates, the coin belt and the front panel are her own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();bk=g.fabric(400,1200,700,1360,size=110)
    a.legs([1]);low=a.bycolour([0],lambda c,p:p[:,1].min()<.785 or len(p)==4 and p[:,1].max()<.81)   # the black skirt with its teeth
    c=[i for i in range(37,120) if (pc==i).any() and P[pc==i,1].min()>.85 and P[pc==i,1].max()<1.04 and np.abs(P[pc==i,0]).max()<.21 and not np.abs(P[pc==i,0]).max()<.053]   # coins and pendants
    f=[i for i in (33,34,63,64,81,85,92,93,94,95,96,102,103) if (pc==i).any()]
    a.mine(bk,([0],dict(where=low&(P[:,1]<.93),lining=False,y0=0.93,low=lambda d,s:np.where(s>0,.56+.13*np.sin(np.radians(d)),.52-.09*np.sin(np.radians(d))))),H=.70,front=.04,back=.12,flare=.13)
    a.asis([0],out=.0,y=.865)   # the dark green yoke fits the hips as on foot: laid on the skirt it stood off in two balls
    g.last=[*getattr(g,'last',[]),lambda:a.lap([14],y0=1.02,k=.62,tilt=.44,out=.022,narrow=0,mask=P[:,2]>0,on=[([i],1.) for i in f if P[pc==i,2].mean()>0])]   # the emblem whole over the lap
    g.ironed={}   # one line from the belt over the lap
