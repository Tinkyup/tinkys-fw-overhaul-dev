"""CD_162: the pleated robe short and whole all round with its row of arches, his sage-bound front panel ending in the same points above the saddle; white trousers, plain to the knee with the panel's sage lozenges down the side, below it pleated under the same arches and bound in sage at the ankle; white shoes with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([2]);ln=(128,128,140);H=.735
    wh=g.fabric(1210,1320,1420,1480,size=90);sage=g.fabric(126,980,142,1300,size=16);sg=sage.dyed(k=.72)
    def arches(n,y0,y1,p,low,h=.034):
        """the robe's border: two rows of arches that meet in points, pleats below them"""
        u=360/n;x=np.linspace(0,1,17);r=np.sqrt(np.clip(1-(2*x-1)**2,0,1))
        def d(c):
            for i in np.arange(-4,n+4):
                b=-120+u*i
                for q in np.arange(b,b+u,p):
                    t=(q-b)/u;c.groove(c.line([(q,y0-h+h*np.sqrt(max(0,1-(2*t-1)**2))-.004),(q,low)],1.1),.55,ln)
                c.groove(c.line(np.c_[b+u*x,y0-h+h*r],1.5),.8,ln);c.groove(c.line(np.c_[b+u*(x+.5),y1-h+h*r],1.3),.6,ln)
        return d
    loz=a.lines(150,1555,290,1770,tol=30,soft=30) if 0 else a.vivid(150,1560,286,1772,th=14,soft=14)
    p=a.pants('straight',wh,hem=.24,decos=[a.emblem(loz,90,.80,.155,r=.09),a.emblem(loz,90,.655,.115,r=.09),arches(6,.545,.575,10.,.262),a.ring(.262,16,sage,ink=ln),a.seam(270,ink=(150,150,165))])
    a.boots(wh,.32,strap=sage)
    def petals(c):   # the long points that hang from the rope
        for i in range(-1,10):
            b=22.5*i;c.groove(c.line([(b-9.5,1.2),(b-10.5,.985),(b-7,.94),(b,.885),(b+7,.94),(b+10.5,.985),(b+9.5,1.2)],1.5),.75,ln)
    q=g.e.sh[D];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[0,13,14]));t=1+np.where(a.pc()[v]==0,.013,.020)/np.maximum(np.hypot(X[v,0],X[v,2]),.04);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # rope and hip plates lie on the skirt
    def rim(c):a.ring(H+.007,2.2,wh,ink=ln)(c)
    a.skirt(wh,H,top=1.10,front=.055,back=.185,flare=.17,lift=.007,on=[],over=[17,27],decos=[petals,arches(12,H+.105,H+.125,4.3,H-.02),rim])
    g.bare(.80,1.085)
    a.recut(D,[4],.83,b=.03,name='panel')
    a.rigid([13],move=(-.026,.060,0),size=.70);a.rigid([14],move=(.026,.060,0),size=.70)   # the hip plates are metal: they keep their shape
    def close():   # the back of the saddle came through the skirt on a galloping horse
        for p in g.parts:
            if p.name.startswith('skirt'):
                for l in p.L:P=l['P'];P[:,2]+=.022*np.clip((1.0-P[:,1])/.09,0,1)*np.clip((.17-np.abs(P[:,0]))/.05,0,1)*(P[:,2]<-.06)
    g.late.append(close)
