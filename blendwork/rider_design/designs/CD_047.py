"""CD_047: grey trousers like his own, with the violet border, the tan tongues and the red-rimmed drops of his tunic above the knee; over them his white shirt with its scalloped hem and the violet tunic with the tan tongues and drops, both short and whole all round; belt and green sash lie on them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([2,3,5,9,20,22,34,35,*range(55,65),79]);[g.e.cover(k,np.arange(len(g.e.sh[k]['P']))) for k in g.e.sh if 'PartsA' in k];H=.775
    gr=g.fabric(640,700,880,820,size=90);vio=g.fabric(250,1930,900,2000,size=50);tan=g.fabric(240,1500,420,1580,size=60);red=g.fabric(1740,1640,1780,1800,size=30).dyed((200,30,30));wh=g.fabric(860,1460,1240,1520,size=70)
    p=a.pants('regular',gr,hem=.31,decos=[a.drops(vio,red,tan,.70,.55,n=6),a.seam(270,ink=(90,88,104))],under=[12,13,23,25])
    lie=[]
    def scallops(c):   # between the lobes one sees the trousers' grey
        q=[(-20,H-.06)];w=12.
        for x in np.arange(-18,200,w):
            t=np.linspace(np.pi,2*np.pi,9);q+=[(x-w/2+.8,H+.040)]+[(x+(w/2-1.6)*np.cos(u),H+.012+.012*np.sin(u)) for u in t]+[(x+w/2-.8,H+.040)]
        q+=[(220,H-.06)];m=c.poly(q);c.put(m,gr.dyed(k=.62),up=-.6);c.ink(c.line(q[1:-1],1.4),1.1,(110,92,70))
    a.skirt(wh,H,top=1.05,front=.06,back=.13,flare=.17,lift=.009,on=[],over=[7]+lie,gap=.014,decos=[a.pleats(18,1.0,H+.06,(190,166,130)),scallops])
    def tunic(c):
        for x in np.arange(-6,200,18.):
            t=np.linspace(np.pi,2*np.pi,11);w=7.4;m=c.poly([(x-w,1.2)]+[(x+w*np.cos(u),H+.150+.022*np.sin(u)) for u in t]+[(x+w,1.2)]);c.put(m,tan,up=.6);c.ink(m,1.,dark(tan))
            b=x+9;q=[(b,H+.140)]+[(b+2.7*np.cos(-u),H+.108+.012*np.sin(-u)) for u in np.linspace(-.25*np.pi,1.25*np.pi,15)];c.put(c.poly(q),tan,up=.8);c.put(c.line(q,3.,True),red,up=.4)
    a.skirt(vio,H+.070,top=1.06,front=.055,back=.125,name='skirt over',flare=.16,lift=.018,on=[],over=[7]+lie,decos=[tunic])
    q=g.e.sh[D];P=q['P0'];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[24,27,30,33,55,57,63,79]));r=np.hypot(P[v,0],P[v,2]);t=1+.026*np.clip((1.10-P[v,1])/.04,0,1)/np.maximum(r,.04);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the sash lies on both skirts
    # the lobes of the belt, whole: a row of leather tongues under it
    lea=g.fabric(30,40,150,100,size=60)
    def rim(c):
        x=np.arange(-14,196,.6);y=lob(np.abs(x))+.008;m=c.line(np.c_[x,y],2.);c.groove(m,1.,dark(lea))
        for z in np.arange(-24,200,24.):m=c.line([(z+12,1.1),(z+12,.95)],1.8);c.groove(m,1.4,dark(lea))
    lob=lambda x:.930+.034*np.abs(np.sin(np.radians((np.asarray(x)+12.)*7.5-90)))**2.2
    a.skirt(lea,lob,top=1.10,name='tongues',flare=.15,lift=.027,level=True,on=[],over=[7],decos=[rim])
