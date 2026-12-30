"""CD_035: his ochre skirt with the yellow peplum, the three white-edged tongues with their silver drops and the flap behind, made anew short and close for the saddle; belt, bull's head, dagger and tail as on foot"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;oc=a.clothof(4,.75,.95);ye=a.clothof(3,.94,1.02,size=40,k=34);sv=a.clothof(19,.7,.95,size=20,k=16);wh=ye.dyed((226,222,204));ink=dark(ye,.45);print(oc.col,ye.col,sv.col)
    a.drop([4,17,18,19,20,27]);g.crop(D,[3],1.0)
    H,f_,b_,w_=a.short(.70,.09,.12,.05);lo=H
    def tongue(c,x,w,y1,y0,drop=True):
        o=[(x-w,y1),(x+w,y1),(x+w,y0+.030),(x,y0),(x-w,y0+.030)];m=c.poly(o);c.put(m,ye,up=1.8,ao=.6,aomm=5);c.ink(m,1.4,ink);l=c.line(np.array(o)[1:]+[[-1.6,0],[-1.6,.004],[0,.010],[1.6,.004]],4.5);c.put(l,wh,up=.6);c.ink(l,.9,dark(wh))
        if drop:
            y=y0+.062;r=[(x+3.6*np.sin(u)*(1-.35*np.cos(u)),y+.020*np.cos(u)) for u in np.linspace(0,2*np.pi,30)];l=np.maximum(c.line(r,5.),c.line([(x,y+.018),(x,y+.040)],7.));c.put(l,sv,up=2.4,ao=.6,aomm=4);c.ink(l,1.1,dark(sv))
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==11)&(q['P0'][:,1]>.93));q['drop'][v]=9;q['done'][v]=True   # the top of the trousers stood out over the skirt in the saddle
    def draw(c):
        for t in np.r_[np.arange(66,150,14)]:c.groove(c.line([(t,1.0),(t+1.5,lo)],1.5),.8,dark(oc,.55))
        l=c.line([(-9,lo+.010),(190,lo+.010)],1.4);c.groove(l,.6,dark(oc,.55))
        tongue(c,0,13,1.12,lo+.045);tongue(c,40,12,1.12,lo+.065)
        m=c.poly([(128,1.12),(190,1.12),(190,lo+.040),(180,lo+.040),(135,lo+.085)]);c.put(m,ye,up=1.8,ao=.6,aomm=5);c.ink(m,1.4,ink);c.groove(c.line([(190,lo+.052),(180,lo+.052),(137,lo+.096)],1.3),.6,ink)
        m=c.poly([(-9,1.12),(190,1.12),(190,lo+.20),(158,lo+.215),(140,lo+.205),(112,lo+.235),(92,lo+.175),(66,lo+.235),(40,lo+.225),(20,lo+.215),(0,lo+.165),(-9,lo+.185)]);c.put(m,ye,up=2.,ao=.7,aomm=6);c.ink(m,1.5,ink)
        q=np.array([(190,.200),(158,.215),(140,.205),(112,.235),(92,.175),(66,.235),(40,.225),(20,.215),(0,.165),(-9,.185)]);c.groove(c.line(np.c_[q[:,0],lo+q[:,1]+.010],1.2),.6,ink)
    a.closed(11,lo=.84,hi=1.0)   # and the same cloth on the body where the trousers' top was
    a.skirt(oc,H,f_,b_,on=[(D,11)],top=1.10,flare=w_,lift=.008,ppm=560,decos=[draw])
    g.last=[*getattr(g,'last',[]),lambda:a.asis([34],out=.006)]
