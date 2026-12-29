"""CD_048y: her own teal skirt with the white drape over it and the coral panel, only shorter, joined at the golden belt as on foot; white riding shorts; the gold frames at her hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.drop([21,22])
    teal=g.fabric(820,900,1000,1000,size=60) if 0 else g.fabric(1000,960,1200,1040,size=60);wh=g.fabric(1290,370,1330,560,size=26).dyed((246,226,224));cor=g.fabric(420,100,560,240,size=50);sc=g.cut(1345,76,1895,128);kn=g.cut(806,1035,1196,1262,only=((128,140,134),46),soft=20);fig=g.cut(1900,190,2024,686,only=((168,62,36),40),soft=18);sh=(176,150,160);H=.735
    a.shorts(wh,decos=[a.ring(.786,5,cor),a.seam(90),a.seam(270)])
    a.mine(teal,([0],dict(out=.008,y0=1.06,relief=.6,low=lambda d,s:.46-.30*np.clip((110-np.abs((d+180)%360-180))/50,0,1),fold=True)),H=.62,front=.06,back=.21,flare=.22)
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.drop([11,12,41,42,83])   # the white points of the stockings lay loose in the bent knees
    for k in([58,72,74,89,90,91,94],[57,76,77,99,100,101,102],[62,80,81,105,106,109,110]):a.charm(k,group=True,move=(0,-.004,-.020))   # each tassel whole, knot and all
    for x in(-1,1):a.charm([i for i in(59,61,73,75,78,79,92,93,95,96,103,104,107,108) if g.e.sh[D]['P0'][a.pc()==i,0].mean()*x>0],group=True,move=(0,0,.030))   # the two dark tassels of the lacing before, whole
    a.forward(y0=1.0,k=.38,tilt=.44)   # the front panel whole over the lap
