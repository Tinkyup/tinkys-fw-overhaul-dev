"""CD_020: full breeches of his red cloth with the rose hem and its yellow scrolls, gathered over his dark leggings; the leather apron with the gold drops close to the body, his crimson sash cut short with its gold fringe"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;B=g.e.named('Base')[0];a.ready({D:[4,15,1,11]});a.drop([4,15,1]);a.drop([4,6,7,8,9,10,11,12,13,14,16],B);g.crop(D,[29,30],.45,below=False)
    red=g.fabric(700,900,900,1100,size=130);rose=g.fabric(1180,1700,1300,1830,size=90);yel=g.fabric(150,1780,320,1840,size=50);hide=g.fabric(1660,560,1880,640,size=60);scr=g.cut(884,1656,1072,1798,only=((186,168,84),70),soft=22)
    p=a.pants('baggy',red,top=1.16,hem=.42,decos=[a.field([(-120,.60),(300,.60),(300,.40),(-120,.40)],rose),a.frieze(scr,.588,.478,n=4,r=.095,mirror=True),a.seam(92,ink=(110,14,16)),a.ring(.60,3,yel)],under=[29,30])
    a.tube('cuff',hide,.455,.415,[a.ring(.449,3,yel),a.ring(.421,3,yel)],out=.012)
    a.over([],D)
    v=[i for i in range(a.pc(B).max()+1) if g.e.sh[B]['P'][a.pc(B)==i,1].min()<.99]
    # his two skirts, short: the rose one with the scrolls, the red one over it
    H=.745;k=dict(on=[],flare=.10)
    a.skirt(rose,H,front=.07,back=.13,top=1.05,lift=.003,name='rose',decos=[a.frieze(scr,H+.055,H+.004,n=7,r=.21,mirror=True) if 0 else a.pleats(12,1.0,H+.06,(120,40,40)),lambda c:[c.stamp(scr,[(x-10*s,H+.052),(x+10*s,H+.052),(x+10*s,H+.004),(x-10*s,H+.004)],up=.3) for x,s in((14,1),(44,-1),(74,1),(104,-1),(134,1),(164,-1))]],**k)
    a.skirt(red,H+.050,front=.07,back=.13,top=1.07,lift=.010,name='red',pleats=16,depth=.005,decos=[a.pleats(16,1.02,H+.07,(120,8,12))],**k)
    a.recut(D,[11],.945,b=.05,name='sash')   # the wine sash behind ends above the saddle, with its gold hem
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(D),[7,25,73]));q['P'][v,1]+=.05;q['done'][v]=True   # the dagger over the cantle
    a.rigid([7,25,28,53,54,73,*range(173,180)],move=(0,.05,0))   # dagger, scabbard, rings and stones hang from the belt as one thing
    a.drop(list(range(17,65)),B);J=g.e.named('Jewel')[0];a.rigid([*range(23,33),42,43],J,move=(0,.05,0));a.rigid([19]);a.rigid([10]);a.drop([5,15],B)
    a.drop([0,1,2,3],B);met=g.fabric(700,20,900,80,size=40)
    # his three pointed leather panels before, short, whole, on the skirts
    for c0,w,lo,L in((0,9.,.835,.022),(24,8.5,.85,.017)):
        def d(c,c0=c0,w=w,lo=lo):
            for s_ in(-1,1):c.groove(c.line([(c0+s_*(w-1.6),1.1),(c0+s_*(w-1.6),lo+.028),(c0,lo+.006)],1.2),.8,(16,8,10))
            a.studs([(c0+dx,y) for dx in((-3.4,3.4) if c0 else (0,)) for y in(lo+.058,lo+.105)],6.,met)(c)
        a.tab(hide.dyed(k=1.15),None,c0,lo,w=w,top=1.075,point=.026,lift=L,flare=.15,name='panel %d'%c0,on=[],decos=[d])
    a.above([16],gap=.004)
    g.e.cover(D,np.flatnonzero((a.pc()==16)&(g.e.sh[D]['P0'][:,2]<-.075)&(g.e.sh[D]['P0'][:,0]>-.08)))   # the leather behind ran in and out of the wine sash
