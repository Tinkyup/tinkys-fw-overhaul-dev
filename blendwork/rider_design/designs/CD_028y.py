"""CD_028y: short pale coat panels with the mint lozenge hem over his own armoured black legs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,5]});a.drop([4,5]);a.legs([1,17,18,33,34])
    pale=g.fabric(120,1650,330,1850,size=120);mint=g.fabric(30,1990,60,2030,size=24).dyed((158,196,180));hem=g.cut(4,1908,428,2042);grey=g.fabric(1100,560,1180,640,size=60)
    m=lambda c:c.stamp(hem,[(-.12,.850),(.12,.850),(.12,.752),(-.12,.752)])
    S=[a.hip('coat','square',128,pale,.060,1.08,.755,w1=.078,lift=.006,belt=1.075,lines=[(0,2.4,grey)],more=m),a.hip('coat','square',72,pale,.072,1.08,.755,w1=.092,lift=.014,belt=1.075,lines=[(0,2.4,grey)],more=m)]
    a.asis([19],out=.006,parts=S,gap=.004)   # the coat goes in under the plates behind
    a.onleg([18],.006,skin=False)

    a.drop([62,63,98,100,101,104,136,137,138,139])   # the thin strap in the hollow of the knee broke up when the knee bends
