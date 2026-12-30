"""CD_091: her own tan pleated skirt and the cream overskirt open before it, with its olive zigzag, only shorter, under the corset as on foot; her own boots; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;S=next(k for k in g.e.sh if '_Skirt_' in k and 'hadow' not in k)
    ol=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));tan=g.fabric(720,1500,860,1800,size=90).dyed((190,170,128));cr=g.fabric(400,860,460,1040,size=90);zz=g.cut(449,1155,668,1248,only=((146,144,92),62),soft=26);H=.725
    a.drop([15,18,19,22])   # small ends of the corset's laces stood through the skirt behind
    a.shorts(ol,top=.955,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
    # drawn anew as one cloth (the two skirts, gathered up, came through each other in rags): the tan pleats before, the cream overskirt falling open over them with its olive zigzag and line
    q=g.e.sh[S];q['drop'][:]=9;q['done'][:]=True;H,f_,b_,w_=a.short(.665,.05,.13,.16);lo=H;ed=lambda y:20+34*np.clip((1.02-y)/(1.02-lo),0,1)**1.2;it=dark(tan);ic=(150,140,112)
    def draw(c):
        for x_ in np.arange(-6,66,5.2):c.groove(c.line([(x_*.72,1.06),(x_,lo+.004)],1.7),1.1,it)
        c.groove(c.line([(-9,lo+.012),(70,lo+.012)],1.3),.6,it)
        ys=np.linspace(1.12,lo-.03,40);m=c.poly(np.r_[np.c_[ed(ys),ys],[(196,lo-.03),(196,1.12)]]);c.put(m,cr,up=1.8,ao=.6,aomm=7)
        for x_ in(72,92,113,135,157,176):c.groove(c.line([(x_*.86+8,1.04),(x_,lo+.10)],1.7),.7,ic)
        l=np.r_[np.c_[ed(ys)+3.0,ys][ys>lo+.012],[(190,lo+.012)]];b=c.line(l,5)*m;c.put(b,ol,up=.3);c.ink(m,1.4,(96,88,62))
        for k in range(8):c.stamp(zz,[(52+k*19.,lo+.086),(71+k*19.,lo+.086),(71+k*19.,lo+.028),(52+k*19.,lo+.028)],relief=.2)
    a.skirt(tan,H,f_,b_,on=[],top=.965,flare=w_,lift=.0,swing=.35,ppm=560,decos=[draw])
