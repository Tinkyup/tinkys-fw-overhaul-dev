"""CD_008: a smaller fan of tail feathers that clears the horse; yellow riding shorts with an orange edge under her little skirt; orange boots (she is barefoot) with the yellow and violet lozenges of her armlets and a yellow cuff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([13])   # the last link of the tail lay on the horse's back
    org=g.fabric(935,1376,1280,1392,size=30).dyed((214,134,88));yel=g.fabric(1500,700,1548,860,size=50).dyed((234,216,88));vio=g.fabric(905,1880,1010,1960,size=50).dyed((110,96,240))
    a.shorts(yel,decos=[a.ring(.786,4,org),a.seam(90),a.seam(270)])
    lz=[a.field([(t*45-11,y),(t*45,y+.028),(t*45+11,y),(t*45,y-.028)],f) for y,f in((.395,yel),(.335,vio)) for t in range(-2,7)]
    a.boots(org,.46,[*lz,a.ring(.300,3,yel)],foot='Flow',cuff=(yel,.030,[a.ring(.455,2,org),a.ring(.435,2,org)]))
