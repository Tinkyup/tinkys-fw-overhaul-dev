"""CD_007: her own white skirt with its leaves, vines and hearts, only shorter, joined under the leaves of the hips as on foot; gold greaves with boots of dark leaf leather; white riding shorts with the vine lines of the skirt"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;g.nocollar=True   # the hips are bare between the leaves, her skirt sits below them
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40);gold=g.fabric(520,1395,740,1420,size=20)
    K=g.e.named('Keep')[0];a.drop([5,7],K);a.drop([65,67,92,99,100,101,102,104,113,48,149,66,108,115,117,93,106,114,113,104,68,116,137,33,34,35,36,39,40,53,54,55,56,57,58,59,60])   # the tendrils that swing free of the hips
    def vines(c):   # the green lines that run slanting down the white skirt
        for x in range(-150,330,60):
            s=np.linspace(0,1,24);l=np.c_[x+34*s+5*np.sin(s*5),1.02-.245*s];m=c.line(l,4.5);c.put(m,vine,up=.8,ao=.3,aomm=3);c.ink(m,.8,(28,60,60))
    a.shorts(white,least=.007,most=.013,decos=[a.ring(.786,5,vine)])
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
    a.mine(white,([0],dict(sh=K,y0=1.04,relief=.4,low=.60,fold=True)),([5],dict(y0=1.04,low=.55,out=.006,lining=False)),([1,2,3,4,6,8,9,10],dict(sh=K,y0=1.04,low=.60,fold=True,out=.008,lining=False)),H=.63,front=.06,back=.20,flare=.20)
    a.follow([103,105,107,110,111,109],(K,0),size=.8)
    q=g.e.sh[D];pc=a.pc()
    for i in(6,7,9,10):   # the gold lies on the boots
        v=np.flatnonzero(pc==i);Q=q['P'];Y=q['P0'][v,1];s_=np.sign(q['P0'][v,0].mean());cx,cz=s_*np.interp(Y,[.09,.35],[.092,.097]),np.interp(Y,[.09,.35],[-.018,-.032]);x,z=Q[v,0]-cx,Q[v,2]-cz;t=1+.009/np.maximum(np.hypot(x,z),.02);Q[v,0]=cx+x*t;Q[v,2]=cz+z*t;q['done'][v]=True
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([8],y0=0.98,k=0.87,tilt=0.29,out=0.028,narrow=.1),)]   # front panels whole over the lap
