"""CD_050: blue breeches with the coral zigzag braid and the gold-dropped scallops of her skirt; the skirt ends over the thighs under its gold crossbow frame"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;o=[14,57,58,59,63,64,65];a.ready({D:[1,3,21]+o});a.drop(o);a.coat(1,.80,slim=.42)
    q=g.e.sh[D];pc=a.pc();u=q['uv'];v=(u[:,0]>.49)&(u[:,0]<.79)&(u[:,1]>.49)&(u[:,1]<.79)&(pc==1);q['P'][v]=q['P0'][v]+[0,0,.004]   # the coral plates before and behind keep their shape
    v=np.isin(pc,[3,21]);q['P'][v]=q['P0'][v];q['P'][v,1]=.90-(.93-q['P0'][v][:,1])*.52;q['P'][v,2]+=.004;q['done'][v]=True   # the ruffle with its gold drops, shorter under the plate
    bl=g.fabric(1120,1700,1230,1900,size=110);braid=g.cut(355,240,1135,335);drop=g.cut(122,28,1235,205);gold=g.fabric(1810,1100,1970,1160,size=40);cor=g.fabric(1870,390,1980,450,size=40)
    p=a.pants('tight',bl,hem=.355,decos=[a.frieze(drop,.605,.492,n=1,r=.074,k=1),a.frieze(braid,.660,.603,n=1,r=.074),a.ring(.372,5,cor),a.seam(270,ink=(30,60,130))],most=.012)
