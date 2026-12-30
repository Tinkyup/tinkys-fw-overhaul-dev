"""CD_145: her own teal gown made anew for the saddle (owner: "clipping still", "check all skirts"; the long one gathered up tore at the hem and pressed between the thighs): straight from under the iron belt, with its folds, the border of feathers along the hem and the violet panel with its teal scrolls before; teal riding shorts with a violet edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    te=g.fabric(300,1620,900,1860,size=110);vi=g.fabric(940,30,1340,120,size=70);fe=g.cut(20,1872,1120,2032);pan=g.cut(14,745,161,1112)
    a.shorts(te,hem=.69,decos=[a.ring(.702,4,vi),a.seam(90),a.seam(270)])
    v=np.flatnonzero((pc==0)&(P[:,1]<.94));q['drop'][v]=9;q['done'][v]=True
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;ink=dark(te,.42)
    def draw(c):
        for x_ in (24,42,61,81,102,123,145,166):c.groove(c.line([(x_,1.0),(x_+1.5,lo+.10)],1.5),.7,ink)
        c.stamp(fe,[(-6,lo+.094),(186,lo+.094),(186,lo-.004),(-6,lo-.004)],relief=.6)
        o=[(-4,1.0),(17,1.0),(18.5,lo+.004),(-4,lo+.004)];m=c.poly(o);c.put(m,vi,up=1.6,ao=.5,aomm=5);c.stamp(pan,[(0,.955),(17,.955),(18.5,lo+.006),(0,lo+.006)],relief=.3);c.ink(m,1.4,dark(vi,.5))
    a.skirt(te,H,f_,b_,on=[],top=.975,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    X=q['P'];v=np.flatnonzero(pc==14);t=1+.034/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;X[v,0]+=.006   # the iron plate lies on the straps
    a.drop([22,24,27,30,33,34,35,37,99])   # two ends of straps lay alone on the skirt behind; the long panel is on the skirt now
    for k,sg in(([21,28,31,36],-1),([23,29,32,38],1)):a.rigid(k,turn=0,lean=0,size=.72,move=(0,.045,.010),bone={'Jnt_C_Hip':1.})   # the two buckled straps keep their shape
    v=np.flatnonzero(np.isin(a.pc(),[2,13]));g.hang(D,v,{'Jnt_C_Hip':np.ones(len(v))})   # the iron belt sits on the hips, as the skirt under it
    a.asis([2],out=.022);a.asis([14,13],out=.040)
    for k,sd in((14,'L'),(13,'R')):a.rigid([k],bone={'Jnt_C_Hip':.6,'Jnt_%s_Leg1Twist'%sd:.4},lean=3,move=(.056 if sd=='L' else -.056,0,0))   # the two iron plates are stiff: bent over the hip they looked like horns
    def under():   # what is left of the gown below the waist lies inside the belt
        v=np.flatnonzero((a.pc()==0)&(P[:,1]<1.04)&(np.hypot(P[:,0],P[:,2])<.26));X=q['P'];t=np.clip((1.04-P[v,1])/.05,0,1);r=np.hypot(X[v,0],X[v,2]);k=1-.012*t/np.maximum(r,.05);X[v,0]*=k;X[v,2]*=k
    g.last=[*getattr(g,'last',[]),under]
