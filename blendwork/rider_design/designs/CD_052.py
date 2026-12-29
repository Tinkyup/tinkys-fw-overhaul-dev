"""CD_052: his own tunic skirt with its border, scrolls, slits and knots, only shorter, under the belt as on foot, over his own wide trousers"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;cr=g.fabric(480,1300,1250,1500,size=90)
    a.mine(cr,([2],dict(y0=1.08,low=('half',0.62))),H=.62,front=.06,back=.21,flare=.22);a.follow([21,22,23,26,27,28,32,33,34,50,51,52],2);a.follow([6],2,size='ride')
    q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc();v=np.flatnonzero(np.isin(pc,[12,13,37,38,49,55]));X[v,2]-=.020*np.clip((1.08-P[v,1])/.06,0,1);q['done'][v]=True
    a.forward(y0=1.02,k=.36)   # the front whole over the lap
    g.ironed={}   # one line from the belt over the lap
