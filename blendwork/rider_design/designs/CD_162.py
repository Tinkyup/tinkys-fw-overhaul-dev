"""CD_162: his own pleated robe with its rows of arches and the sage-bound front panel, only shorter, the waist as on foot; white trousers, plain to the knee with the panel's sage lozenges down the side, below it pleated under the same arches and bound in sage at the ankle; white shoes with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;g.late=[];ln=(128,128,140);H=.735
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
    q=g.e.sh[D];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[0,13,14]));t=1+np.where(a.pc()[v]==0,.013,.020)/np.maximum(np.hypot(X[v,0],X[v,2]),.04);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # rope and hip plates lie on the skirt
    a.mine(wh,([2],dict(y0=.98,sew=.04,low=("half",.62,95,140))),H=.66,front=.11,back=.27)
    a.rigid([13],move=(-.026,.060,0),size=.85);a.rigid([14],move=(.026,.060,0),size=.85)   # the hip plates are metal: they keep their shape
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([4],y0=0.98,k=0.35,tilt=0.42,out=0.034,narrow=.1),)]   # front panels whole over the lap
    a.forward(y0=.98,k=.36)   # the front whole over the lap
