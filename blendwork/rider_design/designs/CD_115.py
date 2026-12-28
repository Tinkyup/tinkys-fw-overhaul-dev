"""CD_115: white trousers laced with black cords like his sleeves, in his own golden greaves; tunic and white skirt end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});
    wh=g.fabric(60,1030,800,1150,size=100);bk=g.fabric(950,980,1350,1150,size=80);gold=g.fabric(1000,1770,1060,1880,size=40)
    p=a.pants('regular',wh,hem=.42,decos=[a.lace(92,1.0,.60,24,bk,gold,bk,n=9,mm=7),a.lace(180,.70,.48,14,bk,gold,bk,n=5,mm=5),a.seam(270,ink=(110,110,130))],under=[7,8])
    # his two skirts, short and whole: the white one, and the red one that opens in front
    P=g.e.sh[D]['P0'];pc=a.pc();a.drop([3]);g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.05)&(np.abs(P[:,0])<.30)));red=g.fabric(1480,960,1980,1200,size=120);H=.745
    a.skirt(wh,H,front=.06,back=.13,top=1.10,flare=.10,lift=.003,on=[],over=[4,14,15],pleats=18,depth=.004,decos=[a.pleats(18,1.05,H+.02,(150,150,166))])
    a.skirt(red,H+.045,front=.10,back=.135,wf=24.,top=1.13,name='skirt red',span=(20.,180.),flare=.12,lift=.011,on=[],over=[4,14,15],pleats=14,depth=.005,decos=[a.pleats(14,1.08,H+.07,(96,16,18)),lambda c:c.groove(c.line([(15,H+.055),(190,H+.055)],1.3),.8,(84,14,16))])
    # the dagger is one stiff thing: it keeps its place on the hip and lies a little further out, on the skirts; the long end of the blue sash, cut short, stood out like a rag
    a.drop([14]);X=g.e.sh[D]['P'];v=np.flatnonzero(np.isin(pc,[15,29]));X[v,0]+=.012;X[v,2]+=.004;g.loose=[(D,15),(D,29)]
    C=g.e.sh[D];col=pictures(g.m)['BC'];n_=len(col);c_=col[np.clip((C['uv'][:,1]%1*n_).astype(int),0,n_-1),np.clip((C['uv'][:,0]%1*col.shape[1]).astype(int),0,col.shape[1]-1),:3].astype(int);P=C['P0'];g.e.cover(D,np.flatnonzero((np.isin(a.pc(),[0,4]))&(P[:,1]<1.14)&(P[:,2]<-.03)&(np.abs(P[:,0])<.3)&(c_[:,0]>c_[:,2])&(c_[:,1]>.33*c_[:,0])))   # the leather end of the back plate stood out under the cape
