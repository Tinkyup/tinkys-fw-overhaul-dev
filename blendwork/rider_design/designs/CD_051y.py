"""CD_051y: full black riding trousers with a pale border of his tunic's meanders, bound at the shin with taupe gaiters and yellow cords; the tunic and its pale panels stay"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.87);D=g.shape;a.ready({D:[0]});a.drop([0]);K=g.e.named('Keep')[0]
    bl=g.fabric(560,1140,900,1190,size=80) if 0 else g.fabric(180,1100,400,1300,size=110);fret=g.cut(62,1888,274,2026);pale=g.fabric(1720,1620,1960,1980,size=110);tau=g.fabric(770,930,980,1180,size=80);yel=g.fabric(1500,40,1560,360,size=40);ln=g.fabric(720,860,920,885,size=30)
    p=a.pants('baggy',bl,hem=.42,decos=[a.frieze(fret,.575,.460,n=3,r=.095),a.ring(.578,5,ln),a.ring(.457,5,ln),a.seam(92,ink=(16,16,18))])
    a.rehang([0,1],K,1.03);a.tube('gaiter',tau,.45,.165,[a.wraps((104,86,80),8,.40,.20),a.ring(.437,5,yel),a.ring(.425,3,yel)],out=lambda y,q,o:np.interp(y,[.165,.20,.43,.45],[.004,.0075,.0085,.010]))
