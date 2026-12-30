"""CD_020: his own white skirt over the rose one, the violet panel behind and the leather apron with its points before, only shorter, the waist as on foot; full breeches of his red cloth with the rose hem and its yellow scrolls, gathered over his dark leggings"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;B=g.e.named('Base')[0];a.ready({D:[4,15,1,11]});a.drop([4,6,14,16],B);g.crop(D,[29,30],.45,below=False)
    red=g.fabric(700,900,900,1100,size=130);rose=g.fabric(1180,1700,1300,1830,size=90);yel=g.fabric(150,1780,320,1840,size=50);hide=g.fabric(1660,560,1880,640,size=60);scr=g.cut(884,1656,1072,1798,only=((186,168,84),70),soft=22)
    p=a.pants('baggy',red,top=1.16,hem=.42,decos=[a.field([(-120,.60),(300,.60),(300,.40),(-120,.40)],rose),a.frieze(scr,.588,.478,n=4,r=.095,mirror=True),a.seam(92,ink=(110,14,16)),a.ring(.60,3,yel)],under=[29,30])
    a.tube('cuff',hide,.455,.415,[a.ring(.449,3,yel),a.ring(.421,3,yel)],out=.012)
    a.over([],D)
    v=[i for i in range(a.pc(B).max()+1) if g.e.sh[B]['P'][a.pc(B)==i,1].min()<.99]
    a.mine(red,([1,15],dict(y0=.98,sew=.03,low=('half',.62,95,140))),([4],dict(y0=.98,sew=.05,out=.012)),([11],dict(y0=.98,wide=.20,sew=.05,out=.018)),H=.66,front=.11,back=.27)
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(D),[7,25,73]));q['P'][v,1]+=.05;q['done'][v]=True   # the dagger over the cantle
    a.rigid([7,25,28,53,54,73,*range(173,180)],move=(0,.05,0))   # dagger, scabbard, rings and stones hang from the belt as one thing
    a.drop([17,*range(19,65)],B);J=g.e.named('Jewel')[0];a.rigid([*range(23,33),42,43],J,move=(0,.05,0));a.rigid([19]);a.rigid([10]);a.drop([5,15],B)
    a.drop([0,8,10,13,4,5,6,7,14,15,16,17,18,19],B)   # as in Part 3: the three tabs with their studs lie on the skirt, the long apron under them has no room before the saddle
    g.stiff=getattr(g,'stiff',set())|{(B,1),(B,2),(B,3)};a.follow([1,2,3],(D,4),sh=B,size=('lie',.014,.62));a.follow([11],(B,1),sh=B,size=.9);a.follow([9],(B,2),sh=B,size=.9);a.follow([12],(B,3),sh=B,size=.9)
