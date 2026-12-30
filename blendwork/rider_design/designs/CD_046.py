"""CD_046: his blue skirt and the plaid with its orange teeth made anew, short and close for the saddle; the fur and the fringed cloths before short, dark riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;f=a.clothof(3,.60,.95,size=40,k=26).dyed((54,82,100));bk=a.clothof(22,.5,.66);br=a.clothof(3,.60,.95,size=40,k=26);cr=br.dyed((214,200,178));br=br.dyed((84,62,54));og=br.dyed((196,92,36));print(f.col)
    a.shorts(bk,hem=.70);a.drop([1,3,25,21])
    H,f_,b_,w_=a.short(.70,.09,.12,.05);lo=H;ink=(24,22,26)
    def draw(c):
        for t in (24,46):c.groove(c.line([(t,1.0),(t+1.5,lo)],1.5),.8,dark(f,.55))
        l=c.line([(20,1.0),(22,lo)],4.);c.put(l,og,up=.7);c.ink(l,.9,dark(og))
        l=c.line([(-9,lo+.012),(100,lo+.012)],1.3);c.groove(l,.6,dark(f,.55))
        e=[(44,1.12),(52,lo+.20),(66,lo+.12),(84,lo+.05),(98,lo-.03)];m=c.poly([*e,(190,lo-.03),(190,1.12)]);c.put(m,br,up=2.,ao=.7,aomm=7)
        L=lambda d,w:np.minimum(c.line([(x,y+d) for x,y in ((40,lo+.120),(66,lo+.085),(100,lo+.045),(140,lo+.030),(190,lo+.030))],w),m)
        for d,w in ((.040,13),(.105,13),(.170,13),(.235,13)):l=L(d,w);c.put(l,cr,up=.2);c.ink(l,.7,dark(cr,.6))
        for t in np.arange(76,186,10.5):
            y=np.interp(t,(40,66,100,140,190),(.120,.085,.045,.030,.030))+lo-.018;k=np.minimum(c.poly([(t-4,y+.022),(t+4,y+.022),(t,y-.004)]),m);c.put(k,og,up=.5);c.ink(k,.9,dark(og))
        c.ink(m,1.5,ink)
        for t in (104,126,150,170):c.groove(c.line([(t-4,1.0),(t,lo)],1.5),.6,ink)
    a.skirt(f,H,f_,b_,on=[],top=1.09,flare=w_,lift=.011,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([24],y0=.98,out=.012,narrow=0),lambda:a.lap([27],y0=.98,out=.016,narrow=0),lambda:a.lap([13],y0=.98,out=.020,narrow=0),lambda:a.asis([37,38,39,40,41,42],out=.004)]
    g.last.append(lambda:a.asis([6,7,17,18,22,23,47,48,52,53]))   # the same as Centurio: the greaves had been sewn together between the knees (2026-12-30)
