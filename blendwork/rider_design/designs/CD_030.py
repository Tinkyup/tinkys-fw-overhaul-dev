"""CD_030: maroon trousers with the flames of his robe's hem, gathered into wrapped boots; his own wine coat, the orange apron with its fringe, the black panel behind and the tongues of the belt, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;w=[i for i in range(a.pc().max()+1) if i in(13,14) or i in a.find(.10,.34)];a.ready({D:[1,3,19,23,*range(37,46),48,*range(83,101)]+w});a.drop([3]+w);
    red=g.fabric(100,850,650,1150,size=120);cream=g.fabric(720,1560,820,1900,size=50);black=g.fabric(1720,320,1980,560,size=80)
    fl=a.lines(80,1180,662,1366,tol=34)
    p=a.pants('baggy',red,hem=.42,decos=[a.frieze(fl,.655,.47,n=2,r=.092),a.seam(92),a.seam(270)])
    a.boots(red,.445,[a.wraps((34,14,16),11,.42,.14)],foot='low',cuff=(red,.045,[a.ring(.435,3,cream),a.ring(.411,3,cream)]))
    a.mine(red,([1],dict(y0=1.04,low=.64,fold=True,relief=.7)),([23],dict(y0=1.04,wide=.20,low=.66,fold=True,out=.014)),H=.66,front=.11,back=.27)
    a.rigid([9,20,74],turn=22,lean=16,move=(.012,0,0))   # the dagger in its blue sheath is stiff
    P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==7)&(P0[:,1]<1.0)&(P0[:,0]>.15)));a.drop([34])   # the loop of the belt that held the sheath where it hung before
    a.drop([35])   # the hook of the belt hung alone behind the sheath
    a.follow([19],1,size=('lie',0.008,.42));a.follow([48],1,size=('lie',0.010,.42));a.follow([37,38,39,40,41,42,43,44,45],1,size=('lie',0.004));a.drop([*range(83,101)])   # the slashed strips under the belts lie on the skirt
    g.last=[*getattr(g,'last',[]),lambda:a.asis([5,7,47,46,75],out=.010,y=.97)]
