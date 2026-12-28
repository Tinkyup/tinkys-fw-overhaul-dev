"""CD_032: his plum robe as a short riding skirt, whole and closed, with the silver blade before it and the lozenge chains; the violet sash end short, with its white crest and fringe; plum trousers with the same
chain down the side, black boots with a silver edge"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();uv=g.e.sh[D]['uv']%1;a.drop([2,3,4,5])
    g.e.cover(D,np.flatnonzero((pc==0)&((uv[:,1]>.555)&(uv[:,0]<.775)&(P[:,1]<1.03)|(uv[:,1]>.44)&(uv[:,1]<.60)&(uv[:,0]>.16)&(uv[:,0]<.605))))   # the long robe and its white lining
    pl=g.fabric(370,520,560,760,size=110);black=g.fabric(1040,120,1350,330,size=110);sil=g.fabric(770,1360,812,1580,size=30);vio=g.fabric(620,80,760,340,size=100);crest=g.cut(1536,390,1720,590,key=(86,56,150),tol=46,soft=22);H=.765
    loz=lambda x0,y0,y1,w:lambda c:[(lambda l:(c.put(l,sil,up=.7),c.ink(l,.8,(40,30,44))))(c.line([(x0,y),(x0+w,y-.040),(x0,y-.080),(x0-w,y-.040)],3.6,True)) for y in np.arange(y0,y1,-.080)]
    a.pants('regular',pl,hem=.44,decos=[loz(92,.86,.50,11),a.seam(270)])
    a.boots(black,.47,[a.band(.014,.009,.42,.14,pl,(3.,sil))],foot='low',cuff=(pl,.035,[a.ring(.466,3,sil),a.ring(.444,3,sil)]))
    h=lambda x:H+.055*np.exp(-(np.asarray(x)/34.)**2)+.130*np.exp(-((180-np.asarray(x))/48.)**2)
    def robe(c):
        x=np.arange(-6,186,1.);l=c.line(np.c_[x,h(np.abs(x))+.012],1.4);c.groove(l,.8,(20,14,24))
        m=c.poly([(-5.5,1.2),(5.5,1.2),(5.5,H+.105),(0,H+.066),(-5.5,H+.105)]);c.put(m,sil,up=.8);c.ink(m,1.1,(44,36,50));c.groove(c.line([(0,1.2),(0,H+.09)],1.2),.7,(70,62,76))
        for y in(1.0,.955,.91):l=c.line([(-5.5,y+.02),(0,y),(5.5,y+.02)],2.6);c.put(l,pl,up=.4)
        for x0 in(48,95,140):loz(x0,float(h(x0))+.185,float(h(x0))+.05,5.5)(c)
    a.skirt(pl,h,top=1.075,on=[],over=[8,9,12,13,16,20],flare=.13,lift=.004,level=True,pleats=16,depth=.004,decos=[a.pleats(16,1.0,H+.10,(24,16,30)),robe])
    y0=.845
    def end(c):
        a.emblem(crest,22,y0+.062,.066,r=.17,up=.7)(c);[c.groove(c.line([(x,y0+.022),(x,y0-.03)],1.4),1.,(48,26,92)) for x in np.arange(6,40,1.7)];c.groove(c.line([(4,y0+.024),(40,y0+.024)],1.4),.9,(48,26,92))
        for x in(12.5,32.):c.groove(c.line([(x,1.1),(x+.4,y0+.03)],1.8),.7,(66,40,118))
    a.skirt(vio,lambda x:y0+0*np.asarray(x),top=1.10,name='sash end',span=(10.,34.),side=(1,),on=[],flare=.15,lift=.012,level=True,pleats=0,decos=[end])
