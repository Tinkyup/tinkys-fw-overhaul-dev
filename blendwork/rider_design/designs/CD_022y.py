"""CD_022y: the rose skirt short and whole, open before the centre strip as it was, with its soft folds and a turned hem; the dark back panel with the gold cords, belt, hip plates and the front strip with the
bone scales lie over it; her own stockings below"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([0]);H=.755
    rose=g.fabric(560,880,900,1060,size=110).dyed((226,92,108));lite=rose.dyed((240,124,134));ink=(120,34,52)
    a.legs([2])
    def edge(c):
        x=np.arange(20,184,1.);y=h(np.abs(x));l=c.line(np.c_[x,y+.010],1.6);c.groove(l,.8,ink);l=c.line(np.c_[x,y+.002],5.);c.put(l,lite,up=.6)
    h=lambda x:H+.105*np.clip((58-np.asarray(x))/34,0,1)**1.7+.125*np.exp(-((180-np.asarray(x))/48)**2)
    a.skirt(rose,h,top=1.055,span=(24.,180.),on=[(D,2)],over=[7,11,13,20,25,26,27,28,53,55],flare=.17,lift=.005,level=True,pleats=14,depth=.007,decos=[a.pleats(14,1.02,H+.05,(150,52,70)),edge])
    a.drop([46,47]);K=g.e.named('Keep')[0];a.drop([3,4,5,8,9],K);a.trim([0],.808,front=True,sh=K)   # the apron of scales ends straight; the straps under the skirt came through it
    pc=a.pc();a.drape(D,np.flatnonzero((pc==20)&(P[:,1]<1.02)))
    for i in np.unique(pc[pc>=30]):
        k=pc==i
        if P[k,2].mean()<-.10 and .70<P[k,1].mean()<1.02:a.drape(D,np.flatnonzero(k),mid=P[k].mean(0))   # the dark panel behind and its bone scales go down over the seat together
    a.drop([53,55])   # the torn tips of cloth under the hip plates
