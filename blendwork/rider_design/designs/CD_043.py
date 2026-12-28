"""CD_043: his blue skirt short, with the cream teeth along its hem, and the fur over it shorter behind, above the saddle, with the bone arch and its three plates; everything else is his own; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc()
    bl=g.fabric(1580,560,1840,700,size=100);cr=g.fabric(1900,20,1960,40,size=20).dyed((206,176,134));H=.70
    a.drop([6,62,64,65]);g.nosew=True
    # the lower fur anew, whole: thick pelt with a shaggy hem, short behind; the arch of bone lies over it
    v=np.flatnonzero((pc==1)&(X[:,2]<-.10));X[v,2]=-.10+(X[v,2]+.10)*.55;q['done'][v]=True
    a.drop([66,67,68,81,82,83]);g.e.cover(D,np.flatnonzero(pc==0));v=np.flatnonzero(pc==63);X[v,1]=P[v,1].max()+.095+(P[v,1]-P[v,1].max())*.72;X[v,0]=P[v,0]*.86;X[v,2]=P[v,2]*.88-.010;q['done'][v]=True
    def teeth(c):
        for x in np.arange(-6,200,12.):m=c.line([(x-3.6,H-.03),(x,H+.085),(x+3.6,H-.03)],3.);c.put(m,cr,up=.5);c.ink(m,1.,(96,74,50))
    a.skirt(bl,lambda x:H+.16*np.exp(-((180-x)/52.)**2),top=1.02,span=(38.,180.),flare=.24,lift=.006,on=[],over=[0,9],decos=[teeth])
    for k,sg in(([46,73,79],-1),([47,74,80],1)):   # the two skull pendants lie along the thighs, each as one stiff thing
        a.rigid(k,turn=-38,lean=10,move=(0,.004,.012),pivot=(sg*.105,1.02,.12),bone={'Jnt_C_Hip':1.})
    a.drop(range(120,136));g.e.cover(D,np.flatnonzero((pc==9)&((P[:,2]<.06)|(np.abs(P[:,0])>.09))))   # the lower fur goes with the skirt it lies on; the white balls between the two furs hung alone

    fu=g.fabric(860,1600,1080,1800,size=110).dyed((142,98,96));rs=np.random.RandomState(3);jag=rs.uniform(-1,1,400)
    fh=lambda x:H+.095+.125*np.exp(-((180-np.asarray(x))/56.)**2)+.05*np.clip((46-np.asarray(x))/20,0,1)+.012*np.abs(((np.asarray(x)/6.5)%1)*2-1)+.006*np.interp(np.asarray(x)*1.7,np.arange(400),jag)
    def hair(c):
        r=np.random.RandomState(5)
        for x,y in zip(r.uniform(20,186,260),r.uniform(H+.06,1.08,260)):
            l=c.line([(x,y),(x+r.uniform(-.9,.9),y-r.uniform(.022,.044))],2.);(c.groove(l,1.,(112,74,72)) if r.rand()<.6 else c.light(l,.14))
    a.skirt(fu,fh,top=1.07,name='pelt',span=(26.,180.),flare=.24,lift=.016,on=[],over=[1,63],level=True,pleats=9,depth=.004,decos=[hair])
    a.rigid([48],move=(0,.006,.016))   # the buckle of bone lies whole on the pelt
