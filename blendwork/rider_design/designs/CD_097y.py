"""CD_097y: her own wine-red skirt with the green pleats before, the strips at the hip and the bone tassels, laid over the seated legs, the waist as on foot; burgundy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bu=g.fabric(1000,20,1480,85,size=90);org=g.fabric(1560,70,1880,120,size=50);gold=g.fabric(1420,700,1980,800,size=60);belt=g.cut(880,1108,1500,1190,key=(188,188,188),tol=40,soft=10)
    a.shorts(bu,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    C=g.e.named('Acc')[0];a.drop([0,1,3,41,42,43,44],sh=C);H,f_,b_,w_=a.short(.67,.04,.12,.12);lo=H;dk_=bu.dyed((62,24,38))   # cut short, her pleated skirt hung crushed under the sash (critics, 2026-12-30): made new, the dark pleated apron with its orange chevrons before, the red skirt behind
    def draw(c):
        m=c.poly([(-40,1.12),(40,1.12),(36,lo-.03),(-36,lo-.03)]);c.put(m,dk_,up=.8,ao=.6,aomm=5)
        for y,mm in((lo+.075,13),(lo+.035,9)):
            k=c.line([(-37,y+.050),(-24,y+.020),(-12,y+.042),(0,y),(12,y+.042),(24,y+.020),(37,y+.050)],mm);c.put(k,org,up=.4);c.ink(k,1.,dark(org))
        for t in range(-32,33,8):c.groove(c.line([(t,1.04),(t*1.02,lo)],1.8),.9,dark(dk_,.5))
        k=c.line([(38,lo+.012),(196,lo+.012)],4);c.put(k,dk_,up=.5)
        for t in(58,80,104,128,152):c.groove(c.line([(t,1.02),(t+1.5,lo+.02)],1.6),.6,dark(bu,.55))
    a.skirt(bu,H,f_,b_,on=[],top=1.06,flare=w_,lift=.004,ppm=560,decos=[draw]);g.untangle=True
    P=g.e.sh[C]['P0'];pc=a.pc(C);bead=[i for i in range(7,pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<1.08 and P[pc==i,1].min()>.55]
    a.follow([],0,sh=C);g.last=[*getattr(g,'last',[]),lambda:a.asis([5,*bead],sh=C,out=.008)]   # the turquoise sash and its bone chains in the game's own shape: laid on the skirt place by place the sash came out in shreds under the belt
