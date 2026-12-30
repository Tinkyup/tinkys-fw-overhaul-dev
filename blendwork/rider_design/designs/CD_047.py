"""CD_047: grey trousers like his own, with the violet border, the tan tongues and the red-rimmed drops of his tunic above the knee; over them his own white shirt with its scalloped hem, the violet tunic, the leather lobes of the belt and the sash behind, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([5,20,22,34,35,62,63]);H=.775
    gr=g.fabric(640,700,880,820,size=90);vio=g.fabric(250,1930,900,2000,size=50);tan=g.fabric(240,1500,420,1580,size=60);red=g.fabric(1740,1640,1780,1800,size=30).dyed((200,30,30));wh=g.fabric(860,1460,1240,1520,size=70)
    p=a.pants('regular',gr,hem=.31,decos=[a.drops(vio,red,tan,.70,.55,n=6),a.seam(270,ink=(90,88,104))],under=[12,13,23,25])
    a.mine(wh,([2],dict(y0=1.08,relief=.4)),([3],dict(y0=1.08,low=.68,out=.012)),([*range(55,62),64],dict(y0=1.08,low=.70,out=.020,lining=False)),H=.66,front=.11,back=.27)
    a.drop([0,1,2,3,4,5,6,7],sh=g.e.named('PartsA')[0])   # his sword: at the belt it went into the saddle, beside the saddle it stood in the air, clear of him (critics, 2026-12-30); it is no weapon he fights with
    a.forward(y0=1.0,k=.42)   # the front whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=1.0,k=.34,tilt=.30,out=.022,narrow=0,back=True)]   # the end of the sash behind, whole
