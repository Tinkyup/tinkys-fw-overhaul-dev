"""CD_142: a short red skirt with the white triangles of the long one along its hem, under her leather belt and strips, over her own shorts"""
from atelier import *
def build(g):
    a=A(g);K=g.e.named('Keep')[0];a.drop([0],K)
    red=g.fabric(300,40,480,140,size=60).dyed((158,52,62));dr=red.dyed(k=.55);wh=g.fabric(1000,1400,1100,1500,size=40).dyed((222,214,205))
    H=.735;a.skirt(red,H,front=.05,back=.15,over=[0,9,10],flare=.06,lift=.004,decos=[a.field([(-10,H+.034),(190,H+.034),(190,H+.006),(-10,H+.006)],dr),lambda c:c.put(c.poly(*[[(x-5.2,H+.010),(x+5.2,H+.010),(x,H+.030)] for x in range(9,180,18)]),wh)])
    g.late=getattr(g,'late',[]);a.rigid([9,10],turn=25,lean=22,move=(.03,0,0),pivot=(.19,1.02,.0))   # the dagger in its green sheath is stiff
    # the strips of the leather apron, before and behind, whole and short; the old ones were folded up between the thighs and on the horse
    P=g.e.sh[g.shape]['P0'];pc=a.pc();g.e.cover(g.shape,np.flatnonzero((pc==0)&(P[:,1]<.925)));le=g.fabric(395,1500,570,1700,size=70);ir=g.fabric(740,1040,1060,1150,size=30)
    def strip(x0,w,lo):   # one strip: its red middle line, silver along both edges and a small triangle at the tip
        def d(c):
            tip=[(x0-w,lo+.055),(x0,lo),(x0+w,lo+.055)]
            m=c.line([(x0-w,1.1),*tip,(x0+w,1.1)],7.);c.put(m,ir,up=.8);c.ink(m,1.,(60,56,52))
            m=c.line([(x0,1.1),(x0,lo+.075)],2.4);c.put(m,red.dyed(k=.7),up=-.6);c.ink(m,.8,(50,30,24));m=c.poly([(x0-w*.34,lo+.058),(x0+w*.34,lo+.058),(x0,lo+.030)]);c.put(m,ir,up=.8);c.ink(m,1.,(60,56,52))
        return d
    for i,(x0,lo) in enumerate(((-22,.800),(0,.785),(22,.800))):a.tab(le,None,x0,lo,w=8.6,top=1.0,point=.055,lift=.016+.002*(i==1),flare=.10,name='strip %d'%i,on=[],over=[0,*range(11,60)],decos=[strip(x0,8.6,lo)])
    for i,(x0,lo) in enumerate(((149,.850),(180,.862),(211,.850))):a.tab(le,None,x0,lo,w=11.5,top=1.0,point=.045,lift=.016+.002*(i==1),flare=.12,name='strip behind %d'%i,on=[],over=[0,*range(11,60)],decos=[strip(x0,11.5,lo)])
