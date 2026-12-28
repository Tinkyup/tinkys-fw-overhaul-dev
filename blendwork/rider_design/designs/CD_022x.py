"""CD_022x: the back apron ends above the saddle, the cape too (capelist.py); wine-red riding shorts with the gold edge of her hip plates, down to her own stockings"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([i for i in a.find(.4,.90,-1) if (pc==i).sum()<200 and P[pc==i,1].mean()<.83 and abs(P[pc==i,0].mean())<.09])   # bone plates of the back apron that hung below its new end
    wine=g.fabric(1590,480,1800,780,size=110);gold=g.fabric(1400,1900,1900,2040,size=40)
    a.shorts(wine,hem=.79,tuck=1.3,decos=[a.ring(1.0,4,gold),a.ring(.80,5,gold),a.seam(90),a.seam(270)])
    K=next(k for k in g.e.sh if '_Keep' in k and 'hadow' not in k);q=g.e.sh[K]['P0'];pk=a.pc(K);a.drop([i for i in range(2,pk.max()+1) if (pk==i).any() and q[pk==i,1].min()<.785 and q[pk==i,2].mean()>.05 and abs(q[pk==i,0].mean())<.09],K);a.drop([119]);a.recut(K,[1],.775,b=.03,name='apron')   # the scale apron ends before the pommel (griffins)
    a.drop([36,37,41,55]);a.onleg([6,7,15],.005)   # the small horns beside the knees were half in the raised thighs: shards
    a.above([8,22,38,39,40,56,57,58,59,60,62,86],gap=.008)   # the back apron lies whole on the shorts
