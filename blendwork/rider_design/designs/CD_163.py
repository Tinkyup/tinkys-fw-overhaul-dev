"""CD_163: her own white tunic skirt, only shorter: cord, bow, cut-outs at the hips and the deep gold fringe, on the thigh and before the back of the saddle; the cape ends above it (capelist.py); riding shorts in the cream of the tunic with its gold braid"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;wh=g.fabric(1434,594,1740,778,size=110).dyed((214,196,186));gold=g.fabric(26,500,54,1900,size=26).dyed((224,178,120));P=g.e.sh[D]['P0'];pc=a.pc()
    a.shorts(wh,hem=.75,top=1.0,decos=[a.ring(.772,6,gold),a.seam(90),a.seam(270)])
    b=next(k for k in g.e.sh if 'Mat_Body' in k and 'hadow' not in k);Q=g.e.sh[b]['P0'];g.e.cover(b,np.flatnonzero((Q[:,1]>.6)&(Q[:,1]<.87)&(np.abs(Q[:,0])<.25)&(g.e.on(b,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)))
    a.drop([0,1],sh=next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k));
    g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<.99)&(P[:,2]>.02)));a.drop([i for i in (43,) if (pc==i).any()])   # the short red flap under the cape came through the skirt in rags
    v=np.flatnonzero((pc==0)&(P[:,1]<1.10));g.e.cover(D,v)   # the skirt anew: her own one, taken up, stood round the hips in lumps (critics, 2026-12-30). Its cut-out with the bow and the deep gold fringe are on it as on foot
    skin=wh.dyed((236,184,158));H,f_,b_,w_=a.short(.68,.05,.14,.16);lo=H;ink=(150,128,120)
    def tunic(c):
        for x_ in (6,24,42,118,136,154,170):c.groove(c.line([(x_,1.03),(x_+1.,lo+.06)],1.8),.7,ink)
        z=[(78,1.0),(90,1.004),(102,1.0),(107,.955),(101,.910),(90,.890),(79,.910),(73,.955)];c.put(c.poly(z),skin,up=-.5);c.ink(c.line(z,1.6,True),1.1,(140,104,92))
        c.put(c.poly([(-120,lo+.048),(330,lo+.048),(330,lo-.03),(-120,lo-.03)]),gold,up=.7)
        for x_ in np.arange(-6,190,2.6):c.groove(c.line([(x_,lo+.040),(x_+.4,lo)],.9),.8,(128,88,44))
        c.ink(c.line([(-9,lo+.048),(190,lo+.048)],1.6),1.,(128,88,44));c.ink(c.line([(-9,lo+.040),(190,lo+.040)],1.2),.8,(128,88,44))
    a.skirt(wh,H,f_,b_,on=[],top=1.115,flare=w_,lift=.002,ppm=620,decos=[tunic])
    g.last=[]
    N=g.e.named('PartsA')[0];q=g.e.sh[N];P=q['P0'];v=np.flatnonzero((a.pc(N)==0)&(P[:,1]>.95)&(P[:,1]<1.20)&(P[:,2]>.04)&(P[:,0]<.14));q['P'][v,2]+=.016;q['done'][v]=True   # its gold edge came through the red flap
    g.e.cover(N,np.flatnonzero((a.pc(N)==0)&(P[:,0]<.035)&(P[:,2]>.05)&(P[:,1]<1.075)))
    g.last=[*g.last,lambda:a.asis([8,9,18,19]),lambda:a.asis([29,30],out=.016)]   # the gold knee armour keeps the game's own shape and joints: its two halves touch between the knees on foot and had been sewn together
