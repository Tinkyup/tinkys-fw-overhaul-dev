"""CD_026y: yellow breeches with the white drops and the band of lozenges of his wrap, gathered into the red greaves; his own leather strips, the yellow panels before and behind and the draped sash, only shorter, joined at the belt as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;st=a.find(.38,.93);st=[i for i in st if i not in(15,16,20,21,28,30,29,45,48,55,56,76,113,114,115)];a.ready({D:st});a.drop([4,16,17,29]+st)   # the red greaves and the straps on them stay as on foot: they had been left out by mistake, and the painted band broke through the strap at the knee (2026-12-30)
    yel=g.fabric(740,1580,960,1800,size=110);pale=g.fabric(1050,1890,1250,1900,size=9).dyed((240,226,212));hide=g.fabric(420,620,980,720,size=80);red=g.fabric(400,790,620,860,size=60);bron=g.fabric(520,150,960,240,size=70)
    band=a.lines(1022,1778,1290,1978,tol=40)
    p=a.pants('straight',yel,hem=.560,decos=[a.frieze(band,.735,.625,n=2,r=.095),a.seam(92),a.seam(270)])
    a.strap(.588,.040,hide,[a.ring(.603,2.,bron),a.ring(.573,2.,bron),a.studs([(x,.588) for x in range(-75,270,45)],4,bron)])
    def greaves():   # bent, the knee came through their upper points
        q=g.e.sh[D];X=q['P'];k=np.flatnonzero(np.isin(a.pc(),[28,30])&(q['P0'][:,1]>.44));X[k,2]+=.012*np.clip((q['P0'][k,1]-.44)/.06,0,1);q['done'][k]=True
    g.last=[*getattr(g,'last',[]),greaves]
    a.drop([6,13,22,14,15,55,56,76,113,114,115])   # taken up, the yellow panels tore before the lap and stood on the thigh as a box behind (critics, 2026-12-30): made new, with the white drops of his wrap and the leather strips at the hips
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==12)&(P[:,2]<.02)&(P[:,1]<1.06)))
    H,f_,b_,w_=a.short(.69,.06,.12,.12);lo=H;wh=yel.dyed((240,234,222));og=yel.dyed((150,96,62))
    def drop_(c,x,y,h,w):t=np.linspace(0,2*np.pi,24);c.put(c.poly([(x+w*np.sin(u)*np.sin(u/2)**1.4,y+h*np.cos(u)/2) for u in t]),wh,up=.2)
    def draw(c):
        for t in (10,30,52,126,150,170):c.groove(c.line([(t,1.04),(t+1.5,lo+.03)],1.7),.7,dark(yel,.62))
        for k,t in enumerate(np.arange(0,190,15)):drop_(c,t,lo+.075+.020*(k%2),.058,3.4)
        c.groove(c.line([(-9,lo+.014),(190,lo+.014)],1.3),.6,dark(yel,.55));c.groove(c.line([(-9,lo+.021),(190,lo+.021)],1.),.5,dark(yel,.55))
        for t,y in ((66,.80),(82,.775),(98,.775),(114,.80)):
            m=c.poly([(t-7.2,1.14),(t-7.6,y+.02),(t-4,y),(t+4,y),(t+7.6,y+.02),(t+7.2,1.14)]);c.put(m,hide,up=1.6,ao=.6,aomm=6);c.ink(m,1.2,(46,30,28));k=c.line([(t-5.6,1.14),(t-6,y+.02),(t-3.2,y+.007),(t+3.2,y+.007),(t+6,y+.02),(t+5.6,1.14)],1.1);c.ink(k,.8,og.col if hasattr(og,'col') else (150,96,62))
            c.put(c.dots([(t,y+.03),(t,y+.11)],7),bron,up=1.6,ao=.5,aomm=3)
    a.skirt(yel,H,f_,b_,on=[],top=1.09,flare=w_,lift=.004,ppm=560,decos=[draw])
