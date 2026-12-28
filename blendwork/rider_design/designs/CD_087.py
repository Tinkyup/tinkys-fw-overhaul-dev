"""CD_087: his lavender trousers, mended and gathered under the knee, with the red meander of his blue skirt around them; the blue skirt short and whole, its red hem and meander, a mended patch, and the red strips with their blue edges and fringe before and behind, over his strapped sandals"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1,5,6]});a.drop([5,6]);
    lav=g.fabric(120,1480,480,1600,size=110);blue=g.fabric(1300,1450,1700,1500,size=80);red=g.fabric(680,1200,740,1500,size=60);navy=g.fabric(1560,1090,1600,1300,size=40)
    p=a.pants('regular',lav,hem=.31,decos=[a.field([(-125,.665),(305,.665),(305,.575),(-125,.575)],blue),a.meander(11,.645,.605,5,red),a.ring(.590,4,red),a.ring(.665,3,red),a.ring(.335,12,navy),a.seam(270,ink=(96,88,108))])
    q=g.e.sh[D];P=q['P0'];pc=a.pc();uv=q['uv']%1
    g.e.cover(D,np.flatnonzero((pc==1)&(uv[:,0]>.50)&(uv[:,1]>.62)&(P[:,1]<1.02)|(pc==0)&(P[:,1]<1.07)|(pc==1)&(P[:,1]<1.06)));H=.765
    side=lambda x:H+.055*np.exp(-(np.asarray(x)/32.)**2)+.120*np.exp(-((180-np.asarray(x))/48.)**2)
    def hem(c):
        x=np.arange(-8,190,1.);b=side(np.abs(x));l=c.line(np.c_[x,b+.003],6.);c.put(l,red,up=.5);l=c.line(np.c_[x,b+.030],2.6);c.put(l,red,up=.5)
        z=[]
        for i in range(-1,24):
            t=i*8.;y=lambda t:float(side(min(abs(t),180)));z+=[(t,y(t)+.042),(t,y(t)+.064),(t+4,y(t+4)+.064),(t+4,y(t+4)+.042)]
        l=c.line(z,2.8);c.put(l,red,up=.6);c.ink(l,.8,(60,20,18))
        for (t,y) in((66,H+.130),):   # the patch he sewed on
            p=[(t-8,y+.022),(t+7,y+.026),(t+9,y-.020),(t-6,y-.026)];c.groove(c.line(p,1.4,True),.8,(16,26,48));[c.groove(c.line([(px-1.2,py+.004),(px+1.2,py-.004)],1.3),.8,(16,26,48)) for px,py in [((p[i][0]*(1-u)+p[(i+1)%4][0]*u),(p[i][1]*(1-u)+p[(i+1)%4][1]*u)) for i in range(4) for u in(.2,.5,.8)]]
    a.skirt(blue,side,top=1.09,name='skirt',on=[],over=[1],flare=.13,lift=.004,level=True,pleats=12,depth=.005,decos=[a.pleats(12,1.0,H+.09,(18,34,60)),hem])
    def strip(c0,lo,w):
        def d(c):
            for x in(c0-w,c0+w):m=c.poly([(x-2.6,1.3),(x+2.6,1.3),(x+2.6,.5),(x-2.6,.5)]);c.put(m,blue,up=.5);c.ink(m,1.,(18,26,48))
            m=c.poly([(c0-w-4,lo+.030),(c0+w+4,lo+.030),(c0+w+4,lo-.05),(c0-w-4,lo-.05)]);c.put(m,navy,up=.3);c.ink(m,1.,(12,16,34));[c.groove(c.line([(x,lo+.026),(x,lo-.02)],1.6),1.,(10,14,30)) for x in np.arange(c0-w-2,c0+w+3,2.4)]
        return d
    a.tab(red,None,0,.815,w=19.,top=1.04,point=0.,lift=.014,flare=.14,on=(),decos=[strip(0,.815,19.)]);a.tab(red,None,180,.880,w=19.,top=1.04,point=0.,lift=.014,flare=.14,on=(),decos=[strip(180,.880,19.)])
    col=pictures(g.m)['BC'];n_=len(col);uv=g.e.sh[D]['uv']%1;C=col[np.clip((uv[:,1]*n_).astype(int),0,n_-1),np.clip((uv[:,0]*col.shape[1]).astype(int),0,col.shape[1]-1),:3].astype(int)
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<1.135)&(C[:,0]>C[:,2]+20)))   # the red robe under the sash came through it
    a.above([11,12],over=[0],gap=.004,low=1.0,top=1.2)
    for i in(43,44):c_=g.e.sh[D]['P0'][a.pc()==i].mean(0);a.charm([i],bone={'Jnt_C_Hip':.4,'Jnt_C_Spine1':.6},move=(0,0,np.sign(c_[2])*.010))
