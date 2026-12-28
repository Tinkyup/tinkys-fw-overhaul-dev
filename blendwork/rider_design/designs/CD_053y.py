"""CD_053y: rough cream trousers with the red war paint of his cape on the thigh and red points at the knee, under his own leather, knee guards and greaves; the leather skirt and its fringe end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,12,27]});a.drop([12]);
    cr=g.fabric(800,1190,940,1330,size=100);red=g.fabric(560,1850,1180,1920,size=70);heart=g.cut(190,875,372,1050,only=((128,26,44),90))
    p=a.pants('regular',cr,hem=.46,decos=[a.emblem(heart,90,.665,.105,r=.095),a.teeth(9,.60,.55,.50,red),a.ring(.497,3,red),a.seam(270,ink=(120,108,92))],under=[8,9,13,14,29,30]);g.inside(p,D,[8,9,13,14],gap=.005,wide=3)
    P=g.e.sh[D]['P0'];uv=g.e.sh[D]['uv']%1;v=np.flatnonzero((a.pc()==0)&(uv[:,0]>.24)&(uv[:,0]<.64)&(uv[:,1]>.87)&(P[:,1]>.90));X=g.e.sh[D]['P'];r=np.hypot(X[v,0],X[v,2]);k=1-.016*np.clip((P[v,1]-.90)/.05,0,1)/np.maximum(r,.05);X[v,0]*=k;X[v,2]*=k;g.e.sh[D]['done'][v]=True   # the red drape lies well inside the leather strips
    a.drop([27]);te=g.fabric(1550,800,1600,900,size=40).dyed((104,72,58));lt=g.fabric(1590,800,1630,900,size=40);rb=g.fabric(1550,1068,1650,1105,size=24);lo=.80
    def apron(c):
        v=lambda y,w:c.poly([(-w,y+.10),(0,y),(w,y+.10),(w,y+.16),(0,y+.06),(-w,y+.16)])
        m=c.poly([(-6.2,1.2),(6.2,1.2),(6.2,.900),(0,.868),(-6.2,.900)]);c.put(m,lt,up=.6);c.ink(m,1.2,(66,48,40));m=c.poly([(-6.2,.880),(0,.848),(6.2,.880),(6.2,.852),(0,.825),(-6.2,.852)]);c.put(m,lt,up=.6);c.ink(m,1.2,(66,48,40))
        m=c.poly([(-20,lo+.022),(20,lo+.022),(20,lo-.03),(-20,lo-.03)]);c.put(m,rb,up=.5);c.ink(m,1.1,(66,48,40))
        for x in np.arange(-14,15,1.5):c.groove(c.line([(x,lo+.020),(x,lo-.02)],1.),.7,(150,140,120))
    a.tab(te,None,0,lo,w=10.,top=1.10,point=0.,lift=.016,flare=.10,on=[],over=[20,21,23],decos=[apron])   # the apron before, short and whole
    uv=g.e.sh[D]['uv']*1000;P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(uv[:,0]>275)&(uv[:,0]<725)&(uv[:,1]>150)&(uv[:,1]<448)&(P0[:,1]<1.0)))   # the ribbed edge of the coat's lining bunched up between the thighs
    # the leather coat below the red drape anew, short and whole, open before, with its studs and the ribbed edge
    g.e.cover(D,np.flatnonzero((a.pc()==0)&(uv[:,0]>268)&(uv[:,0]<620)&(uv[:,1]>345)&(uv[:,1]<728)&(np.abs(P0[:,0])<.45)));H=.755;ct=g.fabric(700,900,820,1080,size=90)
    h=lambda x:H+.06*np.clip((50-np.asarray(x))/28,0,1)**1.5+.12*np.exp(-((180-np.asarray(x))/48.)**2)
    def trim(c):
        x=np.arange(18,184,1.);y=h(np.abs(x));m=c.poly(np.r_[np.c_[x,y+.013],np.c_[x,y-.03][::-1]]);c.put(m,rb,up=.6);c.ink(m,1.1,(66,48,40));m=c.poly([(18,1.2),(23.5,1.2),(23.5,.5),(18,.5)]);c.put(m,rb,up=.6);c.ink(m,1.1,(66,48,40))
        for z in np.arange(19,184,1.6):c.groove(c.line([(z,h(abs(z))+.011),(z,h(abs(z))-.02)],1.),.7,(150,140,120))
        a.studs([(z,float(h(z))+.034) for z in range(32,180,15)],7.,te.dyed(k=.6))(c)
    a.skirt(ct,h,top=1.03,name='coat',span=(20.,180.),flare=.14,lift=.004,level=True,pleats=8,depth=.004,on=[],over=[0],decos=[a.pleats(8,.95,H+.04,(48,32,26)),trim])
    c_=g.e.sh[D]['uv']%1*2048;k_=(a.pc()==0)&(c_[:,0]>.24*2048)&(c_[:,0]<.64*2048)&(c_[:,1]>.87*2048)&(P0[:,1]<1.05);v=np.flatnonzero(k_);X=g.e.sh[D]['P'];r=np.maximum(np.hypot(X[v,0],X[v,2]),.05);t=1+.016*np.clip((1.05-P0[v,1])/.08,0,1)/r;X[v,0]*=t;X[v,2]*=t;a.drape(D,v)   # the red drape lies on the coat
    g.late.append(lambda:g.e.cover(D,np.flatnonzero((a.pc()==7)&(g.e.sh[D]['P0'][:,0]>-.01)&(g.e.sh[D]['P'][:,1]<1.10))))   # the pale half of the cape came out under the red one's hem
    a.asis([13,14])   # the bone guards of the thighs stay whole: their tips were sewn to the coat and pulled up
