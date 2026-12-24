"""Michaela (CD_049), rider version. The long mulberry skirt becomes wide riding trousers; the dark shawl round the hips is
shorter and lies round both thighs, and the cream apron is shorter and lies across the lap."""
import sys
from rideredit import *
def layers(e,n,part,top):
    """the layers of one connected piece below the height top: connected by position and texture place, largest first"""
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    q=e.sh[n];m=part&(q['P0'][:,1]<top);f=q['F'][m[q['F']].all(1)];_,ix=np.unique(np.c_[q['P0'].round(5),q['uv'].round(4)],axis=0,return_inverse=True);ix=ix.ravel();g=ix[f];k=ix.max()+1
    l=connected_components(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),shape=(k,k)))[1][ix];return sorted((np.flatnonzero((l==a)&m) for a in np.unique(l[f])),key=len,reverse=True)
def build(out):
    e=Edit('CD_049');n='CD_049_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];P=q['P'];zc=-.02
    lining,skirt,hem,apron,shawl,aplin,shlin,insert=layers(e,n,pc==0,1.0)[:8];assert [len(x) for x in(lining,skirt,hem,apron,shawl,aplin,shlin,insert)]==[719,593,560,396,322,169,167,36]
    deg=lambda p:np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-zc))
    # under the apron and the shawl the skirt has no cloth above .6: its upper rim there goes up to the waist
    tube=np.concatenate([skirt,hem,lining]);p=P0[tube];y=p[:,1];a=deg(p);r=np.hypot(p[:,0],p[:,2]-zc);front=(a<41.5)&(y>.30);back=(a>82)&(y>.30)
    y1=np.where(front,np.minimum(.30+(y-.30)*(.93-.30)/(.58-.30),.95),np.where(back,np.minimum(.30+(y-.30)*(.93-.30)/(.60-.30),.95),y))
    waist=lambda h:np.interp(h,[.55,.65,.75,.85,.90,.94],[.245,.224,.205,.182,.168,.155]);r=np.where(front|back,r*waist(y1)/waist(y)*np.where(y1>.7,.97,1),r)
    th=np.radians(np.where(a>90,90+(a-90)*90/82.8,a).clip(0,180));sd=np.where(p[:,0]>=0,1,-1)   # the white cloth in the slit behind goes, and the slit closes
    P[tube]=np.stack([sd*np.maximum(r*np.sin(th),1e-4),y1,zc+r*np.cos(th)],1);e.hide(n,insert)
    e.trousers(n,tube,([.242,.97],[.17,.97]),([.17,.30,.50,.70,.86],[.125,.124,.120,.114,.110]),split=.93,flat=([.55,.80],[.33,.74]),seam=True,zc=zc,lining=.022)
    e.hide(n,lining[P[lining,1]>.42])   # only the hem shows its inside
    # the apron's painted shadow: that cloth takes the colour of the plain cloth just above the hem, column by column
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    xy=np.c_[np.degrees(np.arctan2(P0[skirt,0],P0[skirt,2]-zc)),P0[skirt,1]*200];w=(np.abs(xy[:,0])<62)&(xy[:,1]>72);to=np.c_[xy[w,0],72+(xy[w,1]-72)*.12];uv=LinearNDInterpolator(xy,q['uv'][skirt])(to);bad=np.isnan(uv).any(1);uv[bad]=NearestNDInterpolator(xy,q['uv'][skirt])(to[bad]);e.paint(n,skirt[w],uv)
    tails=np.concatenate([shawl,shlin]);low=tails[P0[tails,1]<.97]
    x,y=P0[low,:2].T;y1=.97-(.97-y)*(.97-.70)/(.97-.527);sd=np.where(x>=0,1,-1);L1,L2=[e.X['Jnt_L_'+k] for k in('Leg1','Leg2')];cx,cz=[np.interp(y1,[L2[1],L1[1]],[L2[i],L1[i]]) for i in(0,2)]
    r=np.interp(y1,[.70,.80,.90],[.136,.132,.126])-.007*np.isin(low,shlin);w=(180-deg(P0[low]))/118*(cx+r*np.radians(130));u=np.maximum(w-cx,0)/r;t=smooth(y1,.96,.84)   # from the middle of the back straight to behind the leg, then round it
    P[low]=P0[low]*(1-t[:,None])+np.stack([sd*(np.minimum(w,cx)+r*np.sin(u)),y1,cz-r*np.cos(u)],1)*t[:,None];P[low,1]=y1
    up=smooth(y1,.80,.95);g=smooth(P[low,0],-.09,.09);e.weigh(n,low,{'Jnt_C_Hip':up,'Jnt_L_Leg1Twist':(1-up)*g,'Jnt_R_Leg1Twist':(1-up)*(1-g)})
    # the apron lies on the thighs, its edges bent round them
    v=np.concatenate([apron,aplin]);v=v[P0[v,1]<.97];x,y,z=P0[v].T;y1=.97-(.97-y)*(.97-.56)/(.97-.416);ax=np.abs(x);L1,L2=[e.X['Jnt_L_'+k] for k in('Leg1','Leg2')];cx,cz=[np.interp(y1,[L2[1],L1[1]],[L2[i],L1[i]]) for i in(0,2)]
    r=np.interp(y1,[.56,.80,.95],[.142,.136,.130])-.006*np.isin(v,aplin);u=np.clip((ax-cx)/r,0,.95);t=smooth(y1,.95,.80);P[v]=np.stack([x,y1,z*(1-t)+(cz+r*np.sqrt(1-u*u))*t],1)
    up=smooth(y1,.80,.95);s=smooth(x,-.09,.09);e.weigh(n,v,{'Jnt_C_Hip':up,'Jnt_L_Leg1Twist':(1-up)*s,'Jnt_R_Leg1Twist':(1-up)*(1-s)})
    print('tucked',e.tuck(n,tube,low),e.tuck(n,tube,v))
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|Knee|_[CLR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.30)&(e.sh[k]['P0'][:,1]<.94)))
        if 'Gradation' in k:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|Knee|_[CLR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.24)))   # the shading on the legs
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
