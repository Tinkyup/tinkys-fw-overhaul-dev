"""CD_143: his own trousers and the loincloth before and behind with its violet lozenges and meander, only shorter, the waist as on foot; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.legs([1,8,12,13,14,15]) if 0 else None;
    gr=g.fabric(1640,320,1760,440,size=70);bk=g.fabric(1100,120,1160,260,size=30)
    a.charm([24,98,99],group=True,bone={'Jnt_C_Hip':1.},move=(0,0,.012))   # the rosette of the belt with its clasps, whole
    a.asis([18,29,36,100,101,102,103,104,*range(110,115),*range(122,127)],out=.012)   # the three belts whole, as the game made them
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([7],y0=.95,k=.31,tilt=1.05,out=.044,narrow=.1),a.lap([10],y0=.95,k=.36,tilt=.56,out=.042,narrow=.1,back=True))]   # the front panel whole over the lap
