"""CD_007: her own white skirt made anew for the saddle (the long one gathered up was jagged at the hips): it begins under the leaves of the hips, falls straight, with the green vines that swing round it and the hearts down the front edge; gold greaves with boots of dark leaf leather; white riding shorts with the vine lines of the skirt"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;g.nocollar=True   # the hips are bare between the leaves, her skirt sits below them
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40)
    heart=g.cut(1056,2,1226,198,key=(188,188,188),tol=10,soft=10);lf=g.cut(1078,186,1212,330,key=(188,188,188),tol=10,soft=10)
    K=g.e.named('Keep')[0];a.drop([0,1,2,3,4,5,6,7,8,9,10],K);a.drop([5,65,67,92,99,100,101,102,104,113,48,149,66,108,115,117,93,106,114,113,104,68,116,137,33,34,35,36,39,40,53,54,55,56,57,58,59,60])   # the tendrils that swing free of the hips
    a.shorts(white,least=.007,most=.013,decos=[a.ring(.786,5,vine)])
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo=H;ink=dark(white,.62)
    def draw(c):
        for x_ in (30,52,76,101,127,152,170):c.groove(c.line([(x_,1.05),(x_+1.5,lo+.012)],1.5),.55,ink)
        for y0,d_ in((1.0,.060),(.935,.070),(.865,.075),(.79,.060)):   # the vines sag from the front edge round the hip to behind
            t=np.linspace(24,188,50);l=np.c_[t,np.maximum(y0-.02+.05*((t-24)/164)-d_*np.sin(np.pi*(t-24)/164)**1.2+(lo-.68),lo+.012)];m=c.line(l,4.);c.put(m,vine,up=.9,ao=.35,aomm=3);c.ink(m,.8,(28,60,60))
        m=c.line([(16,1.05),(19,.90),(22,lo-.02)],6);c.put(m,vine,up=1.);c.ink(m,.9,(28,60,60))   # the front edge with its hearts and leaves
        for k,y in enumerate(np.linspace(.965,lo+.055,4)):
            c.stamp(lf,[(20,y-.012),(30,y-.012),(30,y-.052),(20,y-.052)],relief=.5);c.stamp(heart,[(11,y+.026),(26,y+.026),(26,y-.028),(11,y-.028)],relief=.6)
        c.groove(c.line([(-9,lo+.007),(190,lo+.007)],1.2),.5,ink)
    a.skirt(white,H,f_,b_,on=[],top=1.06,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    a.drop([103,105,107,110,111,109])
    q=g.e.sh[D];pc=a.pc()
    for i in(6,7,9,10):   # the gold lies on the boots
        v=np.flatnonzero(pc==i);Q=q['P'];Y=q['P0'][v,1];s_=np.sign(q['P0'][v,0].mean());cx,cz=s_*np.interp(Y,[.09,.35],[.092,.097]),np.interp(Y,[.09,.35],[-.018,-.032]);x,z=Q[v,0]-cx,Q[v,2]-cz;t=1+.009/np.maximum(np.hypot(x,z),.02);Q[v,0]=cx+x*t;Q[v,2]=cz+z*t;q['done'][v]=True
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([8],y0=0.98,k=0.87,tilt=0.29,out=0.028,narrow=.1),)]   # front panels whole over the lap
