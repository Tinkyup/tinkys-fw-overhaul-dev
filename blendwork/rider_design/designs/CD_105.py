"""CD_105: her own violet gown with its slit and ruffle, its gold border and the black frill, only shorter, fitted at the hip as on foot; the coin belt lies on it; plum riding shorts with a coral edge, her own shoes and gold anklets"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    vi=g.fabric(80,420,560,700,size=110);pl=g.fabric(1600,1400,1950,1900,size=110);cor=g.fabric(1130,800,1300,860,size=40)
    a.shorts(pl,decos=[a.ring(.786,4,cor),a.seam(90),a.seam(270)]);a.drop([16])
    a.mine(vi,([0],dict(y0=1.0,low=.60,fold=True,out=.008,lining=False)),H=.63,front=.06,back=.20,flare=.20)
    a.follow([i for i in range(36,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.05],0,size=1.)
    a.rigid([0,1],g.e.named('Keep')[0],turn=-24,size=.80,move=(0,0,.006),bone={'Jnt_C_Hip':.6,'Jnt_C_Spine1':.4})   # the two ends of the bow fall stiffly over the lap: bent by the thighs they broke into shards
    a.drop(range(2,10),g.e.named('Keep')[0])   # the beads that ended the cords of the bow hung alone
