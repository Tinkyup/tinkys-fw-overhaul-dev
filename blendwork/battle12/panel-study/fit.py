from u import *
from scipy.ndimage import gaussian_filter1d
DROP=float(sys.argv[1]) if len(sys.argv)>1 else .02; UNDER=len(sys.argv)<3
p,u,f,lab,at=load(S420); P,U,F,L,AT=load(SRC)
sel=np.isin(lab,[2080,2071] if UNDER else [2080]); fs=f[sel]; ids,i=np.unique(fs,return_inverse=True); i=i.reshape(-1,3)
under=np.isin(ids,f[lab==2071]); q=p[ids].copy(); q[:,1]-=DROP
C=np.array([-.02,0.])                                   # vertical axis (x,z) the panel is pushed away from
def polar(v): d=v[:,[0,2]]-C; return np.degrees(np.arctan2(d[:,1],-d[:,0])),np.hypot(*d.T)   # 0 = straight out to the side, + = front
# outermost obstacle radius over (angle, height); cape (18) and arm (0) are left out
ob=~np.isin(L,[0,18]); T=P[F[ob]]
A=np.arange(-80,81,2.); Y=np.arange(.74,1.13,.01)
def surf(T,pick):
    out=np.full((len(A),len(Y)),np.nan)
    T=T[(T[:,:,0].min(1)<0)&(T[:,:,1].max(1)>.7)&(T[:,:,1].min(1)<1.15)]
    for a,ang in enumerate(A):
        dr=np.array([-np.cos(np.radians(ang)),0,np.sin(np.radians(ang))]); sd=np.array([dr[2],0,-dr[0]])
        w=T-np.array([C[0],0,C[1]]); s=w@sd; r=w@dr; y=w[:,:,1]
        k=(s.min(1)<=0)&(s.max(1)>=0); s,r,y=s[k],r[k],y[k]
        D=(s[:,1]-s[:,0])*(y[:,2]-y[:,0])-(s[:,2]-s[:,0])*(y[:,1]-y[:,0]); D[np.abs(D)<1e-12]=1e-12
        for b,h in enumerate(Y):
            m=((0-s[:,0])*(y[:,2]-y[:,0])-(s[:,2]-s[:,0])*(h-y[:,0]))/D; n=((s[:,1]-s[:,0])*(h-y[:,0])-(0-s[:,0])*(y[:,1]-y[:,0]))/D
            g=(m>=0)&(n>=0)&(m+n<=1); R=(1-m-n)*r[:,0]+m*r[:,1]+n*r[:,2]; R=R[g&(R>.05)]
            if len(R): out[a,b]=R.max() if pick=='max' else R.min()
    return out
O=surf(T,'max'); I=surf(q[i],'min')
need=np.nanmax(np.where(np.isnan(I),np.nan,O+.006-I),axis=1); print('need mm',dict(zip(A.astype(int).tolist(),np.round(need*1000,0).tolist())))
ok=~np.isnan(need); n2=np.interp(A,A[ok],need[ok]).clip(0)
# smooth but never below the need
from scipy.ndimage import maximum_filter1d
s=gaussian_filter1d(maximum_filter1d(n2,5),3,mode='nearest')
a,r=polar(q); k=np.interp(a,A,s); dr=np.c_[-np.cos(np.radians(a)),np.sin(np.radians(a))]
q[:,0]+=dr[:,0]*k; q[:,2]+=dr[:,1]*k
I2=surf(q[i],'min'); g=(I2-O)*1000; print('clearance mm min',np.nanmin(g).round(1),'push mm',(k*1000).min().round(1),(k*1000).max().round(1))
bc=np.load('CD_x04_BC.npy').copy(); em=np.load('CD_x04_EM.npy')
np.savez('panel.npz',p=q,u=u[ids]*.5,f=i,under=under); np.save('panel_ids.npy',ids)
