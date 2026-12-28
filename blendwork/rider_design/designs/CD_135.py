"""CD_135: trousers of his purple cloth with a second row of his leather tongues hung from a maroon band round the thigh, and leather knees with curved seams over his own shin armour; the long skirt and the sash end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;s=[37,38,39,40,41];a.ready({D:[4]});a.drop([0,9,6,60,61]+s)
    pu=g.fabric(1350,1760,1590,1960,size=110);lea=g.fabric(680,1200,770,1340,size=80);ma=g.fabric(610,60,690,460,size=60);gold=g.fabric(240,320,390,370,size=40);ink=(24,18,16)
    def tongues(c):
        n=9
        for i in range(-1,n+1):
            x=-90+40*(i+.5);t=np.linspace(0,np.pi,12);q=np.r_[[(x-17,.755)],[(x-17*np.cos(u),.648-.022*np.sin(u)) for u in t],[(x+17,.755)]];m=c.poly(q);c.put(m,lea,up=1.6,ao=.8,aomm=5);c.ink(c.line(q,1.4,True),1.,ink);c.groove(c.line([(x-11,.745),(x-11,.652)],1.),.5,ink);c.groove(c.line([(x+11,.745),(x+11,.652)],1.),.5,ink);s_=c.dots([(x,.645)],3.4);c.put(s_,gold,up=1.4);c.ink(s_,.9,dark(gold))
    kn=lambda c:(a.field([(-125,.585),(305,.585),(305,.40),(-125,.40)],lea,edge=(3,ma))(c),[c.groove(c.line([(x,y+.012*np.sin(np.radians(x*2))) for x in range(-120,301,8)],1.2),.6,ink) for y in(.56,.535,.51)])
    p=a.pants('regular',pu,hem=.47,decos=[tongues,a.ring(.757,9,ma),a.ring(.768,2.4,gold),a.ring(.746,2.4,gold),kn,a.ring(.478,7,ma),a.ring(.488,2.4,gold),a.seam(270)],under=[7,8]);g.crop(D,[4],.88)
    H=.775;dk=(30,24,34)
    a.skirt(pu,H,top=1.06,front=.06,back=.13,flare=.17,lift=.003,on=[],over=[22],pleats=16,depth=.004,decos=[a.pleats(16,1.0,H+.02,(56,46,62)),a.ring(H+.010,5,ma)])
    def strips(c):   # his row of leather strips, all of one length, over the short purple skirt
        m=c.poly([(-20,1.2),(200,1.2),(200,H-.1),(-20,H-.1)]);c.put(m,pu.dyed(k=.55),up=-.6)
        for x in np.arange(0,190,12.):
            t=np.linspace(np.pi,2*np.pi,9);w=5.3;q=[(x-w,1.2)]+[(x+w*np.cos(u),H+.078+.016*np.sin(u)) for u in t]+[(x+w,1.2)];m=c.poly(q);c.put(m,lea,up=1.4,ao=.7,aomm=4);c.ink(c.line(q,1.4,True),1.1,ink);d=c.dots([(x,H+.080)],3.2);c.put(d,gold,up=1.2);c.ink(d,.8,dark(gold))
    a.skirt(lea,lambda x:H+.055+.055*np.exp(-(x/32.)**2)+.12*np.exp(-((180-x)/48.)**2),top=1.075,name='skirt over',flare=.17,lift=.012,on=[],over=[22],decos=[strips]);a.above([26],gap=.005);a.rigid([4],move=(0,.022,.030),size=.42)
    a.drop([26])
