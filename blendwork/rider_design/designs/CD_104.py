"""CD_104: her own violet skirt with its slits, coral border and golden flames, only shorter, under the ruffles, shawl and belt of coins as on foot; her own straps and laced boots below; violet riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    vi=g.fabric(320,1500,560,1700,size=110);bd=g.cut(84,1735,590,2025,key=(138,106,190),tol=44,soft=20);gold=g.fabric(1500,1300,1640,1440,size=60);cor=g.fabric(120,1980,180,2035,size=40);dk=g.fabric(1320,1450,1370,1700,size=50)
    a.shorts(vi,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.drop([14])
    ov=[4,6]+[i for i in range(20,41) if (a.pc()==i).any()];g.loose=[('_Dress__Mat_Dress',i) for i in range(50,60) if (a.pc()==i).any()]   # the feathers fan out by themselves
    g.hard=[(D,i) for i in range(20,41) if (a.pc()==i).any()]
    P=g.e.sh[D]['P0'];ft=(P[:,1]<1.0)&(P[:,2]>.03);a.mine(vi,([2],dict(y0=.96,mid=.07)),([1],dict(y0=.98,where=(P[:,1]<1.0)&~ft,low=.69,mid=.07,out=.010)),H=.725,front=.05)
    g.e.cover(D,np.flatnonzero((a.pc()==2)&((P[:,1]>.895)&(P[:,2]<.03)|(np.abs(np.degrees(np.arctan2(P[:,0],P[:,2])))>142))))   # the violet skirt under the frills behind came through them
    a.charm([9,50,51,52,53,54],group=True,bone={'Jnt_C_Hip':1.})   # the golden flower with its leaves is one stiff thing
    a.asis([i for i in [*range(22,41),*range(109,125)] if i not in(26,27,29,30)],out=.016)   # the belt of coins lies whole over shawl and frills
    a.drop([73,76,78,82]);a.follow([71,80,83,92,97,98],1,size=1.)   # the golden drops stay sewn on the shawl
    g.last=[*getattr(g,'last',[]),lambda:a.lap([1],y0=1.0,k=.9,tilt=.24,out=.018,at=.08,narrow=0,mask=ft)]   # the slit end of the shawl hangs before the frills, whole
