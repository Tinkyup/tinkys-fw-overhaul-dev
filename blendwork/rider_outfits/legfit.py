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
def inside(e,wide=True,cloth=False):
    """the innermost thing round the hip and waist of the normal outfit, by height (.80 + .02 i) and direction (10 degrees), from the middle: the skin, or the cloth where the model has none"""
    k=9;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];R=np.full((18,36),9.)
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        if cloth and 'Body' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[e.kept(n,0)] if cloth else f;f=f[(P[f][:,:,1].max(1)>.79)&(P[f][:,:,1].min(1)<1.16)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[f]<.1).all(1)]
        if not len(f):continue
        p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);r=np.hypot(p[:,0],p[:,2]);i=((p[:,1]-.80)/.02).round().astype(int);z=(i>=0)&(i<18)&(r>.06);np.minimum.at(R,(i[z],(np.degrees(np.arctan2(p[z,0],p[z,2]))%360/10).astype(int)%36),r[z])
    return np.maximum(np.maximum(R,np.roll(R,1,1)),np.roll(R,-1,1)) if wide else np.minimum(np.minimum(R,np.roll(R,1,1)),np.roll(R,-1,1))
def waist(e,V):
    """the top of new trousers lies on the body: it stood off like a ring where the belt is narrower"""
    from scipy.ndimage import grey_closing
    R=grey_closing(inside(e),(5,1));T=inside(e,False,True)   # closed: a dent of 2 cm across the seat of three outfits read as two bulges
    for n,v in V:
        q=e.sh[n];P=q['P'][v];r=np.hypot(P[:,0],P[:,2]);y=P[:,1];i=np.clip(((y-.80)/.02).round().astype(int),0,17);j=(np.degrees(np.arctan2(P[:,0],P[:,2]))%360/10).astype(int)%36;L=np.minimum(R[i,j]+THICK,np.where(y>.93,T[i,j]-.003,9));t=np.clip((y-.90)/.05,0,1);g=np.where((y>.90)&(L<8)&(r>L),(1-t)+t*L/np.maximum(r,1e-6),1.);P[:,0]*=g;P[:,2]*=g;q['P'][v]=P
def skindown(e,y0):
    """the bare back of the model ends above the waist of new trousers, under the skirt that is gone: its lower edge goes down to y0, inside them"""
    n=e.named('Body')[0];q=e.sh[n];P=q['P0'];m=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();N=[(e.sh[x]['P'][v]) for x,v in ((x,np.fromiter(r['newn'],int)) for x,r in e.sh.items() if r.get('newn') and 'hadow' not in x)]
    X=np.concatenate(N);X=X[np.abs(X[:,1]-y0)<.012];ang=lambda p:np.degrees(np.arctan2(p[:,0],p[:,2]))%360;ax=ang(X);rx=np.hypot(X[:,0],X[:,2]);tot=0
    for l in range(len(e.S[n][2])):
        f=e.faces(n,l);g=m[f];E=np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);u,c=np.unique(E,axis=0,return_counts=True);b=np.unique(u[c==1]);v=np.unique(f);v=v[np.isin(m[v],b)&(P[v,1]>y0+.004)&(P[v,1]<y0+.09)&(P[v,2]<.02)&(np.abs(P[v,0])<.19)]
        for i in v:
            a=ang(P[i:i+1])[0];k=np.abs((ax-a+180)%360-180)<12
            if not k.any():continue
            r=rx[k].min()-.008;s=np.radians(a);q['P'][i]=[r*np.sin(s),y0,r*np.cos(s)];q['done'][i]=True;tot+=1
    print(e.m,'skin down',tot)
