"""CD_028y: short pale coat panels with the mint lozenge hem over his own armoured black legs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[4,5,1]});a.legs([1,17,18,33,34])
    pale=g.fabric(120,1650,330,1850,size=120);mint=g.fabric(30,1990,60,2030,size=24).dyed((158,196,180));hem=g.cut(4,1908,428,2042);grey=g.fabric(1100,560,1180,640,size=60)
    a.mine(pale,([4,5],dict(y0=1.10,relief=.5,low=('half',0.62))),H=.68,front=.09,back=.28)
    a.onleg([18],.006,skin=False)
    a.rigid([0,1],sh=next(k for k in g.e.sh if '_PartsA_' in k and 'hadow' not in k))   # the dagger is stiff

    a.drop([62,63,98,100,101,104,136,137,138,139])   # the thin strap in the hollow of the knee broke up when the knee bends
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([20],y0=1.0,k=.72,tilt=.22,out=.012,narrow=.1),a.asis([21,24,41,150,154],out=.004))]
    g.last=[*getattr(g,'last',[]),lambda:a.lap([19],y0=1.0,k=.74,tilt=.16,out=.040,narrow=0,back=True)]   # the tabs behind over the coat
