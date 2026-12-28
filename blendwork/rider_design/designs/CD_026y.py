"""CD_026y: yellow breeches with the white drops and the band of lozenges of his wrap, gathered into the red greaves; leather strips and the bronze shield with its knotted cloth over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;st=a.find(.38,.93);st=[i for i in st if i not in(15,16,20,21,28,30)];a.ready({D:[4,6,12,14,17,29]+st});a.drop([4,6,12,14,17,29,15,16]+st)
    yel=g.fabric(740,1580,960,1800,size=110);pale=g.fabric(1050,1890,1250,1900,size=9).dyed((240,226,212));hide=g.fabric(420,620,980,720,size=80);red=g.fabric(400,790,620,860,size=60);bron=g.fabric(520,150,960,240,size=70)
    band=a.lines(1022,1778,1290,1978,tol=40)
    p=a.pants('straight',yel,hem=.50,decos=[a.frieze(band,.69,.565,n=2,r=.095),a.seam(92),a.seam(270)])
    a.tube('strap',hide,.56,.515,[a.ring(.553,2.2,bron),a.ring(.522,2.2,bron),a.studs([(x,.5375) for x in range(-75,270,45)],4,bron)],out=.014);a.tube('strap',hide,.47,.42,[a.ring(.463,2.2,bron),a.ring(.427,2.2,bron)],out=.012);a.drop([13,22]);lea=g.fabric(420,620,980,720,size=80).dyed((62,40,42))
    def strip(c0,w,lo):
        def d(c):
            for s_ in(-1,1):c.groove(c.line([(c0+s_*(w-1.6),1.1),(c0+s_*(w-1.6),lo+.030),(c0,lo+.008)],1.2),.8,(30,18,20))
            a.studs([(c0,y) for y in(lo+.045,lo+.085)],5.,bron)(c)
        return d
    for c0,lo in((46,.865),(66,.835),(86,.82),(106,.835),(126,.855),(146,.88)):a.tab(lea,None,c0,lo,w=8.6,top=1.05,point=.024,lift=.010,flare=.12,name='strip %d'%c0,on=[],decos=[strip(c0,8.6,lo)])   # his skirt of leather strips, short, whole
