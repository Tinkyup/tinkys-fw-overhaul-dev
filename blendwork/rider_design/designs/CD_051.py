"""CD_051: the skirt of his beige robe made anew, short and close for the saddle, with the slit, the seam along its hem and the black flaps with their yellow spirals over it; the ends of the sash short"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;f=a.clothof(1,.40,.70).dyed((172,163,148));ink=dark(f,.5);print(f.col)
    a.drop([3]);g.e.cover(D,np.flatnonzero((a.pc()==12)&(g.e.sh[D]['P0'][:,1]>1.075)));H,f_,b_,w_=a.short(.70,.09,.12,.05);lo=H
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]>.93));q['drop'][v]=9;q['done'][v]=True   # the top of the trousers stood out over the skirt in the saddle
    def draw(c):
        c.groove(c.line([(-9,lo+.014),(26,lo+.014),(26,1.1)],1.4),.7,ink);c.groove(c.line([(34,1.1),(34,lo+.014),(190,lo+.014)],1.4),.7,ink)
        c.groove(c.line([(30,1.1),(30,lo-.02)],2.4),1.2,dark(f,.35))
        for t in (62,96,128,158):c.groove(c.line([(t,.98),(t+1.5,lo+.03)],1.5),.5,ink)
    c=a.closed(1,lo=.84,hi=1.0)   # and the same cloth on the body where the trousers' top was
    for L in c.L:X=L['P'][L['F']].mean(1);L['F']=L['F'][~((np.abs(X[:,0])>.115)&(X[:,1]>.93)&(X[:,2]>0))]   # not in the crease of the raised thigh: it came through the skirt there
    a.skirt(f,H,f_,b_,on=[(D,1)],top=1.09,flare=w_,lift=.008,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([24,25,35],out=.004),lambda:a.asis([36],out=.014),lambda:a.lap([12,34],y0=1.0,out=.016,narrow=0)]
