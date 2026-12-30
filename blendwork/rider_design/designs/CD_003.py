"""Solel: white gathered riding trousers with the sage bands of his robe, sun-ray knee guards with his blue gem over his own greaves, his own white robe and red tabard over them, only shorter"""
from kit import *
from atelier import A
def build(g):
    e=g.e;D=g.shape
    white=g.fabric(300,1700,1000,1980,size=150);sage=g.fabric(270,1330,400,1480,size=60).dyed((199,214,194));red=g.fabric(300,640,1200,1100,size=130);gold=g.fabric(140,1080,270,1290,size=56);dark=g.fabric(1420,1700,1640,1880,size=120)
    gink=(92,72,44);sink=(142,164,146);rink=(110,34,30)
    a=A(g);g.late=[];g.bare(.40,1.02)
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
    p=g.trousers('CD_394a',1,1.12,.385,draw,fabric=white,ease=lambda y,a,o:np.where(y>.69,np.minimum(o,np.interp(y,[.80,.90],[.2,.006])),(lambda t:o*t+(1-t)*np.where(y>.50,.009,.0035))(np.clip((y-.625)/.065,0,1)**1.5)));g.inside(p,D,[6,7]);g.tuck(p,1.02,.007);g.belt={D:[5,8,9,10,11,12,13,14,15,16,17]+list(range(18,60))};p.c0=(128,28,0,255)
    # his white robe made anew for the saddle (the long one gathered up tore over the lap): straight from under the golden belt, with the sage bands and points of its waist
    Q0=e.sh[D]['P0'];q_=e.sh[D];v=np.flatnonzero((a.pc()==0)&(Q0[:,1]<1.125));q_['drop'][v]=9;q_['done'][v]=True
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;ink=(150,146,132)
    def robe(c):
        for x_ in (28,52,74,98,120,146,168):c.groove(c.line([(x_,.98),(x_+1.5,lo+.02)],1.5),.7,ink)
        T=1.05
        m=c.poly([(38,T),(84,T),(90,.945),(66,.835),(46,.925)]);c.put(m,sage,up=.4);c.ink(m,1.3,sink)   # the full point at each side
        m=c.poly([(110,T),(156,T),(150,.925),(130,.835),(104,.945)]);c.put(m,sage,up=.4);c.ink(m,1.3,sink)
        for l in ([(26,T),(38,.925),(46,.945)],[(168,T),(156,.925),(148,.945)],[(0,.765),(26,.925),(34,T)],[(88,.95),(97,.89),(106,.95)]):
            m=c.line(l,7);c.put(m,sage,up=.4);c.ink(m,1.1,sink)
        for y0,y1 in((lo+.012,lo+.022),):m=c.poly([(-9,y0),(190,y0),(190,y1),(-9,y1)]);c.put(m,sage,up=.4);c.ink(m,1.,sink)
        m=c.poly([(-24,1.13),(24,1.13),(27,lo+.10),(-27,lo+.10)]);c.put(m,red,up=1.6,ao=.8,aomm=4);c.ink(m,1.6,rink)   # the red front of his robe lies on it as one cloth
        for y in(.975,.935,.895):
            l=c.line([(-15,y+.012),(-7,y-.004),(0,y+.010),(7,y-.004),(15,y+.012)],3.2);c.put(l,gold,up=.5);c.ink(l,.9,rink)
        for d in(.108,.119):l=c.line([(-26.6,lo+d),(26.6,lo+d)],4);c.put(l,gold,up=.4);c.ink(l,.8,rink)
    a.skirt(white,H,f_,b_,on=[],top=1.13,flare=w_,lift=.002,swing=.35,ppm=560,decos=[robe])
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
    q=a.shoes('plate',gold,move=lambda P:np.c_[P[:,0],np.minimum(P[:,1],.158+.25*(P[:,1]-.158)),P[:,2]]);g.inside(q,D,[6,7],gap=.003,wide=0)
    # his cape is cut above the saddle, a little longer at the sides, with the double gold line of its pattern along the new hem
    def hem(c):
        for y0,y1 in((.004,.0085),(.0145,.019)):m=c.poly([(-1,y0),(9,y0),(9,y1),(-1,y1)]);c.put(m,gold,up=.5,soft=.6);c.ink(m,.9,rink)
    Y=lambda P:.93-.04*np.clip((np.abs(P[:,0])-.12)/.35,0,1)**1.3
    a.cape_like([a.recut('PartsA',[0],Y,hem,red,b=.032,inside=lambda c:(c.shade(np.ones((c.h,c.w))*.6),hem(c)))],'C_CD1__Mt_|L_CD1__Mt_|R_CD1__Mt_',Y,calm=.15)
    n_=e.named('PartsA')[0];e.cover(n_,np.flatnonzero((a.pc(n_)==2)&(e.sh[n_]['P0'][:,1]<1.075)))   # the red front below the belt broke over the lap (critics, 2026-12-30): a whole panel of its own
    g.ironed={}   # one line from the belt over the lap
