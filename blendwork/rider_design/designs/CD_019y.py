"""CD_019y: the long kilt ends on the thigh, like his armoured hip skirt; close black breeches with a violet and midnight stripe, his own thigh straps, knee plates and boots over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape
    dk=g.fabric(800,1720,1240,1960,size=110);vi=g.fabric(1190,1312,1560,1334,size=22);nt=g.fabric(1355,1480,1450,1518,size=36)
    a.pants('tight',dk,hem=.50,decos=[a.stripe(90,15,nt,y1=.60,edge=(3,vi)),a.seam(270)],under=[21,31,24,34,37,43,50,73,78,99])
    # the long black wrap skirt, short and whole: its bat-wing points at the hem and the two violet lines
    g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[1,109])|(a.pc()==6)&(g.e.sh[D]['P0'][:,1]<.945)));H=.765
    hem=lambda x:H+.07*np.exp(-(np.asarray(x)/30.)**2)+.125*np.exp(-((180-np.asarray(x))/46.)**2)+.030*np.abs(((np.asarray(x)/36.)%1)*2-1)**1.4
    def edge(c):
        x=np.arange(-2,183,1.);y=hem(np.abs(x))
        for o_,w in((.007,7),(.026,3)):m=c.line(np.c_[x,y+o_],w);c.put(m,vi,up=.7);c.ink(m,.9,(44,36,70))
    a.skirt(dk,hem,top=1.05,on=[],over=[5,12,6,27,28,108],flare=.12,lift=.004,level=True,pleats=14,depth=.004,decos=[a.pleats(14,1.0,H+.07,(8,8,10)),edge])
    q=g.e.sh[D];P=q['P0'];pc=a.pc()
    for i in range(61,162):   # the string of bone tassels lies on it, before the body; the one behind sat in the saddle
        v=np.flatnonzero(pc==i)
        if not len(v) or np.ptp(P[v],axis=0).max()>.08 or P[v,1].min()<.78 or P[v,1].max()>1.0 or np.abs(P[v,0]).max()>.25:continue
        if P[v,2].mean()<0:a.drop([i])
        else:q['P'][v,2]+=.012;a.drape(D,v,mid=q['P'][v].mean(0));q['done'][v]=True
    a.drop([5])   # the torn plate of the left hip
