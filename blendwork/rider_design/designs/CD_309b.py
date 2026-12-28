"""CD_309b: her white robe short and whole all round, with the grey double seam of its upper tier, and the panel before and behind in its grey binding with the ribbed point; her own wrapped boots below; white riding shorts with a grey edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();H=.725
    wh=g.fabric(760,270,980,440,size=110);gr=g.fabric(40,1570,680,1605,size=50);ink=(110,110,134);rib=g.fabric(1880,1840,1960,1900,size=40)
    a.legfrom=.42;a.shorts(wh,decos=[a.ring(.786,4,gr),a.seam(90),a.seam(270)]);g.e.cover(D,np.flatnonzero(np.isin(pc,[0,1])&(P[:,1]<np.where(P[:,2]<0,1.093,1.075))))
    X=g.e.sh[D]['P'];v=np.flatnonzero(np.isin(pc,[6,21,24,27,28,29,31]));t=1+.013/np.maximum(np.hypot(P[v,0],P[v,2]),.04);X[v,0]*=t;X[v,2]*=t;g.e.sh[D]['done'][v]=True   # the lower belt lies on the skirt
    lie=[6,21,24,27,28,29,31]
    def tier(c):
        z=lambda o:[(-20,H+.085+o),(0,H+.085+o),(45,H+.085+o),(90,H+.045+o),(135,H+.085+o),(180,H+.085+o),(200,H+.085+o)]
        m=c.line(z(0),5);c.put(m,gr,up=.7);c.ink(m,1.,ink);c.groove(c.line(z(.012),1.2),.7,ink);c.groove(c.line([(-20,H+.010),(200,H+.010)],1.1),.7,ink)
    a.skirt(wh,H,top=1.150,front=.05,back=.13,flare=.17,lift=.003,on=[],over=lie,pleats=14,depth=.004,decos=[a.pleats(14,1.0,H+.02,(186,186,206)),tier])
    def panel(x0,lo,p=.045,w=16.):
        def d(c):
            y=lambda x:lo+p*abs(x-x0)/w
            m=c.poly([(x0-w-2,lo+p+.055),(x0,lo+.055),(x0+w+2,lo+p+.055),(x0+w+2,lo-.02),(x0-w-2,lo-.02)]);c.put(m,gr.dyed(k=.9),up=.5);c.ink(m,1.1,ink)
            for x in np.arange(x0-w+1,x0+w,1.9):c.groove(c.line([(x,y(x)+.052),(x,y(x)-.01)],1.),.7,ink)
            for s_ in(-1,1):m=c.line([(x0+s_*(w-.8),1.2),(x0+s_*(w-.8),lo+p-.01)],9);c.put(m,gr,up=.8);c.ink(m,1.,ink)
            m=c.line([(x0-w,lo+p+.003),(x0,lo+.003),(x0+w,lo+p+.003)],4);c.put(m,gr,up=.8);c.ink(m,.9,ink)
        return d
    k=dict(w=16.,top=1.150,point=.045,lift=.012,flare=.18,on=[],over=lie);a.tab(wh,None,0,.775,decos=[panel(0,.775)],**k);a.tab(wh,None,180,.855,decos=[panel(180,.855)],**{**k,'lift':.015,'top':1.105})
    a.waist([p for p in g.parts if p.name.startswith('skirt')],y0=1.03,y1=1.10)
    q=g.e.sh[D];X=q['P']
    for i in(7,8):   # her boots are wider at the top
        v=np.flatnonzero((pc==i)&(P[:,1]>.30));c=X[v[P[v,1]>.40]].mean(0);t=1+.09*np.clip((P[v,1]-.30)/.12,0,1);X[v,0]=c[0]+(X[v,0]-c[0])*t;X[v,2]=c[2]+(X[v,2]-c[2])*t;q['done'][v]=True
