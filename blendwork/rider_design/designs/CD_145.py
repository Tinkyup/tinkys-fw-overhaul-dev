"""CD_145: her own teal gown with its border of feathers and the violet panel before, only shorter, the waist as on foot; belts and pouches lie on it; teal riding shorts with a violet edge"""
from atelier import *
def build(g):
    g.bend=True   # the front panel leaves the belt in one line, then bends over the lap
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.slimwaist=.8
    te=g.fabric(300,1620,900,1860,size=110);vi=g.fabric(940,30,1340,120,size=70);fe=g.cut(20,1868,1120,2034);H=.725
    a.shorts(te,hem=.69,decos=[a.ring(.702,4,vi),a.seam(90),a.seam(270)])
    a.mine(te,([0],dict(y0=.97,out=-.004,relief=.4,mid=.30,low=('half',0.62))),H=.62,front=.06,back=.18,flare=.22)
    X=g.e.sh[D]['P'];v=np.flatnonzero(pc==14);t=1+.009/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;X[v,0]+=.006   # the iron plate lies on the straps
    a.drop([22,24,27,30,33,34,35,37])   # two ends of straps lay alone on the skirt behind
    P0=g.e.sh[D]['P0']
    for k,sg in(([21,28,31,36],-1),([23,29,32,38],1)):a.rigid(k,turn=0,lean=0,size=.72,move=(0,.045,.024),bone={'Jnt_C_Hip':1.})   # the two buckled straps keep their shape
    v=np.flatnonzero(np.isin(a.pc(),[2,13]));g.hang(D,v,{'Jnt_C_Hip':np.ones(len(v))})   # the iron belt sits on the hips, as the skirt under it
    a.asis([2,14,13],out=.006)
    g.loose=[*getattr(g,'loose',[]),(D,2),(D,13)]
    for k,sd in((14,'L'),(13,'R')):a.rigid([k],bone={'Jnt_C_Hip':.6,'Jnt_%s_Leg1Twist'%sd:.4},lean=3,move=(.030 if sd=='L' else -.030,0,0))   # the two iron plates are stiff: bent over the hip they looked like horns
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([99],y0=0.94,k=0.34,tilt=0.42,out=0.012,at=.10,narrow=.1),)]   # front panels whole over the lap
    a.forward(y0=.97,k=.34,out=.004)   # the front whole over the lap
