"""CD_037: her own cream skirt with its slit, the lilac diamonds and the pleated hem, only shorter, under the navy waist sash as on foot; the navy strips before and behind end on the thigh; her own laced shoes; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40)
    a.shorts(navy,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(cr,([0],dict(y0=.95,low=('half',.60,110,150),sew=.06,relief=.6,out=.012)),H=.57,front=.11,back=.26,flare=.22)
    a.drop([2]);a.bits(lambda P:P[:,1].max()<.23 and np.hypot(*P[:,[0,2]].mean(0))>.17)   # the lace frill and its beads at the floor
    a.drop([47]);a.rigid([5,23,35],size=.41,move=(0,.045,.028),pivot=(0,.925,.125))   # the long pendant with its stones, whole, a size smaller, on the front strip
    g.bare(.16,.385);a.shins(.39)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([4],y0=0.95,k=0.45,tilt=0.42,out=0.022,at=.10,narrow=.1,on=[[22,25,26,51,56,57,58,47,23,198,199,201,202],[5,35]]),)]   # front panels whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=.95,k=.33,tilt=.28,out=.030,narrow=0,back=True)]   # the panel behind whole, with its fringe
    g.ironed={}   # one line from the belt over the lap
