"""CD_034: the gown as a short skirt all round, in its own pale cloth with the crossing grey ribbons of its long panels, held by the dark sash; her own patterned stockings under it"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.legs([3]);a.drop([9])   # the long front and back panel: cut off alone they hung loose below the sash
    pale=g.fabric(545,600,622,740,size=64);grey=g.fabric(180,1000,900,1030,size=26);H=.735
    def ribbons(c):
        for x in np.arange(-24,204,24.):
            for s_ in(-1,1):m=c.line([(x-s_*12,1.10),(x-s_*12,.99),(x+s_*12,.865),(x+s_*12,.82),(x-s_*12,.70)],13);c.put(m,grey,up=.7);c.ink(m,1.2,(92,92,100))
    a.skirt(pale,H,front=.045,back=.125,top=1.09,on=[(D,3)],over=[2,5,6,7,8,19],flare=.14,lift=.007,pleats=16,depth=.004,decos=[a.pleats(16,1.0,H+.04,(140,154,190)),ribbons,a.ring(H+.006,6,grey)])
    q=g.e.sh[D];P0=q['P0'];g.e.cover(D,np.flatnonzero((a.pc()==2)&(P0[:,1]<1.05)))   # the long points of the bodice lie inside the skirt
