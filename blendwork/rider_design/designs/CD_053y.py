"""CD_053y: rough cream trousers with the red war paint of his cape on the thigh and red points at the knee, under his own leather, knee guards and greaves; his own leather coat with its strips and belts and the apron, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,27]},keep=[12]);
    cr=g.fabric(800,1190,940,1330,size=100);red=g.fabric(560,1850,1180,1920,size=70);heart=g.cut(190,875,372,1050,only=((128,26,44),90))
    p=a.pants('regular',cr,hem=.46,decos=[lambda c:c.put(c.poly([(-140,1.2),(320,1.2),(320,.735),(-140,.735)]),red.dyed(k=.85)),a.emblem(heart,90,.665,.105,r=.095),a.teeth(9,.60,.55,.50,red),a.ring(.497,3,red),a.seam(270,ink=(120,108,92))],under=[8,9,13,14,29,30],bare=(.457,1.045));g.inside(p,D,[8,9,13,14],gap=.005,wide=3)
    P_=g.e.sh[D]['P0'];rd_=a.bycolour([0],lambda c,p:(c[:,0]>1.8*c[:,1]).mean()>.5 if np.ndim(c)>1 else c[0]>1.8*c[1],top=1.09);v_=np.flatnonzero(rd_) if np.asarray(rd_).dtype==bool else np.asarray(rd_);v_=np.unique(np.r_[v_,np.flatnonzero((a.pc()==0)&(P_[:,1]<.845)),(lambda w:np.flatnonzero(w) if np.asarray(w).dtype==bool else np.asarray(w))(a.bycolour([0],lambda c,p:p[:,1].min()<.82,top=1.09))]);g.e.sh[D]['drop'][v_]=9;g.e.sh[D]['done'][v_]=True;a.drop([12])   # the red skirt under the leather strips made new: cut short it came through them and tore (critics, 2026-12-30)
    H,f_,b_,w_=a.short(.74,.05,.09,.08);lo=H
    def draw(c):
        m=c.poly([(-9,lo+.020),(196,lo+.020),(196,lo-.03),(-9,lo-.03)]);c.put(m,cr,up=.5,ao=.4,aomm=3);c.ink(m,1.,dark(red,.5))
        for t in(16,40,64,88,112,136,160):c.groove(c.line([(t,1.0),(t+1.5,lo+.03)],1.6),.7,dark(red,.55))
    a.skirt(red.dyed(k=.85),H,f_,b_,on=[],top=1.06,flare=w_,lift=.010,ppm=560,decos=[draw]);g.untangle=True
    g.last=[*getattr(g,'last',[]),lambda:a.asis([12],out=.022)]   # the leather strips as on foot
    g.late.append(lambda:g.e.cover(D,np.flatnonzero((a.pc()==7)&(g.e.sh[D]['P0'][:,0]>-.01)&(g.e.sh[D]['P'][:,1]<1.10))))   # the pale half of the cape came out under the red one's hem
    g.e.cover(D,np.flatnonzero(np.isin(a.pc(),[13,14])&(P_[:,1]>.735)))   # their leather came out through the coat
    a.asis([13,14])   # the bone guards of the thighs stay whole: their tips were sewn to the coat and pulled up
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([27],y0=1.0,k=0.60,tilt=0.56,out=0.034,narrow=.1),)]   # front panels whole over the lap
    P_=g.e.sh[D]['P0'];k_=np.isin(a.pc(),[0])&(np.abs(P_[:,0])<0.09)&(P_[:,2]>0.08)&(P_[:,1]>0.85)&(P_[:,1]<1.02);g.last=[*getattr(g,'last',[]),lambda:g.e.cover(D,np.flatnonzero(k_))]   # the red cloth came through the panel's tongue
