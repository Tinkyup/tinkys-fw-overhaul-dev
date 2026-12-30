"""CD_115: white trousers laced with black cords like his sleeves, in his own golden greaves; his own white and red skirts with their ruffles, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,3]});
    wh=g.fabric(60,1030,800,1150,size=100);bk=g.fabric(950,980,1350,1150,size=80);gold=g.fabric(1000,1770,1060,1880,size=40)
    p=a.pants('regular',wh,hem=.42,decos=[a.lace(92,1.0,.60,24,bk,gold,bk,n=9,mm=7),a.lace(180,.70,.48,14,bk,gold,bk,n=5,mm=5),a.seam(270,ink=(110,110,130))],under=[7,8])
    C=g.e.sh[D];P=C['P0'];uv=C['uv']%1;g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<1.07)&(P[:,2]<-.03)&(uv[:,0]<.17)&(uv[:,1]<.26)|(a.pc()==4)&(P[:,1]<1.06)&(P[:,2]<-.03)))   # the leather end of the back plate stood out under the cape; the red skirt lies whole under it
    a.drop([3]);a.skirt(wh,.68,.11,.21,top=1.02,flare=.16,name='white')
    red=g.fabric(1690,960,1790,1200,size=120)
    q=g.e.sh[D];g.e.cover(D,np.flatnonzero((a.pc()==0)&(q['P0'][:,1]<1.045)&(np.abs(q['P0'][:,0])<.40)&(g.e.on(D,'Arm|Hand|Elbow|Finger|Cape|Mant')<.2)))   # its ruffled front crumpled in the lap: the red overskirt is cut anew, open before over the white one as on foot
    a.skirt(red,lambda x:.70+.10*np.exp(-((np.abs(np.asarray(x,float))-26)/16.).clip(0))+.19*np.exp(-((180-np.abs(np.asarray(x,float)))/48.)**2),top=1.05,span=(26,180),lift=.022,flare=.20,name='red',ppm=420)
    pc=a.pc();g.last=[*getattr(g,'last',[]),lambda:a.lap([14],y0=1.0,k=.40,tilt=.25,out=.020,narrow=0,back=True)];X=g.e.sh[D]["P"];v=np.flatnonzero(np.isin(pc,[15,29]));X[v,0]+=.012;X[v,2]+=.004;g.loose=[*getattr(g,"loose",[]),(D,15),(D,29)]
    a.forward(y0=1.0,k=.42,tilt=.66)   # the front panel whole over the lap
