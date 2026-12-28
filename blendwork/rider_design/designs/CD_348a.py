"""CD_348a: his white tunic skirt, whole and short, with the row of white fringes along its hem; the leather belts, the pouch panel and the three studded tags lie over it"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<np.where(P[:,2]<-.02,1.09,1.045))|(pc==11)&(P[:,1]>.93)))
    wh=g.fabric(1120,1500,1360,1580,size=80).dyed((236,236,242));H=.775;ink=(150,150,170);n=60;lie=[i for i in np.unique(pc) if i not in(0,11) and (lambda k:P[k,1].min()>.80 and P[k,1].max()<1.15 and np.abs(P[k,0]).max()<.26)(pc==i)]
    hem=lambda x:H+.055*np.exp(-(np.asarray(x)/32.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)+.012*np.abs(((np.asarray(x)*n/180.)%1)*2-1)
    def fringe(c):
        for i in range(-1,n+2):
            x=(i+.5)*180/n;y=float(hem(min(abs(x),180)));m=c.line([(x,y+.052),(x,y-.02)],2.2);c.groove(m,1.6,ink)
        x=np.arange(-3,184,1.);y=hem(np.abs(x))-.012*np.abs(((np.abs(x)*n/180.)%1)*2-1);c.groove(c.line(np.c_[x,y+.056],1.8),1.,ink)
    a.skirt(wh,hem,top=1.10,on=[(D,11)],over=lie,flare=.14,lift=.006,level=True,pleats=16,depth=.004,decos=[a.pleats(16,1.05,H+.08,(176,176,196)),fringe])
    a.drop([73,74,75,76,78,79,82,83,84,175,179]);g.e.cover(D,np.flatnonzero((a.pc()==11)&(P[:,2]<-.03)));lea=g.fabric(1040,40,1180,110,size=40)
    a.charm([56],bone={'Jnt_C_Hip':1.},move=(0,0,.010));a.charm([41,72],group=True,bone={'Jnt_C_Hip':1.},move=(0,0,.008))   # emblem and buckle of the belt, whole
    def tag(x0):
        def d(c):
            for s_ in(-1,1):c.groove(c.line([(x0+s_*4.2,1.1),(x0+s_*4.2,.80)],1.2),.8,(34,24,20))
            for s_ in(-1.6,0,1.6):m=c.line([(x0+s_,.865),(x0+s_,.885)],2.);c.put(m,wh,up=.8);c.ink(m,.8,(70,60,60))
            m=c.poly([(x0-3,.858),(x0+3,.858),(x0+3,.836),(x0-3,.836)]);c.put(m,wh,up=1.);c.ink(m,1.,(70,60,60));m=c.dots([(x0,.847)],3.2);c.ink(m,1.,(70,60,60));m=c.poly([(x0-6,.822),(x0+6,.822),(x0+6,.79),(x0-6,.79)]);c.put(m,wh,up=.8);c.ink(m,1.,(70,60,60))
        return d
    for x0 in(0,27):a.tab(lea,None,x0,.812,w=5.2,top=1.10,point=0.,lift=.036,flare=.17,name='tag %d'%x0,on=[],decos=[tag(x0)])   # the three studded tags, short and whole
    g.bare(.80,1.05)
