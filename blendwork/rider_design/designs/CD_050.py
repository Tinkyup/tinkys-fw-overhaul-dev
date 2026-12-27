"""CD_050: blue breeches with the coral zigzag braid and the gold-dropped scallops of her skirt; the skirt ends over the thighs under its gold crossbow frame"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;o=[14,57,58,59,63,64,65];a.ready({D:[1,3,21]+o});a.drop(o);a.gone(1,[(755,430,788,565),(741,340,765,360)]);a.coat(1,.77,slim=.42,top=.93,cut=False)
    a.fast(1,[(.50,.50,.79,.79),(.19,.17,.23,.21),(.28,.165,.31,.185)],out=.0012);q=g.e.sh[D];pc=a.pc()   # the coral plates before and behind keep their shape
    v=np.isin(pc,[3,21]);q['P'][v]=q['P0'][v];y=q['P0'][v][:,1];d=(1-.52)*np.maximum(.93-y,0);q['P'][v,1]=y+d-.015;q['P'][v,2]-=.15*d-.002;q['done'][v]=True   # the ruffle with its gold drops, shorter under the plate
    v=np.flatnonzero((pc==19)&(np.abs(q['P0'][:,0])<.05)&(q['P0'][:,2]<-.14)&(q['P0'][:,1]<.83));q['P'][v,1]=.83-(.83-q['P0'][v,1])*.45;q['done'][v]=True   # the tail of the bow ends above the saddle
    bl=g.fabric(1120,1700,1230,1900,size=110);braid=g.cut(355,240,1135,335);drop=g.cut(122,28,1235,205);gold=g.fabric(1810,1100,1970,1160,size=40);cor=g.fabric(1870,390,1980,450,size=40)
    p=a.pants('tight',bl,hem=.355,decos=[a.frieze(drop,.605,.492,n=1,r=.074,k=1),a.frieze(braid,.660,.603,n=1,r=.074),a.ring(.372,5,cor),a.seam(270,ink=(30,60,130))],most=.012)
