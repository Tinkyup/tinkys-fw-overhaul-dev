"""CD_051y: his own black tunic with its strapwork over the cream skirt with its row of meanders, the ribbons and cords, laid over the seated legs, the waist as on foot; full black riding trousers with the same meanders, bound at the shin with taupe gaiters and yellow cords"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});K=g.e.named('Keep')[0]
    a.drop([0])
    bl=g.fabric(180,1100,400,1300,size=110);fret=g.cut(62,1888,274,2026);pale=g.fabric(1720,1620,1960,1980,size=110);tau=g.fabric(770,930,980,1180,size=80);yel=g.fabric(1500,40,1560,360,size=40);ln=g.fabric(720,860,920,885,size=30)
    p=a.pants('baggy',bl,hem=.42,decos=[a.frieze(fret,.575,.460,n=3,r=.095),a.ring(.578,5,ln),a.ring(.457,5,ln),a.seam(92,ink=(16,16,18))])
    a.tube('gaiter',tau,.45,.165,[a.wraps((104,86,80),8,.40,.20),a.ring(.437,5,yel),a.ring(.425,3,yel)],out=lambda y,q,o:np.interp(y,[.165,.20,.43,.45],[.004,.0075,.0085,.010]))
    a.mine(pale,([1],dict(sh=K,y0=1.05,low=.66,fold=True)),([0],dict(sh=K,y0=1.06,low=.66,fold=True,out=.026,lining=False)),H=.68,front=.11,back=.27)
    a.charm([48,54,57],group=True)
    a.asis([6]);a.charm([60,69,75,80,93,94,95,112,119,126,133],group=True);a.charm([62,66,76,79,89,90,91,111,118,121,132],group=True)   # his sheath stays straight; the knots with their tassels whole
    a.charm([68,70,71,102],group=True)   # the yellow ribbon of the sheath: one end was caught in the tunic and pulled into a sail
    a.follow([26,27,49,50,51,52,53,136,137],(K,1),size=.8)   # the yellow tassels with their knots whole on the lower skirt
