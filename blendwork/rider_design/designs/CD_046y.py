"""CD_046y: his own trousers and plates; the orange cloth before hangs short down to the saddle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=next(k for k in g.e.sh if 'Acc' in k and 'hadow' not in k)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([10],y0=.98,out=.010,narrow=0),lambda:a.lap([7],sh=K,y0=.98,out=.013,narrow=0),lambda:a.lap([9],sh=K,y0=.98,out=.018,narrow=0)]
