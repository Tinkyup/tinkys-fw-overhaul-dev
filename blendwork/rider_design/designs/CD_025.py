"""CD_025: his tunic's leaves as they are, over bare knees and his own boots; blue riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    blue=g.fabric(1150,640,1350,740,size=90);tan=g.fabric(200,1130,250,1180,size=18).dyed((156,138,114));pale=g.fabric(560,1450,640,1560,size=60)
    a.shorts(blue,decos=[a.ring(.786,4,tan),a.seam(90),a.seam(270)])
    a.drop([3,*range(18,28)]);H=.735   # the lower tier anew, short and whole, with its tan lines and the drops along its hem
    def lines(c):
        for x in range(0,190,36):
            for s_ in(-1,1):
                m=c.line([(x+s_*3,1.0),(x+s_*15,H+.012)],4.);c.put(m,tan,up=.5);c.ink(m,.9,(92,78,60))
            t=np.linspace(0,2*np.pi,24);m=c.poly(np.c_[x+18+3.6*np.sin(t)*(1-.55*np.cos(t)),H+.030+.016*np.cos(t)]);c.put(m,tan.dyed(k=1.25),up=1.2);c.ink(m,1.,(92,78,60))
    a.skirt(blue,H,top=1.07,front=.05,back=.125,flare=.17,lift=.003,on=[],over=[7],pleats=16,depth=.004,decos=[a.pleats(16,1.0,H+.05,(38,86,128)),lines,a.ring(H+.004,4,tan)])
    
    # the upper tier, short and whole, with the loops of his jacket's ends
    q=g.e.sh[D];g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[1,2])&(q['P0'][:,1]<1.05)));lo=g.cut(560,730,890,1110,only=((150,136,112),60),soft=24)
    up=lambda x:H+.085+.022*np.abs(np.cos(np.radians(np.asarray(x)*4.)))**.8+.055*np.exp(-(np.asarray(x)/30.)**2)+.115*np.exp(-((180-np.asarray(x))/48.)**2)
    a.skirt(blue,up,top=1.15,name='tier',snug=True,flare=.19,lift=.012,on=[],over=[7],pleats=8,depth=.007,decos=[a.pleats(8,1.03,H+.14,(38,86,128)),*[a.emblem(lo,x,H+.185,.17,r=.21,up=.5) for x in(28,73,118,160)]])
    a.above([7],gap=.012,low=.90,top=1.25)   # belt and buckle lie on the tiers
