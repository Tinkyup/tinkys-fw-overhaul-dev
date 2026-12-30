"""CD_054y: the rose skirt with its sky-blue and violet border, the gilt loops and the fringe made anew, open in front over her own rose shorts and close over the thighs (owner, 2026-12-30: the thigh went through the long pennants); sash, belt and stockings as on foot"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0']
    ro=a.clothof(1,.98,1.10,size=60,k=50);sky=g.fabric(0,0,1,1,size=1) if 0 else ro.dyed((38,170,205));vi=a.clothof(0,1.0,1.10,size=30,k=26);ye=ro.dyed((236,214,118));go=a.clothof(1,.70,.735,size=24,k=20);print(ro.col,vi.col,go.col)
    a.drop([4,5,12,13,30,31]);v=np.flatnonzero((a.pc()==1)&((P[:,1]<.93)|(P[:,1]<1.045)&(P[:,2]<.02)));q['drop'][v]=9;q['done'][v]=True
    H,f_,b_,w_=a.short(.70,.10,.12,.07);lo=H;ink=(70,24,48)
    def draw(c):
        t=np.linspace(-9,190,160);w=np.abs(np.sin(np.radians((t-24)*180/31.2)));wave=lambda y,d:y+d*w
        m=c.poly(np.r_[np.c_[t,wave(lo+.062,.070)],np.c_[t,np.full(160,lo-.03)][::-1]]);c.put(m,sky,up=.6);c.ink(m,1.2,ink)
        m=c.poly(np.r_[np.c_[t,wave(lo+.022,.062)],np.c_[t,np.full(160,lo-.03)][::-1]]);c.put(m,vi,up=.4);c.ink(m,1.1,ink)
        l=c.line(np.c_[t,wave(lo+.022,.062)],3.4);c.put(l,ye,up=.7);c.ink(l,.8,dark(ye))
        for i in range(6):
            x=24+31.2*(i+.5);y=lo+.098;r=[(x+3.2*np.sin(u),y+.016+.016*np.cos(u)) for u in np.linspace(0,2*np.pi,20)];l=np.maximum(c.line(r,3.),c.line([(x-3.4,y-.016),(x,y+.002),(x+3.4,y-.016)],3.));c.put(l,ye,up=.7);c.ink(l,.8,dark(ye))
        m=c.poly([(-9,lo+.024),(190,lo+.024),(190,lo-.03),(-9,lo-.03)]);c.put(m,go,up=1.2,ao=.5,aomm=4);c.ink(m,1.3,dark(go))
        for i in range(60):s=-8+i*3.3;c.groove(c.line([(s,lo+.021),(s+.6*(i%2),lo-.01)],1.2),.8,dark(go))
        for i in range(12):s=30+i*13.4;c.groove(c.line([(s,1.03),(s+1.4,lo+.14)],1.2),.6,ink)
    a.skirt(ro,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,span=(26.,180.),ppm=560,decos=[draw])
    g.untangle=True   # the violet hem of the bodice came through the rose skirt behind