def bend(e,V):
    """where the model has the bare leg, new trousers bend exactly as it does: with weights of their own the thigh came through them in the saddle"""
    A=[]
    for n,q in e.sh.items():
        if 'Body' not in n or 'hadow' in n:continue
        P=q['P0'];b=np.unique(e.faces(n,0));b=b[(P[b,1]>.10)&(P[b,1]<.92)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[b]<.05)];A.append((n,b))
    A=[x for x in A if len(x[1])>50]
    if not A:return
    X=np.concatenate([e.sh[n]['P0'][b] for n,b in A]);names=sorted({str(x) for n,b in A for x in e.sh[n]['bone'][np.unique(e.sh[n]['I'][b][e.sh[n]['W'][b]>.01])]}&set(e.pal));M=np.zeros((len(X),len(names)));o=0
    for n,b in A:
        q=e.sh[n];nm=q['bone'][q['I'][b]]
        for j,x in enumerate(names):M[o:o+len(b),j]=np.where(nm==x,q['W'][b],0).sum(1)
        o+=len(b)
    t=cKDTree(X)
    if 'Jnt_C_Hip' in names:M[:,names.index('Jnt_C_Hip')]*=np.clip((X[:,1]-.70)/.10,0,1);M/=np.maximum(M.sum(1,keepdims=True),1e-6)   # CD_113's bare legs, never seen, hang on the hip by a fifth down to the ankle: the knee broke
    for s_ in 'LR':   # and those of CD_129 and CD_131 hang on the hip's side joint all the way to the knee, not on the thigh: the thigh lay too high and the knee was pinched
        a_,b_='Jnt_%s_Hip'%s_,'Jnt_%s_Leg1'%s_
        if a_ in names and b_ in e.pal:
            if b_ not in names:names.append(b_);M=np.c_[M,np.zeros(len(M))]
            j=names.index(a_);x=np.maximum(M[:,j]-np.interp(X[:,1],[.70,.80,.95],[0,.30,.75]),0);M[:,j]-=x;M[:,names.index(b_)]+=x
    for n,v in V:
        q=e.sh[n];P=q['P'][v];d,i=t.query(P,k=6);i=np.where(np.sign(X[i,0])*np.sign(P[:,:1])<0,i[:,:1],i);g=1/np.maximum(d,1e-4)**2;g/=g.sum(1,keepdims=True);z=(d[:,0]<.022)&(P[:,1]<.88)&(np.abs(P[:,0])>.004)
        if not z.any():continue
        w=(M[i[z]]*g[z][:,:,None]).sum(1);nm=q['bone'][q['I'][v[z]]];h=np.clip((.88-P[z,1])/.08,0,1);K=sorted(set(names)|{str(x) for x in np.unique(nm)});R={k:(np.where(nm==k,q['W'][v[z]],0).sum(1))*(1-h)+(w[:,names.index(k)]*h if k in names else 0) for k in K if k in e.pal};e.weigh(n,v[z],R)
def lay(e,n,ids):
    """pieces that hung on the skirt that is gone (scales, beads, straps) are moved in until they lie on what is under them, and move with it"""
    X=[];W=[];A=[];pc=e.pieces(n);own=np.isin(pc,ids)
    for m,q in e.sh.items():
        if 'hadow' in m or 'Gradation' in m:continue
        P=q['P'];f=e.faces(m,0);f=f[e.kept(m,0)];f=np.concatenate([f,np.array(q.get('add',{}).get(0,[]),int).reshape(-1,3)]) if q.get('add',{}).get(0) else f
        if m==n:f=f[~own[f].any(1)|np.isin(f,np.fromiter(q.get('newn',{}),int)).all(1)]
        f=f[(P[f][:,:,1].max(1)>.45)&(P[f][:,:,1].min(1)<1.2)&(np.abs(P[f][:,:,0]).max(1)<.32)&(e.on(m,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[f]<.1).all(1)];g=(np.stack(np.meshgrid(*[np.arange(6)]*2),-1).reshape(-1,2)+1/3)/6;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
        X.append(np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3));W+=[(m,int(x)) for x in f[:,g.argmax(1)].ravel()]
    X=np.concatenate(X);t=cKDTree(X);q=e.sh[n]
    for i in ids:
        v=np.flatnonzero(own&(pc==i));P=q['P0'][v].copy();c=P.mean(0);sd=1 if c[0]>=0 else -1;ax=axis(e,c[1]);d=np.array([sd*ax[0]-c[0],0,ax[1]-c[2]]) if c[1]<.90 else np.array([-c[0],0,ax[1]-c[2]]);d/=np.linalg.norm(d);best=None
        for k in np.arange(0,.15,.002):
            h=t.query(P+d*k)[0].min()
            if h<.005:best=k;break
        if best is None:e.hide(n,v);print(e.m,'nothing under piece',i);continue
        P=P+d*max(best-.002,0);q['P'][v]=P;b=t.query(P)[1][np.argmin(t.query(P)[0])];m,x=W[b];w=e.sh[m];e.weigh(n,v,{str(w['bone'][w['I'][x,j]]):np.full(len(v),w['W'][x,j]) for j in range(4) if w['W'][x,j]>.01})
