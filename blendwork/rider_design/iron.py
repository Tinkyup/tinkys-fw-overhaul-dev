"""The outfit's own skirt falls from the belt over the lap in one line.
Between the waist, which goes with the hip, and the cloth that lies on the raised thigh the skirt sank into the fold of the hip and came out of it again: seen from the front a ledge or a cut across the lap, "two pieces"
(owner, 2026-12-28: disjointed waists; critics, 2026-12-29). Seen from the side, in the saddle, every strip of cloth from the belt to the hem now runs as cloth does that is held above and carried below: straight over the hollow.
What is changed is worked out in the seated pose and carried back into the bind pose; pleats, borders and layers keep their relief. The joints of neighbouring places are evened out as well, so that it stays so when the thigh moves."""
import numpy as np
import scipy.ndimage as nd
import drape as D
from under import BC
DY,DA=.008,5.
def _hull(h,y):
    """rows on the outer side of the profile h,y (from the waist to the hem): the ones cloth pulled tight rests on"""
    S=[0]
    for i in range(1,len(h)):
        while len(S)>1:
            a,b=S[-2],S[-1]
            if (h[b]-h[a])*(y[i]-y[a])-(y[b]-y[a])*(h[i]-h[a])>=0:S.pop()   # b lies inside the line a-i
            else:break
        S.append(i)
    return S
