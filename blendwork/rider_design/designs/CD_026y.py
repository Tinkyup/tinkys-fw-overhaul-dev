"""CD_026y: yellow breeches with the white drops and the band of lozenges of his wrap, gathered into the red greaves; leather strips and the bronze shield with its knotted cloth over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;st=a.find(.38,.93);st=[i for i in st if i not in(15,16,20,21,28,30)];a.ready({D:[4,6,12,14,17,29]+st});a.drop([4,6,12,14,17,29,15,16]+st)
    yel=g.fabric(740,1580,960,1800,size=110);pale=g.fabric(1050,1890,1250,1900,size=9).dyed((240,226,212));hide=g.fabric(420,620,980,720,size=80);red=g.fabric(400,790,620,860,size=60);bron=g.fabric(520,150,960,240,size=70)
    band=a.lines(1022,1778,1290,1978,tol=40)
    p=a.pants('straight',yel,hem=.50,decos=[a.frieze(band,.69,.565,n=2,r=.095),a.seam(92),a.seam(270)])
    a.tube('strap',hide,.56,.515,[a.ring(.553,2.2,bron),a.ring(.522,2.2,bron),a.studs([(x,.5375) for x in range(-75,270,45)],4,bron)],out=.014);a.tube('strap',hide,.47,.42,[a.ring(.463,2.2,bron),a.ring(.427,2.2,bron)],out=.012);a.drop([13,22]);lea=g.fabric(420,620,980,720,size=80).dyed((62,40,42))
    n=12;u=360/n;hem=lambda x:.80+.07*np.exp(-(x/34.)**2)+.10*np.exp(-((180-x)/46.)**2)+.024*np.abs(((np.asarray(x)/u)%1)*2-1)
    def strips(c):   # his skirt of leather strips, short, laid side by side: grooved edges, a point and two studs each
        for k_ in range(n//2+1):
            c0=(k_+.5)*u;lo=float(hem(np.float64(c0)))
            for s_ in(-1,1):c.groove(c.line([(c0+s_*u*.5,1.1),(c0+s_*u*.5,lo)],2.6),1.6,(14,8,10));c.groove(c.line([(c0+s_*u*.40,1.1),(c0+s_*u*.40,lo+.032),(c0,lo+.009)],1.2),.8,(30,18,20))
            a.studs([(c0,y) for y in(lo+.045,lo+.085)],5.,bron)(c)
    a.skirt(lea,hem,top=1.05,on=[],over=[],span=(30.,180.),flare=.12,lift=.008,level=True,decos=[strips])
