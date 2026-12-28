"""CD_047y: his violet tunic whole and short: light tongues, the red-edged drops and the fringe along the hem; blue-black trousers as he wears them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;k=[17,18,30,31,35,36,37,38,66,67];a.ready({D:[1,5]},keep=[8, 32, 46, 49]);a.drop([1,5])
    bl=g.fabric(680,1640,860,1800,size=90);vio=g.fabric(420,1720,600,1900,size=60);tan=g.fabric(330,1000,370,1200,size=36);red=g.fabric(1880,1230,1920,1400,size=30).dyed((200,30,30));fr=g.fabric(1100,620,1500,700,size=50)
    a.pants('regular',bl,hem=.43,decos=[a.seam(90),a.seam(270)],under=k);H=.79
    def tunic(c):
        for x in np.arange(0,181,20.):
            t=np.linspace(np.pi,2*np.pi,15);m=c.poly(np.r_[[(x-7,1.25)],np.c_[x+7*np.cos(t),H+.125+.028*np.sin(t)],[(x+7,1.25)]]);c.put(m,tan,up=.6);c.ink(m,1.1,(90,60,40))
            b=x+10;t=np.linspace(-.25*np.pi,1.25*np.pi,17);q=np.r_[[(b,H+.090)],np.c_[b+3.6*np.cos(-t),H+.054+.014*np.sin(-t)]];m=c.poly(q);c.put(m,tan,up=.8);m=c.line(q,2.6,True);c.put(m,red,up=.4)
    a.skirt(vio,H,front=.06,back=.13,top=1.10,on=[],over=[8,23,32],flare=.10,decos=[tunic,a.fringe(150,H+.026,H-.05,fr,(120,86,60)),a.ring(H+.029,3,red)])
    a.above([8],over=[32],gap=.005);a.above([46,49],over=[8,32],gap=.004)   # the leather behind came through the belt, the green cord sank into both
