"""CD_047y: his own violet tunic with its tongues, drops and fringe, only shorter, the waist as on foot; blue-black trousers as he wears them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;k=[17,18,30,31,35,36,37,38,66,67];a.ready({D:[1,5],'PartsA':range(8)},keep=[8, 32, 46, 49]);a.drop([5])
    bl=g.fabric(680,1640,860,1800,size=90);vio=g.fabric(420,1720,600,1900,size=60);tan=g.fabric(330,1000,370,1200,size=36);red=g.fabric(1880,1230,1920,1400,size=30).dyed((200,30,30));fr=g.fabric(1100,620,1500,700,size=50)
    a.pants('regular',bl,hem=.43,decos=[a.seam(90),a.seam(270)],under=k);H=.79
    a.drop([1]);H,f_,b_,w_=a.short(.70,.07,.13,.12);lo=H   # its fringed front broke into the belt's tongue (critics, 2026-12-30): made new, tan gores on violet, the red-edged drops and the fringe along the hem
    def draw(c):
        for t in(0,45,90,135,180):
            z=[(t-17,1.14),(t-19,1.00),(t-16,.90),(t-8,lo+.105),(t,lo+.090),(t+8,lo+.105),(t+16,.90),(t+19,1.00),(t+17,1.14)];m=c.poly(z);c.put(m,tan,up=.5,ao=.4,aomm=4);c.ink(m,1.,dark(vio,.5))
        for t in range(-10,196,15):
            y=lo+.068+.008*((t//15)%2);m=c.poly([(t-4.6,y+.004),(t-1.5,y+.017),(t+3.8,y+.008),(t+4.4,y-.010),(t-1,y-.017)]);c.put(m,red,up=.5);n_=c.poly([(t-3.2,y+.003),(t-1.2,y+.011),(t+2.6,y+.005),(t+3.0,y-.007),(t-.8,y-.011)]);c.put(n_,tan,up=.2)
        k=c.line([(-9,lo+.043),(190,lo+.043)],3);c.put(k,red,up=.5)
        m=c.poly([(-9,lo+.038),(190,lo+.038),(190,lo-.03),(-9,lo-.03)]);c.put(m,fr.dyed((214,196,164)),up=.8,ao=.6,aomm=4)
        for t in np.arange(-9,190,1.9):c.groove(c.line([(t,lo+.034),(t+.2,lo-.02)],1.2),.8,(120,100,74))
    a.skirt(vio,H,f_,b_,on=[],top=1.09,flare=w_,lift=.002,ppm=600,decos=[draw]);g.untangle=True
    g.last=[*getattr(g,'last',[]),lambda:a.asis([23],out=.012)]   # the tongue of the belt whole over the skirt
    a.above([8],over=[32],gap=.005);a.above([46,49],over=[8,32],gap=.004)   # the leather behind came through the belt, the green cord sank into both
    a.drop([0,1,2,3,4,5,6,7],sh=g.e.named('PartsA')[0])   # his sword: at the belt it went into the saddle, beside the saddle it stood in the air, clear of him (critics, 2026-12-30); it is no weapon he fights with
