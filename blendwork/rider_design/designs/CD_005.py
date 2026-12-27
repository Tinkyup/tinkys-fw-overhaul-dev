"""CD_005: wide black trousers gathered under the knee, with the gold lines and the row of eyes of his skirt's hem, violet hip panels with his sash's chain of eyes and gold fringe, black boots tied with gold cord"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.90,also=[3]);D=g.shape;tb,tf=a.find(.05,.40,-1),a.find(.05,.40,1);a.ready({D:[2,3]+tb+tf});a.drop([2,7,8])
    black=g.fabric(200,1200,700,1500,size=150);gold=g.fabric(100,1790,900,1812,size=20);violet=g.fabric(1260,1290,1420,1330,size=36).dyed((62,56,140));eyes=g.cut(150,1600,850,1812);chain=g.cut(1290,1400,1410,1575,key=(56,52,124),tol=50,soft=24)
    p=a.pants('gather',black,hem=.50,decos=[a.frieze(eyes,.74,.63,n=1,r=.105),a.pleats(26,.60,.52,(14,14,16))])
    a.sash([3],.80,True,tf);a.sash([3],.82,False,tb)
    b,t,c,*_=a.boots(black,.51,[a.wraps((12,12,14),9,.42,.18)],foot='corded',trims=[((222,196,70),80,gold)],cuff=(black,.05,[a.ring(.508,5,gold),a.ring(.492,2.4,gold),a.ring(.468,5,gold)]))
    a.above([60,62,151,157],over=[3],gap=.006)
    a.knee('leaf',gold,w=.034,y0=.62,y1=.50,lines=[(0,3,gold.dyed(k=1.1))],gem=(gold.dyed((66,170,50),mu=(120,40,255,255)),.548,.020))
    a.hip('panel','square',90,violet,.062,1.04,.80,w1=.070,lines=[(5,4.,gold)],stamps=[(chain,.925,.12,gold.mu)],fringe=(gold,.040))
