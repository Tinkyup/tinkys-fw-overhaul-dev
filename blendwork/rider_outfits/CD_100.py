"""Cleobulus (CD_100), rider version. The long navy skirt becomes wide riding trousers with its side vents sewn up; the purple train two
coat-tails over the thighs that end above the knee, and the purple sash in front is shorter and lies on the saddle."""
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
    # the train: its slanted hem rises to the thigh, a little lower behind
    a=deg(P0[train]);old=np.interp(a,[52,64,76,88,100,112,124,136],[.479,.435,.403,.364,.295,.252,.087,.035]);new=np.interp(a,[50,180],[.62,.47])
    q['P'][train,1]=np.where(P0[train,1]<.97,.97-(.97-P0[train,1])*(.97-new)/(.97-old),P0[train,1])
    e.trousers(n,train,([.3,.97],[.3,.97]),([.45,.60,.80,.90],[.148,.142,.134,.122]),span=(66,300),shin=False,zc=zc,hang=.20,out=.03)
    d=np.flatnonzero((pc==21)&(P0[:,1]<1.0));e.cling(n,d,train);q['P'][d]=P0[d]   # the draped cloth behind keeps its folds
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
