"""CD_032: his own plum robe with its silver lines and the violet scarf end with crest and fringe, only shorter, the waist as on foot; plum trousers with the same chain down the side, black boots with a silver edge"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    pl=g.fabric(370,520,560,760,size=110);black=g.fabric(1040,120,1350,330,size=110);sil=g.fabric(770,1360,812,1580,size=30);vio=g.fabric(620,80,760,340,size=100);crest=g.cut(1536,390,1720,590,key=(86,56,150),tol=46,soft=22);H=.765
    loz=lambda x0,y0,y1,w:lambda c:[(lambda l:(c.put(l,sil,up=.7),c.ink(l,.8,(40,30,44))))(c.line([(x0,y),(x0+w,y-.040),(x0,y-.080),(x0-w,y-.040)],3.6,True)) for y in np.arange(y0,y1,-.080)]
    a.pants('regular',pl,hem=.44,decos=[loz(92,.86,.50,11),a.seam(270)])
    a.boots(black,.47,[a.band(.014,.009,.42,.14,pl,(3.,sil))],foot='low',cuff=(pl,.035,[a.ring(.466,3,sil),a.ring(.444,3,sil)]))
    P0_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P0_[:,1]<1.02)&(g.e.on(D,'Arm|Hand')<.2)));H,f_,b_,w_=a.short(.68,.07,.13,.12);lo=H   # the coat cut short came through the end of the scarf (critics, 2026-12-30): made new
    def draw(c):
        k=c.line([(-9,lo+.016),(196,lo+.016)],4);c.put(k,sil,up=.6);c.ink(k,.9,(40,30,44))
        for t in(12,34,58,122,146,166):c.groove(c.line([(t,1.04),(t+1.5,lo+.03)],1.6),.7,dark(pl,.5))
        loz(90,lo+.215,lo+.06,7)(c)
    a.skirt(pl,H,f_,b_,on=[],top=1.05,flare=w_,lift=.003,ppm=560,decos=[draw]);g.untangle=True
    def cut():   # his black legwear reached up the thigh under the trousers and came through them
        for n,q in g.e.sh.items():
            if 'hadow' in n:continue
            k=a.pc(n);X=q['P0']
            for i in range(k.max()+1):
                w=k==i
                if w.any() and X[w,1].min()<.2 and X[w,1].max()>.6 and np.abs(X[w,0]).max()<.25 and i!=0:g.e.cover(n,np.flatnonzero(w&(X[:,1]>.52)))
    cut()
    g.last=[*getattr(g,'last',[]),lambda:a.short_end([2,3],y0=1.03,low=.950,out=.030)]   # the end of the scarf with crest and fringe hangs whole from the sash, above the lap
