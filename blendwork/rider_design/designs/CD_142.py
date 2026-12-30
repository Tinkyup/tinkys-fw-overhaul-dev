"""CD_142: her own leather skirt with its strips over the red skirt with the white triangles, only shorter, the waist as on foot, over her own shorts"""
from atelier import *
def build(g):
    a=A(g);K=g.e.named('Keep')[0];red=g.fabric(300,40,480,140,size=60)
    a.drop([0],K);g.keepguide=True;a.mine(red,([0],dict(y0=.98,low=.68,out=.028,lining=False)),H=.70,top=.965);g.untangle=True
    g.late=getattr(g,'late',[]);a.rigid([9,10],turn=22,lean=12,move=(.004,0,0),pivot=(.19,1.02,.0))   # the dagger in its green sheath is stiff
