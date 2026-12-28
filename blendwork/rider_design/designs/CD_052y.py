"""CD_052y: her own gown, only shorter: the white pleated skirt with its ringed border, the teal overskirt that opens in front and falls to the sides in its folds, and the long teal panel with the gold scrolls; white riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cr=g.fabric(1480,1640,1720,1900,size=120);gold=g.fabric(330,1130,760,1190,size=60);H=.725
    a.shorts(cr,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    h=lambda x:H+.02*np.exp(-(np.asarray(x)/32.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)
    p=a.skirt(cr,h,top=1.10,on=[],flare=.18,lift=.004,pleats=0)
    k=dict(low=.02,band=.07);a.own([1],p,1.0,h,relief=.25,**k);a.own([0],p,1.03,h,out=.018,relief=.7,**k);a.own([12],p,1.03,h,out=.026,relief=.6,low=.17,band=.07);a.lining([0,1])
