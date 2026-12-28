"""CD_164: his own red panel trousers (owner, 2026-12-28: "redo for lind keeping existing design"): wide and straight, the dark hem with its full row of spades and staples, the dark inner side showing between the
panels, over the green leather leggings with their white cuff; the hem ends on the shin, clear of saddle and stirrup, and he wears shoes of the leggings' leather for riding"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[9,10,5]});a.drop([9,10])
    red=g.fabric(200,1720,420,1880,size=110).dyed(k=1.12);green=g.fabric(1320,280,1500,430,size=90);black=g.fabric(80,1190,900,1370,size=100).dyed((38,46,44));band=a.lines(12,1420,496,1612,tol=45);H=.375
    wide=lambda y,q,o:np.interp(y,[H,.50,.70,.90,1.02],[.040,.034,.024,.013,.007])*(1-.55*np.clip(np.cos(np.radians(np.asarray(q)-270)),0,1)**1.5)+.35*np.clip(o,0,.012)
    inner=a.field([(232,1.02),(308,1.02),(303,H-.03),(237,H-.03)],black,(2.4,red.dyed(k=.45)))
    dark_=a.field([(-140,H+.040),(320,H+.040),(320,H-.03),(-140,H-.03)],black)
    tr=a.pants('straight',red,hem=H,folds=.35,ease=wide,decos=[a.pleats(10,.98,H+.16,(110,4,20)),dark_,a.frieze(band,H+.150,H+.010,n=2,r=.110),a.ring(H+.012,2.6,red)])
    b=a.shoes('soft',green,k=1.1,top=.125);g.inside(b,D,[5],gap=.004,wide=2)
    P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==5)&(P[:,1]>.62)))   # the green leggings showed at the seat beside the red cloth
    q=g.e.sh[D];pc=a.pc();v=np.flatnonzero(np.isin(pc,[7,11,33,34,35])&(P[:,1]<1.14)&(P[:,2]>.05));t=np.clip((1.14-P[v,1])/.06,0,1);X=q['P'];X[v,2]+=.010*t+.012*(pc[v]==7)*t;X[v,1]+=.03*t*np.clip((1.06-P[v,1])/.1,0,1);w=t*.8;n0=np.array([str(x) for x in q['bone']])
    W={}
    for c in range(q['W'].shape[1]):
        for b in np.unique(q['I'][v,c]):W[n0[b]]=W.get(n0[b],0)+np.where(q['I'][v,c]==b,q['W'][v,c],0)*(1-w)
    W['Jnt_C_Hip']=W.get('Jnt_C_Hip',0)+w*.75;W['Jnt_C_Spine1']=W.get('Jnt_C_Spine1',0)+w*.25;g.hang(D,v,W)   # the plate with its red flap keeps its shape over the lap
    a.asis([33,34,35],out=.006,parts=[tr],gap=.003)   # the green flaps lie on the trousers
