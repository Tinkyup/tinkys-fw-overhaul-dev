"""CD_037: her own cream skirt with its slit, the lilac diamonds and the pleated hem, only shorter, under the navy waist sash as on foot; the navy strips before and behind end on the thigh; her own laced shoes; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40)
    a.shorts(navy,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(cr,([0],dict(y0=.95,low=('half',.60,110,150),sew=.06,relief=.6,out=.012)),H=.57,front=.11,back=.26,flare=.22)
    a.drop([2]);a.bits(lambda P:P[:,1].max()<.23 and np.hypot(*P[:,[0,2]].mean(0))>.17)   # the lace frill and its beads at the floor
    a.drop([47]);a.drop([5,23,35])   # the long pendant with its stones, whole, a size smaller, on the front strip
    g.bare(.16,.345);a.shins(.39)
    g.last=[*getattr(g,'last',[]),None]
    g.e.cover(D,np.flatnonzero((a.pc()==4)&(g.e.sh[D]['P0'][:,1]<g.e.sh[D]['P0'][a.pc()==4][:,1].min()+.10)));a.follow([4],0,size=('lie',0.012,.45))   # front panels whole over the lap
    a.follow([9],0,size=('lie',0.005))   # the panel behind whole, with its fringe
    g.ironed={}   # one line from the belt over the lap
