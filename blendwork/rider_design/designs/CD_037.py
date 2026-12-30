"""CD_037: her own cream skirt with its slit, the lilac diamonds and the pleated hem, only shorter, under the navy waist sash as on foot; the navy strips before and behind end on the thigh; her own laced shoes; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40)
    a.shorts(navy,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    P0_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P0_[:,1]<1.0)&(g.e.on(D,'Arm|Hand')<.2)));H,f_,b_,w_=a.short(.72,.05,.12,.14);lo=H   # the skirt cut short stood off in two halves (critics, 2026-12-30): made new
    lav=cr.dyed((170,168,226))
    def draw(c):
        t=np.linspace(-9,196,240);z=[(x,lo+.030+.006*abs(np.sin(np.radians(x)*9))) for x in t];m=c.poly(z+[(196,lo-.03),(-9,lo-.03)]);c.put(m,lav,up=.5,ao=.4,aomm=3);c.ink(m,1.1,(92,88,140))
        for t in(14,34,54,74,94,114,134,156):c.groove(c.line([(t,1.0),(t+1.5,lo+.04)],1.7),.7,(170,160,140))
    a.skirt(cr,H,f_,b_,on=[],top=1.03,flare=w_,lift=.015,ppm=560,decos=[draw]);g.untangle=True
    a.drop([2]);a.bits(lambda P:P[:,1].max()<.23 and np.hypot(*P[:,[0,2]].mean(0))>.17)   # the lace frill and its beads at the floor
    a.drop([47,4]);a.drop([5,23,35])   # the long pendant with its stones, whole, a size smaller, on the front strip
    g.bare(.16,.345);a.shins(.39)
    g.last=[*getattr(g,'last',[]),None]
    g.e.cover(D,np.flatnonzero((a.pc()==4)&(g.e.sh[D]['P0'][:,1]<g.e.sh[D]['P0'][a.pc()==4][:,1].min()+.10)));None   # front panels whole over the lap
    a.follow([9],0,size=('lie',0.005))   # the panel behind whole, with its fringe
    g.ironed={}   # one line from the belt over the lap
