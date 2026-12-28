"""CD_145: a short skirt of the teal gown with its border of feathers, whole all round, and over it the violet panel before with the blue scroll; belts and pouches lie on it; teal riding shorts with a violet edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.slimwaist=.8
    te=g.fabric(300,1620,900,1860,size=110);vi=g.fabric(940,30,1340,120,size=70);fe=g.cut(20,1868,1120,2034);H=.725
    a.shorts(te,hem=.69,decos=[a.ring(.702,4,vi),a.seam(90),a.seam(270)])
    g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.0)));a.drop([99])
    S=[a.skirt(te,H,top=1.05,front=.05,back=.085,flare=.17,lift=.001,on=[],over=[2],pleats=16,depth=.0015,decos=[a.pleats(16,1.0,H+.085,(48,104,112)),a.frieze(fe,H+.078,H-.003,r=.21)])]
    sc=g.cut(14,470,160,1108);w=np.hstack([np.asarray(sc)[:,::-1],np.asarray(sc)]).view(type(sc));f=sc.nm[:,::-1].copy();f[:,:,0]*=-1;w.nm=np.hstack([f,sc.nm]);lo=H+.035   # one half of the panel is on the sheet
    a.tab(vi,None,0,lo,w=17.,top=1.02,point=0.,lift=.014,flare=.19,decos=[a.emblem(w,0,lo+.115,.23,r=.17)],over=[2],gap=.003)
    X=g.e.sh[D]['P'];v=np.flatnonzero(pc==14);t=1+.009/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;X[v,0]+=.006   # the iron plate lies on the straps
    a.drop([22,24,27,30,33,34,35,37])   # two ends of straps lay alone on the skirt behind
    P0=g.e.sh[D]['P0']
    for k,sg in(([21,28,31,36],-1),([23,29,32,38],1)):a.rigid(k,turn=0,lean=0,size=.72,move=(0,.045,.024),bone={'Jnt_C_Hip':1.})   # the two buckled straps keep their shape
    v=np.flatnonzero(np.isin(a.pc(),[2,13]));g.hang(D,v,{'Jnt_C_Hip':np.ones(len(v))})   # the iron belt sits on the hips, as the skirt under it
    a.asis([2,14,13],out=.006,parts=S,gap=.008)
    g.loose=[*getattr(g,'loose',[]),(D,2),(D,13)]
    for k,sd in((14,'L'),(13,'R')):a.rigid([k],bone={'Jnt_C_Hip':.6,'Jnt_%s_Leg1Twist'%sd:.4},lean=3,move=(.012 if sd=='L' else -.012,0,0))   # the two iron plates are stiff: bent over the hip they looked like horns
