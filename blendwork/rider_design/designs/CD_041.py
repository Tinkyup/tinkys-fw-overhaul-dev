"""CD_041: her two skirts short and whole: the black one with the pale blue petals, over it the charcoal one with its black lace border and the blue drops; lacing, ribbons and the bow behind are her own; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([0,7,15,16,19,20,21,22,23,24,25,26,35,37,*range(51,61),62,63])
    bk=g.fabric(540,480,800,860,size=120);ch=g.fabric(560,1100,900,1350,size=110);lace=bk.dyed((24,22,24));rose=g.fabric(1970,850,2030,1020,size=20).dyed((98,72,78));blue=g.fabric(740,980,810,1080,size=40).dyed((124,150,200));H=.725
    def petals(c):
        for x in range(0,190,24):
            t=np.linspace(0,1,16);w=5.6*np.sin(np.pi*np.clip(t*.86+.14,0,1))**.8;y=H+.020+.115*t;m=c.poly(np.r_[np.c_[x+12-w,y],np.c_[x+12+w,y][::-1]]);c.put(m,blue,up=.7);c.ink(m,1.2,(40,50,84))
    k=dict(front=.05,back=.125)
    a.skirt(bk,H,top=1.03,flare=.21,lift=.003,on=[],pleats=24,depth=.005,decos=[a.pleats(24,.95,H+.01,(8,8,10)),petals],**k)
    up=lambda x:H+.075+.022*np.abs(np.sin(np.radians(np.asarray(x)*3.)))+.045*np.exp(-(np.asarray(x)/32.)**2)+.12*np.exp(-((180-np.asarray(x))/48.)**2)
    def border(c):
        x=np.arange(-2,183,1.);y=up(np.abs(x));m=c.poly(np.r_[np.c_[x,y+.040+.008*np.cos(np.radians(x*18))],np.c_[x,y-.03][::-1]]);c.put(m,lace,up=.9);c.ink(m,1.1,(6,6,8))
        for i,z in enumerate(np.arange(2,182,4.5)):
            for d,r in((.013,.0042),(.026,.0036)):t=np.linspace(0,2*np.pi,9);u=z+(2.2 if d>.02 else 0);c.put(c.poly(np.c_[u+1.35*np.sin(t),up(u)+d+r*np.cos(t)]),rose,up=-.5)
        for z in range(30,184,30):
            t=np.linspace(0,2*np.pi,20);b=up(z)+.066;m=c.poly(np.c_[z+2.7*np.sin(t),b+.021*np.cos(t)]);c.put(m,lace,up=.8);m=c.poly(np.c_[z+1.3*np.sin(t),b+.013*np.cos(t)]);c.put(m,blue,up=.6)
        for z in(20,62,98,142):   # the ruffles that run down it
            s_=np.linspace(0,1,40);q=np.c_[z+2.4*np.sin(s_*34),1.06-(1.06-up(z)-.06)*s_];l=c.line(q,3.);c.groove(l,1.6,(14,14,16));c.light(c.line(q+[1.3,0],2.4),.16)
    a.skirt(ch,up,top=1.115,snug=True,name='skirt over',flare=.17,lift=.010,level=True,on=[],over=[1,32,42,46,47,40,41,49,61,67,*range(69,83),*range(94,104)],pleats=12,depth=.004,decos=[a.pleats(12,1.0,H+.15,(16,16,18)),border])
    a.drape(D,np.flatnonzero(np.isin(a.pc(),[40,41,*range(69,83),*range(94,104)])))   # the lacing goes with the skirt it is laced on