def tuck(e,top):
    """trousers, new or their own, reach up under the tunic to the height top and move there with the cloth that lies over them: when the rider leaned forward the tunic rose off them behind and one saw through the outfit"""
    A=[];C=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n:continue
        P=np.where(q['done'][:,None],q['P'],q['P0']);new=np.fromiter(q.get('newn',{}),int);pc=e.pieces(n).copy();pc[new]=-1;far=e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')>.1;leg=e.on(n,r'Leg|Hip|Thigh');J=[]
        for l in range(min(4,len(e.S[n][2]))):f=e.faces(n,l);f=f[e.kept(n,l)];f=f[~np.isin(f,new).any(1)];J+=[(l,i,f[pc[f[:,0]]==i]) for i in np.unique(pc[f])]+[(l,-1,np.array(q.get('add',{}).get(l,[]),int).reshape(-1,3))]
        for l,i,g in J:
            if not len(g):continue
            v=np.unique(g);p=P[v];lo,hi=p.min(0),p.max(0);w=lo[0]<-.08 and hi[0]>.08 and lo[2]<-.05 and hi[2]>.05
            if w and lo[1]<.90 and .93<hi[1]<1.125 and not far[v].any() and np.abs(p).max(0)[0]<.33 and leg[v].mean()>.5:A.append((n,i,v,g))
            elif l==0:
                k=(p[:,1]>.93)&(p[:,1]<1.25)&(np.hypot(p[:,0],p[:,2])<.26)&~far[v];C+=[(n,x) for x in v[k]]
    if not A or not C:return
    X=np.array([np.where(e.sh[n]['done'][x],e.sh[n]['P'][x],e.sh[n]['P0'][x]) for n,x in C]);t=cKDTree(X);T=inside(e,False,True)
    for n,i,v,g in A:
        q=e.sh[n];P=np.where(q['done'][:,None],q['P'],q['P0']);key=np.unique(P[v].round(4),axis=0,return_inverse=True)[1].ravel();ix=np.full(len(P),-1);ix[v]=key;E=np.sort(np.concatenate([ix[g][:,[0,1]],ix[g][:,[1,2]],ix[g][:,[2,0]]]),1);E=E[E[:,0]!=E[:,1]];u,c=np.unique(E,axis=0,return_counts=True);rim=np.isin(key,np.unique(u[c==1]));up=v[rim&(P[v,1]>max(.93,P[v,1].max()-.10))]
        if i!=-1 and len(up) and P[up,1].max()<top-.01:
            p=P[up].copy();p[:,1]=top;r=np.hypot(p[:,0],p[:,2]);j=(np.degrees(np.arctan2(p[:,0],p[:,2]))%360/10).astype(int)%36;L=T[min(int(round((top-.80)/.02)),17),j]-.004;i0=int(round((P[up,1].max()-.80)/.02))+1;ok_=np.array([(T[i0:min(int(round((top-.80)/.02)),17)+1,c]<8).all() for c in j]);p[:,1]=np.where(ok_,top,P[up,1]);s=np.where(L<8,np.minimum(1,L/np.maximum(r,1e-6)),1);p[:,0]*=s;p[:,2]*=s;q['P'][up]=p;q['done'][up]=True;P=np.where(q['done'][:,None],q['P'],q['P0'])
        z=v[P[v,1]>.96];h=np.clip((P[z,1]-.96)/.08,0,1);d,k=t.query(P[z]*[1,1,1],k=4);k=np.where(d<.06,k,k[:,:1]);G=1/np.maximum(d,.004);G/=G.sum(1,keepdims=True);R={}
        ok=d[:,0]<.06;z=z[ok];h=h[ok];k=k[ok];G=G[ok]
        if not len(z):continue
        for j in range(4):
            for y,l in enumerate(k[:,j]):
                m,x=C[l];w=e.sh[m]
                for b in range(w['W'].shape[1]):
                    if w['W'][x,b]>.01:R.setdefault(str(w['bone'][w['I'][x,b]]),np.zeros(len(z)))[y]+=w['W'][x,b]*G[y,j]*h[y]
        if any(b not in e.pal for b in R):R={b:x for b,x in R.items() if b in e.pal}
        for b in range(q['W'].shape[1]):
            nm=q['bone'][q['I'][z,b]]
            for x in np.unique(nm):R.setdefault(str(x),np.zeros(len(z)))[nm==x]+=(q['W'][z,b]*(1-h))[nm==x]
        e.weigh(n,z,{b:x for b,x in R.items() if b in e.pal})
