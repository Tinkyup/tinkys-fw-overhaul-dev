"""CD_024y: under the feathered peplum a white pleated skirt, short, with the gold and olive leaves of her train along its hem, the white apron before it; white riding shorts with a gold edge over her own white and gold leg armour; the long ruffles at the sides are left off for riding"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([1,2,10,11]);[a.drop(list({int(i) for i in np.unique(a.pc(n)) if g.e.on(n,'_(Ep|Ac|Eq)')[a.pc(n)==i].mean()>.3}),n) for n in g.e.sh if 'hadow' not in n];a.drop([0],g.e.named('Keep')[0]);k=(pc==0)&(P[:,1]<.93)&(g.e.on(D,'Sk|Apron|Cloth')>.3);g.e.cover(D,np.flatnonzero(k));wh=g.fabric(1700,520,1780,690,size=50).dyed((232,232,236));gold=g.fabric(1220,1780,1370,1980,size=60)
    a.shorts(wh,hem=.79,least=.008,most=.016,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)]);H=.735;leaf=g.cut(386,330,530,660,key=(222,222,227),tol=14,soft=10);ink=(150,150,172);ol=g.fabric(1290,890,1540,930,size=30)
    def hem(c):
        for x in range(12,190,24):a.emblem(leaf,x,H+.056,.100,r=.21,up=1.)(c)
    a.skirt(wh,H,front=.055,back=.13,top=1.06,on=[],over=[13],flare=.15,lift=.004,pleats=24,depth=.004,decos=[a.pleats(24,1.03,H+.01,ink),hem,a.ring(H+.005,5,gold)])
