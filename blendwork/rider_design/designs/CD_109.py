"""CD_109: his robe short and whole all round under the belt he wears: slate with its ribbed hem and navy bindings, and the corded flaps before and behind; under it trousers of the dark brown under-robe that showed at its open sides, gathered into dark ribbed boots, a gold cord with its ring down the side"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[1,3,4],K:[0]});a.drop([1,3,4,17,18,19,20,21,22,23]);a.drop([0],K);H=.74;ink=(20,24,32)
    sl=g.fabric(1500,1450,1620,1650,size=110);dk=g.fabric(1160,900,1300,1100,size=110);nv=g.fabric(860,1830,1400,1880,size=60);gold=g.fabric(100,430,440,470,size=50);gn=g.fabric(1000,1760,1060,1800,size=20) if 0 else nv
    def cord(c):
        x=90;m=c.line([(x,1.0),(x,.60)],4.2);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[x+5*np.cos(t),.592+.0085*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('straight',dk,hem=.238,flare=.006,decos=[cord,a.field([(-125,.46),(305,.46),(305,.20),(-125,.20)],nv),a.pleats(30,.455,.25,ink),a.seam(270)])
    def rib(c):
        m=c.poly([(-20,H+.034),(200,H+.034),(200,H-.05),(-20,H-.05)]);c.put(m,nv,up=.7);c.ink(m,1.1,ink)
        for x in np.arange(-10,192,2.4):c.groove(c.line([(x,H+.032),(x,H-.02)],1.1),.7,ink)
    def side(c):
        for x in(62,120):m=c.line([(x,1.2),(x,H+.034)],14);c.put(m,nv,up=.8);c.ink(m,1.,ink)
    def flaps(c):   # the three gold-lined tabs of the long robe's front, on each side
        for x,lo in((13,.850),(31,.835),(49,.815)):
            m=c.poly([(x-7,1.12),(x+7,1.12),(x+7,lo),(x-7,lo)]);c.put(m,nv,up=1.);c.ink(m,1.1,ink)
            for z in(-4.2,0,4.2):l=c.line([(x+z,1.10),(x+z,lo+.020)],2.6);c.put(l,gold,up=.6);c.ink(l,.8,dark(gold))
            c.groove(c.line([(x-7,lo+.010),(x+7,lo+.010)],1.2),.7,ink)
    fl=g.cut(1016,1274,1068,1520,key=(188,188,188),tol=22,soft=10)
    a.skirt(sl,H,front=.055,back=.175,top=1.06,flare=.17,lift=.012,on=[],over=[0,16],decos=[side,rib,flaps])
    for c,lo in((136,.80),(153,.85)):
        a.tab(nv,fl,c,lo,w=7.6,top=1.0,point=-.014,lift=.024 if c>90 else .036,flare=.17,name='flap %d'%c,on=[],over=[0,16])
    q=g.e.sh[D];P=q['P0'];pc=a.pc();v=np.flatnonzero((np.isin(pc,[0,16,39])&(P[:,1]<1.03)&(P[:,2]>.0)));k=.38*np.clip((1.03-P[v,1])/.06,0,1)*np.clip(P[v,2]/.12,0,1)   # belt and front point sink a good part of the way onto the lap: on the hip alone they stood off it like a shelf
    X=q['P'][v].copy();m=pc[v]==39;X[m]=X[m].mean(0);k[m]=.1
    W={b:w*k for b,w in g.cloth(X).items()};W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+1-k;g.hang(D,v,W)
    # the point of the belt before the body, whole, with its two corded rings; the scales of the breastplate hang stiff above it
    a.drop([17]);g.e.cover(D,np.flatnonzero((pc==0)&((P[:,1]<1.01)|(q['uv'][:,1]>1700/2048)&(P[:,1]<1.08))&(np.abs(P[:,0])<.30)&(g.e.on(D,'Arm|Hand|Finger|Wrist|Elbow')<.1)));a.skirt(nv,.955,top=1.08,name='belt',flare=.15,lift=.022,on=[],level=True,snug=True,decos=[lambda c:[c.groove(c.line([(-5,y),(190,y)],1.6),.9,ink) for y in(.966,1.02)]])
    def close():   # the back of the saddle came through the tunic on a galloping horse
        for p in g.parts:
            if p.name.startswith(('skirt','flap')):
                for l in p.L:P=l['P'];P[:,2]+=.020*np.clip((1.0-P[:,1])/.09,0,1)*np.clip((.20-np.abs(P[:,0]))/.05,0,1)*(P[:,2]<-.06)
    g.late.append(close)