def fit(e,sel={}):
    kind=B['kind'][e.m];s_=lambda y:(lambda t:t*t*(3-2*t))(np.clip((y-.80)/.12,0,1))
    V=[(n,np.setdiff1d(np.fromiter(q['newn'],int),np.fromiter(q.get('trim',[]),int))) for n,q in e.sh.items() if q.get('newn') and 'hadow' not in n];V=[(n,v) for n,v in V if len(v)];lo=9.;top_=max([e.sh[n]['P'][v,1].max() for n,v in V] or [.94])
    for n,v in V:
        q=e.sh[n];P=q['P'][v].copy();sd,cx,cz,r,a=polar(e,P);k=skin(kind,P[:,1],a)+THICK;t=s_(P[:,1]);R=k*(1-t)+np.clip(r,k,k+getattr(e,'hip',.02)+.05*np.clip(np.cos(np.radians(a-290)),0,1)+.05*np.clip(np.cos(np.radians(a-250)),0,1)*np.clip((P[:,1]-.84)/.06,0,1))*t;mid=np.abs(P[:,0])<.003
        x=np.maximum(cx+R*np.sin(np.radians(a)),.002);P[:,0]=np.where(mid&(P[:,1]>.83),P[:,0],sd*x);P[:,2]=cz+R*np.cos(np.radians(a));q['P'][v]=P;lo=min(lo,P[:,1].min())
    waist(e,V);bend(e,V)
    # legwear of its own under them: what lies close to the skin (stockings, wraps) goes as far as the trousers reach; boots stay whole, and the trousers end inside them
    boot={};lay_={}
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        P=q['P0'];y=P[:,1];body='Body' in n or 'Gradation' in n;v=np.flatnonzero((e.on(n,r'Leg|Hip|Thigh|Knee|Foot')>.6)&(e.on(n,r'Leg')>.2)&(y>lo+.004)&(y<.86))
        if body:v=np.union1d(v,np.flatnonzero((y>max(.60,lo+.004))&(y<max(.89,top_-getattr(e,'under',.03)))&(np.abs(P[:,0])<.2)&(np.abs(P[:,2])<.2)&(e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')<.1)))
        pc=e.lodpieces(n)
        if n in sel:v=v[~np.isin(pc[v],np.unique(pc[sel[n]]))]
        if q.get('newn'):v=v[~np.isin(v,np.fromiter(q['newn'],int))]
        if not len(v):continue
        if body:w=v
        else:
            _,_,_,r,a=polar(e,P[v]);d=r-skin(kind,y[v],a);w=[]
            for i in np.unique(pc[v]):
                k=pc[v]==i;m=np.median(d[k])
                if os.environ.get('SAY') and np.ptp(P[v[k]],axis=0)[1]>.05:print(e.m,n,i,k.sum(),'legwear %.4f'%m,np.percentile(d[k],[5,95]).round(3),P[v[k]].min(0).round(2),P[v[k]].max(0).round(2))
                if m<THICK+.004 or (d[k]<THICK).all():w.append(v[k])
                elif np.ptp(P[v[k]],axis=0)[1]>.05 and k.sum()>40:boot.setdefault(n,[]).append(v[k])
            w=np.concatenate(w) if w else np.zeros(0,int)
        if len(w):
            lay_[n]=w
            if 'hold' in q:q['hold'][w]=False
            # faces across the hem stay whole: their upper end goes under the trousers, where a stocking up to 8 mm thick came out through them
            u=w[y[w]<.80];_,cx,cz,r,a=polar(e,P[u]);g=np.minimum(r,skin(kind,y[u],a)+THICK-.005)/np.maximum(r,1e-6);X=q['P'][u].copy();sg=np.where(X[:,0]>=0,1,-1);X[:,0]=sg*(cx+(X[:,0]*sg-cx)*g);X[:,2]=cz+(X[:,2]-cz)*g;q['P'][u]=X;q['done'][u]=True;w=w[y[w]>lo+.02]
            e.cover(n,w)
    # the hem lies over the leg this outfit has there, up to 2 mm off it
    H={s:np.zeros((9,36)) for s in(1,-1)};g=(np.stack(np.meshgrid(*[np.arange(8)]*2),-1).reshape(-1,2)+1/3)/8;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
    for n,w in lay_.items():
        P=e.sh[n]['P'];k=np.zeros(len(P),bool);k[w]=True;f=e.faces(n,0);f=f[k[f].any(1)&e.kept(n,0)];f=f[(P[f][:,:,1].max(1)>lo-.01)&(P[f][:,:,1].min(1)<lo+.035)]
        if not len(f):continue
        S=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);S=S[(S[:,1]>lo-.01)&(S[:,1]<lo+.035)];sd,_,_,r,a=polar(e,S)
        for s in(1,-1):k=sd==s;np.maximum.at(H[s],(((S[k,1]-lo+.01)/.005).astype(int).clip(0,8),(a[k]/10).astype(int)%36),r[k])
    for s in(1,-1):h=np.pad(H[s],((1,1),(1,1)),mode='edge');h[1:-1,0]=H[s][:,-1];h[1:-1,-1]=H[s][:,0];H[s]=np.max([h[1+i:10+i,1+j:37+j] for i in(-1,0,1) for j in(-1,0,1)],0)
    for n,v in V:
        q=e.sh[n];P=q['P'][v];sd,cx,cz,r,a=polar(e,P);b=np.where(sd>0,*[H[s][((P[:,1]-lo+.01)/.005).astype(int).clip(0,8),(a/10).astype(int)%36] for s in(1,-1)])+.002;k=(P[:,1]<lo+.03)&(b>r)&(b<r+.009);t=np.where(k,b/np.maximum(r,1e-6),1);P[:,0]=np.where(k,sd*(cx+(P[:,0]*sd-cx)*t),P[:,0]);P[:,2]=np.where(k,cz+(P[:,2]-cz)*t,P[:,2]);q['P'][v]=P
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
            g=R/np.maximum(r,1e-6);P[:,0]=s*(cx+(P[:,0]*s-cx)*g);P[:,2]=cz+(P[:,2]-cz)*g;q['P'][w]=P;z=np.zeros(len(q['P']),bool);M=np.isfinite(C[s]);M=M&np.roll(M,1,1)&np.roll(M,-1,1);M[:-2]&=M[1:-1]&M[2:];z[w[(q['P'][w,1]<top-.05)&M[np.clip((P[:,1]/.02).astype(int),0,49),(a/20).astype(int)%18]]]=True
            for l in q.get('add',{}):q['add'][l]=[x for x in q['add'][l] if not z[list(x)].any()]
