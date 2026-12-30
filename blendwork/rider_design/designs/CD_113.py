"""CD_113: a riding gown of her own cloth, cut and hung like the riding skirts the game gives its own riders (owner, 2026-12-30: "skirt should sit naturally, not puffed out", "still bulging", "still rolled up or not flowing naturally"): the cream overskirt falls from the gold belt in real folds and opens in front, its edge curving away to the side, over the crimson one with the gold hem; the gold band before, short; crimson riding shorts, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);q=g.e.sh[K]
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24)
    v=np.flatnonzero((a.pc(K)==0));uv=q['uv'][v]*2048;top=v[q['P0'][v,1]>.98];x,y=np.median(q['uv'][top]*2048,0);cream=g.fabric(int(x)-45,int(y)-45,int(x)+45,int(y)+45,size=110)
    a.newleg=True;a.legfrom=0.;a.shorts(red,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero((np.isin(a.pc(K),[0,1]))&(q['P0'][:,1]<1.045));q['drop'][v]=9;q['done'][v]=True   # her gown as it is down to the waist, from there the new one
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==0)&(q['P0'][:,1]<1.135)&(np.abs(q['P0'][:,0])<.20));q['drop'][v]=9;q['done'][v]=True;q=g.e.sh[K];v=np.flatnonzero((np.isin(a.pc(K),[0,1]))&(np.abs(q['P0'][:,0])<.20));q['drop'][v]=9;q['done'][v]=True   # and the blouse below the belt
    a.drop([1])   # the two long ribbons behind: they lay on the horse's back
    ink=dark(cream,.62)
    def under(c):t=np.linspace(-9,110,60);b=c.line(np.c_[t,np.full(60,.815)],9);c.put(b,gold,up=.8);c.ink(b,1.,dark(gold))
    a.gown(red,hem=lambda x:.815+.05*np.clip((np.asarray(x,float)-65)/35,0,1),top=1.15,folds=(0,24,50,78,104),amp=.006,out=.90,span=(0.,100.),swing=.9,decos=[under],name='skirt0')
    hem=lambda x:.785+.135*np.clip((62-np.asarray(x,float))/48,0,1)**1.7+.060*np.clip((np.asarray(x,float)-88)/52,0,1)
    def draw(c):
        a.foldshade(.785,top=1.13,k=.36,col=(.68,.62,.46))(c)
        t=np.linspace(13,183,80);b=c.line(np.c_[t,np.full(80,.785+.010)],2.2);c.groove(b,.5,ink)
    a.gown(cream,top=1.15,hem=hem,folds=(20,38,57,77,96,116,137,158,180),amp=.012,out=.97,lip=.006,span=(13.,180.),lift=.004,decos=[draw],name='skirt')
    # the gold band before: a cloth of its own over the crimson, from under the buckle
    q=g.e.sh[K];v=np.flatnonzero((a.pc(K)==2)&(q['P0'][:,1]<1.08));q['drop'][v]=9;q['done'][v]=True;rib=g.cut(1300,1260,1330,1520)
    def band(c):c.stamp(rib,[(-7.4,1.10),(7.4,1.10),(7.4,.83),(-7.4,.83)],relief=.8);[c.ink(c.line([(x,1.2),(x,.80)],2.5),1.,dark(gold)) for x in(-7.6,7.6)]
    a.gown(gold,top=1.15,hem=lambda x:.812+.0016*np.abs(np.asarray(x,float)),folds=(),out=1.0,lift=.010,span=(0.,8.),droop=.35,decos=[band],name='skirt3')
