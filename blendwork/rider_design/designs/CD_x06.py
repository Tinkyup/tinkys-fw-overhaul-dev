"""CD_x06: without the white robe behind (owner, 2026-12-30: "lose the robe"): the pleated plum skirt with its tabard, short, under his white hip plates, the wings behind above the saddle's edge; plum riding shorts, the thigh free above his own armoured boots as in the outfit itself"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];Ad=g.e.named('Add')[0];v=np.arange(len(g.e.sh[Ad]['P0']));g.e.weigh(Ad,v,{'Jnt_C_Hip':np.ones(len(v))});g.e.sh[Ad]['done'][v]=True
    pu=g.fabric(745,1180,1010,1260,size=60);gold=g.fabric(820,690,980,715,size=20)
    a.pants('tight',pu,hem=.775,bare=(.80,1.06),decos=[a.ring(.789,5,gold),a.seam(92),a.seam(270)])
    a.drop([0],sh=K)
    a.shift([0,1],dy=.125,sh=Ad)   # the wings behind sit above the back edge of the saddle
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.045));q['drop'][v]=9;q['done'][v]=True   # the waistband stays; below it the same skirt, drawn anew: kept whole it was crushed on the lap
    H,f_,b_,w_=a.short(.71,.09,.12,.06);lo=H;dk=pu.dyed(k=.55);cr=g.fabric(130,255,300,345,size=80).dyed((236,228,200));ink=(26,10,32)
    def draw(c):
        m=c.poly([(-9,1.12),(190,1.12),(190,lo-.02),(-9,lo-.02)]);c.put(m,dk)
        for i in range(12):   # the pleats with their gilt tips
            x=-4+i*16.;r=c.poly([(x-7,1.12),(x+7,1.12),(x+7,lo+.008),(x,lo-.004),(x-7,lo+.008)]);c.put(r,dk.dyed(k=1.12),up=1.8,ao=.6,aomm=4);c.ink(r,1.3,ink);t=c.line([(x-6,lo+.014),(x,lo+.003),(x+6,lo+.014)],3.6);c.put(t,gold,up=.8);c.groove(c.line([(x,1.0),(x,lo+.03)],1.),.5,ink)
        n=40;t=np.linspace(-9,190,n);y=lo+.075-.030*np.cos(np.radians(np.clip(t,0,90)*2));m=c.poly(np.r_[np.c_[t,np.full(n,1.12)],np.c_[t,y][::-1]]);c.put(m,pu,up=2.2,ao=.6,aomm=7);c.ink(m,1.5,ink)   # the apron over them
        c.put(c.line(np.c_[t,y+.008],3.4),gold,up=.8)
        m=c.poly(np.r_[np.c_[t,np.full(n,1.12)],np.c_[t,y+.055+.012*np.cos(np.radians(t*4))][::-1]]);c.put(m,dk.dyed(k=1.2),up=1.6,ao=.5,aomm=5);c.ink(m,1.4,ink)   # the dark yoke at the hips
        for x in(38,66,94,122,150):c.groove(c.line([(x,lo+.13),(x+5,lo+.10),(x,lo+.075)],1.3),.6,ink)
        yv=lo+.095;m=c.poly([(-9,yv+.030),(9,yv+.030),(3.4,yv+.004),(0,yv-.022),(-3.4,yv+.004)]);m=np.maximum(c.line([(8.5,yv+.024),(0,yv-.018),(-8.5,yv+.024)],5),c.line([(4,yv+.024),(0,yv+.002),(-4,yv+.024)],2.4));c.put(m,cr,up=1.,ao=.4,aomm=3);c.ink(m,1.,dark(gold))
    a.skirt(pu,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([3,4,26,29,33,34,39,40,55,71],out=.006)]   # the buckle as the game made it
