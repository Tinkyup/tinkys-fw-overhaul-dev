"""CD_023y: her own black skirt with its slit, only shorter; the violet drape, the bows and all her beads as they were; black riding shorts with a violet edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[1];0 and a.drop([i for i in range(a.pc(K).max()+1) if (a.pc(K)==i).any() and g.e.sh[K]['P0'][a.pc(K)==i,1].mean()<.98 and np.abs(g.e.sh[K]['P0'][a.pc(K)==i,0]).max()<.12 and g.e.sh[K]['P0'][a.pc(K)==i,2].mean()>.08],K)
    black=g.fabric(1400,1180,1700,1420,size=140);vio=g.fabric(1100,120,1200,300,size=80);bd=g.cut(1168,1550,2016,2030);H=.735
    a.shorts(black,decos=[a.ring(.786,4,vio),a.seam(90),a.seam(270)])
    a.drop([39,40,41,42,43,44,45,46,47,48,49]);a.drop(range(14),next(n for n in g.e.sh if 'Mat_CDAcc' in n and 'hadow' not in n))
    a.follow(range(206,216),0)   # the two long strings would hang between the legs
    a.mine(black,([0],dict(sh=K,y0=1.03,low=.68,fold=True,relief=.3)),([0],dict(y0=1.03,low=.68,fold=True,out=.016,relief=.5,lining=False)))
