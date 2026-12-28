"""CD_142: a short red skirt with the white triangles of the long one along its hem, under her leather belt and strips, over her own shorts"""
from atelier import *
def build(g):
    a=A(g);K=g.e.named('Keep')[0];a.drop([0],K)
    red=g.fabric(300,40,480,140,size=60).dyed((158,52,62));dr=red.dyed(k=.55);wh=g.fabric(1000,1400,1100,1500,size=40).dyed((222,214,205))
    H=.735;a.skirt(red,H,front=.05,back=.15,over=[0,9,10],flare=.06,lift=.004,decos=[a.field([(-10,H+.034),(190,H+.034),(190,H+.006),(-10,H+.006)],dr),lambda c:c.put(c.poly(*[[(x-5.2,H+.010),(x+5.2,H+.010),(x,H+.030)] for x in range(9,180,18)]),wh)])
    g.late=getattr(g,'late',[]);a.rigid([9,10],turn=25,lean=22,move=(.03,0,0),pivot=(.19,1.02,.0))   # the dagger in its green sheath is stiff
    # the strips of the leather apron, before and behind, whole and short; the old ones were folded up between the thighs and on the horse
    P=g.e.sh[g.shape]['P0'];pc=a.pc();g.e.cover(g.shape,np.flatnonzero((pc==0)&(P[:,1]<.925)));le=g.fabric(395,1500,570,1700,size=70);ir=g.fabric(740,1040,1060,1150,size=30)
    def strips(c0,n,w,lo):
        def d(c):
            for i in range(n+1):
                x=c0-w+2*w*i/n
                for s_,e_ in((-1,i>0),(1,i<n)):
                    if e_:
                        m=c.line([(x+s_*1.1,lo-.02),(x+s_*1.1,lo+.055),(x+s_*2.2,lo+.068)],3.2);c.put(m,ir,up=.7);c.ink(m,.9,(60,56,52))
                if 0<i<n:m=c.line([(x,lo-.02),(x,lo+.13)],2.2);c.put(m,red.dyed(k=.7),up=-.6);c.ink(m,.8,(50,30,24))
        return d
    a.tab(le,None,0,.790,w=30.,top=1.0,point=0.,lift=.016,flare=.10,on=[],over=[0,*range(11,60)],decos=[strips(0,3,30.,.790)])
    a.tab(le,None,180,.845,w=46.,top=1.0,point=0.,lift=.016,flare=.12,on=[],over=[0,*range(11,60)],decos=[strips(180,5,46.,.845)])
