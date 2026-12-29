"""CD_052y: her own gown, only shorter: the white pleated skirt with its ringed border, the teal overskirt that opens in front and falls to the sides in its folds, and the long teal panel with the gold scrolls; white riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1480,1640,1720,1900,size=120);gold=g.fabric(330,1130,760,1190,size=60);H=.725
    a.shorts(cr,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(cr,([1],dict(y0=1.00,sew=.04,relief=.6)),([0],dict(y0=1.05,low=('hem',.03),out=.026,relief=.6)),([12],dict(y0=1.05,sew=.04,out=.034,relief=.6,lining=False)),H=.62,front=.06,back=.21,flare=.22)   # her overskirt falls to the sides in steps, as on foot
    g.ironed={}   # one line from the belt over the lap
