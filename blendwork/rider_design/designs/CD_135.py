"""CD_135: trousers of his purple cloth with a second row of his leather tongues hung from a maroon band round the thigh, and leather knees with curved seams over his own shin armour; his own long skirt, striped ribbons and leather strips, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;s=[37,38,39,40,41];a.ready({D:[0,4,6,9,26,60,61]+s})
    pu=g.fabric(1350,1760,1590,1960,size=110);lea=g.fabric(680,1200,770,1340,size=80);ma=g.fabric(610,60,690,460,size=60);gold=g.fabric(240,320,390,370,size=40);ink=(24,18,16)
    def tongues(c):
        n=9
        for i in range(-1,n+1):
            x=-90+40*(i+.5);t=np.linspace(0,np.pi,12);q=np.r_[[(x-17,.755)],[(x-17*np.cos(u),.648-.022*np.sin(u)) for u in t],[(x+17,.755)]];m=c.poly(q);c.put(m,lea,up=1.6,ao=.8,aomm=5);c.ink(c.line(q,1.4,True),1.,ink);c.groove(c.line([(x-11,.745),(x-11,.652)],1.),.5,ink);c.groove(c.line([(x+11,.745),(x+11,.652)],1.),.5,ink);s_=c.dots([(x,.645)],3.4);c.put(s_,gold,up=1.4);c.ink(s_,.9,dark(gold))
    kn=lambda c:(a.field([(-125,.585),(305,.585),(305,.40),(-125,.40)],lea,edge=(3,ma))(c),[c.groove(c.line([(x,y+.012*np.sin(np.radians(x*2))) for x in range(-120,301,8)],1.2),.6,ink) for y in(.56,.535,.51)])
    p=a.pants('regular',pu,hem=.468,bare=(.4695,1.045),decos=[tongues,a.ring(.757,9,ma),a.ring(.768,2.4,gold),a.ring(.746,2.4,gold),kn,a.ring(.478,7,ma),a.ring(.488,2.4,gold),a.seam(270)],under=[7,8]);g.crop(D,[4],.88)
    a.drop([0,6,60,61,37,38,39,40,41]);H=.665
    def strips(c):   # his long skirt with the leather strips over it, made anew for the saddle: laid on in layers the strips folded up over the thigh and tore the cloth
        for x in (12,40,68,96,124,152,180):c.groove(c.line([(x,1.),(x+1.5,H)],1.6),.8,dark(pu))
        for y in(H+.020,H+.034):c.groove(c.line([(-9,y),(190,y)],1.3),.6,dark(pu))
        for i,x in enumerate((0,26,52,78,104,130,156,180)):
            lo=(.80 if i%2 else .775)+.05*np.exp(-(x/30.)**2)+.09*np.exp(-((180-x)/40.)**2);w=10.5;m=c.poly([(x-w,1.12),(x-w,lo+.018),(x-w*.55,lo),(x+w*.55,lo),(x+w,lo+.018),(x+w,1.12)]);c.put(m,lea,up=2.,ao=.9,aomm=6);c.ink(m,1.2,ink)
            for s_ in(-.72,.72):c.groove(c.line([(x+w*s_,1.1),(x+w*s_,lo+.022)],1.1),.5,ink)
            s_=c.dots([(x,lo+.020)],3.6);c.put(s_,gold,up=1.4);c.ink(s_,.9,dark(gold))
    a.skirt(pu,lambda x:H+.09*np.exp(-(np.asarray(x,float)/32.)**2)+.20*np.exp(-((180-np.asarray(x,float))/48.)**2),on=[],top=1.06,flare=.14,lift=.003,ppm=560,decos=[strips])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([26],y0=.98,k=.7,tilt=.3,out=.020,narrow=0)]
    a.drop([9])
    a.rigid([4],move=(0,.022,.030),size=.42)

    g.last=[*getattr(g,"last",[]),lambda:a.onleg([7,8],.006,skin=False)]   # skin and trousers came through the bands
    g.nounder=True   # it cut the layers to rags at the hip
