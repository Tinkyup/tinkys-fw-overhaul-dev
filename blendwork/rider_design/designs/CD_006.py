"""CD_006: without the white robe (owner, 2026-12-30: "the original one for rider lose the robe"): his own wrapped plum tunic with the gold bands, one shoulder bare, short and close to the thighs, the winged belt, white breeches with the pointed bands of his stole and plum boots with gold; hood and cloak as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1]})
    plum=g.fabric(560,1700,680,1900,size=70);white=g.fabric(1180,1300,1290,1410,size=90);gold=g.fabric(980,1960,1060,2030,size=50);cream=g.fabric(1790,1880,1830,1990,size=30)
    medal=g.cut(936,280,1200,548)
    a.shift([24,54],dz=-.014)
    a.arms('CD_115',lambda P:(P[:,1]<1.50)&(np.abs(P[:,0])<.56)&((np.abs(P[:,0])>.17)&(P[:,1]>1.15)|(np.abs(P[:,0])>.30)&(P[:,1]>.80)))   # the robe hid them: arms, bare shoulder and chest
    for d in('CD_094','CD_005','CD_143'):a.arms(d,lambda P:(P[:,1]<1.50)&(np.abs(P[:,0])<.23)&((np.abs(P[:,0])>.12)&(P[:,1]>1.22)|(P[:,1]>1.33)),fill=True)
    a.drop([0,90,3,86,68,69,27,45,85,88,30,33,34,38,41,46,47,49])
    a.pants('regular',white,hem=.40,decos=[a.stripe(90,16,gold,y1=.44,edge=(2.5,plum)),a.zig(4,.70,.625,7,gold),a.seam(270)])
    a.boots(plum,.46,[a.band(.016,.010,.40,.15,white,(3.,gold)),a.zig(4,.36,.31,6,gold)],cuff=(gold,.045,[a.ring(.452,3,plum),a.ring(.418,3,plum)]));a.drop(a.find(.05,.35))
    q=g.e.sh[D];m=g.e.sh[g.e.named('Mant')[0]];v=np.flatnonzero((a.pc()==6)&(q['P'][:,1]<1.30));T=cKDTree(m['P']);d,i=T.query(q['P'][v],k=12);z=m['P'][i][...,2].min(1);q['P'][v,2]=np.minimum(q['P'][v,2],z-.004*np.clip((1.30-q['P'][v,1])/.1,0,1));q['done'][v]=True   # the plum band lies on the cloak all the way down
    v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.045));q['drop'][v]=9;q['done'][v]=True   # the wrapped tunic as it is down to the belt; below it the same cloth, short, with his gold border and the pointed band of the stole
    H,f_,b_,w_=a.short(.70,.10,.14,.02);a.skirt(plum,H,f_,b_,on=[],top=1.078,flare=w_,lift=.004,ppm=500,decos=[a.ring(H+.012,19,gold),a.ring(H+.028,3,cream),a.zig(16,H+.085,H+.045,8,cream)])
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([1],out=.0),a.asis([20,21,74,75,76,25,26,28,52,53,*range(56,64),8,12,13,22,23,92],out=.014))]   # the winged clasp with its rays as the game made it
