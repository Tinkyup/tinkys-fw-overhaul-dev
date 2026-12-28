"""CD_010: her gown short: the white skirt with its lozenge border, over it the blue one with the orange flowers and the pink tier with the gold tracery, open in front as before; blue riding shorts with a gold edge; white boots with gold cuffs (she is barefoot)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;g.slimwaist=.74
    blue=g.fabric(700,1440,900,1560,size=90).dyed((94,112,200));pink=g.fabric(760,1980,900,2030,size=40).dyed((214,132,170));gold=g.fabric(1360,60,1420,180,size=50);white=g.fabric(300,650,420,760,size=60).dyed((238,238,244))
    a.clear(.80);a.drop([0,2]);a.shorts(blue,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.boots(white,.46,[a.band(.014,.010,.45,.16,blue,(2.6,gold))],foot='Flow',cuff=(gold,.032,[a.ring(.455,2,blue),a.ring(.435,2,blue)]))
    loz=g.cut(66,404,714,456,key=(160,162,182),tol=34,soft=20);tr=g.cut(722,1796,940,1976);ora=g.fabric(820,1100,860,1150,size=24).dyed((232,184,144));H=.74
    a.skirt(white,H,top=1.09,on=[],over=[3],front=.045,back=.125,flare=.11,pleats=24,depth=.003,decos=[a.pleats(24,1.12,H+.05,(176,178,200)),a.frieze(loz,H+.044,H+.014,r=.21)])
    op=lambda x:.17*np.clip((50-x)/28,0,1);h2=lambda x:.765+op(x)+.11*np.exp(-((180-x)/48)**2)
    def tier(c):
        m=c.poly([(-10,.868),(195,.868),(195,.70),(-10,.70)]);c.put(m,pink,up=.6);c.ink(m,1.2,(120,70,110))
        for x in(52,84,116,148,180):a.emblem(tr,x,.812,.088,r=.21)(c)
        for y,w,f in((.773,5,blue),(.781,2,gold)):r=c.line([(-10,y),(195,y)],w);c.put(r,f)
        for i,x in enumerate(np.arange(36,190,16.)):a.flower(x,.868+(.007 if i%2 else -.005),.027,ora,(130,84,60),turn=i*40)(c)
    a.skirt(blue,h2,top=1.125,on=[],over=[3],ppm=1050,name='skirt over',span=(20.,180.),flare=.15,lift=.012,decos=[tier])
    a.waist([p for p in g.parts if p.name.startswith('skirt')])
    P=g.e.sh[D]['P0'];pc=a.pc();a.drop([i for i in range(60,pc.max()+1) if (pc==i).any() and np.ptp(P[pc==i],axis=0).max()<.024 and P[pc==i,2].mean()>.143 and P[pc==i,1].max()<1.0]);a.charm([25],move=(0,0,.014))   # the thin second chain had lost its end with the long skirt
    a.drop([71,77,85,122,124,150,211])   # single beads far from their chain, the needle under the star behind
