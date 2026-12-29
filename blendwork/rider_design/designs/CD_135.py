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
    a.mine(pu,([0],dict(y0=.98,low=.64,fold=True)),H=.665,front=.11,back=.27)
    a.drop([9])
    a.rigid([4],move=(0,.022,.030),size=.42)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([37,38,39,40,41],y0=.98,k=.40,tilt=.74,out=.028,narrow=0),a.lap([26],y0=.98,k=.66,tilt=.68,out=.042,narrow=0))]   # the leather strips and the plate before them
    g.last=[*g.last,lambda:a.asis([6,60,61],out=.022)]   # the leather plates under the sash as the game made them
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([7,8],.006,skin=False)]   # skin and trousers came through the bands
