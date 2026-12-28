"""CD_100: a short navy skirt with the magenta chain of the gown along its hem, over it the magenta drape with its navy line, open in front, under the draped sashes; navy riding shorts with a magenta edge, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    navy=g.fabric(1260,1560,1600,1900,size=60);mag=g.fabric(130,1330,600,1700,size=60).dyed((186,74,180));deep=mag.dyed(k=.62)
    a.drop([0,53,55,44,45,60,61,74,75]);g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<1.03)))
    X=g.e.sh[D]['P'];v=np.flatnonzero((pc==1)&(P[:,1]<1.12)&(np.abs(P[:,0])<.2));t=1-.012*np.clip((1.12-P[v,1])/.04,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;g.e.sh[D]['done'][v]=True   # the gown stays inside the draped sash
    a.shorts(navy,decos=[a.ring(.786,4,mag),a.seam(90),a.seam(270)]);ch=g.cut(1326,1960,1386,2014,key=(50,54,94),tol=60,soft=24);H=.735
    S=[a.skirt(navy.dyed((56,60,104)),H,top=1.06,on=[],over=[3,4],front=.05,back=.125,flare=.10,decos=[a.zig(20,H+.030,H+.012,1.6,mag),a.zig(20,H+.012,H+.030,1.6,mag)])]
    h2=lambda x:.775+.15*np.clip((52-x)/30,0,1)+.145*np.exp(-((180-x)/48)**2)
    S+=[a.skirt(mag,h2,top=1.05,on=[],over=[3,4],name='skirt over',span=(24.,180.),flare=.20,lift=.008,decos=[a.pleats(18,1.1,.80,(120,40,116)),a.ring(.80,7,navy.dyed((62,64,110)))])]
    lo=.80;fr=lambda c:[c.groove(c.line([(x,lo+.035),(x,lo-.04)],1.6),1.1,(110,36,104)) for x in np.arange(-20,21,2.6)]+[c.ink(c.line([(-20,lo+.037),(20,lo+.037)],1.6),1.,(110,36,104))]
    a.tab(mag,None,0,lo,w=17.,top=1.10,point=0.,lift=.022,flare=.13,on=[],over=[2,3,4,50,51,52,54,56,57,64],decos=[a.pleats(9,1.0,lo+.05,(120,40,116)),fr])   # the sash's end hangs from the belt
    a.asis([2,3,4,21,34],out=.006,parts=S,gap=.004,step=.002)