def iron(g,share=1.,back=(95.,150.)):
    M={b:v[-1:] for b,v in D.pose(g.m).items()};G_=getattr(g,'wears',[]);log=[];own=[p for p in g.parts if p.name.startswith('own ') and len(p.L[0]['P'])]
    # all layers together: one change for a place on the lap, so that no layer comes through another
    if own:
        names=sorted({b for p in own for b in p.L[0]['W'] if b in M});R_=[]
        for p in own:
            L=p.L[0];P=np.asarray(L['P'],float);n=len(P);W=np.stack([np.broadcast_to(np.asarray(L['W'].get(b,0.),float),(n,)) for b in names],1);W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
            top=G_[int(p.name[4:])][3]+.004;R_.append((P,W,(P[:,1]<top)&~np.asarray(L.get('inner',np.zeros(n,bool))),top))
        P,W,k=(np.concatenate([r[q] for r in R_]) for q in range(3));top=max(r[3] for r in R_)
        A=np.einsum('nj,jab->nab',W,np.stack([M[b][0] for b in names]));X=D.move(A,P);ang=np.degrees(np.arctan2(P[:,0],P[:,2]))
        if k.sum()<200:return
        ny=int((top-P[k,1].min())/DY)+2;na=int(360/DA)
        def grid(V,s=(.8,.7)):
            i=np.clip(((top-P[k,1])/DY).astype(int),0,ny-1);j=np.round(ang[k]/DA).astype(int)%na;E=np.zeros((ny,na,V.shape[1]));C=np.zeros((ny,na));np.add.at(E,(i,j),V[k]);np.add.at(C,(i,j),1.);c=nd.gaussian_filter(C,s,mode=('nearest','wrap'));return np.stack([nd.gaussian_filter(E[...,q],s,mode=('nearest','wrap')) for q in range(V.shape[1])],-1)/np.maximum(c,1e-9)[...,None],c
        R,c=grid(np.c_[X,P,W]);T=np.zeros((ny,na,3));H=np.zeros((ny,na));S=R[...,6:].copy()
        for j in range(na):
            r=np.flatnonzero(c[:,j]>.02)
            if len(r)<8:continue
            r=r[:1+np.flatnonzero(np.r_[np.diff(r)>3,True])[0]]   # the first unbroken run of cloth from the waist
            if len(r)<8:continue
            Q,O=R[r,j,:3],R[r,j,3:6];d=Q[-max(3,len(r)//3):].mean(0)-Q[0];d[1]=0;rad=np.array([Q[0,0],0,Q[0,2]]);rad/=max(np.linalg.norm(rad),1e-6);d=rad if np.linalg.norm(d)<.03 else d/np.linalg.norm(d);d=d+rad*.6;d/=max(np.linalg.norm(d),1e-6);e=np.cross([0,1,0],d)
            h=Q@d;y=Q[:,1];l=Q@e;s=_hull(h,y)
            H[r,j]=1
            if len(s)==len(r):continue
            f=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))];f/=f[-1];K=np.stack([h[s],y[s]],1);q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]
            # between two places the cloth rests on, its points are spread as they lie on the cloth; where it rests they stay
            hh=np.interp(f,f[s],h[s]);yy=np.interp(f,f[s],y[s]);u=np.minimum(np.arange(len(r)),np.arange(len(r))[::-1])/2.;u=np.clip(u,0,1);sm=lambda a:a*(1-u)+nd.gaussian_filter1d(a,1.6,mode='nearest')*u
            hh,yy,ll=sm(hh),sm(yy),l*(1-u)+nd.gaussian_filter1d(l,2.5,mode='nearest')*u;T[r,j]=(hh-h)[:,None]*d+(ll-l)[:,None]*e;T[r,j,1]+=yy-y
            if len(r)<ny:T[r[-1]+1:,j]=T[r[-1],j];
        # places without cloth take the change of their neighbours; across the lap it is as even as cloth is stiff
        for sg in ((.8,2.2),(.6,1.4)):
            w=np.maximum(nd.gaussian_filter(H,sg,mode=('nearest','wrap')),1e-6);T=np.stack([nd.gaussian_filter(T[...,q]*H,sg,mode=('nearest','wrap')) for q in range(3)],-1)/w[...,None];H=np.clip(H+(w>.05),0,1)
        fr=1-np.clip((np.abs((np.arange(na)*DA+180)%360-180)-back[0])/(back[1]-back[0]),0,1);fr=fr*fr*(3-2*fr);T=T*share*fr[None,:,None]   # behind, the cloth hangs onto the saddle as it did
        # joints: evened out over about 3 cm where the cloth was moved
        hw=np.clip(np.linalg.norm(T,axis=-1)/.012,0,1);hw=nd.gaussian_filter(nd.maximum_filter(hw,(5,3),mode=('nearest','wrap')),(1.5,1.),mode=('nearest','wrap'));cw=np.maximum(nd.gaussian_filter((c>.02)*1.,(3.,1.2),mode=('nearest','wrap')),1e-6);S=np.stack([nd.gaussian_filter(S[...,q]*(c>.02),(3.,1.2),mode=('nearest','wrap')) for q in range(S.shape[-1])],-1)/cw[...,None]
        pad=lambda Z:np.concatenate([Z[:,-2:],Z,Z[:,:2]],1);T,S,hw=pad(T),pad(S),pad(hw)[...,None]
        for p,l,L in [(p,l,L) for p in own for l,L in enumerate({id(x):x for x in p.L}.values())]:
            P=np.asarray(L['P'],float);n=len(P)
            if not n:continue
            nm=list(L['W']);W=np.stack([np.broadcast_to(np.asarray(L['W'][b],float),(n,)) for b in nm],1);W=W/np.maximum(W.sum(1,keepdims=True),1e-9);A=np.einsum('nj,jab->nab',W,np.stack([M[b][0] if b in M else np.eye(4) for b in nm]));X=D.move(A,P);a=np.degrees(np.arctan2(P[:,0],P[:,2]));at=[np.clip((top-P[:,1])/DY-.5,0,ny-1),(a%360)/DA+2];on=np.clip((top-P[:,1])/.012,0,1)[:,None]
            s_=lambda Z:np.stack([nd.map_coordinates(Z[...,q],at,order=1,mode='nearest') for q in range(Z.shape[-1])],1)
            dX=s_(T)*on;hv=s_(hw)*on*.8;SW=np.zeros_like(W);sv=s_(S)
            for q,b in enumerate(names):
                if b in nm:SW[:,nm.index(b)]=sv[:,q]
            SW/=np.maximum(SW.sum(1,keepdims=True),1e-9);W=W*(1-hv)+SW*hv;A=np.einsum('nj,jab->nab',W,np.stack([M[b][0] if b in M else np.eye(4) for b in nm]));Y=X+dX;Z=np.linalg.solve(A[:,:3,:3],(Y-A[:,:3,3])[...,None])[...,0];Z[on[:,0]==0]=P[on[:,0]==0]
            if len(L['F']):L['N']=D.turned(P,Z,np.asarray(L['N'],float),np.asarray(L['F'])).astype(np.asarray(L['N']).dtype)
            L['P']=Z.astype(np.asarray(L['P']).dtype);L['W']={b:W[:,i] for i,b in enumerate(nm) if W[:,i].max()>1e-4}
            if not l:log.append('%s %.0f mm'%(p.name,np.linalg.norm(dX,axis=1).max()*1000))
    print('  ironed over the lap:',', '.join(log));g._bg=None
