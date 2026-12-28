"""CD_008: a smaller fan of tail feathers that clears the horse; yellow riding shorts with an orange edge under her little skirt; orange boots (she is barefoot) with the yellow and violet lozenges of her armlets and a yellow cuff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([13])   # the last link of the tail lay on the horse's back
    org=g.fabric(935,1376,1280,1392,size=30).dyed((214,134,88));yel=g.fabric(1500,700,1548,860,size=50).dyed((234,216,88));vio=g.fabric(905,1880,1010,1960,size=50).dyed((110,96,240))
    a.shorts(yel,decos=[a.ring(.786,4,org),a.seam(90),a.seam(270)])
    lz=[a.field([(t*45-11,y),(t*45,y+.028),(t*45+11,y),(t*45,y-.028)],f) for y,f in((.395,yel),(.335,vio)) for t in range(-2,7)]
    a.boots(org,.46,[*lz,a.ring(.300,3,yel)],foot='Flow',cuff=(yel,.030,[a.ring(.455,2,org),a.ring(.435,2,org)]))
    # the tail plate lies close to her back and has only its outer fingers: the middle ones went through every cantle
    a.drop([1,3,35,37,51,52,53,75,76,77,80,86,91]);q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[2,4,25,50,54,74,78,79,92,102])&(q['P'][:,2]<-.13));P=q['P'];P[v,2]=-.13+(P[v,2]+.13)*.45;P[v,1]+=.03;q['done'][v]=True;g._bg=None
    for n in g.e.sh:
        if 'hadow' not in n and 'Body' not in n:x=g.e.sh[n];pc=a.pc(n);a.drop([i for i in range(pc.max()+1) if (pc==i).any() and x['P'][pc==i,1].min()>.45 and x['P'][pc==i,1].max()<.86 and x['P'][pc==i,2].mean()<-.21],n)   # what hung on the tail
    a.bits(lambda P:P[:,1].max()<.915 and P[:,1].min()<.86 and P[:,2].mean()<-.15 and np.ptp(P[:,1])>.06)   # the lowest feathers went into the horse's cover
