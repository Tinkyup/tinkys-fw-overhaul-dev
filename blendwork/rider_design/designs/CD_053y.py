"""CD_053y: rough cream trousers with the red war paint of his cape on the thigh and red points at the knee, under his own leather, knee guards and greaves; his own leather coat with its strips and belts and the apron, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,12,27]});
    cr=g.fabric(800,1190,940,1330,size=100);red=g.fabric(560,1850,1180,1920,size=70);heart=g.cut(190,875,372,1050,only=((128,26,44),90))
    p=a.pants('regular',cr,hem=.46,decos=[a.emblem(heart,90,.665,.105,r=.095),a.teeth(9,.60,.55,.50,red),a.ring(.497,3,red),a.seam(270,ink=(120,108,92))],under=[8,9,13,14,29,30],bare=(.457,1.045));g.inside(p,D,[8,9,13,14],gap=.005,wide=3)
    a.mine(cr,([12],dict(y0=.97,low=.52,fold=True)),([0],dict(y0=.93,band=.14,out=.012,lining=False)),H=.60,front=.13,back=.29)
    g.late.append(lambda:g.e.cover(D,np.flatnonzero((a.pc()==7)&(g.e.sh[D]['P0'][:,0]>-.01)&(g.e.sh[D]['P'][:,1]<1.10))))   # the pale half of the cape came out under the red one's hem
    a.asis([13,14])   # the bone guards of the thighs stay whole: their tips were sewn to the coat and pulled up
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([27],y0=1.0,k=0.60,tilt=0.56,out=0.034,narrow=.1),)]   # front panels whole over the lap
    P_=g.e.sh[D]['P0'];k_=np.isin(a.pc(),[0])&(np.abs(P_[:,0])<0.09)&(P_[:,2]>0.08)&(P_[:,1]>0.85)&(P_[:,1]<1.02);g.last=[*getattr(g,'last',[]),lambda:g.e.cover(D,np.flatnonzero(k_))]   # the red cloth came through the panel's tongue
