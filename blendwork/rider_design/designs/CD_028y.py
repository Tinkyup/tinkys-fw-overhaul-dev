"""CD_028y: short pale coat panels with the mint lozenge hem over his own armoured black legs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,5]});a.drop([4,5]);a.legs([1,17,18,33,34])
    pale=g.fabric(120,1650,330,1850,size=120);mint=g.fabric(30,1990,60,2030,size=24).dyed((158,196,180));hem=g.cut(4,1908,428,2042);grey=g.fabric(1100,560,1180,640,size=60)
    m=lambda c:c.stamp(hem,[(-.12,.850),(.12,.850),(.12,.752),(-.12,.752)])
    a.hip('coat','square',128,pale,.060,1.08,.755,w1=.078,lift=.006,belt=1.075,lines=[(0,2.4,grey)],more=m);a.hip('coat','square',72,pale,.072,1.08,.755,w1=.092,lift=.014,belt=1.075,lines=[(0,2.4,grey)],more=m)
    a.onleg([18],.006)
    P0=g.e.sh[D]['P0'];p=a.pc();0 and print('KNEE',[(i,P0[p==i].min(0).round(2).tolist(),P0[p==i].max(0).round(2).tolist()) for i in range(p.max()+1) if (p==i).any() and .45<P0[p==i,1].mean()<.72])
    a.drop([62,63,98,100,101,104,136,137,138,139])   # the thin strap in the hollow of the knee broke up when the knee bends
