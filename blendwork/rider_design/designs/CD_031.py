"""CD_031: her own brown skirt with the black strips before and behind, only shorter, under the belt as on foot; brown riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([10])
    br=g.fabric(150,1350,430,1650,size=60).dyed((122,102,72));dk=g.fabric(1090,1400,1200,1900,size=60).dyed((62,50,38));gold=g.fabric(1345,1055,1500,1210,size=60);bk=g.fabric(460,520,700,560,size=30);tab=g.cut(1130,560,1246,1166,key=(188,188,188),tol=22,soft=12)
    a.shorts(dk,top=1.0,decos=[a.field([(-125,1.2),(305,1.2),(305,.90),(-125,.90)],br),a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.mine(br,([2],dict(y0=.955,low=.60,fold=True,relief=.6)),([1],dict(y0=.955,low=.60,fold=True,out=.010,relief=.4,lining=False)),H=.64,front=.06,back=.20,flare=.16)
    a.forward(y0=.955,k=.34)   # the front whole over the lap
