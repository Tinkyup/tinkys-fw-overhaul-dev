"""CD_006: his white coat ends at the hip with its gold hem, plum breeches with the pointed bands of his stole, ram's-horn guards on the knees and white boots with gold under the anklets"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1]});g.crop(D,[1],1.0);
    plum=g.fabric(560,1700,680,1900,size=70);white=g.fabric(1180,1300,1290,1410,size=90);gold=g.fabric(980,1960,1060,2030,size=50);cream=g.fabric(1790,1880,1830,1990,size=30)
    medal=g.cut(936,280,1200,548)
    p=a.pants('regular',plum,hem=.40,decos=[a.zig(4,.760,.680,17,cream),a.zig(4,.715,.635,7,cream),a.stripe(90,16,gold,y1=.74,edge=(2.5,cream)),a.seam(270)])
    b,t,c,*_=a.boots(white,.44,[a.band(.016,.010,.40,.15,plum,(3.,gold)),a.zig(4,.36,.31,6,gold)],cuff=(gold,.045,[a.ring(.437,3,cream),a.ring(.402,3,cream)]));a.drop(a.find(.05,.35))
    a.knee('disc',cream,w=.050,y0=.598,lines=[(0,4,gold)],stamps=[(medal,.548,.088)])
    a.over([10,38,41,86,90,3]);a.front(plum,.060,1.02,.85,lines=[],more=lambda c:[a.vee(c,.955,-.045,20,cream,w=.06),a.vee(c,.905,-.045,8,cream,w=.06)])
    q=g.e.sh[D];m=g.e.sh[g.e.named('Mant')[0]];v=np.flatnonzero((a.pc()==6)&(q['P'][:,1]<1.30));T=cKDTree(m['P']);d,i=T.query(q['P'][v],k=12);z=m['P'][i][...,2].min(1);q['P'][v,2]=np.minimum(q['P'][v,2],z-.004*np.clip((1.30-q['P'][v,1])/.1,0,1));q['done'][v]=True   # the plum band lies on the cloak all the way down
    v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.02));g.e.cover(D,v)
    # the coat ends in a short skirt, open before the plum band as the long one, with its gold hem and flames
    P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.085)&(np.abs(P[:,0])<.33)));H=.765;lav=g.fabric(1250,1450,1400,1560,size=60)
    def hem(c):
        m=c.poly([(-10,H-.2),(200,H-.2),(200,H+.034),(-10,H+.034)]+[]);c.put(m,gold,up=.5);c.ink(m,1.,dark(gold))
        for x in(30,75,120,165):
            m=c.poly([(x-7,H+.030),(x-2.2,H+.055),(x,H+.100),(x+2.2,H+.055),(x+7,H+.030)]);c.put(m,gold,up=.5)
        m=c.poly([(-10,1.092),(200,1.092),(200,1.116),(-10,1.116)]);c.put(m,gold,up=.8);c.ink(m,1.,dark(gold))
        m=c.poly([(26,1.2),(30,1.2),(30,.5),(26,.5)]);c.put(m,gold,up=.5)
    a.skirt(white,H,front=.09,back=.135,top=1.118,name='coat',span=(27.,180.),flare=.12,lift=.013,pleats=8,depth=.004,on=[(D,0)],ppm=700,decos=[a.pleats(8,1.04,H+.05,(150,150,176)),hem])
    a.drop([27,45,85,88,30,33,34,38,41,46,47,49]);a.charm([3,86,68,69],group=True,bone={'Jnt_C_Hip':1.})   # the pendant hangs from the belt as one thing; its long tassels stood out stiffly over the thighs
