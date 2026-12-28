"""CD_094: his purple kilt whole and short, with the torn black hem of the one below it, under belt, chains and dagger, over his own armoured trousers"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});a.legs([12,6,7,30,31,10,11]);a.drop([0]);P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<1.03)))
    pu=g.fabric(960,1060,1300,1200,size=60).dyed((70,48,118));bk=g.fabric(60,400,240,900,size=70);f=lambda x:.008*np.sin(np.radians(x*7))+.006*np.sin(np.radians(x*13+40));top=dict(top=1.10,on=[('Dress',12)],over=[4,5])
    b=lambda H,x:H+.07*np.exp(-(x/32.)**2)+.13*np.exp(-((180-x)/48.)**2)+f(x)
    S=[a.skirt(bk,lambda x:b(.765,x)+.010*np.abs(np.sin(np.radians(x*17))),front=0,back=0,name='skirt under',flare=.10,**top)]
    S+=[a.skirt(pu,lambda x:b(.83,x),front=0,back=0,name='skirt',flare=.12,lift=.012,pleats=14,depth=.004,decos=[a.pleats(14,1.1,.84,(38,24,72))],**top)]
    a.asis([47,48,51,53,57,59,62,63,66,69,75,76,50,52,54,56,58,60,*range(61,79)],out=.004,parts=S,gap=.004)   # the chains run round the hips whole, as the game made them, over the kilt
