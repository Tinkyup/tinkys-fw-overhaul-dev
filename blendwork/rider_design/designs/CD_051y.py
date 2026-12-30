"""CD_051y: his own black tunic with its strapwork over the cream skirt with its row of meanders, the ribbons and cords, laid over the seated legs, the waist as on foot; full black riding trousers with the same meanders, bound at the shin with taupe gaiters and yellow cords"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[0]});K=g.e.named('Keep')[0]
    a.drop([0])
    bl=g.fabric(180,1100,400,1300,size=110);fret=g.cut(62,1888,274,2026);pale=g.fabric(1720,1620,1960,1980,size=110);tau=g.fabric(770,930,980,1180,size=80);yel=g.fabric(1500,40,1560,360,size=40);ln=g.fabric(720,860,920,885,size=30)
    p=a.pants('baggy',bl,hem=.42,decos=[a.frieze(fret,.575,.460,n=3,r=.095),a.ring(.578,5,ln),a.ring(.457,5,ln),a.seam(92,ink=(16,16,18))])
    a.tube('gaiter',tau,.45,.165,[a.wraps((104,86,80),8,.40,.20),a.ring(.437,5,yel),a.ring(.425,3,yel)],out=lambda y,q,o:np.interp(y,[.165,.20,.43,.45],[.004,.0075,.0085,.010]))
    q=g.e.sh[K];P0=np.asarray(edit(g.m).sh[K]['P0'],float);F=g.e.faces(K,0);F=F[a.pc(K)[F[:,0]]==0];t=P0[F];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);c=t.mean(1);r=np.hypot(c[:,0],c[:,2]);an=np.arctan2(c[:,0],c[:,2]);inw=(n*c*[1,0,1]).sum(1)<0   # the wrap in front is two cloths thick with a lining: laid over the lap the inner ones came through as black shreds
    from scipy.spatial import cKDTree
    smp=np.concatenate([(t*np.array(w)[None,:,None]).sum(1) for w in((1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45))]);own=np.tile(np.arange(len(F)),7);key=lambda X:np.c_[np.arctan2(X[:,0],X[:,2])*.16,X[:,1]];ok=~inw[own];T=cKDTree(key(smp[ok]));R=np.hypot(smp[ok][:,0],smp[ok][:,2]);nb=T.query_ball_point(key(c),.014);under=np.array([len(b)>0 and R[b].max()>x+.0035 for b,x in zip(nb,r)]);z=(np.abs(an)<1.2)&(c[:,1]>.87)&(inw|under)
    top=np.setdiff1d(np.unique(F[z]),np.unique(F[~z]));print('  wrap: inner cloth left out',len(top));g.e.cover(K,top)
    a.mine(pale,([1],dict(sh=K,y0=1.05,low=.66,fold=True)),([0],dict(sh=K,y0=1.06,low=.66,fold=True,out=.026,relief=0.,lining=False)),H=.68,front=.11,back=.27)
    a.charm([48,54,57],group=True)
    a.asis([6]);a.charm([60,69,75,80,93,94,95,112,119,126,133],group=True);a.charm([62,66,76,79,89,90,91,111,118,121,132],group=True)   # his sheath stays straight; the knots with their tassels whole
    a.charm([68,70,71,102],group=True)   # the yellow ribbon of the sheath: one end was caught in the tunic and pulled into a sail
    a.follow([26,27,49,50,51,52,53,136,137,97,98,99,100,101,103,108,109],(K,1),size=.8)   # the yellow tassels with their knots whole on the lower skirt
