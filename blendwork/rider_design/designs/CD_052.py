"""CD_052: his own tunic made anew for the saddle (owner: "check all skirts"; the long one gathered up stood off the hips like a bell): straight from under the belt, with its green scroll in front, the grey border that runs up beside the slit and in an arch at each side, the knots of the front; over his own wide trousers"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;cr=g.fabric(480,1300,1250,1500,size=90);gy=g.fabric(1290,650,1470,740,size=60);sc=g.cut(590,1120,1046,1322,key=(206,200,180),tol=34,soft=22)
    q=g.e.sh[D];pc=a.pc();v=np.flatnonzero(pc==2);q['drop'][v]=9;q['done'][v]=True;a.drop([21,26,32,50])
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;ink=dark(cr,.45);gi=dark(gy,.45)
    def draw(c):
        for x_ in (30,48,68,90,113,136,160):c.groove(c.line([(x_,1.09),(x_+1.5,lo+(.17 if 55<x_<125 else .06))],1.5),.55,ink)
        c.stamp(sc,[(-36,.995),(36,.995),(36,.880),(-36,.880)],relief=.3)
        o=[(5,.862),(5,lo+.030),(48,lo+.030),(55,lo+.085),(68,lo+.128),(88,lo+.142),(108,lo+.128),(121,lo+.085),(128,lo+.030),(190,lo+.030)]
        m=c.line(o,9);c.put(m,gy,up=.3);c.ink(m,1.1,gi)
        c.groove(c.line([(0,.868),(0,lo-.03)],2.2),1.2,gi)   # the slit
        c.groove(c.line([(-9,lo+.006),(190,lo+.006)],1.2),.5,ink)
    a.skirt(cr,H,f_,b_,on=[],top=1.10,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    g.loose=[*getattr(g,'loose',[]),(D,6)]
    def flat():   # the sash end lies on the skirt, it does not stand off it
        v=np.flatnonzero(a.pc()==6);X=g.e.sh[D]['P'];t=np.clip((1.10-X[v,1])/.12,0,1);X[v,2]-=.020*t*t*(3-2*t)
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([12,13,37,38,49,55],out=.004,y=.80),a.lap([22,27,33,51],y0=1.06,k=.62,tilt=.25,out=.016,narrow=0),a.short_end([6],y0=1.04,k=.6,low=.935,out=.004),flat())]
    a.closed(4,lo=.80,hi=1.07,f=a.clothof(4,.55,.80))   # his trousers end where the tunic hid them: closed to the waist
