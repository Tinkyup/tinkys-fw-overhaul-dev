"""CD_x04: his own orange trousers with the crimson lotus border and its gold lines, now gathered under the knee; the shaded drape ends over the thighs with its green edge; navy gaiters wound in crimson, with the gold meander of his bracelets"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1,2]});a.drop([1]);q=g.e.sh[D];v=np.flatnonzero(a.pc()==2);lo=np.clip((1.0-q['P'][v,1])/.12,0,1)*.45;x=q['P'][v,0];l=np.clip(.5+x/.12,0,1);g.hang(D,v,{'Jnt_C_Hip':1-lo,'Jnt_L_Leg1Twist':lo*l,'Jnt_R_Leg1Twist':lo*(1-l)});   # the drape is only a hand long now: hip and thighs carry it, the cloth joints of the long one stood off
    
    org=g.fabric(80,300,600,760,size=200);lot=g.cut(48,1010,634,1206);gold=g.fabric(3060,836,3400,856,size=14);red=g.fabric(1400,1310,1780,1400,size=80);navy=g.fabric(940,400,1080,560,size=100);key=g.cut(3050,824,3630,918)
    p=a.pants('baggy',org,hem=.42,decos=[a.frieze(lot,.690,.500,n=2,r=.098),a.ring(.696,3.4,gold),a.ring(.494,3.4,gold),a.seam(92,ink=(90,30,16)),a.seam(270,ink=(90,30,16))])
    a.tube('gaiter',navy,.455,.140,[a.ring(.422,58,red,up=.2),a.frieze(key,.446,.398,n=2,r=.062),a.ring(.452,4,gold),a.ring(.392,4,gold),a.wraps((104,18,24),7,.375,.17),a.ring(.147,5,gold)],out=lambda y,q,o:np.interp(y,[.14,.17,.43,.455],[.009,.0085,.0085,.011])+.006*np.clip((.24-y)/.06,0,1)*np.exp(-((np.asarray(q)%360-235)/40)**2));g.bare(.165,.44)
