"""CD_113w: the cream gown short: pleated skirt with the swagged overskirt and its folded ruffle, open before over the red one; the gold chain ends above the saddle; red riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([1,2]);g.e.cover(D,np.flatnonzero((pc==0)&(g.e.on(D,'Arm|Hand|Finger|Wrist|Elbow')<.1)&(P[:,1]<np.where(P[:,2]<-.02,1.145,1.10))));a.trim([9],.86,front=True)
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);cr=g.fabric(260,620,620,860,size=90);lt=cr.dyed((226,220,190));H=.735;ink=(122,112,78)
    a.shorts(red,least=.007,most=.013,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)]);k=dict(top=1.15,on=[],over=[13,16,46])
    a.skirt(red,H,front=.14,wf=52.,back=.125,flare=.10,ppm=800,span=(0,80),name='skirt under',decos=[a.ring(H+.010,4,gold)],**k)
    def hem(c):
        m=c.poly([(-10,H+.034),(195,H+.034),(195,H-.05),(-10,H-.05)]);c.put(m,lt,up=.8);c.ink(m,1.2,ink)
        for i,x in enumerate(np.arange(4,184,5.)):c.groove(c.line([(x,H+.034),(x+(1.2 if i%2 else -1),H)],1.2),.8,ink)
    op=lambda x:.12*np.clip((52-x)/30,0,1)
    a.skirt(cr,lambda x:H+op(x)*.5+.125*np.exp(-((180-x)/48)**2),span=(20.,180.),flare=.17,lift=.011,pleats=24,depth=.004,name='skirt',ppm=1000,decos=[a.pleats(24,1.15,H+.034,ink),hem],**k)
    h2=lambda x:.845+op(x)+.035*np.abs(np.cos(np.radians(x*2)))+.05*np.exp(-((180-x)/48)**2)
    def swag(c):
        for x in(45,135):
            for d in np.linspace(.012,.17,6):t=np.linspace(-1,1,25);c.groove(c.line(np.c_[x+44*t,.845+d+.05*t*t],1.4),.7,ink)
        r=c.line([(-10,.852),(195,.852)],6);c.put(r,lt,up=1.);c.ink(r,1.,ink)
    a.skirt(lt,h2,span=(24.,180.),flare=.20,lift=.018,name='skirt over',ppm=900,decos=[swag],**k)
