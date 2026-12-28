"""CD_017: his cream tunic skirt short and whole over his own trousers, with the blue flap and its white knots, the three red leather tabs with their steel points and the bag as before, all lying on the lap"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc();a.drop([1,30,31,32]);bc=g.pic['BC'];C=bc[(q['uv'][:,1]*len(bc)).astype(int)%len(bc),(q['uv'][:,0]*bc.shape[1]).astype(int)%bc.shape[1],:3].astype(int);redc=C[:,0]>C[:,2]+40;g.e.cover(D,np.flatnonzero((np.isin(pc,(0,10)))&(P[:,1]<np.where((np.abs(P[:,0])<.13)&~redc,1.125,np.where(pc==0,1.10,1.085)))&(np.abs(P[:,0])<.40)))
    cr=g.fabric(540,410,710,500,size=80);bl=g.fabric(420,1330,660,1370,size=70);red=g.fabric(1811,1294,1940,1466,size=60);st=g.fabric(1880,870,1915,925,size=20);wh=g.fabric(1000,440,1150,560,size=40).dyed((236,232,226));H=.755
    kn=g.cut(500,1345,580,1470,only=((226,224,226),60),soft=20);ink=(120,112,96)
    S=[a.skirt(cr,H,top=1.10,front=.10,back=.125,flare=.17,lift=.006,on=[(D,2)],pleats=14,depth=.005,decos=[a.pleats(14,1.02,H+.03,(170,160,140)),lambda c:c.groove(c.line([(-8,H+.010),(195,H+.010)],1.3),.6,ink)])]
    for c0,lo in((-20,.885),(0,.872),(20,.885)):
        def tip(c,c0=c0,lo=lo):
            m=c.poly([(c0-3.6,lo+.045),(c0+3.6,lo+.045),(c0,lo+.020)]);c.put(m,st,up=1.2);c.ink(m,1.1,(60,60,66))
            for s_ in(-1,1):c.groove(c.line([(c0+s_*6.6,1.1),(c0+s_*6.6,lo+.034),(c0,lo+.006)],1.2),.7,(70,24,22))
        S.append(a.tab(red,None,c0,lo,w=8.,top=1.09,point=.022,lift=.012,flare=.17,name='tab %d'%c0,on=[],decos=[tip]))
    def knots(y,k=1.,at=0):
        def d(c):
            for dx in(-8.5,0,8.5):
                m=c.line([(at+dx-6*k,y),(at+dx,y+.026*k),(at+dx+6*k,y),(at+dx,y-.026*k),(at+dx-6*k,y)],2.6);c.put(m,wh,up=.6)
        return d
    F=a.tab(bl,None,0,.945,w=17.,top=1.09,point=.010,lift=.019,flare=.17,name='flap',on=[],decos=[knots(1.012,.85),lambda c:c.groove(c.line([(-20,.967),(0,.957),(20,.967)],1.3),.6,(16,30,90))])
    a.tab(bl,None,180,.890,w=21.,top=1.09,point=.010,lift=.014,flare=.17,name='flap back',on=[],decos=[knots(.950,.8,180),lambda c:c.put(c.line([(158,.918),(180,.908),(202,.918)],3.),wh,up=.6)])
    a.asis([7,10],out=.008,parts=S+[F],gap=.004,step=.003)   # the tabs and the flap too go in under the belt: its lower edge cut into their upper ends;a.rigid([18,36],move=(0,.01,-.014))
    A_=np.degrees(np.arctan2(P[:,0],P[:,2]))%360;g.late=[*getattr(g,'late',[]),lambda:g.e.cover(D,np.flatnonzero((pc==2)&(P[:,1]>.89)&(A_>65)&(A_<295)))]   # his trousers came through the skirt below the sheath on a galloping horse: there they lie under it anyway
    for n in g.e.sh:   # the green sheath is stiff: its middle bent over the raised thigh
        if 'Part' in n and 'hadow' not in n:a.rigid([0,1],n,turn=24,lean=11,move=(.014,.016,-.012))
