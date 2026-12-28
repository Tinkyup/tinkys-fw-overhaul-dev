"""CD_113w: her own cream gown with its swags, ruffles and flounce, open before over the red one, and the ribbons behind, only shorter, the waist as on foot; the gold chain ends above the saddle; red riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24)
    a.shorts(red,least=.007,most=.013,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)]);a.trim([9],.86,front=True)
    a.mine(red,([1],dict(y0=1.0,sew=.02)),([0],dict(y0=1.02,sew=.10,out=.006)),([2],dict(y0=1.04,sew=.05,out=.014)),flare=.18)
