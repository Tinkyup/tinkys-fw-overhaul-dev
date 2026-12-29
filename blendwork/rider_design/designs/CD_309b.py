"""CD_309b: her own white robe with its panels before and behind, only shorter, the waist as on foot; her own wrapped boots below; white riding shorts with a grey edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();H=.725
    wh=g.fabric(760,270,980,440,size=110);gr=g.fabric(40,1570,680,1605,size=50);ink=(110,110,134);rib=g.fabric(1880,1840,1960,1900,size=40)
    a.legfrom=.42;a.shorts(wh,decos=[a.ring(.786,4,gr),a.seam(90),a.seam(270)])
    a.mine(wh,([1],dict(y0=1.04,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),([0],dict(y0=1.05,out=.014,low=lambda d,s:0.42+0.20*np.clip((np.abs((d+180)%360-180)-70)/50,0,1),fold=True)),H=.62,front=.06,back=.21,flare=.22)
    q=g.e.sh[D];X=q['P']
    for i in(7,8):   # her boots are wider at the top
        v=np.flatnonzero((pc==i)&(P[:,1]>.30));c=X[v[P[v,1]>.40]].mean(0);t=1+.09*np.clip((P[v,1]-.30)/.12,0,1);X[v,0]=c[0]+(X[v,0]-c[0])*t;X[v,2]=c[2]+(X[v,2]-c[2])*t;q['done'][v]=True
    g.ironed={}   # one line from the belt over the lap
