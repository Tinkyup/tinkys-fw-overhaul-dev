"""CD_008: a smaller fan of tail feathers that clears the horse; yellow riding shorts with an orange edge under her little skirt; orange boots (she is barefoot) with the yellow and violet lozenges of her armlets and a yellow cuff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;pass
    org=g.fabric(935,1376,1280,1392,size=30).dyed((214,134,88));yel=g.fabric(1500,700,1548,860,size=50).dyed((234,216,88));vio=g.fabric(905,1880,1010,1960,size=50).dyed((110,96,240))
    a.shorts(yel,top=1.045,tuck=1.3,decos=[a.ring(.786,4,org),a.seam(90),a.seam(270)]);a.charm([48,65],move=(.014,0,-.004));a.charm([49,66],move=(-.014,0,-.004))
    lz=[a.field([(t*45-11,y),(t*45,y+.028),(t*45+11,y),(t*45,y-.028)],f) for y,f in((.395,yel),(.335,vio)) for t in range(-2,7)]
    a.boots(org,.46,[*lz,a.ring(.300,3,yel)],foot='Flow',cuff=(yel,.030,[a.ring(.455,2,org),a.ring(.435,2,org)]))
    # the fan of feathers is whole as in the game's own outfit; it is one stiff thing on the hip, spread level behind her above every cantle
    P=g.e.sh[D]['P0'];pc=a.pc();fan=[i for i in range(pc.max()+1) if (pc==i).any() and i not in(5,21,22,24,27,46) and P[pc==i,2].mean()<-.085 and P[pc==i,1].max()<1.08 and P[pc==i,1].min()>.42 and np.abs(P[pc==i,0]).max()<.62]
    a.rigid(fan,turn=30,size=.85,pivot=(0,.985,-.10),move=(0,.050,-.012))
    for n in g.e.sh:
        if 'hadow' not in n and 'Body' not in n and n!=D:x=g.e.sh[n];k=a.pc(n);f=[i for i in range(k.max()+1) if (k==i).any() and x['P0'][k==i,1].min()>.45 and x['P0'][k==i,1].max()<1.04 and x['P0'][k==i,2].mean()<-.10];f and a.rigid(f,n,turn=30,size=.85,pivot=(0,.985,-.10),move=(0,.050,-.012))
