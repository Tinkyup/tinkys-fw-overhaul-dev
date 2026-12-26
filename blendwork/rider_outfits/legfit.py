"""The new trousers on the body's own legs (owner, 2026-12-25: "EACH UNIT HAS A BODY TYPE MODEL AND THEIR LEGS SIZE SHOULD EXACTLY MATCH THEIR BODY TYPE").
bodyleg.json: kind {outfit: sex + 体格 of AssetTable.bin}, leg {kind: distance in mm of the bare leg's skin from the line hip, knee, ankle, by height (.08 + .02 i) and direction (10 degrees
each, 0 front, 90 outside)}, the median of the bare legs of all vanilla outfits of that body type. Every trouser vertex goes to that distance plus the cloth's thickness: never thinner than the leg, never wider."""
import json,os
import numpy as np
from scipy.spatial import cKDTree
B=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'bodyleg.json')))
THICK=.006
def skin(kind,y,a):
    """distance of the skin at the heights y and directions a (degrees)"""
    T=np.array(B['leg'][kind])/1000;f=np.clip((y-.08)/.02,0,len(T)-1.001);i=f.astype(int);u=f-i;g=(a%360)/10;j=g.astype(int)%36;v=g-np.floor(g);h=lambda i:T[i,j]*(1-v)+T[i,(j+1)%36]*v;return h(i)*(1-u)+h(i+1)*u
def axis(e,y):
    X=np.stack([e.X['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]);return [np.interp(y,X[:,1],X[:,i]) for i in(0,2)]
def polar(e,P):
    sd=np.where(P[:,0]>=0,1,-1);cx,cz=axis(e,P[:,1]);x=P[:,0]*sd-cx;z=P[:,2]-cz;return sd,cx,cz,np.hypot(x,z),np.degrees(np.arctan2(x,z))%360
def inside(e):
    """the innermost thing round the hip and waist of the normal outfit, by height (.80 + .02 i) and direction (10 degrees), from the middle: the skin, or the cloth where the model has none"""
    k=9;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];R=np.full((18,36),9.)
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[(P[f][:,:,1].max(1)>.79)&(P[f][:,:,1].min(1)<1.16)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[f]<.1).all(1)]
        if not len(f):continue
        p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);r=np.hypot(p[:,0],p[:,2]);i=((p[:,1]-.80)/.02).round().astype(int);z=(i>=0)&(i<18)&(r>.06);np.minimum.at(R,(i[z],(np.degrees(np.arctan2(p[z,0],p[z,2]))%360/10).astype(int)%36),r[z])
    return np.maximum(np.maximum(R,np.roll(R,1,1)),np.roll(R,-1,1))
def waist(e,V):
    """the top of new trousers lies on the body: it stood off like a ring where the belt is narrower"""
    R=inside(e)
    for n,v in V:
        q=e.sh[n];P=q['P'][v];r=np.hypot(P[:,0],P[:,2]);y=P[:,1];i=np.clip(((y-.80)/.02).round().astype(int),0,17);L=R[i,(np.degrees(np.arctan2(P[:,0],P[:,2]))%360/10).astype(int)%36]+THICK;t=np.clip((y-.90)/.05,0,1);g=np.where((y>.90)&(L<8)&(r>L),(1-t)+t*L/np.maximum(r,1e-6),1.);P[:,0]*=g;P[:,2]*=g;q['P'][v]=P
