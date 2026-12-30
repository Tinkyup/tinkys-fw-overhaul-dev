"""CD_054: her dancer's skirt made anew for the saddle: the violet yoke with its scallops and the sky-blue skirt with the petals, close over the thighs instead of standing out all round; white bloomers with a frill, her own stockings and pouch"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0']
    vi=a.clothof(0,.98,1.10,size=40,k=34);sky=vi.dyed((44,168,206));wh=vi.dyed((238,232,226));pk=a.clothof(28,.8,1.0,size=26,k=20);ye=a.clothof(21,.95,1.1,size=24,k=18);print(vi.col,pk.col,ye.col)
    v=np.flatnonzero((a.pc()==0)&(P[:,1]<1.06));q['drop'][v]=9;q['done'][v]=True;a.drop([1,8,*range(24,40)])
    def frill(c):
        t=np.linspace(-120,300,300);y=.793+.004*np.sin(np.radians(t*24));l=c.line(np.c_[t,y+.012],1.6);c.groove(l,.9,(150,136,140));c.groove(c.line(np.c_[t,np.full(300,.812)],1.4),.8,(150,136,140))
        for k in np.arange(-120,300,7.5):c.groove(c.line([(k,.810),(k+1.2,.785)],1.2),.8,(160,146,150))
    a.shorts(wh,hem=.785,decos=[frill])
    H,f_,b_,w_=a.short(.72,.09,.12,.08);lo=H;ink=dark(vi)
    def draw(c):
        for i in range(13):t=-2+i*15.4;c.groove(c.line([(t,1.0),(t+1.5,lo+.0)],1.5),.9,dark(sky,.55))
        for i in range(8):   # the petals: violet, rose inside, a gilt line round them
            t=12+i*24;y=lo+.105;p=lambda k:[(t+k*9*np.sin(u)*(1 if np.cos(u)>0 else .72),y-.012+k*.058*np.cos(u)*(1.25 if np.cos(u)>0 else .85)) for u in np.linspace(0,2*np.pi,28)[:-1]]
            m=c.poly(p(1.));c.put(m,vi,up=1.4,ao=.5,aomm=4);c.ink(m,1.2,ink);m=c.poly(p(.74));c.put(m,ye,up=.5);m=c.poly(p(.62));c.put(m,pk,up=.8);c.ink(m,.9,dark(pk))
        for y0,d,k in((lo+.205,.028,0),(lo+.245,.022,1)):   # the yoke, two rows of scallops
            t=np.linspace(-9,190,120);y=y0-d*np.abs(np.sin(np.radians((t+k*11)*8.2)));m=c.poly(np.r_[np.c_[t,np.full(120,1.14)],np.c_[t,y][::-1]]);c.put(m,vi.dyed(k=1.-.12*(1-k)),up=2.,ao=.6,aomm=6);c.ink(m,1.4,ink);l=c.line(np.c_[t,y+.009],2.2);c.put(l,ye,up=.3)
        m=c.line([(-9,lo+.004),(190,lo+.004)],4);c.put(m,ye,up=.6);c.ink(m,.9,dark(ye))
    a.skirt(sky,H,f_,b_,on=[],top=1.045,flare=w_,lift=.004,ppm=560,decos=[draw])

    a.rigid([18,50,51],size=.74,move=(-.006,-.112,.004),bone={'Jnt_L_Leg1Twist':1.})   # the dagger at the thigh: its hilt came through the skirt
