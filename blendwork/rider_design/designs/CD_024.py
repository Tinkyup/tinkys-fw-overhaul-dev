"""CD_024: her own white gown with its slit, only shorter, joined at the braided bands as on foot; her braided belts, sage bands and laced shoes stay; white riding shorts with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;da=next(k for k in g.e.sh if k.endswith('Mat_DressA') and 'hadow' not in k);a.drop([11]);a.drop([0],da);a.drop([0],next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k))   # the garter with its pendant lies under the skirt
    white=g.fabric(1300,1560,1420,1760,size=100);sage=g.fabric(1760,160,1900,230,size=50)
    a.shorts(white,top=1.04,decos=[a.ring(.786,4,sage),a.seam(90),a.seam(270)])
    a.mine(white,([1],dict(y0=.98,relief=.6,lining=False,sew=.04)),H=.62,front=.06,back=.21,flare=.22)
    a.asis([4,5]);a.asis([10,6],out=.002)   # the plaited hip pieces and the garter with its pendant as the game has them
    a.forward(y0=.98,k=.34)   # the front whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([4,5],y0=1.0,k=.60,tilt=.36,out=.020,narrow=0,at=.03,mask=(g.e.sh[D]['P0'][:,2]>0)&(g.e.sh[D]['P0'][:,1]<.99))]   # the plaited trim before it
