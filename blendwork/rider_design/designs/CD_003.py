"""Solel: white gathered riding trousers with the sage bands of his robe, sun-ray knee guards with his blue gem over his own greaves, red side panels and a short front panel with the gold lines and leaves of his cape and tabard"""
from kit import *
from atelier import A
def build(g):
    e=g.e;D=g.shape
    white=g.fabric(300,1700,1000,1980,size=150);sage=g.fabric(270,1330,400,1480,size=60).dyed((199,214,194));red=g.fabric(300,640,1200,1100,size=130);gold=g.fabric(140,1080,270,1290,size=56);dark=g.fabric(1420,1700,1640,1880,size=120)
    gink=(92,72,44);sink=(142,164,146);rink=(110,34,30)
    # his robe ends under the belt, the tabard under the buckle
    g.crop(D,[0],1.135);
    g.crop(e.named('PartsA')[0],[2],1.10);g.bare(.40,1.02)
    leaf=g.cut(1862,563,1982,632,key=(218,80,64),tol=45,soft=30)
    def draw(c):
        c.shade(np.clip(-c.fold[1]*1.1,0,1)*.5+np.clip(np.abs(c.fold[0])-.1,0,1)*.35)
        def vee(a,w,top,tip,mm):   # a band folded to a point, as on his robe
            m=c.line([(a-w,top),(a,tip),(a+w,top)],mm);c.put(m,sage);c.ink(m,1.5,sink)
        for a in(20,160):
            m=c.poly([(a-34,1.12),(a+34,1.12),(a,.835)]);c.put(m,sage);c.ink(m,1.6,sink);vee(a,42,1.12,.792,8)
        z=[(-120+30*i,.722 if i%2==0 else .790) for i in range(15)];m=c.poly(z+[(300,.70),(-120,.70)]);c.put(m,sage);c.ink(m,1.6,sink)
        # seams, and the hem of the gathers
        for a in range(-90,271,15):   # pleats under the gold band
            c.groove(c.line([(a,.70),(a+3,.655),(a+2,.632+.012*(a%30>0))],1.5),.55,(176,172,162))
        m=c.poly([(-120,.628),(300,.628),(300,.603),(-120,.603)]);c.put(m,sage,up=.8);c.ink(m,1.4,sink)
        m=c.poly([(-120,.715),(300,.715),(300,.700),(-120,.700)]);c.put(m,gold,up=1.2,ao=.6);c.ink(m,1.6,gink)
        # the shield of red cloth sewn on the outside of the thigh, under the hip panel
        for s_,f_,up_,col in((1.,red,1.,rink),(.905,gold,.5,None),(.865,red,.5,None),(.775,gold,.5,None),(.735,red,.5,None)):
            k=lambda a,yv:(90+a*s_,.925+(yv-.925)*(s_ if s_==1 else 1-(1-s_)*.42));m=c.poly([k(-41,1.08),k(41,1.08),k(37,.860),k(0,.712),k(-37,.860)]);c.put(m,f_,up=up_)
            if col:c.ink(m,1.4,col)
        for yv,kk in((.822,.95),):c.stamp(leaf,[(90-21*kk,yv+.0205*kk),(90+21*kk,yv+.0205*kk),(90+21*kk,yv-.0205*kk),(90-21*kk,yv-.0205*kk)],mu=gold.mu,up=1.)
    p=g.trousers('CD_394a',1,1.12,.385,draw,fabric=white,ease=lambda y,a,o:np.where(y>.69,o,(lambda t:o*t+(1-t)*np.where(y>.50,.009,.0035))(np.clip((y-.625)/.065,0,1)**1.5)));g.inside(p,D,[6,7]);g.tuck(p,1.02,.007);g.belt={D:[5,8,9,10,11,12,13,14,15,16,17]+list(range(18,60))};p.c0=(128,28,0,255)
    def border(c,o,w=5.5,inner=None):
        """the double gold line of his cape along the edge"""
        for d in(0.004,.0125):
            z=o.buffer(-d,join_style=2);r=z.difference(z.buffer(-.0032,join_style=2));m=c.shape(r);c.put(m,gold,up=.5,soft=.6);c.ink(m,.9,rink)
    def cloth(o,leaves):
        def draw(c):
            yy=np.linspace(0,1,c.h)[:,None];c.shade(np.broadcast_to(np.clip(1-yy*3.5,0,1)*.6,(c.h,c.w)));border(c,o)
            for yv,k in leaves:c.stamp(leaf,[(-.042*k,yv+.0205*k),(.042*k,yv+.0205*k),(.042*k,yv-.0205*k),(-.042*k,yv-.0205*k)],mu=gold.mu,up=1.)
        return draw
    up=Polygon([(-.058,1.115),(.058,1.115),(.062,1.062),(.070,1.040),(.077,1.018),(.080,.995),(0,.925),(-.080,.995),(-.077,1.018),(-.070,1.040),(-.062,1.062)]);q=g.panel('hip',up,cloth(up,((1.026,.95),(.982,.9))),at=90,lift=.015,thick=.0035,step=.009,flare=lambda x,y:-.0135*np.clip((y-.975)/.09,0,1)**1.3-.004*np.clip((np.abs(x)-.055)/.03,0,1),fabric=red,bone={'Jnt_C_Hip':1.},belt=1.065,slope=.62);q.c0=(128,175,0,255);g.rounded(p,.62);g.inside(p,q,gap=.0105,wide=2)
    front=Polygon([(-.070,1.125),(.070,1.125),(.070,.905),(0,.835),(-.070,.905)]);q=g.panel('front',front,cloth(front,((1.018,.95),(.970,.95),(.922,.95))),at=0,lift=.004,thick=.0035,flare=lambda x,y:-.005*np.clip((y-1.030)/.02,0,1),fabric=red,body=.99,side=(1,),W=lambda P:(lambda t:{'Jnt_C_Hip':1-.5*t,'Jnt_C_Spine1':.5*t})(np.clip((P[:,1]-1.0)/.08,0,1)));g.inside(p,q,gap=.013);q.c0=(128,200,0,255)   # its top moves with the buckle
    # knee guards: the sun of his collar
    pts=[(0,.445),(.034,.487),(.050,.500),(.046,.530),(.066,.560),(.040,.572),(.040,.606),(.018,.594),(0,.648)];knee=Polygon(pts+[(-x,yv) for x,yv in pts[-2:0:-1]])
    gem=g.cut(1842,8,1948,143,key=(189,189,189),tol=30,soft=20)
    def dknee(c):
        for x,yv in pts[1:-1]:
            for s_ in(1,-1):c.groove(c.line([(s_*x*.5,.545+(yv-.545)*.5),(s_*x*.92,.545+(yv-.545)*.92)],.9),.5,gink)
        fan=Polygon([(0,.470),(.032,.548),(.022,.575),(0,.586),(-.022,.575),(-.032,.548)]);m=c.shape(fan);c.put(m,gold,up=1.6);c.ink(m,1.3,gink)
        blue=fan.buffer(-.0065,join_style=2);m=c.shape(blue);c.put(m,gold.dyed((24,110,196),mu=(120,40,255,255)),up=1.);yy=np.linspace(0,1,c.h)[:,None];x0=c.P(np.array([[0,.572],[0,.488]]));t=np.clip((np.arange(c.h)[:,None]-x0[0,1])/(x0[1,1]-x0[0,1]),0,1);c.bc=np.where(m[:,:,None]>.5,np.array([6,46,92])*(1-t[:,:,None])+np.array([70,176,250])*t[:,:,None],c.bc);c.ink(m,1.1,(20,40,70))
        c.ink(c.shape(c.outline.buffer(-.0025)),1.2,gink)
    q=g.panel('knee',knee,dknee,at=2,lift=.005,thick=.007,dome=.008,step=.007,fabric=gold,bone={'Jnt_S_Knee':.55,'Jnt_S_Leg2':.45},round_=.005);q.c0=(128,255,0,255)
    if 'Jnt_L_Knee' not in e.pal:raise SystemExit('no knee bone')
    # the plate in the notch of his greaves, over the shin: without it the flank of some horses fills the notch
    def dton(c):
        o=c.outline;c.ink(c.shape(o.buffer(-.0024)),1.2,gink)
        for k in(.35,.62):c.groove(c.line([(-.040*(1-k)-.004,.500),(0,.500-.115*(1-k)),(.040*(1-k)+.004,.500)],1.1),.6,gink)
    q=g.panel('tongue',Polygon([(-.050,.512),(.050,.512),(.044,.468),(.020,.408),(0,.372),(-.020,.408),(-.044,.468)]),dton,at=2,lift=.0085,thick=.004,dome=.003,flare=lambda x,y:-.0085*np.clip((y-.440)/.030,0,1),fabric=gold,bone={'Jnt_S_Leg2':1.});q.c0=(128,235,0,255)
    # his greaves become boots: a foot of the same gold plates below them, its seams as on the greaves (the shape of a plated foot of the game's own, CD_047y)
    a=A(g);g.late=[];q=a.shoes('plate',gold,move=lambda P:np.c_[P[:,0],np.minimum(P[:,1],.158+.25*(P[:,1]-.158)),P[:,2]]);g.inside(q,D,[6,7],gap=.003,wide=0)
    # his cape is cut above the saddle, a little longer at the sides, with the double gold line of its pattern along the new hem
    def hem(c):
        for y0,y1 in((.004,.0085),(.0145,.019)):m=c.poly([(-1,y0),(9,y0),(9,y1),(-1,y1)]);c.put(m,gold,up=.5,soft=.6);c.ink(m,.9,rink)
    Y=lambda P:.93-.04*np.clip((np.abs(P[:,0])-.12)/.35,0,1)**1.3
    a.cape_like([a.recut('PartsA',[0],Y,hem,red,b=.032,inside=lambda c:(c.shade(np.ones((c.h,c.w))*.6),hem(c)))],'C_CD1__Mt_|L_CD1__Mt_|R_CD1__Mt_',Y,calm=.15)
