"""CD_026y: yellow breeches with the white drops and the band of lozenges of his wrap, gathered into the red greaves; leather strips and the bronze shield with its knotted cloth over them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;st=a.find(.38,.93);st=[i for i in st if i not in(15,16,20,21,28,30)];a.ready({D:[4,6,12,14,17,29]+st});a.drop([4,6,12,14,17,29,15,16]+st)
    yel=g.fabric(740,1580,960,1800,size=110);pale=g.fabric(1050,1890,1250,1900,size=9).dyed((240,226,212));hide=g.fabric(420,620,980,720,size=80);red=g.fabric(400,790,620,860,size=60);bron=g.fabric(520,150,960,240,size=70)
    band=a.lines(1022,1778,1290,1978,tol=40)
    p=a.pants('straight',yel,hem=.50,decos=[a.frieze(band,.69,.565,n=2,r=.095),a.seam(92),a.seam(270)])
    a.tube('strap',hide,.56,.515,[a.ring(.553,2.2,bron),a.ring(.522,2.2,bron),a.studs([(x,.5375) for x in range(-75,270,45)],4,bron)],out=.014);a.tube('strap',hide,.47,.42,[a.ring(.463,2.2,bron),a.ring(.427,2.2,bron)],out=.012);a.drop([13,22]);lea=g.fabric(420,620,980,720,size=80).dyed((62,40,42))
    for x0 in(-100,-78,78,100):a.tab(lea,None,x0,.80+.012*(abs(x0)==76),w=9.5,top=1.02,point=.03,lift=.012+.003*(abs(x0)==76),flare=.13,name='lappet %d'%x0,on=[],decos=[(lambda c,x0=x0:[c.groove(c.line([(x0+q,1.1),(x0+q,.85),(x0,.822)],1.5),.8,(24,14,16)) for q in(-7,7)])])   # the middle strip ran down into the saddle
