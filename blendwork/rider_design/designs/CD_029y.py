"""CD_029y: the cape ends above the saddle (capelist.py); everything else is its own"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]<.86)&(P[:,2]<-.09)&(np.abs(P[:,0])<.17)))   # the strips in the middle behind went through the saddle: only their ends came out of it
    q=g.e.sh[D];W=g.e.on(D,'LegUp|Knee')if 0 else None;g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]>.86)&(P[:,0]>.12)))   # the root of the strips came through the hip armour on a galloping horse
    a.drop([54,59])   # the thigh plates came through it too
    g.bare(.80,1.06)
    for n,q in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=q['P0'];X=q['P'];v=np.flatnonzero((P[:,1]>.86)&(P[:,1]<1.18)&(np.abs(P[:,0])<.36)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.034*np.clip((1.18-P[v,1])/.06,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the flank came through where the hip armour is pinched by the raised thigh
    for n in [x for x in g.e.sh if 'Body' in x and 'hadow' not in x]:g.e.cover(n,np.flatnonzero((a.pc(n)>0)&(g.e.sh[n]['P0'][:,1]>np.where(g.e.sh[n]['P0'][:,2]>-.02,.72,.78))&(np.abs(g.e.sh[n]['P0'][:,0])<.30)&(g.e.on(n,'Leg')>.2)))   # the raised thigh came through the hip armour
    q=g.e.sh[D];P=q['P0'];X=q['P'];pc=a.pc();t=np.exp(-(X[:,0]/.17)**4)*np.clip((P[:,1]-.60)/.04,0,1)*np.clip((1.16-P[:,1])/.12,0,1);v=np.flatnonzero((P[:,2]<-.12)&(t>.01)&(P[:,1]<1.2)&(P[:,1]>.60));X[v,2]+=(.055+.035*np.clip((1.0-P[v,1])/.10,0,1))*t[v]+.045*np.clip((.98-P[v,1])/.10,0,1)*np.exp(-(X[v,0]/.24)**4)*np.clip((P[v,1]-.60)/.04,0,1);X[v,1]+=.105*np.clip((.99-P[v,1])/.22,0,1)*np.exp(-(X[v,0]/.21)**4)*np.clip((-.10-P[v,2])/.04,0,1);q['done'][v]=True   # flat behind, its rim in a shallow arch: the back of the Ornius saddle came through the hip armour
    q=g.e.sh[D];g.e.cover(D,np.flatnonzero((a.pc()!=3)&(q['P0'][:,1]<.88)&(q['P0'][:,2]<-.07)&(np.abs(q['P0'][:,0])<.13)&(g.e.on(D,'Leg')<.5)))   # the fur strips in the middle behind came out through the saddle
    g.last=[*getattr(g,'last',[]),lambda:a.lap(list(range(15)),sh=g.e.named('Keep')[0],y0=.99,k=.55,tilt=.42,out=.026,at=.10,narrow=.08)]   # the studded apron whole over the lap
    g.nounder=True   # the studs belong on the apron
    from CD_112 import shields;shields(g)   # the tower shields on the greaves went into the horse's neck
    a.closed(0,lo=.80,hi=1.0,f=a.clothof(0,.70,.95).dyed((58,44,40)))   # under the hip armour the body was open: short dark breeches
    P_=g.e.sh[D]['P0'];g.e.cover(D,np.flatnonzero((a.pc()==0)&(P_[:,2]>.03)&(P_[:,1]<.80)))   # the ends of the strips before stood up in shreds over the lap
