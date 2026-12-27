"""CD_018y: dark red breeches with the gold double hem of his tunic, the emblem of his shield cloth on a rounded panel over each hip, his white and red strips, plates and greaves over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([20,27,*range(46,61)])
    red=g.fabric(560,740,740,900,size=110).dyed(k=1.25);wine=g.fabric(1550,960,1620,1000,size=40).dyed((86,24,30));gold=g.fabric(910,1380,980,1800,size=60);seal=a.pick(1515,700,2047,1225)
    p=a.pants('baggy',red,hem=.42,decos=[a.stripe(90,20,wine,y1=.60,edge=(3,gold)),a.ring(.595,9,gold),a.ring(.578,3,gold),a.seam(270)],under=[12,13]);g.inside(p,D,[14,15,38,4,19]+list(range(41,46)),gap=.004)
    q=a.hip('seal','round',90,wine,.052,1.04,.775,w1=.088,lift=.032,lines=[(0,3.4,gold)],stamps=[(seal,.890,.205)])
    g.outside(q,D,[9],.80,1.02,gap=.005,blend=.04);g.inside(q,D,[0],gap=.003,wide=0,deep=.03);g.inside(p,q,gap=.003)
    # the red wrap skirt, short and whole, with its two gold lines
    a.drop([1,2,9,61,63,65]);q_=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[41,42,43])&(q_['P0'][:,1]<1.02));q_['P'][v,1]=np.interp(q_['P0'][v,1],[.78,1.02],[.885,1.02]);q_['done'][v]=True;H=.775
    a.shift([41,42,43],dz=.016)
    def two(c):
        for y0,y1 in((H-.01,H+.010),(H+.022,H+.0265)):m=c.poly([(-10,y0),(200,y0),(200,y1),(-10,y1)]);c.put(m,gold,up=.5);c.ink(m,.9,dark(gold))
    a.skirt(red,H,front=.075,back=.13,top=1.08,name='wrap',flare=.10,lift=.006,on=[],over=[0,5,28],pleats=10,depth=.004,decos=[a.pleats(10,1.02,H+.05,(86,14,20)),two])
