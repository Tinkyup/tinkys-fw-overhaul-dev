"""CD_113: her cream gown short, open in front over the crimson one, with its flounce along the hem and its ruffles down the opening; the long gold band before; crimson riding shorts with a gold edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k)
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);cr=g.fabric(260,620,620,860,size=90);ln=(150,136,92);H=.725
    a.newleg=True;a.legfrom=0.;a.shorts(red,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)]);a.drop([0,1],K);a.drop([1])
    k=dict(on=[],front=.05,back=.125);op=lambda y:26
    a.skirt(red,H+.012,top=1.165,span=(0.,75.),flare=.13,lift=.002,pleats=16,depth=.003,decos=[a.pleats(16,1.0,H+.03,(96,30,44))],**k)
    a.skirt(cr,H-.004,top=1.0,name='flounce',span=(24.,180.),flare=.22,lift=.020,pleats=44,depth=.006,decos=[a.pleats(44,H+.05,H-.01,ln)],**k)
    def ruffle(c):
        z=[(23.+(7. if i%2 else 1.5),y) for i,y in enumerate(np.arange(1.13,H-.02,-.022))];c.ink(c.line(z,1.5),1.1,ln);c.groove(c.line([(33,1.1),(33,H)],1.2),.7,ln);c.groove(c.line([(23,H+.058),(200,H+.058)],1.3),.8,ln)
    a.skirt(cr,H+.045,top=1.165,name='skirt over',span=(24.,180.),flare=.20,lift=.012,pleats=22,depth=.005,decos=[a.pleats(22,1.06,H+.07,ln),ruffle],**k)
    a.waist([p for p in g.parts if p.name.startswith(('skirt','flounce'))],y0=1.05,y1=1.13)
    q=g.e.sh[K];pk=a.pc(K);P=q['P'];v=np.flatnonzero((pk==2)&(q['P0'][:,1]<1.10));P[v,2]+=.030*np.clip((1.10-P[v,1])/.16,0,1);q['done'][v]=True   # the gold band lies on the skirt
    a.drop([35]);a.trim([2],.80,front=True,sh=K)
