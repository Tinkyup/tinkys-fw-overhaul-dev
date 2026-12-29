"""CD_095: dark blue trousers with the black and white border of his apron between leather bands, in his own straps and knee guards; his own pleated kilt, black apron and leather one with their borders, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,11,16,17,39,40,41,53,54]},keep=[1, 3, 11, 45, 120, 122, 123, 130, 138, 153, 233, 234, 236, 237, 238, 239, 240, 245, 246, 262, 264, 282, 308, 310, 311, 316, 324, 329]);a.drop([11,55]);
    bl=g.fabric(1640,1500,1720,1700,size=60);lea=g.fabric(880,1830,1000,1990,size=80);bd=g.cut(848,880,1010,968)
    p=a.pants('regular',bl,hem=.38,decos=[a.frieze(bd,.635,.555,n=5,r=.092),a.ring(.645,9,lea),a.ring(.546,9,lea),a.ring(.40,10,lea),a.seam(270)],under=[12,13,43,44,46,47,66,67])
    a.mine(bl,([0],dict(y0=.98,lining=False)),([16,17],dict(y0=.98,wide=.20,low=.66,fold=True,out=.012,lining=False)),([39],dict(y0=.98,wide=.20,low=.66,fold=True,out=.020,lining=False)),([40,41,53,54],dict(y0=.95,wide=.20,low='own',out=.028,lining=False)),H=.62,front=.11,back=.27)
    P=g.e.sh[D]['P0'];v=np.flatnonzero((a.pc()==1)&(P[:,1]<1.075)&(P[:,2]<-.02));X=g.e.sh[D]['P'];k=1-.030*np.clip((1.075-P[v,1])/.03,0,1)/np.hypot(X[v,0],X[v,2]);X[v,0]*=k;X[v,2]*=k   # the leather under the red sash lies well inside it
    a.sash([10,38],.85,front=False)
