"""CD_095: dark blue trousers with the black and white border of his apron between leather bands, in his own straps and knee guards; kilt and aprons end over the thighs with their borders"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,11,16,17]},keep=[1, 3, 11, 45, 54, 120, 122, 123, 130, 138, 153, 233, 234, 236, 237, 238, 239, 240, 245, 246, 262, 264, 282, 308, 310, 311, 316, 324, 329]);a.drop([0,11,16,17,39,55]);
    bl=g.fabric(1640,1500,1720,1700,size=60);lea=g.fabric(880,1830,1000,1990,size=80);bd=g.cut(848,880,1010,968)
    p=a.pants('regular',bl,hem=.38,decos=[a.frieze(bd,.635,.555,n=5,r=.092),a.ring(.645,9,lea),a.ring(.546,9,lea),a.ring(.40,10,lea),a.seam(270)],under=[12,13,43,44,46,47,66,67])
    bl2=g.fabric(1500,1480,1580,1640,size=90);dk=g.fabric(640,700,800,860,size=80);H=.785;bdw=g.cut(626,880,1010,968)
    a.skirt(bl2,H,on=[],top=1.02,front=.06,back=.13,flare=.10,lift=.004,pleats=16,depth=.005,decos=[a.pleats(16,1.0,H+.035,(10,18,40)),lambda c:(lambda m:(c.put(m,lea,up=.8),c.ink(m,1.2,(24,16,12))))(c.poly([(-20,H+.026),(200,H+.026),(200,H-.06),(-20,H-.06)]))])
    for n,c0,lo in(('apron back',180,.87),):   # his aprons with their border, whole
        def border(c,c0=c0,lo=lo):
            h=lo+.022;c.stamp(bdw,[(c0-13.5,h+.044),(c0+13.5,h+.044),(c0+13.5,h),(c0-13.5,h)],up=.2)
        a.skirt(dk,lo,on=[],top=1.02,name=n,span=(0.,13.) if c0==0 else (167.,180.),flare=.10,lift=.016,level=True,front=0.,back=0.,decos=[border])
    P=g.e.sh[D]['P0'];v=np.flatnonzero((a.pc()==1)&(P[:,1]<1.075)&(P[:,2]<-.02));X=g.e.sh[D]['P'];k=1-.030*np.clip((1.075-P[v,1])/.03,0,1)/np.hypot(X[v,0],X[v,2]);X[v,0]*=k;X[v,2]*=k   # the leather under the red sash lies well inside it
    a.sash([10,38],.85,front=False)
    lr=g.fabric(880,1830,1000,1990,size=80).dyed(k=1.35);met=g.fabric(640,700,800,860,size=30).dyed((120,116,118))
    a.tab(lr,None,0,.795,w=19.,top=1.06,point=0.,lift=.018,flare=.12,name='apron',on=[],decos=[lambda c:[c.groove(c.line([(x,1.1),(x,.79)],1.5),.9,(30,18,14)) for x in(-15.5,15.5)]+[c.groove(c.line([(-19,.806),(19,.806)],1.5),.9,(30,18,14))],a.studs([(x,y) for x in(-13,13) for y in(.835,.93)],6.,met)])   # the leather apron with its rivets, short and whole
