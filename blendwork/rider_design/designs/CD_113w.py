"""CD_113w: the same riding gown as in CD_113, of her own cloth (the long one gathered up stood off the hips in rags): cream, straight from under the gold belt, open in front over the red one between two falls of ruffles, the swag round the hips and the flounce at the hem; the gold band before, short; red riding shorts, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc()
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24);cream=g.fabric(150,560,600,820,size=90)
    a.shorts(red,least=.007,most=.013,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero((np.isin(pc,[0,1]))&(P[:,1]<1.115)&(np.hypot(P[:,0],P[:,2])<.17+(1.115-P[:,1])*.45));q['drop'][v]=9;q['done'][v]=True;v=np.flatnonzero((pc==1)|(pc==0)&(P[:,1]<.78));q['drop'][v]=9;q['done'][v]=True;a.drop([2])   # her gown as it is down to the belt, from there the new one; the two long ribbons lay on the horse's back
    H,f_,b_,w_=a.short(.70,.06,.12,.20);ink=dark(cream,.62);lo=H
    ed=lambda y:5+22*np.clip((1.10-y)/(1.10-lo),0,1)   # where the cream opens over the red, in degrees
    def draw(c):
        ys=np.linspace(1.10,lo-.02,40);m=c.poly(np.r_[np.c_[np.full(40,-9.),ys],np.c_[ed(ys),ys][::-1]]);c.put(m,red,ao=0)
        b=c.line([(-9,lo+.012),(60,lo+.012)],9)*m;c.put(b,gold,up=.8);c.ink(b,1.,dark(gold))
        n=6;y=np.linspace(1.08,lo+.05,n+1)   # the ruffles: one fold falling over the next
        for i in range(n):
            y0,y1=y[i],y[i+1];e0,e1=ed(y0),ed(y1);r=c.poly([(e0-1,y0+.012),(e0+9,y0+.006),(e1+13,y1-.004),(e1+7,y1-.022),(e1-3,y1-.004),(e0-2,y0-.012)]);c.put(r,cream,up=1.6,ao=.5,aomm=5);c.ink(r,1.3,ink);c.groove(c.line([(e0+3,y0),(e1+6,y1-.012)],1.2),.6,ink)
        t=np.linspace(20,185,40);e_=.86+.10*np.clip((t-20)/80,0,1)**.8;m=c.poly(np.r_[np.c_[t,np.full(40,1.20)],np.c_[t,e_][::-1]]);c.put(m,cream,up=1.4,ao=.45,aomm=7);c.ink(m,1.3,ink)   # drawn up to the hip, as on foot
        for x_,y0,y1 in ((40,1.12,.925),(58,1.13,.955),(78,1.12,.975),(102,1.13,.985),(128,1.12,.985),(152,1.13,.985)):c.groove(c.line([(x_,y0),(x_-1,y1)],1.5),.8,ink)
        for x_ in (44,63,84,108,133,158):c.groove(c.line([(x_,.86+.10*min((x_-20)/80,1)**.8-.012),(x_+1,lo+.060)],1.5),.8,ink)
        t=np.linspace(28,190,30);m=c.poly(np.r_[np.c_[t,np.full(30,lo+.050)],np.c_[t,np.full(30,lo-.02)][::-1]]);c.put(m,cream,up=1.6,ao=.45,aomm=6);c.ink(m,1.4,ink)
        for i in range(19):x_=34+i*8.4;c.groove(c.line([(x_,lo+.046),(x_+(1.6 if i%2 else -1.2),lo+(.004 if i%2 else .016))],1.3),.9,ink)
    a.skirt(cream,H,f_,b_,on=[],top=1.165,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=1.05,k=.30,tilt=.36,out=.012,narrow=0)]   # the gold band
