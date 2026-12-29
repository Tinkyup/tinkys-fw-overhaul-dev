"""CD_032: his own plum robe with its silver lines and the violet scarf end with crest and fringe, only shorter, the waist as on foot; plum trousers with the same chain down the side, black boots with a silver edge"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    pl=g.fabric(370,520,560,760,size=110);black=g.fabric(1040,120,1350,330,size=110);sil=g.fabric(770,1360,812,1580,size=30);vio=g.fabric(620,80,760,340,size=100);crest=g.cut(1536,390,1720,590,key=(86,56,150),tol=46,soft=22);H=.765
    loz=lambda x0,y0,y1,w:lambda c:[(lambda l:(c.put(l,sil,up=.7),c.ink(l,.8,(40,30,44))))(c.line([(x0,y),(x0+w,y-.040),(x0,y-.080),(x0-w,y-.040)],3.6,True)) for y in np.arange(y0,y1,-.080)]
    a.pants('regular',pl,hem=.44,decos=[loz(92,.86,.50,11),a.seam(270)])
    a.boots(black,.47,[a.band(.014,.009,.42,.14,pl,(3.,sil))],foot='low',cuff=(pl,.035,[a.ring(.466,3,sil),a.ring(.444,3,sil)]))
    a.mine(pl,([0],dict(y0=.97,low=.64,fold=True,relief=.7)),H=.66,front=.11,back=.27,over=[8,9,12,13])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2,3],y0=1.0,k=.55,tilt=.32,out=.020,narrow=0)]
