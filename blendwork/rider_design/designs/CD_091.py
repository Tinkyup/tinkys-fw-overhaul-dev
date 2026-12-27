"""CD_091: olive breeches with the green zigzag and lozenges of her overskirt on a cream border, laced at the side like her bodice, in her own boots; the overskirt ends over the thighs with its border"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Skirt')[0];a.ready({K:[0,1],D:[0]});v=np.flatnonzero((a.pc()==0)&(g.e.sh[D]['P'][:,1]<1.02));a.stiff(v);Q=g.e.sh[D]['P'];Q[v]*=1+np.c_[np.ones(len(v)),0*v,np.ones(len(v))]*(.005*np.clip((.97-Q[v,1])/.04,0,1)/np.hypot(Q[v,0],Q[v,2]))[:,None];a.gone(0,[(26,1885,1540,2047),(1550,1690,1910,2047)],K);P=g.e.sh[K]['P0'];g.e.cover(K,np.flatnonzero((a.pc(K)==0)&(P[:,2]<.03)));a.coat(1,.80,slim=.38,sh=K,top=.97);a.coat(0,.81,slim=.38,sh=K,top=.97)
    tan=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));cr=g.fabric(400,860,640,1040,size=90);grn=g.fabric(1480,560,1520,640,size=30);tau=g.fabric(1820,960,1960,1100,size=60)
    lo=lambda y,ph:(lambda c:[(c.put(m,grn,up=.4),) for i in range(-1,11) for m in[c.poly([(-90+ph+36*i,y+.009),(-90+ph+36*i+4.5,y),(-90+ph+36*i,y-.009),(-90+ph+36*i-4.5,y)])]])
    p=a.pants('tight',tan,hem=.24,decos=[a.field([(-125,.665),(305,.665),(305,.565),(-125,.565)],cr),a.zig(10,.635,.595,6,grn),lo(.648,18),lo(.582,0),a.ring(.667,2.4,grn),a.ring(.563,2.4,grn),a.lace(92,.50,.30,13,cr,tau,tan.dyed(k=.55),n=5,mm=4),a.seam(270,ink=(60,62,34))],most=.012,under=[6,7])
    g.inside(p,D,[0],gap=.006,wide=3)
