"""CD_104: her violet skirt short and whole, slit before the thighs, with its coral border and golden flames under the ruffles; her own straps and laced boots below; violet riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    vi=g.fabric(320,1500,560,1700,size=110);bd=g.cut(84,1735,590,2025,key=(138,106,190),tol=44,soft=20);gold=g.fabric(1500,1300,1640,1440,size=60);cor=g.fabric(120,1980,180,2035,size=40);dk=g.fabric(1320,1450,1370,1700,size=50)
    a.shorts(vi,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.drop([2,14]);H=.725;side=lambda x:H+.055*np.exp(-(np.asarray(x)/30.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)
    fl=g.cut(30,1738,560,2040,key=(138,106,190),tol=44,soft=20)
    def hem(c):
        x=np.arange(-8,190,1.);b=side(np.abs(x));m=c.poly(np.r_[np.c_[x,b+.030],np.c_[x,b-.03][::-1]]);c.put(m,cor)
        for i in range(-1,5):
            t=25+50*i;y=float(side(min(abs(t),180)));y0,y1=(float(side(min(abs(t+d),180))) for d in(-25,25));c.stamp(fl,[(t-25,y0+.098),(t+25,y1+.098),(t+25,y1-.002),(t-25,y0-.002)],up=.7)
        c.put(c.line(np.c_[x,b+.0015],3.),gold,up=.6)
    ov=[4,6]+[i for i in range(20,41) if (a.pc()==i).any()];g.loose=[('_Dress__Mat_Dress',i) for i in range(50,60) if (a.pc()==i).any()]   # the feathers fan out by themselves
    g.hard=[(D,i) for i in range(20,41) if (a.pc()==i).any()]
    a.skirt(vi,side,top=1.02,name='skirt',span=(27.,180.),on=[],over=ov,flare=.14,lift=.005,level=True,pleats=12,depth=.004,decos=[a.pleats(12,1.0,H+.12,(84,58,130)),hem])
    a.skirt(vi,side,top=1.02,name='skirt front',span=(0.,19.),on=[],over=[],flare=.14,lift=.005,level=True,pleats=0,decos=[a.pleats(12,1.0,H+.16,(84,58,130)),hem])
    q=g.e.sh[D];X=q['P'];pc=a.pc();v=np.flatnonzero(np.isin(pc,[1,*range(71,85)])&(q['P0'][:,1]<1.01));k=1+.013*np.clip((1.01-q['P0'][v,1])/.05,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=k;X[v,2]*=k;q['done'][v]=True   # the end of the shawl lies on the skirt
    a.charm([9,50,51,52,53,54],group=True,bone={'Jnt_C_Hip':1.})   # the golden flower with its leaves is one stiff thing
    pc=a.pc();P0=q['P0'];k_=np.isin(pc,[1,*range(71,85)]);v=np.flatnonzero(k_&(P0[:,1]<1.0)&(P0[:,2]<0.));t=np.clip(-P0[v,2]/.09,0,1);X[v,1]+=t*(.86+(P0[v,1]-.69)*(1.0-.86)/.31-P0[v,1]).clip(0);q['done'][v]=True   # behind it ends above the saddle
    v=np.flatnonzero((pc==1)&(P0[:,1]<1.0)&(P0[:,2]>.0));a.drape(D,v)
    for i in range(71,85):a.charm([i],bone={'Jnt_C_Hip':1.}) if P0[pc==i][:,2].mean()<0 else a.drape(D,np.flatnonzero(pc==i),X[pc==i].mean(0))
    a.asis([i for i in [*range(22,41),*range(109,125)] if i not in(26,27,29,30)],out=.016)   # the belt of coins lies whole over shawl and frills
    a.follow([71,73,76,78,80,82,83,92,97,98],1)   # the golden drops stay sewn on the shawl
