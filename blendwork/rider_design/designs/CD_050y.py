"""CD_050y: blue breeches with rows of the gold flowers from her gown's hem and a white pleated panel between flowers at the side; the gown ends over the thighs, her gold hip wings clear of the saddle"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0]});a.coat(0,.80,slim=.38,top=.95,cut=True);v=a.fast(0,[(0,.345,.255,.585)],out=.016);a.behind(0,v,.86);a.stiff(v);a.part_front(0,v,.168,.965);q=g.e.sh[D];u=q['uv']*2048;w=(a.pc()==0)&(u[:,0]>1185)&(u[:,0]<1705)&(u[:,1]>80)&(u[:,1]<1150)&(q['P'][:,1]<1.0);r=np.hypot(q['P'][w,0],q['P'][w,2]);q['P'][np.ix_(w,[0,2])]*=(1-.011/r)[:,None];q['drop'][w&(q['P'][:,2]<.02)]=9
    bl=g.fabric(300,1400,480,1800,size=130);gold=g.fabric(2090-60,560,2040,700,size=30);fl=g.cut(163,1918,707,1994,key=(78,132,218),tol=60,soft=20);wh=g.fabric(1470,1060,1560,1200,size=50);gold=g.fabric(840,860,980,920,size=50)
    def pl(c):
        a.field([(74,1.02),(106,1.02),(100,.70),(90,.665),(80,.70)],wh,edge=(3.4,gold))(c)
        for x in(80,86,92,98):c.groove(c.line([(x+(90-x)*.0,1.0),(x+(90-x)*.35,.70)],1.4),.7,(150,146,170))
    p=a.pants('tight',bl,hem=.28,decos=[a.stripe(90,30,wh,y0=1.05,y1=.625,edge=(3.4,gold)),a.frieze(fl,.620,.565,n=1,r=.074),a.frieze(fl,.350,.305,n=1,r=.062),a.ring(.290,4,gold),a.seam(270,ink=(30,60,130))],most=.012)
