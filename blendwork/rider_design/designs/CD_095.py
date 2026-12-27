"""CD_095: dark blue trousers with the black and white border of his apron between leather bands, in his own straps and knee guards; kilt and aprons end over the thighs with their borders"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.84,also=[55,10,38],front=[17,39],HF=.79);D=g.shape;a.ready({D:[0,11,16,17]},keep=[1, 3, 11, 45, 54, 120, 122, 123, 130, 138, 153, 233, 234, 236, 237, 238, 239, 240, 245, 246, 262, 264, 282, 308, 310, 311, 316, 324, 329]);a.drop([11]);a.coat(0,.79,slim=.55);[a.tier(i,None,.80,k=.5,on=[0],hip=True) for i in(16,17)]
    bl=g.fabric(1640,1500,1720,1700,size=60);lea=g.fabric(880,1830,1000,1990,size=80);bd=g.cut(848,880,1010,968)
    p=a.pants('regular',bl,hem=.38,decos=[a.frieze(bd,.635,.555,n=5,r=.092),a.ring(.645,9,lea),a.ring(.546,9,lea),a.ring(.40,10,lea),a.seam(270)],under=[12,13,43,44,46,47,66,67])
    Q=g.e.sh[D]['P'];v=np.flatnonzero(np.isin(a.pc(),[43,46])&(Q[:,2]>.03));Q[v,2]+=.007*np.clip((Q[v,1]-.735)/.03,0,1)*np.clip((Q[v,2]-.03)/.04,0,1)   # the upper edge of the straps lies over the kilt
