"""Cleobulus (CD_100), rider version. The long navy skirt becomes wide riding trousers with its side vents sewn up; the purple train a
short wrap round the hips and thighs with a level hem, and the purple sash in front is shorter and lies on the saddle."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_100');n='CD_100_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];zc=-.01;deg=lambda p:np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-zc))
    train=np.flatnonzero(pc==0);navy=np.flatnonzero((pc==1)&(P0[:,1]<.97))
    assert np.allclose(P0[train].min(0),(-.42,.03,-.55),atol=.012) and np.allclose(P0[pc==1].max(0),(.25,1.30,.25),atol=.012)
    s_=P0[navy];h=np.arange(.05,.96,.1);axis=(h,[(s_[abs(s_[:,1]-y)<.07][:,2].min()+s_[abs(s_[:,1]-y)<.07][:,2].max())/2 for y in h])   # it flares to the front
    e.trousers(n,navy,([.025,.97],[.17,.97]),([.17,.30,.50,.70,.86],[.125,.124,.120,.114,.110]),split=.93,flat=([.55,.80],[.33,.74]),seam=True,zc=axis,lining=.022,
        slit=(0,[.62,.65,.70,.80,.90,.92],[66,64,60,57,56,56],[66,68,75,80,92,92],70,0))
    # inside the skirt hangs a cloth wall, from its back towards the axis: gone
    N=vnormals(P0,q['F'])[navy];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12);r=np.stack([s_[:,0],s_[:,2]-np.interp(s_[:,1],*axis)],1);R=np.linalg.norm(r,axis=1);b=deg(s_)
    wall=(s_[:,1]>.06)&((np.abs((N[:,[0,2]]*r).sum(1)/R)<.5)&(np.abs(N[:,1])<.6)&(np.linalg.norm(N,axis=1)>.5)&((b<45)|(b>100)))
    e.hide(n,navy[wall]);print('wall',wall.sum())
    # the train hung in folds that double back on themselves: it is laid out flat by its place on the texture and draped anew, in one piece from
    # the middle of the back round both thighs, with a level hem (owner, 2026-12-24: "the cloth is cut very poorly on cleo")
    uv=q['uv'][train];lin=uv[:,0]>.36;s=np.empty(len(train));v=np.empty(len(train))
    _,ix=np.unique(np.c_[P0.round(5),q['uv'].round(4)],axis=0,return_inverse=True);ix=ix.ravel()
    for k in(~lin,lin):
        f=ix[q['F'][np.isin(q['F'],train[k]).all(1)]];g=np.sort(np.concatenate([f[:,:2],f[:,1:],f[:,::2]]),1);g,c=np.unique(g,axis=0,return_counts=True);rim=np.isin(ix[train[k]],g[c==1])   # its outline
        u=uv[k]-[(uv[k,0].min()+uv[k,0].max())/2,0];U=u[rim];x_=np.zeros(k.sum());E_=[]
        for sd in(1,-1):
            c0,c1=U[np.argmin(U[:,1]-.3*U[:,0]*sd)],U[np.argmax(U[:,1]+U[:,0]*sd)];z=U[(U[:,0]*sd>.6*c0[0]*sd)&(U[:,1]>=c0[1])&(U[:,1]<=c1[1])];z=z[np.argsort(z[:,1])];m=u[:,0]*sd>=0;x_[m]=u[m,0]/np.interp(u[m,1],z[:,1],z[:,0]*sd);E_.append((c0,c1))
        mid=(u[:,1].min()+u[:,1].max())/2;cap=np.abs(x_)<=1.02
        for j,(lo_,w_) in enumerate(((True,'top'),(False,'hem'))):
            z=rim&((u[:,1]<=max(E_[0][0][1],E_[1][0][1])+.001) if lo_ else (u[:,1]>=min(E_[0][1][1],E_[1][1][1])-.001));o=np.flatnonzero(z)[np.argsort(x_[z])];z=np.interp(x_,x_[o],u[o,1]);lo,hi=(z,None) if lo_ else (lo,z)
        s[k]=np.clip(x_,-1,1);v[k]=np.clip((u[:,1]-lo)/(hi-lo),0,1)
    s*=np.sign((s*P0[train,0]).sum());top=np.interp(np.abs(s),*(lambda o:(np.abs(s)[o],P0[train][o,1]))(np.flatnonzero(v<.02)[np.argsort(np.abs(s)[v<.02])]))
    hem=.665;y1=np.interp(v,[0,.80,1],[1.,.30,0.])*(top-hem)+hem
    L1,L2=[e.X['Jnt_L_'+k] for k in('Leg1','Leg2')];cx,cz=[np.interp(y1,[L2[1],L1[1]],[L2[i],L1[i]]) for i in(0,2)]
    r=np.interp(y1,[.66,.80,.90],[.140,.133,.124])-.007*lin;w=np.abs(s)*(cx+r*np.radians(185));sd=np.where(s>=0,1,-1);u=np.maximum(w-cx,0)/r;t=smooth(y1,.90,.76)
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    at=np.c_[s,P0[train,1]];to=np.c_[s,y1];hip=LinearNDInterpolator(at,P0[train])(to);k=np.isnan(hip).any(1);hip[k]=NearestNDInterpolator(at,P0[train])(to[k])   # under the drapes it keeps its shape
    q['P'][train]=hip*(1-t[:,None])+np.stack([sd*(np.minimum(w,cx)+r*np.sin(u)),y1,cz-r*np.cos(u)],1)*t[:,None];q['P'][train,1]=y1
    up=smooth(y1,.80,.95);g=smooth(q['P'][train,0],-.09,.09);e.weigh(n,train,{'Jnt_C_Hip':up,'Jnt_L_Leg1Twist':(1-up)*g,'Jnt_R_Leg1Twist':(1-up)*(1-g)})
    # the draped cloths over it keep their folds and go with it
    from scipy.spatial import cKDTree
    d=np.flatnonzero(np.isin(pc,(3,4,21))&(P0[:,1]<1.0));j=train[cKDTree(q['P'][train]).query(P0[d])[1]];q['W'][d]=q['W'][j];q['I'][d]=q['I'][j];q['done'][d]=True
    print('under the drapes',e.tuck(n,train,d,gap=.006,low=.80,reach=.05))
    sash=np.flatnonzero((pc==20)&(P0[:,1]<.96));e.swing(n,sash,(0,.96,.125),(.85,.62,.8),22)
    x=P0[sash,0];g=.35*smooth(P0[sash,1],.95,.78);e.weigh(n,sash,{'Jnt_C_Hip':1-g,'Jnt_L_Leg1Twist':g*smooth(x,-.05,.05),'Jnt_R_Leg1Twist':g*(1-smooth(x,-.05,.05))})
    e.hide(n,np.flatnonzero(np.isin(pc,[k for k in range(40,pc.max()+1) if (lambda b:.52<b[:,1].min() and b[:,1].max()<.61 and abs(b[:,0]).min()>.1)(P0[pc==k])])))   # pendants at the vents
    print('tucked under the train',e.tuck(n,navy,train))
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|_[CLR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.30)&(e.sh[k]['P0'][:,1]<.94)))
        if 'Gradation' in k:e.hide(k,np.arange(len(e.sh[k]['P'])))
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
