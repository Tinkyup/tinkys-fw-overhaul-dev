"""CD_125: her own red drape over the right hip and the green bodice with its panels before and behind, only shorter, the waist as on foot; dark riding shorts up to the belt with an ember edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    dk=g.fabric(100,970,340,1030,size=50);em=g.fabric(1440,1060,1550,1400,size=70).dyed((150,42,46));bk=g.fabric(1600,1540,1880,1640,size=24) if 0 else dk
    a.shorts(dk,top=1.13,decos=[a.ring(.945,34,em),a.ring(.786,4,em),a.seam(90),a.seam(270)]);fl=g.cut(1818,820,1892,1200);H=.735
    a.mine(em,([1],dict(y0=.99,low=('hem',0.),wide=.20)),([0],dict(y0=.99,low=('hem',0.),out=.014)),H=.63,front=.06,back=.20,flare=.20)
    g.last=[*getattr(g,'last',[]),lambda:a.charm([38,42,43],group=True,bone={'Jnt_C_Hip':1.},move=(-.014,.034,0))]   # the red bow hangs from the belt: the band it was tied in lies under the shorts
