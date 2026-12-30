"""CD_113: a riding gown of her own cloth (redone, owner 2026-12-30: "skirt should sit naturally, not puffed out"): cream, close over the thighs, open in front over the crimson one between two falls of ruffles, the swag round the hips and the flounce with its small folds at the hem; the gold band before, short; crimson riding shorts, her own sandals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);q=g.e.sh[K]
    red=g.fabric(800,1500,980,1860,size=110);gold=g.fabric(1360,1500,1385,1560,size=24)
    v=np.flatnonzero((a.pc(K)==0));uv=q['uv'][v]*2048;top=v[q['P0'][v,1]>.98];x,y=np.median(q['uv'][top]*2048,0);cream=g.fabric(int(x)-45,int(y)-45,int(x)+45,int(y)+45,size=110);print('cream',cream.col,x,y)
    a.newleg=True;a.legfrom=0.;a.shorts(red,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    v=np.flatnonzero((np.isin(a.pc(K),[0,1]))&(q['P0'][:,1]<1.045));q['drop'][v]=9;q['done'][v]=True   # her gown as it is down to the waist, from there the new one
    a.drop([1])   # the two long ribbons behind: they lay on the horse's back
    H,f_,b_,w_=a.short(.70,.06,.12,.05);ink=dark(cream,.62);lo=H
    ed=lambda y:5+22*np.clip((1.02-y)/(1.02-lo),0,1)   # where the cream opens over the crimson, in degrees
    def draw(c):
        ys=np.linspace(1.10,lo-.02,40);m=c.poly(np.r_[np.c_[np.full(40,-9.),ys],np.c_[ed(ys),ys][::-1]]);c.put(m,red,ao=0)
        b=c.line([(-9,lo+.012),(60,lo+.012)],9)*m;c.put(b,gold,up=.8);c.ink(b,1.,dark(gold))
        # the ruffles: one fold falling over the next
        n=5;y=np.linspace(1.0,lo+.05,n+1)
        for i in range(n):
            y0,y1=y[i],y[i+1];e0,e1=ed(y0),ed(y1);r=c.poly([(e0-1,y0+.012),(e0+9,y0+.006),(e1+13,y1-.004),(e1+7,y1-.022),(e1-3,y1-.004),(e0-2,y0-.012)]);c.put(r,cream,up=1.6,ao=.5,aomm=5);c.ink(r,1.3,ink);c.groove(c.line([(e0+3,y0),(e1+6,y1-.012)],1.2),.6,ink)
        # the swag round the hips
        for k,(p,r_) in enumerate(((.905,.028),(.940,.022),(.972,.016))):
            t=np.linspace(24,185,50);s_=p-r_*np.sin(np.clip((t-24)/150,0,1)*np.pi)
            if k==0:
                m=c.poly(np.r_[np.c_[t,np.full(50,1.10)],np.c_[t,s_][::-1]]);c.put(m,cream,up=2.2,ao=.5,aomm=9);c.ink(m,1.4,ink)
                for i in range(n):
                    if y[i]<.90:break
            else:c.groove(c.line(np.c_[t[4:-6],s_[4:-6]],1.4),.9,ink)
        # the flounce
        t=np.linspace(28,190,30);m=c.poly(np.r_[np.c_[t,np.full(30,lo+.050)],np.c_[t,np.full(30,lo-.02)][::-1]]);c.put(m,cream,up=1.6,ao=.45,aomm=6);c.ink(m,1.4,ink)
        for i in range(19):x_=34+i*8.4;c.groove(c.line([(x_,lo+.046),(x_+(1.6 if i%2 else -1.2),lo+(.004 if i%2 else .016))],1.3),.9,ink)
    a.skirt(cream,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([2],sh=K,y0=1.05,k=.30,tilt=.36,out=.012,narrow=0)]   # the gold band
