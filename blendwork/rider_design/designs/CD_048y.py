"""CD_048y: her own teal skirt with the white drape over it and the coral panel, for the saddle, joined at the golden belt as on foot; navy riding shorts of the cloth of her armbands; the gold frames at her hips smaller, clear of the thighs, as one piece with the hip"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;n=next(x for x in g.e.sh if 'Dress_PartsB' in x and 'hadow' not in x);pc=a.pc(n);x=np.array([abs(g.e.sh[n]['P0'][pc==i][:,0]).mean() if (pc==i).any() else 0 for i in range(pc.max()+1)])
    a.drop([21,22])
    teal=g.fabric(820,900,1000,1000,size=60) if 0 else g.fabric(1000,960,1200,1040,size=60);wh=g.fabric(1290,370,1330,560,size=26).dyed((246,226,224));cor=g.fabric(420,100,560,240,size=50);sc=g.cut(1345,76,1895,128);kn=g.cut(806,1035,1196,1262,only=((128,140,134),46),soft=20);fig=g.cut(1900,190,2024,686,only=((168,62,36),40),soft=18);sh=(176,150,160);H=.735
    navy=g.fabric(1080,1400,1200,1460,size=50);a.shorts(navy,decos=[a.ring(.786,5,cor),a.seam(90),a.seam(270)])
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==0)&(q['P0'][:,1]<1.115));q['drop'][v]=9;q['done'][v]=True   # the long gown gathered up stood off the hips (owner, 2026-12-30: "bulging"): made anew, straight from under the golden belt
    ink=dark(teal,.55);wi=dark(wh,.45);gr=teal.dyed((122,140,136));knot=g.cut(904,1056,1155,1236,key=(48,122,114),tol=26,soft=20);pan=g.cut(1886,170,2036,760)
    # the teal skirt open in front over the white one, the white drape on the hips and the coral panel: each a cloth of its own with a free edge, as on foot (owner, 2026-12-30: "still rolled up or not flowing naturally")
    low=lambda x:.792+.11*np.clip((58-np.asarray(x,float))/46,0,1)**1.8+.060*np.clip((np.asarray(x,float)-88)/52,0,1);lo=.792
    def teald(c):
        a.foldshade(lo,top=1.10,k=.55,col=(.50,.60,.60))(c)
        l=c.line([(20,1.12),(23,1.00),(30,.95),(44,.93),(52,.90),(58,lo+.04)],6);c.put(l,gr,up=.3)   # the grey band down the front edge
        c.stamp(knot,[(80,lo+.135),(118,lo+.135),(118,lo+.030),(80,lo+.030)],relief=.4)
        for z in range(9):x0=-6+z*22;c.stamp(sc,[(x0,lo+.024),(x0+22,lo+.024),(x0+22,lo),(x0,lo)],relief=.5)   # the coral border along the hem
        c.ink(c.poly([(-9,lo+.024),(190,lo+.024),(190,lo-.03),(-9,lo-.03)]),1.1,dark(cor))
    a.gown(teal,top=1.14,hem=low,folds=(22,41,60,80,100,120,140,160,180),amp=.010,out=.98,lip=.006,lift=.003,span=(14.,180.),decos=[teald],name='skirt')
    hip=lambda x:.925+.13*np.clip((70-np.asarray(x,float))/52,0,1)**1.4+.070*np.clip((np.asarray(x,float)-85)/60,0,1);hl=.925
    dr=g.cut(1245,336,1668,652,key=(188,188,188),tol=16,soft=14)
    def swag(c):c.stamp(dr,[(165,1.15),(165,hl-.012),(16,hl-.012),(16,1.15)],relief=.6);c.groove(c.line([(-9,hl+.008),(190,hl+.008)],1.6),.5,wi)   # the folds of her own drape
    a.gown(wh,top=1.145,hem=hip,folds=(24,48,74,100,126,152,180),amp=.0035,out=.955,lift=.006,early=.018,span=(20.,180.),decos=[swag],name='skirt2')
    def panel(c):
        c.stamp(pan,[(-14,1.10),(14,1.10),(14,.812),(-14,.812)],relief=.5);c.ink(c.line([(-13.2,1.2),(-13.2,.80)],2),1.,dark(cor,.5));c.ink(c.line([(13.2,1.2),(13.2,.80)],2),1.,dark(cor,.5))
    a.gown(cor,top=1.145,hem=lambda x:.805+.0022*np.asarray(x,float),folds=(),out=.99,lift=.008,span=(0.,14.),droop=.4,decos=[panel],name='skirt3')
    a.frame(np.flatnonzero(x>.09),(.15,1.09,.01),.62,25,sh=n)
    a.drop([3,70,11,12,41,42,83])   # the white points of the stockings lay loose in the bent knees
    for k in([58,72,74,89,90,91,94],[57,76,77,99,100,101,102],[62,80,81,105,106,109,110]):a.charm(k,group=True,move=(0,-.004,-.020))   # each tassel whole, knot and all
    a.drop([59,61,73,75,78,79,92,93,95,96,103,104,107,108])   # the two dark tassels before: they ran through the raised skirt
