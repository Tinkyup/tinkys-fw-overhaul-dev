"""CD_309b: white breeches with grey patches cut to the point of her robe's flounce and its double seam, grey ribbed chevrons at the knee, over her own wound stockings; robe and panels end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0,1]});a.coat(1,.80,slim=.4,top=1.0,snug=1.0,cone=.16);a.coat(0,.80,slim=.5,top=.98,cut=False);a.above([1],over=[0],top=.965)
    
    wh=g.fabric(760,270,980,440,size=110);gr=g.fabric(40,1570,680,1605,size=50);ink=(110,110,134)
    def seams(c):
        for y0,m in((.665,1.4),(.648,1.4)):c.groove(c.line([(x,y0+(.035 if (x//45)%4 in(1,3) else 0)*1.) for x in range(-135,316,45)],m),.8,ink)
        for k in range(5):
            y=.60-.017*k;z=[(-125+i*45-10,y+(.022 if i%2 else 0)) for i in range(11)];l=c.line([(-90+90*i/1.,y+(.03 if i%2 else 0)) for i in range(-1,6)],9);c.put(l,gr.dyed(k=1.05-.04*k),up=.8,ao=.3,aomm=2);c.ink(l,1.,dark(gr))
    p=a.pants('tight',wh,hem=.42,decos=[seams,a.seam(270,ink=ink)],most=.012,under=[7,8]);g.inside(p,D,[1],gap=.010,wide=2,deep=.06)