def fit(e,sel={}):
    kind=B['kind'][e.m];s_=lambda y:(lambda t:t*t*(3-2*t))(np.clip((y-.80)/.12,0,1))
    V=[(n,np.setdiff1d(np.fromiter(q['newn'],int),np.fromiter(q.get('trim',[]),int))) for n,q in e.sh.items() if q.get('newn') and 'hadow' not in n];V=[(n,v) for n,v in V if len(v)];lo=9.
    for n,v in V:
        q=e.sh[n];P=q['P'][v].copy();sd,cx,cz,r,a=polar(e,P);k=skin(kind,P[:,1],a)+THICK;t=s_(P[:,1]);R=k*(1-t)+np.maximum(r,k)*t;mid=np.abs(P[:,0])<.003
        x=np.maximum(cx+R*np.sin(np.radians(a)),.002);P[:,0]=np.where(mid&(P[:,1]>.83),P[:,0],sd*x);P[:,2]=cz+R*np.cos(np.radians(a));q['P'][v]=P;lo=min(lo,P[:,1].min())
    waist(e,V)
    # legwear of its own under them: what lies close to the skin (stockings, wraps) goes as far as the trousers reach; boots stay whole, and the trousers end inside them
    boot={}
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        P=q['P0'];y=P[:,1];body='Body' in n or 'Gradation' in n;v=np.flatnonzero((e.on(n,r'Leg|Hip|Thigh|Knee|Foot')>.6)&(e.on(n,r'Leg')>.2)&(y>lo+.02)&(y<.86))
        if body:v=np.union1d(v,np.flatnonzero((y>max(.60,lo+.02))&(y<.89)&(np.abs(P[:,0])<.2)&(np.abs(P[:,2])<.2)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')<.1)))
        pc=e.lodpieces(n)
        if n in sel:v=v[~np.isin(pc[v],np.unique(pc[sel[n]]))]
        if q.get('newn'):v=v[~np.isin(v,np.fromiter(q['newn'],int))]
        if not len(v):continue
        if body:w=v
        else:
            _,_,_,r,a=polar(e,P[v]);d=r-skin(kind,y[v],a);w=[]
            for i in np.unique(pc[v]):
                k=pc[v]==i;m=np.median(d[k])
                if m<THICK+.004 or (d[k]<THICK).all():w.append(v[k])
                elif np.ptp(P[v[k]],axis=0)[1]>.05 and k.sum()>40:boot.setdefault(n,[]).append(v[k])
            w=np.concatenate(w) if w else np.zeros(0,int)
        if len(w):
            if 'hold' in q:q['hold'][w]=False
            e.cover(n,w)
    if not boot:return
    # how high each boot closes round the leg
    C={s:np.full((50,18),np.nan) for s in(1,-1)}
    for n,l in boot.items():
        P=e.sh[n]['P0'];k=np.zeros(len(P),bool);k[np.concatenate(l)]=True;f=e.faces(n,0);f=f[k[f].all(1)&e.kept(n,0)]
        if not len(f):continue
        g=(np.stack(np.meshgrid(*[np.arange(6)]*2),-1).reshape(-1,2)+1/3)/6;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];S=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);sd,_,_,r,a=polar(e,S)
        for s in(1,-1):k=sd==s;i=np.clip((S[k,1]/.02).astype(int),0,49);j=(a[k]/20).astype(int)%18;np.fmin.at(C[s],(i,j),r[k])
    for s in(1,-1):
        c=np.isfinite(C[s]).mean(1)>.85;top=0
        for i in range(int(lo/.02)+1,50):   # closed all the way up from the hem
            if c[i]:top=(i+1)*.02
            elif top and i*.02>top+.03:break
            elif not top and i*.02>lo+.12:break
        if not top:continue
        print(e.m,'the trousers end in the boot at %.2f'%top)
        for n,v in V:
            q=e.sh[n];w=v[(q['P'][v,0]*s>=0)&(q['P'][v,1]<top)];P=q['P'][w];_,cx,cz,r,a=polar(e,P);R=C[s][np.clip((P[:,1]/.02).astype(int),0,49),(a/20).astype(int)%18]-.004;R=np.where(np.isfinite(R),np.minimum(r,R),r)
            g=R/np.maximum(r,1e-6);P[:,0]=s*(cx+(P[:,0]*s-cx)*g);P[:,2]=cz+(P[:,2]-cz)*g;q['P'][w]=P;z=np.zeros(len(q['P']),bool);z[w[q['P'][w,1]<top-.05]]=True
            for l in q.get('add',{}):q['add'][l]=[x for x in q['add'][l] if not z[list(x)].any()]
