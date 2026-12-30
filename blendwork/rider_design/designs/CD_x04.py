"""CD_x04: his own orange trousers with the crimson lotus border and its gold lines, now gathered under the knee; his own shaded drape with the green edge and the leather tongues, only shorter, the waist as on foot; navy gaiters wound in crimson, with the gold meander of his bracelets"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([1])
    org=g.fabric(80,300,600,760,size=200);lot=g.cut(48,1010,634,1206);gold=g.fabric(3060,836,3400,856,size=14);red=g.fabric(1400,1310,1780,1400,size=80);navy=g.fabric(940,400,1080,560,size=100);key=g.cut(3050,824,3630,918)
    p=a.pants('baggy',org,hem=.42,decos=[a.frieze(lot,.690,.500,n=2,r=.098),a.ring(.696,3.4,gold),a.ring(.494,3.4,gold),a.seam(92,ink=(90,30,16)),a.seam(270,ink=(90,30,16))])
    a.tube('gaiter',navy,.455,.140,[a.ring(.422,58,red,up=.2),a.frieze(key,.446,.398,n=2,r=.062),a.ring(.452,4,gold),a.ring(.392,4,gold),a.wraps((104,18,24),7,.375,.17),a.ring(.147,5,gold)],out=lambda y,q,o:np.interp(y,[.14,.17,.43,.455],[.009,.0085,.0085,.011])+.006*np.clip((.24-y)/.06,0,1)*np.exp(-((np.asarray(q)%360-235)/40)**2));g.bare(.165,.44)
    a.mine(navy,([2],dict(y0=1.05,low=('hem',.0))),H=.66,front=.11,back=.27)
    g.last=[*getattr(g,'last',[]),lambda:a.rigid([0,1,2,3,4],g.e.named('PartsA')[0],bone={'Jnt_C_Hip':1.},move=(.012,0,0))]   # his sword stays straight
    g.last=[*getattr(g,'last',[]),lambda:a.asis([9,10,11,12,13,53,57,59,62,66],out=.014)]   # the leather strips under the belt as the game made them
