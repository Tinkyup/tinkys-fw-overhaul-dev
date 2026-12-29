"""CD_018: breeches of the slate cloth of his torn kilt, laced with leather at the side and gathered into the red greaves, his leather strips and red cloths over them, leather shoes in the greaves"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;torn=[0,15,16,24,27];tb=[48,49,50,52,53,54,56,57,58,59];a.ready({D:torn+[18,36,41,43]});a.drop(torn)
    slate=g.fabric(200,900,340,1000,size=80);hide=g.fabric(1090,220,1220,400,size=80);red=g.fabric(1320,760,1480,920,size=80);gold=g.fabric(1010,1480,1130,1500,size=18).dyed((214,166,112));lite=slate.dyed(k=1.35)
    p=a.pants('baggy',slate,top=1.115,hem=.445,under=[7,8],decos=[a.lace(90,.86,.62,16,hide.dyed(k=1.5),hide,red,n=5,mm=7),a.seam(270),a.ring(.60,5,lite),a.ring(.585,2,lite),a.pleats(24,.58,.515,(20,26,32))])
    g.inside(a.tube('under',slate,.53,.40,[a.field([(-125,.535),(305,.535),(305,.487),(-125,.487)],hide,up=2.),a.ring(.531,2.4,hide.dyed(k=1.6)),a.ring(.491,2.4,hide.dyed(k=1.6)),a.studs([(x,.511) for x in range(-75,270,30)],4.,gold)],out=.004),D,[7,8],gap=.003,wide=2,deep=.02);
    b=a.shoes('soft',hide.dyed(k=1.15),top=.165);g.inside(b,D,[7,8,33,34],gap=.002);g.bare(.11,.50)
    # red cloth and leather before, short, whole: they stood out over the lap like boards
    # no slate skirt under the leather: its hem ran as a dark band across the thighs
    #   # the red cloth, the leather and the silver before it as one, in the outfit's own shape
    a.drop([89,90,36,41,43]);a.asis([37,38,39,40,79,80,81,82,83,84],out=.012,parts=[p],gap=.004);a.asis([18,21,28,29,30],out=.004,parts=[p],gap=.004)   # two pins had lost their straps; the leather and its strips behind keep the game's shape
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[21,28,29,30]));q['P'][v,2]-=.004;v=np.flatnonzero(np.isin(a.pc(),[18,21,36,41,43])&(q['P'][:,2]<-.05));y=q['P'][v,1];q['P'][v,1]=np.where(y<1.02,1.02-(1.02-y)*.48,y)   # the strips behind end above the saddle: they came out through its back
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([9,14,20],y0=1.0,k=0.55,tilt=0.52,out=0.018,narrow=.1),)]   # front panels whole over the lap
