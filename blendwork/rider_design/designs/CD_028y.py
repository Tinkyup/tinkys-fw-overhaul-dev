"""CD_028y: short pale coat panels with the mint lozenge hem over his own armoured black legs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,5]});a.drop([4,5]);a.legs([1,17,18,33,34])
    pale=g.fabric(120,1650,330,1850,size=120);mint=g.fabric(30,1990,60,2030,size=24).dyed((158,196,180));hem=g.cut(4,1908,428,2042);grey=g.fabric(1100,560,1180,640,size=60)
    a.skirt(pale,.755,front=0.,back=.10,top=1.085,on=[("Dress",1)],over=[20],lift=.008,span=(26.,180.),flare=.13,pleats=10,depth=.003,decos=[a.pleats(10,1.05,.86,(168,160,158)),a.frieze(hem,.850,.752,r=.20),lambda c:c.groove(c.line([(28.5,1.1),(28.5,.76)],2.),.8,(96,96,100))])   # one coat open in front, before: four stiff panels with a gap at the hip
    a.onleg([18],.006,skin=False)
    a.rigid([0,1],sh=next(k for k in g.e.sh if '_PartsA_' in k and 'hadow' not in k))   # the dagger is stiff

    a.drop([62,63,98,100,101,104,136,137,138,139])   # the thin strap in the hollow of the knee broke up when the knee bends
