"""CD_035y: his blue skirt made anew for the saddle: the black fringe along the hem, the leather tabs with their silver studs and the stars under them; the tabard and the two straps short; black riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];f=a.clothof(8,.60,.85);bk=a.clothof(6,.3,.6);br=a.clothof(54,.7,.95,size=30,k=24);sv=a.clothof(70,.6,.9,size=24,k=20)
    a.shorts(bk,hem=.775)
    a.drop([8,*range(45,56),*range(60,82),84,86,87,88,89,90])
    H,f_,b_,w_=a.short(.70,.09,.12,.05);lo=H;ink=(14,18,30)
    def star(c,x,y,r):
        k=r/3.1;m=c.poly([(x,y+r*1.5/1000*10),(x+k*.9,y+r/420),(x+k*3,y),(x+k*.9,y-r/420),(x,y-r*1.5/1000*10),(x-k*.9,y-r/420),(x-k*3,y),(x-k*.9,y+r/420)]);c.put(m,sv,up=1.4,ao=.5,aomm=3);c.ink(m,1.,dark(sv))
    def draw(c):
        m=c.poly([(-9,lo+.020),(190,lo+.020),(190,lo-.02),(-9,lo-.02)]);c.put(m,bk,up=.6);c.ink(m,1.2,ink)
        for i in range(66):t=-6+i*3;c.groove(c.line([(t,lo+.018),(t+.4*(i%2),lo-.012)],1.2),.8,(8,8,10))
        for t in np.arange(12,181,28):
            m=c.poly([(t-6,1.12),(t+6,1.12),(t+6,lo+.118),(t,lo+.092),(t-6,lo+.118)]);c.put(m,br,up=1.8,ao=.6,aomm=4);c.ink(m,1.3,dark(br));star(c,t,lo+.140,3.);star(c,t,lo+.064,5.5)
        for t in np.arange(26,181,28):c.groove(c.line([(t,1.0),(t,lo+.03)],1.1),.5,ink)
    a.skirt(f,H,f_,b_,on=[],top=.99,flare=w_,lift=.004,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.lap([9],y0=.98,out=.014,narrow=0,on=([40],[32])),lambda:a.lap([21,22],y0=1.02,out=.022,narrow=0)]
