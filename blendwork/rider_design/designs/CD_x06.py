"""CD_x06: dark purple breeches with the gold chevrons and the diamond of his tabard, tucked into his own armoured boots; the white half skirt ends over the thighs with its gold double line and diamonds"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({g.e.named('Add')[0]:[0,1]});
    pu=g.fabric(745,1180,1010,1260,size=60);gold=g.fabric(820,690,980,715,size=20)
    def chev(c):
        for y,m in((.712,9),(.684,3.2)):
            l=c.line([(-135+45*i,y+(.030 if i%2 else 0)) for i in range(11)],m);c.put(l,gold,up=1.,ao=.4,aomm=3);c.ink(l,1.,dark(gold))
        for x in(0,90,180,270):
            for k,f in((1,gold),(.5,pu)):
                m=c.poly([(x,.768+.026*k),(x+8*k,.768),(x,.768-.026*k),(x-8*k,.768)]);c.put(m,f,up=1.1);c.ink(m,1.,dark(gold))
    p=a.pants('regular',pu,hem=.50,decos=[chev,a.seam(92),a.seam(270)],under=[7,8,9,10,14,15,21,22,23,24])
    a.shift([0,1],dy=.05,sh=g.e.named('Add')[0])   # the wings behind sit above the back edge of the saddle
    # the white coat tail, short and whole, with the plum band and its chevrons in the middle, and the plum skirt under it
    a.drop([0],K);a.drop([1]);H=.785;white=g.fabric(130,255,300,345,size=80)
    def ps(c):
        for y0,y1 in((H+.010,H+.018),(H+.026,H+.029)):m=c.poly([(-10,y0),(200,y0),(200,y1),(-10,y1)]);c.put(m,gold,up=.6);c.ink(m,.9,dark(gold))
    pl=g.fabric(60,680,440,900,size=100)
    def apron(c):   # the lighter tabard of his skirt with its white and gold point
        t=np.linspace(-1,1,25);low=np.c_[36*t,.872+.040*np.abs(t)**2.2];up=np.c_[36*t[::-1],1.012+.012*np.abs(t[::-1])**2];m=c.poly(np.r_[low,up]);c.put(m,pl,up=.8);c.ink(m,1.2,(30,12,34));c.groove(c.line(np.c_[33*t,.884+.036*np.abs(t)**2.2],1.4),.7,(40,18,46))
        for x_ in(-20,20):c.groove(c.line([(x_*1.5,.985),(x_,.965),(x_*.9,.925),(x_*1.2,.893)],1.5),.7,(40,18,46))
        for mm,f in((9,gold),(3.6,wt)):l=c.line([(-9.5,.985),(0,.916),(9.5,.985)],mm);c.put(l,f,up=1.);c.ink(l,.9,dark(gold)) if f is gold else None
        m=c.poly([(0,.992),(3.2,.973),(0,.954),(-3.2,.973)]);c.put(m,gold,up=1.);c.ink(m,.9,dark(gold))
    wt=g.fabric(130,255,300,345,size=80)
    a.skirt(pu,H,front=.06,back=.14,top=1.165,name='skirt plum',flare=.10,lift=.003,on=[],pleats=22,depth=.004,decos=[a.pleats(22,1.05,H+.04,(40,18,46)),ps,apron])
    T=H+.03
    def tail(c):
        for d,m_ in((.022,5.),(.038,2.2)):
            l=c.line([(x,T+d+.010*np.cos(np.radians((x-90)*4))) for x in range(40,186,3)],m_);c.put(l,gold,up=.7);c.ink(l,.9,dark(gold))
        for x in(108,):
            for k,f in((1,gold),(.55,pu)):m=c.poly([(x,.905+.030*k),(x+7*k,.905),(x,.905-.030*k),(x-7*k,.905)]);c.put(m,f,up=.8);c.ink(m,.9,dark(gold))
        m=c.poly([(158,1.2),(190,1.2),(190,.5),(158,.5)]);c.put(m,pu);l=c.line([(158,1.2),(158,.5)],5);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
        for y in(1.0,.965):l=c.line([(158,y+.035),(180,y),(202,y+.035)],4.5);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
    a.skirt(white,T,front=.0,back=.135,top=1.10,name='tail',span=(62.,180.),flare=.13,lift=.013,on=[],pleats=8,depth=.004,decos=[a.pleats(8,1.05,T+.06,(160,156,190)),tail])
    g.bare(.80,1.15);a.waist([p_ for p_ in g.parts if p_.name=='skirt plum'],y0=1.06,y1=1.15)   # no bare strip between corset and belt when he leans
