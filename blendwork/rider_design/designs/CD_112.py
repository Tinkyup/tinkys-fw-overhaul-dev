"""CD_112: the cape ends above the saddle (capelist.py); the tower shields on the greaves, which went into the horse's neck, are narrower and end at the knee; everything else is its own"""
from atelier import *
def shields(g,wide=.56,up=.30,down=.86):
    """the shields hang on the shins in the shape PartsA, held in the frame of the shin itself: x along it, y before it, z across; left and right turned round"""
    for n in [k for k in g.e.sh if 'PartsA' in k]:_shields(g,n,wide,up,down)
def _shields(g,n,wide,up,down):
    a=A(g);q=g.e.sh[n];P=q['P0'];X=q['P'];pc=a.pc(n);nm=np.array([str(b) for b in q['bone']]);R=np.char.startswith(nm[q['I'][np.arange(len(P)),q['W'].argmax(1)]],'Jnt_R');s=np.where(R,1.,-1.);x,y=P[:,0]*s,P[:,1]*s
    for i in range(pc.max()+1):
        v=pc==i
        if not v.any():continue
        c=np.array([x[v].mean(),y[v].mean(),P[v,2].mean()]);big=np.ptp(P[v],0).max()>.05
        if c[1]<.12:continue   # hinges and arms
        f=lambda t:np.where(t>0,t*up,t*down);X_=f(x[v]) if big else x[v]-c[0]+f(c[0]);X[v,0]=X_*s[v];X[v,2]=(P[v,2]*wide if big else P[v,2]-c[2]+c[2]*wide)-s[v]*.022   # outwards, away from the horse
    q['done'][:]=True;q['rigid']=True;g._bg=None
def build(g):
    shields(g);a=A(g)
    g.last=[*getattr(g,'last',[]),lambda:a.lap([21],y0=.98,out=.010,narrow=0)]   # the dark tabs hang short before the belly: they stood out over the saddle like boards
    g.last.append(lambda:a.asis([9,10,17,18,19,20]))   # the two halves of the leg armour touch between the ankles on foot and had been sewn together: in the saddle a long strip stretched from leg to leg (2026-12-30)
