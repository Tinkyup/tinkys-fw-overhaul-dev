"""CD_093: the sage skirt short, open over her left thigh as before, with its zigzag border and the salmon edge; belt, tabs and the white sash as they were"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.035)));a.trim([9],.86,front=False);q=g.e.sh[D];X=q['P'];v=np.flatnonzero(pc==2);k=1-.13*np.clip((X[v,1]-.84)/.10,0,1);X[v,0]*=k;X[v,2]*=k;q['done'][v]=True   # her shorts came through the skirt under the belt
    sg=g.fabric(180,600,330,860,size=70).dyed((122,148,110));sal=g.fabric(1220,560,1290,800,size=40).dyed((214,164,130));bd=g.cut(44,926,548,1000);H=.735
    dec=[a.frieze(bd,H+.052,H+.012,r=.21),a.ring(H+.054,4,sal),a.ring(H+.006,5,sal)]
    e=lambda x:lambda c:(lambda m:(c.put(m,sal,up=.8),c.ink(m,1.,(110,70,50))))(c.line([(x,H-.03),(x,1.2)],7))
    k=dict(top=1.075,on=[],over=[10,38,39,40,44,59,60,62],lift=.010,front=.05,back=.125,flare=.09,ppm=1100)
    a.skirt(sg,H,side=(-1,),decos=dec,**k);a.skirt(sg,H,side=(1,),span=(0,46),name='skirt front',decos=dec+[e(45)],**k);a.skirt(sg,H,side=(1,),span=(66,180),name='skirt back',decos=dec+[e(67)],**k)
    a.drop([40])   # the red tab under the sash behind came through it
    a.drop([37,58]);a.rigid([39,44],move=(0,.012,-.010))   # the braided straps ended in the middle of the new skirt; the two red tabs hang from the belt
