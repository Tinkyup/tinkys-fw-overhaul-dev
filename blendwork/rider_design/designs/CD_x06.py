"""CD_x06: the white coat short, open before the thighs, with the golden double wave, the diamonds and the plum band with its chevrons behind; under it the pleated plum skirt with the tabard and its white and gold
chevron; plum riding shorts, the thigh free above his own armoured boots as in the outfit itself"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({g.e.named('Add')[0]:[0,1]})
    pu=g.fabric(745,1180,1010,1260,size=60);gold=g.fabric(820,690,980,715,size=20);white=g.fabric(130,255,300,345,size=80).dyed((236,234,240));pl=g.fabric(60,680,440,900,size=100);dk=(34,14,40)
    a.pants('tight',pu,hem=.775,bare=(.80,1.06),decos=[a.ring(.789,5,gold),a.seam(92),a.seam(270)])
    a.shift([0,1],dy=.085,sh=g.e.named('Add')[0])   # the wings behind sit above the back edge of the saddle
    a.drop([0],K);a.drop([1]);H=.785
    def ps(c):
        for y0,y1 in((H+.006,H+.013),(H+.020,H+.023)):m=c.poly([(-10,y0),(200,y0),(200,y1),(-10,y1)]);c.put(m,gold,up=.6);c.ink(m,.9,dark(gold))
    def apron(c):   # the lighter tabard of his skirt with its white and gold point
        t=np.linspace(-1,1,25);low=np.c_[34*t,.880+.036*np.abs(t)**2.2];up=np.c_[34*t[::-1],1.012+.012*np.abs(t[::-1])**2];m=c.poly(np.r_[low,up]);c.put(m,pl,up=.8);c.ink(m,1.2,dk);c.groove(c.line(np.c_[31*t,.891+.033*np.abs(t)**2.2],1.4),.7,(40,18,46))
        for mm,f in((9,gold),(3.6,white)):l=c.line([(-9.5,.990),(0,.921),(9.5,.990)],mm);c.put(l,f,up=1.);c.ink(l,.9,dark(gold)) if f is gold else None
        m=c.poly([(0,.997),(3.2,.978),(0,.959),(-3.2,.978)]);c.put(m,gold,up=1.);c.ink(m,.9,dark(gold))
    a.skirt(pu,H,front=.06,back=.135,top=1.10,name='skirt plum',flare=.12,lift=.004,on=[],over=[26,29,33,34,38,39,40,55],pleats=26,depth=.005,decos=[a.pleats(26,1.05,H+.03,(40,18,46)),ps,apron])
    # the white coat
    wv=lambda x:.020*np.cos(np.radians((np.asarray(x)-100)*4.5));T=lambda x:.755+.085*np.clip((62-np.asarray(x))/22,0,1)**1.6+.150*np.exp(-((180-np.asarray(x))/46.)**2)
    def coat(c):
        x=np.arange(36,190,1.);b=T(np.minimum(x,180))
        for d,m_ in((.030,4.6),(.041,2.2)):l=c.line(np.c_[x,b+d+wv(x)],m_);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
        for x0 in(74,118):
            y0=float(T(x0)+wv(x0))+.088
            for k,f in((1,gold),(.52,pu)):m=c.poly([(x0,y0+.028*k),(x0+6.5*k,y0),(x0,y0-.028*k),(x0-6.5*k,y0)]);c.put(m,f,up=.9);c.ink(m,.9,dark(gold))
        l=c.line([(44,1.2),(44,.5)],5.5);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
        m=c.poly([(161,1.2),(200,1.2),(200,.5),(161,.5)]);c.put(m,pl);l=c.line([(161,1.2),(161,.5)],5);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
        for y in(1.0,.955):l=c.line([(161,y+.030),(180,y),(199,y+.030)],4.5);c.put(l,gold,up=.8);c.ink(l,.9,dark(gold))
    a.skirt(white,T,top=1.09,name='coat',span=(42.,180.),flare=.17,lift=.016,on=[],over=[3,4,37],level=True,pleats=10,depth=.005,decos=[a.pleats(10,1.05,.87,(170,166,196)),coat])
    g.bare(.95,1.15);a.waist([p_ for p_ in g.parts if p_.name=='skirt plum'],y0=1.06,y1=1.15)   # no bare strip between corset and belt when he leans
