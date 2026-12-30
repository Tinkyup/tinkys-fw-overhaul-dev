"""CD_002x: her own blue skirt with the midnight panel, only shorter, joined at the hips as on foot; cords, tassels and fringes lie on it; midnight riding shorts with a gold edge, her own stockings and greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;mid=g.fabric(870,1450,1000,1560,size=70);go=g.fabric(1000,520,1200,600,size=50)
    a.legfrom=.80;a.shorts(mid,decos=[a.ring(.786,4,go),a.seam(90),a.seam(270)])
    a.mine(mid,([1,6],dict(y0=.97,low=lambda d,s:.30+.34*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True,relief=.7)),H=.63,front=.06,back=.20,flare=.20);a.follow([*range(43,63),27,28,29,30],6);g.untangle=True
