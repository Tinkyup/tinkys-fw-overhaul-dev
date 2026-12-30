"""CD_095: dark blue trousers with the black and white border of his apron between leather bands, in his own straps and knee guards; his own pleated kilt, black apron and leather one with their borders, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,11,16,17,39,40,41,53,54]},keep=[1, 3, 11, 45, 120, 122, 123, 130, 138, 153, 233, 234, 236, 237, 238, 239, 240, 245, 246, 262, 264, 282, 308, 310, 311, 316, 324, 329]);a.drop([11,55]);
    bl=g.fabric(1640,1500,1720,1700,size=60);lea=g.fabric(880,1830,1000,1990,size=80);bd=g.cut(848,880,1010,968)
    p=a.pants('regular',bl,hem=.38,bare=(.374,1.045),decos=[a.frieze(bd,.635,.555,n=5,r=.092),a.ring(.645,9,lea),a.ring(.546,9,lea),a.ring(.40,10,lea),a.seam(270)],under=[12,13,43,44,46,47,66,67])
    P0_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P0_[:,1]<1.01)&(g.e.on(D,'Arm|Hand')<.2)));H,f_,b_,w_=a.short(.68,.07,.13,.12);lo=H   # the skirt cut short had holes over the lap (critics, 2026-12-30): made new
    def draw(c):
        m=c.poly([(-9,lo+.026),(196,lo+.026),(196,lo-.03),(-9,lo-.03)]);c.put(m,lea,up=.5,ao=.4,aomm=3);c.ink(m,1.,dark(bl,.5))
        for t in(16,40,64,88,112,136,160):c.groove(c.line([(t,1.04),(t+1.5,lo+.04)],1.6),.7,dark(bl,.55))
    a.skirt(bl,H,f_,b_,on=[],top=1.04,flare=w_,lift=.003,ppm=560,decos=[draw]);g.untangle=True
    P=g.e.sh[D]['P0'];v=np.flatnonzero((a.pc()==1)&(P[:,1]<1.075)&(P[:,2]<-.02));X=g.e.sh[D]['P'];k=1-.030*np.clip((1.075-P[v,1])/.03,0,1)/np.hypot(X[v,0],X[v,2]);X[v,0]*=k;X[v,2]*=k   # the leather under the red sash lies well inside it
    a.drop([10,38,16,17])   # the red end of the sash lay in shreds on the seat
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([39],y0=.98,k=.62,tilt=.34,out=.018,at=.10,narrow=.05),a.lap([40,41,53,54],y0=.98,k=1.,tilt=.20,out=.022,at=.08,narrow=0))]   # front panels whole over the lap
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([66,67],.007,skin=False)]   # skin and trousers came through the bands
