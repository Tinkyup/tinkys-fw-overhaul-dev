"""CD_024: her white gown made anew as a short skirt that lies on the thighs, with the pleated hem, the scales and the tall leaves over it as on her gown and her cape; braided belts, sage bands and laced shoes stay; white riding shorts with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;da=next(k for k in g.e.sh if k.endswith('Mat_DressA') and 'hadow' not in k);a.drop([1,6,10,11]);a.drop([0],da);a.drop([0],next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k))   # the garter with its pendant lies under the skirt
    white=g.fabric(1300,1560,1420,1760,size=100).dyed((236,233,236));sage=white.dyed((112,130,108));ln=(140,134,146)
    a.shorts(white,top=1.04,decos=[a.ring(.786,4,sage),a.seam(90),a.seam(270)])
    H,f_,b_,w_=a.short(.68,.09,.13,.06);lo=H
    def draw(c):
        x=np.linspace(0,1,15);r=np.sqrt(np.clip(1-(2*x-1)**2,0,1));u=11.25
        for t in np.arange(-9,190,2.8):c.groove(c.line([(t,lo+.050),(t+.3,lo+.004)],1.1),.7,ln)
        c.groove(c.line([(-9,lo+.005),(190,lo+.005)],1.4),.7,ln)
        for i in range(-1,18):
            b=u*i;c.groove(c.line(np.c_[b+u*x,lo+.070-.022*r],1.5),.9,ln);c.groove(c.line(np.c_[b+u*(x+.5),lo+.092-.024*r],1.4),.8,ln)
        for i in range(-1,9):
            t=22.5*i;p=[(t-4.6*np.sin(np.pi*k)**.8*(1-.35*k),lo+.088+.085*k) for k in x]+[(t+4.6*np.sin(np.pi*k)**.8*(1-.35*k),lo+.088+.085*k) for k in x[::-1]];c.groove(c.line(p,1.4),.8,ln)
    a.skirt(white,H,f_,b_,on=[],top=1.075,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([4,5],out=.006)]   # the plaited hip pieces as the game has them
