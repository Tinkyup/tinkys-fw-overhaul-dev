"""CD_023y: the black skirt short, with the violet drops and the wine-red chain of the long one along its hem; the violet drape, the bows and all her beads as they were; black riding shorts with a violet edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Keep')[1];a.drop([0,4],K);a.drop([i for i in range(a.pc(K).max()+1) if (a.pc(K)==i).any() and g.e.sh[K]['P0'][a.pc(K)==i,1].mean()<.98 and np.abs(g.e.sh[K]['P0'][a.pc(K)==i,0]).max()<.12 and g.e.sh[K]['P0'][a.pc(K)==i,2].mean()>.08],K)
    for n in [x for x in g.e.sh if 'CDAcc' in x and 'hadow' not in x]:
        O=g.e.sh[n]['P0'];q_=a.pc(n);a.drop([i for i in range(q_.max()+1) if (q_==i).any() and O[q_==i,1].max()<1.0 and np.abs(O[q_==i,0]).max()<.12 and O[q_==i,2].mean()>.05 and O[q_==i,1].min()>.5],n)
    # the bead net before her: its own joints threw it off the lap
    black=g.fabric(1400,1180,1700,1420,size=140);vio=g.fabric(1100,120,1200,300,size=80);bd=g.cut(1168,1550,2016,2030);H=.735
    a.shorts(black,decos=[a.ring(.786,4,vio),a.seam(90),a.seam(270)])
    q=g.e.sh[D];pc=a.pc();sm=[0]+[i for i in range(pc.max()+1) if (pc==i).any() and q['P0'][pc==i,1].min()>.50 and q['P0'][pc==i,1].max()<1.0];v=np.flatnonzero(np.isin(pc,sm)&(q['P0'][:,1]<.95));q['P'][v,1]=np.interp(q['P0'][v,1],[.70,.95],[.80,.95]);q['done'][v]=True   # the drape ends above the saddle
    wine=g.fabric(1210,1800,1240,1840,size=16).dyed((150,52,72))
    def hem(c):
        for x in np.arange(0,190,15.):
            t=np.linspace(0,1,14);w=3.4*np.sin(np.pi*t)**.8*(1-.45*t);l=np.r_[np.c_[x-w,H+.048+.085*t],np.c_[x+w,H+.048+.085*t][::-1]];m=c.poly(l);c.put(m,vio,up=.8);c.ink(m,1.1,(30,12,40))
            t=np.linspace(0,2*np.pi,20);m=c.poly(np.c_[x+7.5+2.2*np.sin(t),H+.019+.007*np.cos(t)]);c.put(m,wine,up=.8)
        m=c.line([(x,H+.038+(.007 if i%2 else -.007)) for i,x in enumerate(np.arange(-15,200,7.5))],3.4);c.put(m,wine,up=.7)
    S=[a.skirt(black,H,front=.05,back=.125,top=1.09,on=[],over=[0],flare=.14,lift=.004,decos=[hem,a.ring(H+.004,4,vio)])]
    a.drop([*range(39,50),*range(206,216)])   # the two strings that hung to the knees between the legs
    pk=a.pc(K);P=g.e.sh[K]['P0'];a.charm([i for i in range(pk.max()+1) if (pk==i).any() and np.ptp(P[pk==i],axis=0).max()<.05],K)   # each bead of the net keeps its shape
    a.asis([i for i in sm if i and i not in range(39,50) and i not in range(206,216)],out=.014,parts=S,gap=.004)   # the strings of beads at the hips whole, over the skirt
