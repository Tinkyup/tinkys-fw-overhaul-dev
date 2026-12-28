"""CD_005x: his own black and violet legs with their gold lines stay; the long black coat tails are one short coat skirt now, open before the sash, with the broad gold wave along its hem; the violet hip plates,
the sash and the draped cloth with the gold rope lie over it"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1]});a.legs([0]);a.drop([9,10,13]);H=.83
    bk=g.fabric(1100,1100,1300,1500,size=120) if 0 else g.fabric(1130,560,1330,860,size=60);bk=g.fabric(1060,1240,1300,1700,size=140);gold=g.fabric(1010,1840,1060,1980,size=36)
    h=lambda x:H+.06*np.clip((50-np.asarray(x))/25,0,1)**1.5+.115*np.exp(-((180-np.asarray(x))/46)**2)
    def wave(c):
        x=np.arange(20,184,1.);b=h(np.abs(x));t=b+.050+.022*np.cos(np.radians(x*8));m=c.poly(np.r_[np.c_[x,t],np.c_[x,b-.03][::-1]]);c.put(m,gold,up=1.);c.ink(m,1.2,dark(gold))
    a.skirt(bk,h,top=1.10,span=(30.,180.),on=[(D,0)],over=[1],flare=.13,lift=.004,level=True,pleats=12,depth=.005,decos=[a.pleats(12,1.02,H+.08,(8,8,10))])
    uv=g.e.sh[D]['uv']%1*2048;P0=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==1)&(uv[:,0]>540)&(uv[:,0]<1062)&(uv[:,1]>345)&(uv[:,1]<940)))
    d=lambda x:.835+.050*np.clip((62-np.asarray(x))/40,0,1)-.004+.075*np.exp(-((172-np.asarray(x))/30.)**2)
    def swag(c):   # the draped cloth with its broad ribbed gold edge, whole
        x=np.arange(20,176,1.);b=d(np.abs(x));m=c.poly(np.r_[np.c_[x,b+.032],np.c_[x,b-.03][::-1]]);c.put(m,gold,up=1.);c.ink(m,1.2,dark(gold))
        for z in np.arange(22,176,1.9):c.groove(c.line([(z,float(d(z))+.030),(z+1.4,float(d(z))-.02)],1.),.7,dark(gold))
        for k in(.22,.42,.64,.86):y=1.03-(1.03-b-.032)*k;c.groove(c.line(np.c_[x,y+.010*np.sin(np.radians((x-30)*1.25))*k],2.4),1.3,(8,8,10));c.light(c.line(np.c_[x,y+.007+.010*np.sin(np.radians((x-30)*1.25))*k],2.4),.16)
    a.skirt(bk,d,top=1.055,name='drape',span=(32.,166.),on=[(D,1)],over=[],flare=.16,lift=.012,level=True,pleats=0,decos=[swag,lambda c:(lambda m:(c.put(m,gold,up=1.),c.ink(m,1.1,dark(gold))))(c.poly([(20,1.075),(180,1.075),(180,1.036),(20,1.036)]))])
    t_=np.degrees(np.arctan2(np.abs(P0[:,0]),P0[:,2]));g.e.cover(D,np.flatnonzero((a.pc()==1)&(P0[:,1]<1.005)&(t_>42)&(t_<158)))   # the violet hip cloth goes under the bound edge of the drapery
    g.e.cover(D,np.flatnonzero((a.pc()==1)&(np.abs(P0[:,0])>.072)&(P0[:,1]<.955)&(P0[:,2]>0)))   # tips of the hip cloth and its white lining beside the front panel
