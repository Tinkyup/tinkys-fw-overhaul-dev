"""CD_024: a short skirt of the white gown with its border of feathers along the hem, whole all round; her braided belts, sage bands and laced shoes stay; white riding shorts with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;da=next(k for k in g.e.sh if k.endswith('Mat_DressA') and 'hadow' not in k);a.drop([1,6,10,11]);a.drop([0],da)   # the slit gown; the garter with its pendant lies under the skirt
    white=g.fabric(1300,1560,1420,1760,size=100);sage=g.fabric(1760,160,1900,230,size=50);feath=a.lines(1184,1830,1549,2016,tol=40,soft=40)
    a.shorts(white,decos=[a.ring(.786,4,sage),a.seam(90),a.seam(270)]);H=.735
    a.skirt(white,H,top=1.10,front=.05,back=.125,flare=.18,on=[],over=[0,4,5],pleats=20,depth=.004,decos=[a.pleats(20,1.0,H+.13,(196,188,196)),a.frieze(feath,H+.130,H+.002,r=.21)])
