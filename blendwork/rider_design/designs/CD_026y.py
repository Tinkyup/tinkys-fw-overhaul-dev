"""CD_026y: yellow breeches with the white drops and the band of lozenges of his wrap, gathered into the red greaves; his own leather strips, the yellow panels before and behind and the draped sash, only shorter, joined at the belt as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;st=a.find(.38,.93);st=[i for i in st if i not in(15,16,20,21,28,30,29,55,56,76,113,114,115)];a.ready({D:st});a.drop([4,16,17,28,29,30]+st)
    yel=g.fabric(740,1580,960,1800,size=110);pale=g.fabric(1050,1890,1250,1900,size=9).dyed((240,226,212));hide=g.fabric(420,620,980,720,size=80);red=g.fabric(400,790,620,860,size=60);bron=g.fabric(520,150,960,240,size=70)
    band=a.lines(1022,1778,1290,1978,tol=40)
    p=a.pants('straight',yel,hem=.50,decos=[a.frieze(band,.69,.565,n=2,r=.095),a.seam(92),a.seam(270)])
    a.tube('strap',hide,.56,.515,[a.ring(.553,2.2,bron),a.ring(.522,2.2,bron),a.studs([(x,.5375) for x in range(-75,270,45)],4,bron)],out=.014);a.tube('strap',hide,.47,.42,[a.ring(.463,2.2,bron),a.ring(.427,2.2,bron)],out=.0145);
    q=g.e.sh[D];X=q['P'];v=np.flatnonzero(np.isin(a.pc(),[13,22])&(X[:,1]>.94));t=1-.10*np.clip((X[v,1]-.94)/.05,0,1);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the strips' tops came through the sash
    a.mine(hide,([13,22],dict(y0=1.08,low=.76,out=.006,relief=.35,lining=False)),([6],dict(y0=1.08,low=.60,fold=True,out=.028)),([14],dict(y0=1.09,low=.80,out=.034,relief=.2,lining=False)),H=.70,front=.0,back=.16,flare=.14)
    g.last=[*getattr(g,'last',[]),None]
    a.drop([15,55,56,76,113,114,115])   # the knotted cloth under the buckle has no room before the saddle   # the knotted sash end, whole over the lap
