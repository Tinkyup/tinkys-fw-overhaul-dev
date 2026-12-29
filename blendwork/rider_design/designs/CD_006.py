"""CD_006: his own white coat, whole, ends on the thigh with its gold hem, plum breeches with the pointed bands of his stole, ram's-horn guards on the knees and white boots with gold under the anklets"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0,1]});g.crop(D,[1],1.0);
    plum=g.fabric(560,1700,680,1900,size=70);white=g.fabric(1180,1300,1290,1410,size=90);gold=g.fabric(980,1960,1060,2030,size=50);cream=g.fabric(1790,1880,1830,1990,size=30)
    medal=g.cut(936,280,1200,548)
    p=a.pants('regular',plum,hem=.40,decos=[a.zig(4,.760,.680,17,cream),a.zig(4,.715,.635,7,cream),a.stripe(90,16,gold,y1=.74,edge=(2.5,cream)),a.seam(270)])
    b,t,c,*_=a.boots(white,.44,[a.band(.016,.010,.40,.15,plum,(3.,gold)),a.zig(4,.36,.31,6,gold)],cuff=(gold,.045,[a.ring(.437,3,cream),a.ring(.402,3,cream)]));a.drop(a.find(.05,.35))
    a.knee('disc',cream,w=.050,y0=.598,lines=[(0,4,gold)],stamps=[(medal,.548,.088)])
    a.over([10,38,41,86,90,3]);a.front(plum,.050,1.02,.85,lines=[],more=lambda c:[a.vee(c,.955,-.045,20,cream,w=.06),a.vee(c,.905,-.045,8,cream,w=.06)])
    q=g.e.sh[D];m=g.e.sh[g.e.named('Mant')[0]];v=np.flatnonzero((a.pc()==6)&(q['P'][:,1]<1.30));T=cKDTree(m['P']);d,i=T.query(q['P'][v],k=12);z=m['P'][i][...,2].min(1);q['P'][v,2]=np.minimum(q['P'][v,2],z-.004*np.clip((1.30-q['P'][v,1])/.1,0,1));q['done'][v]=True   # the plum band lies on the cloak all the way down
    v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.02));g.e.cover(D,v)
    # his own coat, whole, only shorter below the waist band, with the gold border of its hem
    v=np.flatnonzero((a.pc()==0)&(q['P0'][:,1]>.80)&(np.abs(q['P0'][:,0])<.36));nm=np.array([str(b) for b in q['bone']]);leg=np.array(['Leg' in b for b in nm]);W={b:np.where(q['I'][v]==j,q['W'][v],0).sum(1) for j,b in enumerate(nm) if not leg[j] and (q['I'][v]==j).any()}
    W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+(q['W'][v]*leg[q['I'][v]]).sum(1);g.e.weigh(D,v,{b:x for b,x in W.items() if np.max(x)>1e-4})   # the coat's waist goes with the hip: with the thigh's share it folded into itself over the raised leg
    g.e.cover(D,np.flatnonzero((a.pc()==1)&(g.e.sh[D]['P0'][:,1]<1.12)&(g.e.sh[D]['P0'][:,2]<.06)))   # the robe under the coat: it came through at the hips
    a.mine(white,([0],dict(y0=1.09,low=.46,band=.09,relief=.35,mid=.11,lining=False,where=np.abs(g.e.sh[D]['P0'][:,0])<.42)),H=.59,front=.16,back=.34,flare=.22)
    a.drop([27,45,85,88,30,33,34,38,41,46,47,49]);a.charm([3,86,68,69],group=True,bone={'Jnt_C_Hip':1.})   # the pendant hangs from the belt as one thing; its long tassels stood out stiffly over the thighs
    g.last=[*getattr(g,'last',[]),lambda:a.asis([1,8,12,13,22,23,92],out=.022)]   # the winged clasp with its rays as the game made it
    g.ironed={}   # one line from the belt over the lap
