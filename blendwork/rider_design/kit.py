"""Workshop for designed riding bottoms (owner, 2026-12-27: "I wanted you to design the rider version of bottom half so it's consistent with the top half ... Ensure matching design elements and quality, no simple pants").

Garment(m): an outfit's own model with a second 2048 x 2048 sheet under its own pictures (colour BC, normal NM, material MU). New parts are drawn on that sheet with the outfit's own fabrics,
colours and emblems (fabric(), cut()) and modelled on the unit's own legs:
  trousers()   the game's own trousers (class outfits: same skeleton for all men, all women) fitted to the body type and shaped by a function of height and direction
  panel()      a plate or flap with thickness, laid on the legs or on the hips: tassets, knee guards, side strips, bands, laces
  borrow()     pieces of another vanilla outfit, repainted
  own()        pieces of the outfit itself in another place: gems, emblems, straps, feathers
Heights are metres, directions degrees round the leg: 0 front, 90 outside, 180 behind, 270 inside. write.py puts it into the game file."""
import os,sys,json
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../rider_outfits']
from rideredit import *
import legfit,hipref,bntxtex as X,cv2
from scipy.spatial import cKDTree,Delaunay
from scipy.ndimage import gaussian_filter,map_coordinates
from shapely.geometry import Polygon,Point,LineString
from shapely.affinity import scale as sscale
import shapely
B=X.B;S=2048;DIP=float(os.environ.get('DIP','.015'))
KIND=legfit.B['kind'];skin=legfit.skin
def donorkind(m):return KIND.get(m,'M4' if m.endswith('a') else 'F2')
_pic={}
def pictures(m):
    """{'BC','NM','MU',...: RGBA uint8} of the outfit's own sheet"""
    if m not in _pic:
        _,t=X.textures(mpath(m));_pic[m]={n[-2:]:X.rgb(x) for n,x in t.items() if n.startswith(m+'_')}
    return _pic[m]
_ed={}
def edit(m):
    if m not in _ed:
        from joints8 import lend
        _ed[m]=lend(Edit(m))
    return _ed[m]
class Fabric:
    """a cloth, leather or metal: colour, roughness/metal value and the fine grain of a place on a sheet. rect: x0,y0,x1,y1 in pixels of the 2048 sheet"""
    def __init__(s,m,rect,tint=None,grain=1.,mu=None):
        x0,y0,x1,y1=rect;p=pictures(m);a=p['BC'][y0:y1,x0:x1,:3].astype(np.float32);s.col=np.median(a.reshape(-1,3),0);g=a.mean(2);g=g/max(np.median(g),1);g=np.clip(g-gaussian_filter(g,8)+1,.88,1.12)   # the grain only: no shade, fold or drawn line of the place it came from (mirrored side by side they made a pattern)
        s.mu=np.median(p['MU'][y0:y1,x0:x1].reshape(-1,4),0) if mu is None else np.array(mu,float);n=p['NM'][y0:y1,x0:x1].astype(np.float32)/127.5-1;s.nx,s.ny=[q-gaussian_filter(q,8) for q in(n[:,:,0],n[:,:,3])]
        s.g=np.block([[g,g[:,::-1]],[g[::-1],g[::-1,::-1]]]);s.grain=grain
        mir=lambda q,sx,sy:np.block([[q,q[:,::-1]*sx],[q[::-1]*sy,q[::-1,::-1]*sx*sy]]);s.nx,s.ny=mir(s.nx,-1,1),mir(s.ny,1,-1)
        if tint is not None:s.col=np.array(tint,np.float32)
    def dyed(s,rgb=None,k=1.,mu=None):
        import copy;o=copy.copy(s);o.col=(np.array(rgb,np.float32) if rgb is not None else s.col*k).clip(0,255);o.mu=s.mu if mu is None else np.array(mu,float);return o
    def tile(s,h,w):
        H,W=s.g.shape;iy=np.arange(h)%H;ix=np.arange(w)%W;t=lambda q:q[iy][:,ix];return s.col[None,None]*(1+(t(s.g)-1)*s.grain)[:,:,None],t(s.nx)*s.grain,t(s.ny)*s.grain
class Canvas:
    """a drawing of w x h pixels. P(points) turns the drawing's own coordinates into pixels; layers go on with put()"""
    SS=3
    def __init__(s,w,h,P,fabric,ppm):
        s.w,s.h,s.P,s.ppm=w,h,P,ppm;s.bc,s.nx,s.ny=fabric.tile(h,w);s.bc=s.bc.astype(np.float32);s.nx=s.nx.astype(np.float32);s.ny=s.ny.astype(np.float32);s.mu=np.broadcast_to(fabric.mu,(h,w,4)).astype(np.float32).copy();s.hgt=np.zeros((h,w),np.float32);s.base=fabric
    def mm(s,x):return x*s.ppm/1000
    # masks
    def poly(s,*pts):
        m=np.zeros((s.h,s.w),np.uint8)
        for p in pts:m=np.maximum(m,s._fill([s.P(np.asarray(p,float))]))
        return m.astype(np.float32)/255
    def _fill(s,rings):
        k=s.SS;m=np.zeros((s.h*k,s.w*k),np.uint8);cv2.fillPoly(m,[np.round((r+.5)*k*16).astype(np.int32) for r in rings],255,cv2.LINE_AA,4);return cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_AREA)
    def shape(s,g):
        """a shapely shape in the drawing's coordinates"""
        m=np.zeros((s.h,s.w),np.float32)
        for q in getattr(g,'geoms',[g]):
            if q.is_empty or q.geom_type!='Polygon':continue
            m=np.maximum(m,s._fill([s.P(np.array(r.coords)) for r in(q.exterior,*q.interiors)]).astype(np.float32)/255)
        return m
    def line(s,pts,mm,closed=False):
        k=s.SS;m=np.zeros((s.h*k,s.w*k),np.uint8);p=s.P(np.asarray(pts,float));cv2.polylines(m,[np.round((p+.5)*k*16).astype(np.int32)],closed,255,max(1,int(round(s.mm(mm)*k))),cv2.LINE_AA,4);return cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    def dots(s,pts,mm):
        k=s.SS;m=np.zeros((s.h*k,s.w*k),np.uint8)
        for p in s.P(np.asarray(pts,float)):cv2.circle(m,tuple(int(x) for x in np.round((p+.5)*k*16)),int(s.mm(mm)*k*16),255,-1,cv2.LINE_AA,4)
        return cv2.resize(m,(s.w,s.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    # paint
    def put(s,m,fabric,ink=0.,inkcol=None,up=0.,soft=1.2,ao=0.,aomm=6.):
        """fabric inside the mask m; ink: width in mm of the darker line round it, as the game draws its seams; up: how far it stands out, in mm; ao: shade it throws on what is under it"""
        if ao:s.shade(np.maximum(gaussian_filter(m,s.mm(aomm))-m,0)*2*ao)
        t,nx,ny=fabric.tile(s.h,s.w);a=m[:,:,None];s.bc=s.bc*(1-a)+t*a;s.nx=s.nx*(1-m)+nx*m;s.ny=s.ny*(1-m)+ny*m;s.mu=s.mu*(1-a)+fabric.mu*a
        if up:s.hgt+=gaussian_filter(m,max(s.mm(soft),.6))*s.mm(up)
        if ink:s.ink(m,ink,inkcol)
        return s
    def ink(s,m,mm=1.2,col=None,k=1.):
        """a line along the edge of a mask"""
        r=max(s.mm(mm)/2,.7);e=np.clip(1-np.abs(s._sd(m))/r+.5,0,1)*k;s.tint(e,col)
    def _sd(s,m):
        u=(m>.5).astype(np.uint8);return cv2.distanceTransform(u,cv2.DIST_L2,5)-cv2.distanceTransform(1-u,cv2.DIST_L2,5)+(.5-u)
    def tint(s,m,col=None):
        a=m[:,:,None];c=s.bc*np.array([.42,.38,.40],np.float32) if col is None else np.array(col,np.float32);s.bc=s.bc*(1-a)+c*a
    def groove(s,m,mm=.8,col=None):
        """a seam or an engraved line: dark and pressed in"""
        s.tint(m*.85,col);s.hgt-=gaussian_filter(m,.8)*s.mm(mm)
    def shade(s,m,col=(.52,.44,.52)):
        """darker by the mask, warm or cold as the game's shade"""
        a=np.clip(m,0,1)[:,:,None];s.bc*=(1-a)+a*np.array(col,np.float32)
    def light(s,m,k=.25):s.bc+=(255-s.bc)*np.clip(m,0,1)[:,:,None]*k
    def stamp(s,rgba,quad,mu=None,up=0.,relief=1.,k=1.):
        """a picture cut from a sheet (cut()), onto the four corners quad (upper left, upper right, lower right, lower left) in the drawing's coordinates"""
        h,w=rgba.shape[:2];q=s.P(np.asarray(quad,float)).astype(np.float32);M=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],np.float32),q);f=cv2.INTER_AREA if np.ptp(q[:,0])<w else cv2.INTER_CUBIC
        t=cv2.warpPerspective(np.asarray(rgba).astype(np.float32),M,(s.w,s.h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);a=np.clip(t[:,:,3:]/255,0,1);s.bc=s.bc*(1-a)+(np.where(a>0,t[:,:,:3]/np.maximum(a,1e-3),0)*k).clip(0,255)*a
        if relief and getattr(rgba,'nm',None) is not None:
            n=cv2.warpPerspective(np.asarray(rgba.nm),M,(s.w,s.h),flags=cv2.INTER_LINEAR);u=q[1]-q[0];u=u/max(np.linalg.norm(u),1e-6);s.nx=s.nx*(1-a[:,:,0])+(n[:,:,0]*u[0]+n[:,:,1]*u[1])*relief;s.ny=s.ny*(1-a[:,:,0])+(n[:,:,1]*u[0]-n[:,:,0]*u[1])*relief
        if mu is not None:s.mu=s.mu*(1-a)+np.array(mu,np.float32)*a
        if up:s.hgt+=gaussian_filter(a[:,:,0],1.)*s.mm(up)
    def finish(s):
        """(BC, NM, MU) uint8"""
        gx=np.gradient(s.hgt,axis=1);gy=np.gradient(s.hgt,axis=0);nx=s.nx-gx;ny=s.ny+gy;l=np.sqrt(nx*nx+ny*ny+1);k=np.minimum(1,.93/np.maximum(np.hypot(nx/l,ny/l),1e-6));nx,ny=nx/l*k,ny/l*k
        u=lambda a:np.clip(np.round(a),0,255).astype(np.uint8);bc=np.dstack([u(s.bc),np.full((s.h,s.w),255,np.uint8)]);x=u(127.5+127.5*nx);y=u(127.5+127.5*ny);return bc,np.dstack([x,x,x,y]),u(s.mu)
def cut(m,rect,key=None,tol=60,soft=20,only=None):
    """a picture from the outfit's own sheet; key: the colour of the ground it stands on, which becomes clear"""
    x0,y0,x1,y1=rect;a=pictures(m)['BC'][y0:y1,x0:x1,:3].astype(np.float32);al=np.full(a.shape[:2],255,np.float32)
    if key is not None:al=np.clip((np.linalg.norm(a-np.array(key,np.float32),axis=2)-tol)/soft,0,1)*255
    if only is not None:al=al*np.clip((only[1]-np.linalg.norm(a-np.array(only[0],np.float32),axis=2))/soft,0,1)   # only=(colour, tolerance): what differs more is clear too
    n=pictures(m)['NM'][y0:y1,x0:x1].astype(np.float32)/127.5-1;o=np.dstack([a*(al/255)[:,:,None],al]).view(Cut);o.nm=np.dstack([n[:,:,0]*al/255,n[:,:,3]*al/255]);return o
class Cut(np.ndarray):
    """a picture cut from a sheet, with its relief (nm)"""
    nm=None
def corners(F,uvc):
    """one vertex per point and place on the picture: (index of the point, uv, faces)"""
    k=np.c_[F.ravel(),np.round(uvc.reshape(-1,2)*16384)].astype(np.int64);_,h,r=np.unique(k,axis=0,return_index=True,return_inverse=True);return F.ravel()[h],uvc.reshape(-1,2)[h],r.reshape(-1,3)
def tangents(P,N,uv,F):
    a,b,c=P[F].transpose(1,0,2);u0,u1,u2=uv[F].transpose(1,0,2);e1,e2=b-a,c-a;d1,d2=u1-u0,u2-u0;det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];det=np.where(np.abs(det)<1e-12,1e-12,det);T=(e1*d2[:,1:]-e2*d1[:,1:])/det[:,None];V=(e2*d1[:,:1]-e1*d2[:,:1])/det[:,None]
    ar=np.linalg.norm(np.cross(e1,e2),axis=1,keepdims=True);T=T/np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9)*ar;V=V/np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-9)*ar;o=np.zeros_like(P);v=np.zeros_like(P)
    for k in range(3):np.add.at(o,F[:,k],T);np.add.at(v,F[:,k],V)
    o-=N*(o*N).sum(1,keepdims=True);l=np.linalg.norm(o,axis=1,keepdims=True);o=np.where(l>1e-9,o/np.maximum(l,1e-9),np.cross(N,[0,1,.013]));o/=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9);s=np.where((np.cross(N,o)*v).sum(1)<0,1,-1);return o,s   # +1: cross(N,T) looks up the picture, as in the game's files
def smoothn(P,F,key=None):
    n=vnormals(P,F);_,ix=np.unique((P if key is None else key).round(5),axis=0,return_inverse=True);ix=ix.ravel();o=np.zeros((ix.max()+1,3));np.add.at(o,ix,n);n=o[ix];return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def _joinp(Q):
    """both sides of a part as one"""
    return dict(P=np.concatenate([q['P'] for q in Q]),N=np.concatenate([q['N'] for q in Q]),uv=np.concatenate([q['uv'] for q in Q]),F=np.concatenate([q['F'] for q in Q]),W=None)
class Part:
    """one mesh at up to five detail levels: L[l]=dict(P,N,uv (pixels of the new sheet, or of the old one if old),F,W {bone: share})"""
    def __init__(s,name,L,old=False):s.name,s.L,s.old,s.back=name,L,old,False
PREV=os.environ.get('PREV','/tmp/rd/prev');_prev={}
def riding(m):
    """the outfit's file with cape and skirt at riding length (ridingcape.py), or None: the game's own"""
    from capelist import CAPES
    if m not in CAPES or os.environ.get('LONG'):return None
    import ridingcape,rideredit;return ridingcape.short(m,rideredit.matrices(m) if m in rideredit.MATRICES else None)
class Garment:
    def __init__(s,m,shape='Dress'):
        from joints8 import lend;s.m=m;s.e=lend(Edit(m,riding(m)));s.kind=KIND[m];s.sex=s.kind[0];s.shape=next((n for n in s.e.named(shape) if n.endswith('Mat_Dress')),s.e.named(shape)[0]);s.pic=pictures(m);s.parts=[];s.sheet=[np.zeros((S,S,4),np.uint8) for _ in range(3)];s.sheet[1][:]=127;s.sheet[0][:,:,3]=255;s.sheet[2][:]=(0,179,255,255);s.sky=np.zeros(S//4,int);s.grid=None
        s.cut_hems();s.J=np.stack([s.e.X['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')])
    def cut_hems(s):
        """the faces below the clean hem that ridingcape.py has drawn (cut) go, at every distance and in the shadow"""
        from capelist import CAPES
        from ridingcape import GATHER
        for n,v in GATHER.get(s.m,()):s.e.cover(n,v)
        for c in CAPES.get(s.m,()) if not os.environ.get('LONG') else ():
            for w,i,y in c.get('cut',()):
                Y=y if callable(y) else lambda P,y=y:y
                o=edit(s.m);n=o.named(w)[0];v=np.flatnonzero((o.pieces(n)==i)&(o.sh[n]['P0'][:,1]<Y(o.sh[n]['P0'])+1e-4));s.e.cover(n,v);P=o.sh[n]['P0'][v]
                for sh in s.e.sh:
                    if 'hadow' in sh:q=o.sh[sh]['P0'];s.e.cover(sh,np.flatnonzero((q[:,1]<Y(q))&(cKDTree(P).query(q)[0]<.004)))
    def _firm(s):
        """legs meant to stay under a long gown hang on the hip by a fifth (CD_113, CD_141), or CD_025y's stockings), which tears them from knee and shoe in the saddle: below the thigh they follow the leg alone. Called when the file is written"""
        for n,q in s.e.sh.items():
            b=np.array([str(x) for x in q['bone']]);leg=np.array([any(k in x for k in('Leg','Knee','Foot','Toe')) for x in b]);I,W=q['I'],q['W'];l=np.where(leg[I],W,0).sum(1);h=np.where((b=='Jnt_C_Hip')[I],W,0);k=(q['P0'][:,1]<.80)&(h.sum(1)>.02)&(l+h.sum(1)>.98)&(l>.4)
            x=np.asarray(q['P0']);pc=s.e.pieces(n);mid=(np.abs(x[:,0])<.035)&(x[:,1]<.80)&(x[:,1]>.3);skirts=[i for i in np.unique(pc[mid]) if mid[pc==i].sum()>5] if 'Body' not in n else [];k&=~np.isin(pc,skirts+[i for a_,i,_,_ in getattr(s,'follows',[]) if a_==n])   # beads on a hem keep the joints of the cloth they are sewn on: without the hip's share they hung free of it (CD_025, CD_090y). A skirt or apron crosses between the legs: changed here and there only, it wrinkled over the thigh (CD_027y)
            if not k.any():continue
            t=np.clip((.80-q['P0'][:,1])/.20,0,1)[:,None];w=np.where((b=='Jnt_C_Hip')[I],W*(1-t),W);w/=w.sum(1,keepdims=True);q['W']=np.where(k[:,None],w,W);q['done'][k]=True
    def fabric(s,x0,y0,x1,y1,size=None,**k):
        """a fabric of the outfit; size: the plainest square of that size inside the rectangle (no seam, line or shade in the pattern)"""
        if size:
            size=min(size,x1-x0,y1-y0);a=s.pic['BC'][y0:y1,x0:x1,:3].astype(np.float32);md=np.median(a.reshape(-1,3),0);d=np.abs(a-md).max(2)**2;I=np.pad(d,((1,0),(1,0))).cumsum(0,dtype=np.float64).cumsum(1);c=I[size:,size:]-I[:-size,size:]-I[size:,:-size]+I[:-size,:-size];j,i=np.unravel_index(c.argmin(),c.shape);x0,y0,x1,y1=x0+i,y0+j,x0+i+size,y0+j+size
        return Fabric(s.m,(int(x0),int(y0),int(x1),int(y1)),**k)
    def cut(s,x0,y0,x1,y1,**k):return cut(s.m,(x0,y0,x1,y1),**k)
    def crop(s,shape,ids,y,below=True):
        """pieces of the outfit end at the height y in a clean line: what lies past it goes, the faces across it are drawn up to it"""
        e=s.e;q=e.sh[shape];P=q['P'];k=np.isin(e.pieces(shape),ids)&((P[:,1]<y) if below else (P[:,1]>y));e.cover(shape,np.flatnonzero(k));v=np.flatnonzero(k&(q['drop']!=9));q['P'][v,1]=y;q['done'][v]=True;s._bg=None
    def ready(s,shape,ids):
        """pieces (capes, sleeves, what hangs from the back) as they are in the rider version made before, which is clear of the saddles there: same vertices, new places and joints. PREV: its folder"""
        global _prev
        if s.m not in _prev:_prev[s.m]=Edit(s.m,PREV+'/%s.zst'%s.m)
        e=s.e;q,o=e.sh[shape],_prev[s.m].sh[shape];assert len(q['P'])==len(o['P0']);pc=e.pieces(shape);far=np.abs(q['P0']-edit(s.m).sh[shape]['P0']).max(1)>1e-3;ids=[i for i in np.ravel(ids) if far[pc==i].mean()<.05]   # not what ridingcape.py has shortened
        v=np.flatnonzero(np.isin(e.pieces(shape),ids));q['P'][v]=o['P0'][v];q['W'][v]=o['W'][v];q['I'][v]=o['I'][v];q['done'][v]=True;used=np.zeros(len(q['P']),bool)
        f=o['F'];used[f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]]=True;n=e.S[shape][2][1][2] if len(e.S[shape][2])>1 else len(used);e.cover(shape,v[(v<n)&~used[v]]);s._bg=None
    def cape(s,shape,i,H,**k):
        """a cape ends at the height H, whole, with its hem and border (capeshort.py)"""
        import capeshort;capeshort.short(s.e,shape,i,H,**k);capeshort.weights(s.e);s._bg=None
    def follow(s,shape,ids):
        """pieces close round hips and thighs move like the trousers under them, no longer as hanging cloth"""
        q=s.e.sh[shape];v=np.flatnonzero(np.isin(s.e.pieces(shape),ids));s.hang(shape,v,s.weights(q['P'][v]))
    def hang(s,shape,v,W):
        """vertices of the outfit get new weights {bone: share}"""
        q=s.e.sh[shape];K=[k for k in W if np.max(W[k])>.004];M=np.stack([np.broadcast_to(W[k],len(v)) for k in K],1);n=min(q['W'].shape[1],4);o=np.argsort(-M,1)[:,:n];w=np.take_along_axis(M,o,1)
        ix=np.array([int(np.flatnonzero(q['bone']==k)[0]) for k in K])[o];W_=np.zeros((len(v),q['W'].shape[1]));I_=np.zeros(W_.shape,int);m=w.shape[1];W_[:,:m]=w/w.sum(1,keepdims=True);I_[:,:m]=np.where(w>0,ix,0);q['W'][v]=W_;q['I'][v]=I_;q['done'][v]=True;s._bg=None
    def pommel(s,shape,ids,top,k=.5,tilt=30):
        """what hangs in front (sash, apron, tassel) lies forward on the pommel: below the height top it bends out by tilt degrees, k of its length, and moves with the hip"""
        e=s.e;q=e.sh[shape];v=np.flatnonzero(np.isin(e.pieces(shape),ids)&(q['P'][:,1]<top));P=q['P'][v];d=top-P[:,1];t=np.radians(tilt)*np.clip(d/.16,0,1);dd=d*k;o=P.copy();o[:,1]=top-dd*np.cos(t);o[:,2]=P[:,2]+dd*np.sin(t);q['P'][v]=o;q['done'][v]=True
        i=int(np.flatnonzero(q['bone']=='Jnt_C_Hip')[0]);a=np.clip(d/.03,0,1);q['W'][v]*=(1-a)[:,None]
        j=np.argmin(q['W'][v],1);h=(q['I'][v]==i);has=h.any(1);j=np.where(has,h.argmax(1),j);w=q['W'][v];w[np.arange(len(v)),j]+=a;ii=q['I'][v];ii[np.arange(len(v)),j]=i;w/=w.sum(1,keepdims=True);q['W'][v]=w;q['I'][v]=ii;s._bg=None
    def bare(s,lo,hi,clean=.045):
        """the skin between these heights, under new cloth, goes; what is left below ends in a level line at lo, so no corner of skin stands over the hem"""
        for n,q in s.e.sh.items():
            if 'Body' in n or 'Gradation' in n:
                P=q['P0'];k=(P[:,1]>lo)&(P[:,1]<hi)&(np.abs(P[:,0])<.3)&(s.e.on(n,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1);s.e.cover(n,np.flatnonzero(k))
                if clean and 'Body' in n:
                    v=np.flatnonzero(k&(P[:,1]<lo+clean)&(q['drop']!=9))
                    if len(v):sd,r,a=s.polar(P[v]);Y=np.full(len(v),lo);t=(r+skin(s.kind,Y,a)-skin(s.kind,P[v,1],a)).clip(.01)/np.maximum(r,1e-6);cx,cz=s.axis(P[v,1]);dx,dz=s.axis(Y);q['P'][v]=np.c_[sd*(dx+(P[v,0]*sd-cx)*t),Y,dz+(P[v,2]-cz)*t];q['done'][v]=True
    # the sheet
    def place(s,w,h):
        """room for a drawing: the lowest place where it fits (a skyline in steps of 4 pixels)"""
        W,H=(w+8+3)//4,(h+8+3)//4;K=s.sky;t=np.lib.stride_tricks.sliding_window_view(K,W).max(1);x=int(t.argmin());y=int(t[x])
        if y+H>len(K):raise SystemExit('%s: the sheet is full (%d x %d)'%(s.m,w,h))
        K[x:x+W]=y+H;return x*4+4,y*4+4
    def lay(s,c,x,y,mask=None):
        for a,b in zip(s.sheet,c.finish() if isinstance(c,Canvas) else c):
            p=np.pad(b,((4,4),(4,4),(0,0)),mode='edge');a[y-4:y+b.shape[0]+4,x-4:x+b.shape[1]+4]=p
    # the leg
    def axis(s,y):return [np.interp(y,s.J[:,1],s.J[:,i]) for i in(0,2)]
    def polar(s,P,sd=None):
        sd=np.where(P[:,0]>=0,1,-1) if sd is None else sd;cx,cz=s.axis(P[:,1]);x=P[:,0]*sd-cx;z=P[:,2]-cz;return sd,np.hypot(x,z),np.degrees(np.arctan2(x,z))%360
    def point(s,sd,y,a,r):
        cx,cz=s.axis(y);t=np.radians(a);return np.stack([sd*(cx+r*np.sin(t)),y,cz+r*np.cos(t)],-1)
    def under(s,y,a):
        """distance of what lies on the leg there: the trousers once they are made, else the skin"""
        k=skin(s.kind,y,a)
        if s.grid is None:return k
        G,y0,dy=s.grid;q=map_coordinates(np.pad(G,((0,0),(2,2)),mode='wrap'),[np.clip((np.asarray(y)-y0)/dy,0,len(G)-1),(np.asarray(a)%360)/5+2],order=1);return np.maximum(q,k)
    def weights(s,P):
        return hipref.weights(s.e,P)
    def cloth(s,P,back=.65):
        """weights of a skirt over hips and thighs, by direction and height alone: folds and ruffles that lie at different depths in one place move as one, and the change from hip to thigh and from
        one thigh to the other is soft, or the front crumples into shreds between the raised thighs. back: how much more the cloth beside the seat goes with the thigh, so that its corner does not hang down as a spike.
        s.leg (Atelier.settle): how far the trousers reach there; the cloth then moves like the very place of the trousers under it, so that thigh and seat never come through"""
        if getattr(s,'_cl',None) is None:
            a=np.radians(np.arange(0,360,5.));y=np.arange(.50,1.16,.01);Y,A_=np.meshgrid(y,a,indexing='ij');leg=getattr(s,'leg',None)
            if leg is None:X_,Z_=np.sin(A_)*.160,np.cos(A_)*.115-.01
            else:R=np.maximum(gaussian_filter(leg[np.clip((y-.6)/.01,0,80).round().astype(int)],(1.,1.),mode=('nearest','wrap')),.05);c=np.clip((np.abs((np.degrees(A_)+180)%360-180)-15)/30,0,1);c=c*c*(3-2*c);X_,Z_=np.sin(A_)*(R*c+.160*(1-c)),np.cos(A_)*(R*c+.115*(1-c))   # before the crotch it spans from thigh to thigh
            d=np.abs((np.degrees(A_)+180)%360-180);G=np.stack([X_,Y-(0 if leg is None else DIP*np.clip((130-d)/40,0,1)*np.clip((1.02-Y)/.08,0,1)),Z_],-1).reshape(-1,3);W=hipref.weights(s.e,G);s._cl={}
            b=0 if leg is not None else back*np.clip((d-80)/30,0,1)*np.clip((172-d)/22,0,1)*np.clip((.94-Y)/.12,0,1);T={k:w.reshape(Y.shape).copy() for k,w in W.items()};h=T['Jnt_C_Hip']*b;T['Jnt_C_Hip']=T['Jnt_C_Hip']-h
            for e in 'LR':
                n=next(x for x in('Jnt_%s_Leg1'%e,'Jnt_%s_Leg1Twist'%e) if x in T);T[n]=T[n]+h*((np.sin(A_)>=0)==(e=='L'))
            s._cl={k:gaussian_filter(t,(2.,3.) if leg is None else (1.2,2.),mode=('nearest','wrap')) for k,t in T.items()}
        ax,bz,o=(.160,.115,.01) if getattr(s,'leg',None) is None else (1.,1.,0.)
        u=(np.degrees(np.arctan2(P[:,0]/ax,(P[:,2]+o)/bz))%360)/5;v=np.clip((P[:,1]-.50)/.01,0,64.999);i=v.astype(int);j=u.astype(int)%72;p,q=v-i,u-u.astype(int);k=(j+1)%72
        return {n:(t[i,j]*(1-q)+t[i,k]*q)*(1-p)+(t[i+1,j]*(1-q)+t[i+1,k]*q)*p for n,t in s._cl.items()}
    def bind(s,part,W):
        """the part hangs on these bones only: {bone: share}, S for the side"""
        for q in part.L:k=q['P'][:,0]>=0;q['W']={b.replace('S_',e+'_'):np.where(k==(e=='L'),x,0.) if 'S_' in b else np.full(len(k),x) for b,x in W.items() for e in('LR' if 'S_' in b else 'L')}
        return part
    def bodyunder(s,y,t,drop=None):
        """distance from the middle of the body of what lies there, by height and direction (0 front, 90 left); below the height drop it stays as it is at drop: cloth that hangs"""
        if getattr(s,'_bg',None) is None:   # s.belt: {shape: pieces} that lie over the panels, not under them
            g=(np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)+1/3)/9;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];Q=[np.einsum('ij,fjk->fik',g,p.L[0]['P'][p.L[0]['F']]).reshape(-1,3) for p in s.parts if p.name=='trousers']
            for n,q in s.e.sh.items():
                if 'hadow' in n:continue
                f=s.e.faces(n,0);f=f[s.e.kept(n,0)&~np.isin(s.e.pieces(n)[s.e.faces(n,0)[:,0]],getattr(s,'belt',{}).get(n,[]))];f=f[(s.e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb|Cape|Mant')[f]<.1).all(1)&(q['P'][f][:,:,1].max(1)<1.5)];Q.append(np.einsum('ij,fjk->fik',g,q['P'][f]).reshape(-1,3))
            P=np.concatenate(Q);r=np.hypot(P[:,0],P[:,2]);ok=(P[:,1]>.6)&(P[:,1]<1.4)&(r<.32);P,r=P[ok],r[ok];G=np.zeros((81,72));np.maximum.at(G,(np.round((P[:,1]-.6)/.01).astype(int),np.round(np.degrees(np.arctan2(P[:,0],P[:,2]))/5).astype(int)%72),r);s._bg=G
        yy=np.maximum(y,drop) if drop else np.asarray(y);G=s._bg;return map_coordinates(np.pad(G,((0,0),(2,2)),mode='wrap'),[np.clip((yy-.6)/.01,0,80),(np.asarray(t)%360)/5+2],order=1)
    def bodypoint(s,y,t,r):
        t=np.radians(t);return np.stack([r*np.sin(t),np.broadcast_to(y,np.shape(t)),r*np.cos(t)],-1)
    def tuck(s,p,y0=.99,gap=.004,upto=1.2):
        """the top of the trousers stays inside the outfit's own belt and bodice"""
        T=legfit.inside(s.e,False,True)
        for q in p.L:s._within(q['P'],T,y0,gap)
        s._grid(p.L[0])
    @staticmethod
    def _within(P,T,y0,gap):
        T=np.where(T<8,T,9.)
        if 1:
            r=np.hypot(P[:,0],P[:,2]);j=(np.degrees(np.arctan2(P[:,0],P[:,2]))%360)/10;i=np.clip((P[:,1]-.80)/.02,0,17);L=np.minimum(T[np.floor(i).astype(int),np.round(j).astype(int)%36],T[np.minimum(np.ceil(i).astype(int),17),np.round(j).astype(int)%36])-gap;t=np.clip((P[:,1]-y0)/.03,0,1);k=np.where((L<8)&(r>L),(1-t)+t*L/np.maximum(r,1e-6),1);P[:,0]*=k;P[:,2]*=k
    def rounded(s,p,slope,gap=.012):
        """trousers come out from under the belt as softly as the panel on them (panel(slope=))"""
        T=legfit.inside(s.e,False,True)
        for q in p.L:s._round(q['P'],T,slope,gap=gap)
    def _thick(s,L,old,t=.0015):
        """front and back of a plate pushed inside something keep a thickness: they never lie in one plane"""
        P=L['P'];sd,r,_=s.polar(P);r0=s.polar(old)[1];k=np.unique(np.c_[np.round(L['uv'],2),sd>0],axis=0,return_inverse=True)[1].ravel();m0,m1=np.zeros(k.max()+1),np.zeros(k.max()+1);np.maximum.at(m0,k,r0);np.maximum.at(m1,k,r)
        back=(r0<m0[k]-1e-4)&(r>m1[k]-t);cx,cz=s.axis(P[:,1]);f=np.where(back,(m1[k]-t)/np.maximum(r,1e-6),1);P[:,0]=sd*(cx+(P[:,0]*sd-cx)*f);P[:,2]=cz+(P[:,2]-cz)*f
    @staticmethod
    def _round(P,T,slope,soft=.010,gap=.002):
        """cloth that comes out from under the belt falls in a round line, not in a corner: from the belt's lower edge it may go out by slope metres a metre"""
        j=np.round(np.degrees(np.arctan2(P[:,0],P[:,2]))%360/10).astype(int)%36;ok=(T<.2)&(np.arange(len(T))[:,None]*.02+.80>1.0);lo=np.argmax(ok,0);has=ok.any(0);b=np.where(has,T[lo,np.arange(36)],np.nan);yb=np.where(has,.80+.02*lo,np.nan)
        for x in(b,yb):i=np.arange(36);g=np.isfinite(x);x[:]=np.interp(i,i[g],x[g],period=36)
        b=gaussian_filter(b,1.,mode='wrap');yb=gaussian_filter(yb,1.,mode='wrap');u=np.degrees(np.arctan2(P[:,0],P[:,2]))%360/10;i=np.arange(37);B,Y=np.interp(u,i,np.r_[b,b[0]]),np.interp(u,i,np.r_[yb,yb[0]])
        r=np.hypot(P[:,0],P[:,2]);L=B-gap+slope*np.clip(Y-P[:,1],0,None);h=np.clip(.5+.5*(r-L)/soft,0,1);n=np.minimum(r*(1-h)+L*h-soft*h*(1-h),r);k=np.where(P[:,1]>.9,n/np.maximum(r,1e-6),1);P[:,0]*=k;P[:,2]*=k
    @staticmethod
    def patched(P,f,most=10):
        """small holes of a donor's mesh are closed (its own panels hid them)"""
        ix=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();g=ix[f];ok=(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,0]!=g[:,2]);f,g=f[ok],g[ok];E={}
        for t in range(len(g)):
            for a,b in((0,1),(1,2),(2,0)):E[g[t,a],g[t,b]]=(f[t,a],f[t,b])
        nxt={};bad=set()
        for (a,b),(i,j) in E.items():
            if (b,a) not in E:
                if b in nxt:bad.add(b)
                nxt[b]=(a,j)
        new=[];seen=set()
        for a0 in list(nxt):
            if a0 in seen:continue
            loop=[];a=a0
            while a in nxt and a not in seen and len(loop)<200:seen.add(a);loop.append(nxt[a][1]);a=nxt[a][0]
            if a==a0 and 3<=len(loop)<=most:new+=[(loop[0],loop[k],loop[k+1]) for k in range(1,len(loop)-1)]
        return np.r_[f,np.array(new,int).reshape(-1,3)],len(new)
    def _calm(s,P,f,hem,n):
        """the pinched folds round the knee, which stand out as thorns once the knee is bent, are smoothed without the leg getting thinner (Taubin); the folds stay in the normal picture"""
        j=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel();m=j.max()+1;X=np.zeros((m,3));X[j]=P;g=j[f];E=np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]);E=np.unique(np.sort(E,1),axis=0);E=E[E[:,0]!=E[:,1]];y=s.J[1][1]
        u,c=np.unique(np.sort(np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1),axis=0,return_counts=True);rim=np.zeros(m,bool);rim[u[c==1]]=True;k=np.clip((.17-np.abs(X[:,1]-y+.01))/.06,0,1)*~rim*(np.abs(X[:,0])>.006);k=k[:,None];d=np.maximum(np.bincount(E.ravel(),minlength=m),1)[:,None]
        for i in range(2*n):
            S=np.zeros_like(X);np.add.at(S,E[:,0],X[E[:,1]]);np.add.at(S,E[:,1],X[E[:,0]]);X=X+(.5 if i%2==0 else -.51)*k*(S/d-X)
        return X[j]
    def _round_legs(s,P,f,hem,n=30,strong=(1.3,4.)):
        """wide trousers: the hollows between the donor's folds, which cut notches into the outline, are filled: over each stretch of a leg the cloth reaches at least nearly as far as its neighbours. The folds stay in the normal picture"""
        sd=np.where(P[:,0]>=0,1,-1);cx,cz=s.axis(P[:,1]);x=P[:,0]*sd-cx;z=P[:,2]-cz;r=np.hypot(x,z);a=np.degrees(np.arctan2(x,z))%360;w=np.stack(np.meshgrid(*[np.arange(7)]*2),-1).reshape(-1,2)/6.;w=w[w.sum(1)<=1];w=np.c_[w,1-w.sum(1)];o=r-skin(s.kind,P[:,1],a)
        X=np.einsum('ij,fjk->fik',w,P[f]).reshape(-1,3);S=np.where(X[:,0]>=0,1,-1);ax,az=s.axis(X[:,1]);u=X[:,0]*S-ax;v=X[:,2]-az;R=np.hypot(u,v);A=np.degrees(np.arctan2(u,v))%360;O=R-skin(s.kind,X[:,1],A);G=np.zeros((130,60));C=np.zeros((130,60));i=(X[:,1]*100).astype(int).clip(0,129),(A/6).astype(int)%60;np.add.at(G,i,O);np.add.at(C,i,1)
        b=lambda q:gaussian_filter(q,strong,mode=('nearest','wrap'));b2=lambda q:gaussian_filter(q,(strong[1],1.5),mode=('nearest','wrap'));G=b2(G)/np.maximum(b2(C),1e-6);G=np.maximum(G,0)
        t=map_coordinates(np.pad(G,((0,0),(2,2)),mode='wrap'),[P[:,1]*100-.5,a/6-.5+2],order=1);k=np.clip((s.J[2][1]*.93-P[:,1])/.08,0,1)*np.clip((P[:,1]-hem-.01)/.04,0,1)*(np.abs(P[:,0])>.004);r2=r+(t-o)*k*.85;m=np.maximum(r,1e-6);return np.stack([sd*(cx+x*r2/m),P[:,1],cz+z*r2/m],-1)
    def trousers(s,donor,piece,top,hem,draw,ease=None,shape='Dress',res=(1100,1500),fabric=None,folds=1.,seam=.42,calm=0):
        """the donor's trousers from the height top down to hem. draw(canvas) paints them; coordinates of the drawing: (direction round the leg, height), both legs alike.
        ease(y,a,own): distance from the skin given the donor's own; folds: strength of the donor's own folds; calm: rounds of smoothing at the knee"""
        o=edit(donor);n=next((k for k in o.named(shape) if k.endswith('Mat_Dress')),o.named(shape)[0]);q=o.sh[n];pc=o.pieces(n);dk=donorkind(donor);W_,H_=res;pad=14.
        P0=q['P0'];sd=np.where(P0[:,0]>=0,1,-1);px=lambda b,y:np.stack([(np.asarray(b)+pad)/(360+2*pad)*W_-.5,(top-np.asarray(y))/(top-hem)*H_-.5],-1)
        P=lambda p:px((p[:,0]-270)%360 if False else p[:,0]+90,p[:,1])   # the drawing's direction runs from -90 (inside) over 0 (front), 90 (outside), 180 (behind) to 270 (inside)
        Jd=np.stack([o.X['Jnt_L_'+k][1] for k in('Foot','Leg2','Leg1')]);Ju=s.J[:,1];ym=lambda y:np.interp(y,np.r_[Jd[0]-1,Jd,Jd[2]+1],np.r_[Ju[0]-1,Ju,Ju[2]+1]);ax_=lambda y,J_=np.stack([o.X['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]):[np.interp(y,J_[:,1],J_[:,i]) for i in(0,2)]
        X0,Y0=s.place(W_,H_);C=Canvas(W_,H_,P,fabric,H_/(top-hem));L=[];N0=unpack(np.ascontiguousarray(raw(bytes(o.d),o.S[n][0]['_n0'],o.S[n][1],4)))[0]
        for l in range(len(o.S[n][2])):
            f=o.faces(n,l);f=f[pc[f[:,0]]==piece];y=ym(P0[f][:,:,1]);f=f[(y.min(1)<top)&(y.max(1)>hem)];v,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);p=P0[v].copy();nn=N0[v]
            side=np.sign(np.where(np.abs(p[f][:,:,0].mean(1))<1e-5,1,p[f][:,:,0].mean(1)));mid=np.abs(p[:,0])<.004
            # faces across the middle belong to the side of their centre; their corners past the middle go onto it
            sv=np.where(p[:,0]>=0,1,-1);cx,cz=ax_(p[:,1]);x=p[:,0]*sv-cx;z=p[:,2]-cz;r=np.hypot(x,z);a=np.degrees(np.arctan2(x,z))%360;own=r-skin(dk,p[:,1],a);p[:,1]=np.clip(ym(p[:,1]),hem,top);e_=own if ease is None else ease(p[:,1],a,own);r2=skin(s.kind,p[:,1],a)+e_;q_=s.point(sv,p[:,1],a,r2)
            q_[:,0]=np.where(mid&(p[:,1]>.8 if s.sex=='M' else mid&(p[:,1]>.7)),p[:,0],np.where(sv>0,np.maximum(q_[:,0],0),np.minimum(q_[:,0],0)))
            if calm:q_=s._calm(q_,f,hem,calm)
            if calm>14:q_=s._round_legs(q_,f,hem)
            f,k_=s.patched(q_,f);side=np.sign(np.where(np.abs(q_[f][:,:,0].mean(1))<1e-5,1,q_[f][:,:,0].mean(1)));b=np.empty((len(f),3))
            if k_ and l==0:print(donor,'holes closed:',k_,'faces')
            for i in range(3):
                x=np.where(q_[f[:,i],0]*side<0,0,q_[f[:,i],0]*side);cx,cz=s.axis(q_[f[:,i],1]);b[:,i]=np.degrees(np.arctan2(x-cx,q_[f[:,i],2]-cz))%360
            b=(b-270)%360;b=np.where(b-b[:,:1]>180,b-360,np.where(b-b[:,:1]<-180,b+360,b));b=np.where(b.mean(1,keepdims=True)<0,b+360,np.where(b.mean(1,keepdims=True)>360,b-360,b));uvc=px(b.clip(.8-pad,360+pad-.8),q_[f][:,:,1])
            nr=smoothn(q_,f);i,uv,g=corners(f,uvc);L.append(dict(P=q_[i],N=nr[i],uv=uv+[X0,Y0],F=g,W=None,src=v[i],seam0=q_[i].copy()))
        if folds:s._bake(C,o,n,piece,lambda b,y:px(b,ym(y)),(sd,N0),folds,seam,ax_)
        draw(C);s.lay(C,X0,Y0);p=Part('trousers',L);s.parts.append(p);s.grid is None and s._grid(L[0]);p.rect=(X0,Y0,W_,H_);return p
    def _bake(s,C,o,n,piece,px,aux,k,seam,ax_):
        """the donor's own normal picture, laid out anew: its folds"""
        f=o.faces(n,0);pc=o.pieces(n);f=f[(pc[f[:,0]]==piece)];q=o.sh[n];P0=q['P0'];f=f[P0[f][:,:,0].mean(1)>0];A,nv,_=o.S[n];d=bytes(o.d);N0=aux[1];T0,tw=unpack(np.ascontiguousarray(raw(d,A['_t0'],nv,4)));sg=np.where(tw==3,-1,1);pic=pictures(o.m)['NM'].astype(np.float32)/127.5-1
        x=np.maximum(P0[f][:,:,0],0);cx,cz=ax_(P0[f][:,:,1]);b=(np.degrees(np.arctan2(x-cx,P0[f][:,:,2]-cz))-270)%360;b=np.where(b-b[:,:1]>180,b-360,np.where(b-b[:,:1]<-180,b+360,b));b=np.where(b.mean(1,keepdims=True)<0,b+360,np.where(b.mean(1,keepdims=True)>360,b-360,b));uv=px(b,P0[f][:,:,1])
        nx,ny=np.zeros((C.h,C.w),np.float32),np.zeros((C.h,C.w),np.float32);hit=np.zeros((C.h,C.w),bool)
        for t in range(len(f)):
            u=uv[t];x0,y0=np.floor(u.min(0)).astype(int);x1,y1=np.ceil(u.max(0)).astype(int);x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,C.w-1),min(y1,C.h-1)
            if x1<x0 or y1<y0:continue
            gy,gx=np.mgrid[y0:y1+1,x0:x1+1];den=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
            if abs(den)<1e-9:continue
            a=((u[1,1]-u[2,1])*(gx-u[2,0])+(u[2,0]-u[1,0])*(gy-u[2,1]))/den;b_=((u[2,1]-u[0,1])*(gx-u[2,0])+(u[0,0]-u[2,0])*(gy-u[2,1]))/den;c=1-a-b_;m=(a>-.02)&(b_>-.02)&(c>-.02)
            if not m.any():continue
            w=np.stack([a[m],b_[m],c[m]],1);i=f[t];uv_=w@q['uv'][i]*S-.5;s_=[map_coordinates(pic[:,:,ch],[uv_[:,1]%S,uv_[:,0]%S],order=1,mode='wrap') for ch in(0,3)];N=w@N0[i];N/=np.linalg.norm(N,axis=1,keepdims=True);T=w@T0[i];T-=N*(T*N).sum(1,keepdims=True);T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9);Bt=np.cross(N,T)*sg[i[0]]
            nz=np.sqrt(np.maximum(1-s_[0]**2-s_[1]**2,.05));M=T*s_[0][:,None]+Bt*s_[1][:,None]+N*nz[:,None]
            e1,e2=P0[i[1]]-P0[i[0]],P0[i[2]]-P0[i[0]];d1,d2=u[1]-u[0],u[2]-u[0];det=d1[0]*d2[1]-d2[0]*d1[1];U=(e1*d2[1]-e2*d1[1])/det;V=(e2*d1[0]-e1*d2[0])/det;U=U-N*(N@U)[:,None];U/=np.maximum(np.linalg.norm(U,axis=1,keepdims=True),1e-9);V=-(V-N*(N@V)[:,None]-U*(U@V)[:,None]);V/=np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-9)
            z=np.maximum((M*N).sum(1),.15);nx[gy[m],gx[m]]=(M*U).sum(1)/z;ny[gy[m],gx[m]]=(M*V).sum(1)/z;hit[gy[m],gx[m]]=True
        if not hit.all():   # the margin
            i=cv2.distanceTransformWithLabels((~hit).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)[1];ys,xs=np.nonzero(hit);lut=np.zeros(i.max()+1,int);lut[i[ys,xs]]=np.arange(len(ys));j=lut[i];nx=nx[ys[j],xs[j]];ny=ny[ys[j],xs[j]]
        q=np.hypot(nx,ny);bad=cv2.dilate((q>seam).astype(np.uint8),np.ones((7,7),np.uint8))>0;w=gaussian_filter((~bad).astype(np.float32),6)+1e-4
        nx,ny=[np.where(bad,gaussian_filter(np.where(bad,0,z),6)/w,z) for z in(nx,ny)];nx,ny=[gaussian_filter(z,1.2) for z in(nx,ny)];C.nx+=nx*k;C.ny+=ny*k;C.fold=(nx,ny)
    def outside(s,p,shape,ids,y0,y1,gap=.005,blend=.05):
        """the part p hangs over pieces of the outfit (a sock's top) between the heights y0 and y1: one smooth ring per leg, so the hem stays round"""
        q=s.e.sh[shape];f=s.e.faces(shape,0);f=f[np.isin(s.e.pieces(shape)[f[:,0]],ids)];g=np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(1/3,1/3,1/3)]);X=np.einsum('ij,fjk->fik',g,q['P'][f]).reshape(-1,3);sd,r,a=s.polar(X);k=(X[:,1]>y0-.004)&(X[:,1]<y1);G=np.zeros((2,72));np.maximum.at(G,((sd<0).astype(int)[k],(a[k]/5).astype(int)%72),r[k])
        G=np.max([np.roll(G,i,1) for i in range(-2,3)],0);G=np.mean([np.roll(G,i,1) for i in range(-3,4)],0)+gap
        for L in p.L:
            P=L['P'];o=P.copy();sd,r,a=s.polar(P);R=np.stack([np.interp(a,np.arange(-1,74)*5+2.5,np.r_[g_[-1],g_,g_[0],g_[1]]) for g_ in G])[(sd<0).astype(int),np.arange(len(P))];w=np.clip((y1+blend-P[:,1])/blend,0,1);w=w*w*(3-2*w);t=(r+np.maximum(R-r,0)*w)/np.maximum(r,1e-6);cx,cz=s.axis(P[:,1]);P[:,0]=sd*(cx+(P[:,0]*sd-cx)*t);P[:,2]=cz+(P[:,2]-cz)*t
            if p.back:s._thick(L,o)
    def inside(s,p,shape,ids=(),gap=.003,wide=1,deep=.004):
        """the part p stays inside pieces of the outfit (greaves, boots) wherever they close round the leg. deep: how far under the body type's own skin such a piece may lie and still count"""
        if isinstance(shape,Part):q={'P':shape.L[0]['P']};f=shape.L[0]['F']
        else:q=s.e.sh[shape];f=s.e.faces(shape,0);f=f[np.isin(s.e.pieces(shape)[f[:,0]],ids)];f=f[(q['drop'][f]!=9).all(1)]
        if not len(f):return
        g=(np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)+1/3)/9;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];X_=np.einsum('ij,fjk->fik',g,q['P'][f]).reshape(-1,3);G=np.full((2,140,72),9.);sd,r,a=s.polar(X_);k_=r>skin(s.kind,X_[:,1],a)-deep;sd,r,a,X_=sd[k_],r[k_],a[k_],X_[k_];np.minimum.at(G,((sd<0).astype(int),np.clip((X_[:,1]/.01).astype(int),0,139),(a/5).astype(int)%72),r);
        for _ in range(wide):G=np.minimum(np.minimum(np.minimum(G,np.roll(G,1,2)),np.roll(G,-1,2)),np.minimum(np.pad(G[:,1:],((0,0),(0,1),(0,0)),constant_values=9.),np.pad(G[:,:-1],((0,0),(1,0),(0,0)),constant_values=9.)))
        for L in p.L:
            P=L['P'];o=P.copy();sd,r,a=s.polar(P);R=G[(sd<0).astype(int),np.clip((P[:,1]/.01).astype(int),0,139),(a/5).astype(int)%72]-gap;k=r>R;cx,cz=s.axis(P[:,1]);t=np.where(k,np.maximum(R,.007)/np.maximum(r,1e-6),1);P[:,0]=sd*(cx+(P[:,0]*sd-cx)*t);P[:,2]=cz+(P[:,2]-cz)*t
            if p.back:s._thick(L,o)
        if p.name=='trousers':s._grid(p.L[0])
    def _grid(s,L):
        """distance of the trousers' surface by height and direction, for what goes on top of them"""
        g=(np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)+1/3)/9;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];P=np.einsum('ij,fjk->fik',g,L['P'][L['F']]).reshape(-1,3);P=np.r_[P,L['P']];P=P[P[:,0]>-1e-4];_,r,a=s.polar(P,np.ones(len(P),int));y0,dy=.0,.01;G=np.zeros((130,72));i=np.round((P[:,1]-y0)/dy).astype(int);j=np.round(a/5).astype(int)%72;ok=(i>=0)&(i<130);np.maximum.at(G,(i[ok],j[ok]),r[ok]);s.top=L['P'][:,1].max();s.hem=L['P'][:,1].min()
        z=np.zeros_like(G)+np.nan;z[G>0]=G[G>0]
        for y in range(130):
            k=np.isfinite(z[y])
            if k.any():z[y]=np.interp(np.arange(72),np.flatnonzero(k),z[y][k],period=72)
        s.grid=(np.nan_to_num(z,nan=0.),y0,dy)
    def panel(s,name,outline,draw,at=0.,lift=.002,thick=.004,dome=0.,round_=.004,side=(1,-1),fabric=None,ppm=1500,step=.012,back=True,rigid=None,flare=None,smooth_=2.,bone=None,body=None,belt=None,slope=None,W=None,tuck=0.):
        """a plate or flap. outline: points (x across in metres, y height); x=0 lies in the direction at (degrees; or a function of the height). lift: distance from what is under it, thick: its thickness,
        dome: extra rise in its middle, flare(x,y): more distance, rigid: moves as one with the leg at that height (None: bends with the leg), bone: {bone: share} with S for the side,
        body: laid round the hips instead of a leg, hanging straight down below that height (at: 0 front, 180 behind); side=(1,) then"""
        g=outline if hasattr(outline,'exterior') else Polygon(outline);g=g.buffer(0);x0,y0,x1,y1=g.bounds;m=.006;w,h=int((x1-x0+2*m)*ppm)+2,int((y1-y0+2*m)*ppm)+2;X0,Y0=s.place(w,h);P=lambda p:np.stack([(p[:,0]-x0+m)*ppm-.5,(y1+m-p[:,1])*ppm-.5],-1);C=Canvas(w,h,P,fabric,ppm);C.outline=g;draw(C);s.lay(C,X0,Y0)
        at_=at if callable(at) else (lambda y,at=at:np.full(np.shape(y),float(at)));part=Part(name,[])
        ys=np.linspace(y0,y1,25);under=s.under if body is None else (lambda y,a:s.bodyunder(y,a,body));point=s.point if body is None else (lambda sd,y,a,r:s.bodypoint(y,a,r));R0=np.maximum(np.array([under(np.array([y]),np.array([float(at_(np.array([y]))[0])]))[0] for y in ys]),.03);R0=gaussian_filter(R0,2.5,mode='nearest')
        for l,k in enumerate((1.,1.35,1.9,3.,5.)):
            st=step*k;rings=[];b=g if l<3 else g.simplify(.001*k);inner=[b] if round_ else []
            pts=[_ring(b,st)];tag=[np.zeros(len(pts[0]))]
            if round_ and l<3:
                for d in((round_*.35,round_) if l<2 else (round_,)):
                    z=b.buffer(-d,join_style=2)
                    for q in getattr(z,'geoms',[z]):
                        if q.is_empty:continue
                        r=_ring(q,st);pts.append(r);tag.append(np.full(len(r),d))
            z=b.buffer(-max(round_,0)-st*.55)
            if not z.is_empty:
                bx=z.bounds;gx,gy=np.meshgrid(np.arange(bx[0],bx[2]+st,st),np.arange(bx[1],bx[3]+st,st*.87));gx[1::2]+=st/2;c=np.c_[gx.ravel(),gy.ravel()];c=c[shapely.contains_xy(z,c[:,0],c[:,1])];pts.append(c);tag.append(np.full(len(c),9.))
            p=np.concatenate(pts);nb=len(pts[0]);T=Delaunay(p).simplices;ce=p[T].mean(1);T=T[shapely.contains_xy(b.buffer(1e-6),ce[:,0],ce[:,1])];c1,c2=p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]];ar=c1[:,0]*c2[:,1]-c1[:,1]*c2[:,0];T=T[np.abs(ar)>1e-9];ar=ar[np.abs(ar)>1e-9];T=np.where((ar<0)[:,None],T[:,[0,2,1]],T)
            dd=shapely.distance(b.exterior,shapely.points(p));dm=max(dd.max(),1e-6);e=1-np.clip(1-dd/max(round_,1e-6),0,1)**2 if round_ else np.ones(len(p));rise=thick*(.30+.70*np.sqrt(np.clip(e,0,1)))+dome*(1-(1-np.clip(dd/dm,0,1))**2)
            r0=np.interp(p[:,1],ys,R0);a=at_(p[:,1])+np.degrees(p[:,0]/r0)
            # what is under it, smoothed: a plate does not follow every fold
            base=np.mean([under(p[:,1]+dy,a+da) for dy in(-.012*smooth_,0,.012*smooth_) for da in(-5*smooth_,0,5*smooth_)],0);base=np.maximum(base,under(p[:,1],a)-.001);r=base+lift+rise+(flare(p[:,0],p[:,1]) if flare else 0)
            rb=base+lift+(flare(p[:,0],p[:,1]) if flare else 0);Q=[];i0=0
            for sd in side:
                f_=point(sd,p[:,1],a,r);bk=point(sd,p[:,1],a,rb);F=T if sd>0 else T[:,[0,2,1]];nf=smoothn(f_,F);uv=P(p)+[X0,Y0];V=[f_];N=[nf];U=[uv];Fs=[F]
                if back and l<4:
                    V.append(bk);N.append(-smoothn(bk,F));U.append(uv);Fs.append(F[:,::-1]+len(p));i=np.arange(nb);j=np.r_[i[1:],0];ex=np.stack([i,j],1) if True else None
                    # the rim between front and back
                    o=2*len(p);V.append(np.r_[f_[:nb],bk[:nb]]);c_=f_[:nb]-point(sd,p[:nb,1],a[:nb],r[:nb]*0);t=np.roll(f_[:nb],-1,0)-np.roll(f_[:nb],1,0);rn=np.cross(t,nf[:nb]);rn/=np.maximum(np.linalg.norm(rn,axis=1,keepdims=True),1e-9);rn*=np.sign((rn*(f_[:nb]-f_.mean(0))).sum(1).sum() or 1);N.append(np.r_[rn,rn]);U.append(np.r_[uv[:nb],uv[:nb]]);R=np.r_[np.stack([i,j,i+nb],1),np.stack([j,j+nb,i+nb],1)]+o;q=np.concatenate(V);ccw=(p[:nb,0]*np.roll(p[:nb,1],-1)-np.roll(p[:nb,0],-1)*p[:nb,1]).sum()>0;R=R if ccw!=(sd>0) else R[:,[0,2,1]];x=np.cross(q[R[:,1]]-q[R[:,0]],q[R[:,2]]-q[R[:,0]]);N[-1]=N[-1]*(1 if (x*np.concatenate(N)[R[:,0]]).sum()>=0 else -1);Fs.append(R)
                V,N,U,F=np.concatenate(V),np.concatenate(N),np.concatenate(U),np.concatenate(Fs);W_=W(V) if W else s._panelw(sd,rigid,bone or ({'Jnt_C_Hip':1.} if body is not None else None),V);Q.append(dict(P=V,N=N,uv=U,F=F+i0,W=W_));i0+=len(V)
            part.L.append(_join(Q))
        if belt:   # its top is held by the belt: above that height it lies inside it
            T=legfit.inside(s.e,False,True)
            for q in part.L:
                P=q['P'];o=P.copy()
                if slope:s._round(P,T,slope)
                s._within(P,T,belt,.0015+tuck)
                if s.grid is not None and body is None:   # never under the trousers' cloth, however narrow the waist above is
                    sd,r,a=s.polar(P);u=s.under(P[:,1],a)+max(lift,.003);f=1+(np.maximum(u/np.maximum(r,1e-6),1)-1)*np.clip((belt+.012-P[:,1])/.02,0,1);cx,cz=s.axis(P[:,1]);P[:,0]=sd*(cx+(P[:,0]*sd-cx)*f);P[:,2]=cz+(P[:,2]-cz)*f
                s._thick(q,o)
        s.parts.append(part);part.rect=(X0,Y0,w,h);part.back=back;return part
    def skirt(s,name,top,hem,draw,fabric,flare=.12,lift=.006,pleats=0,depth=.005,span=(0.,180.),ppm=1300,belt=None,side=(1,-1),swing=.65,begin=None,thick=.003,on=None,level=False,snug=False,shape=None,weights=None):
        """a new short skirt round the hips, closed or open at the front/behind. hem: height by direction (0 front, 90 side, 180 behind), both sides alike; span: directions it covers on each side; flare: how much it widens
        per metre; pleats: how many, all round, of the given depth. draw(canvas): coordinates (direction, height); the drawing is laid on from the hem upwards, so that a border runs along the hem wherever that is.
        level: the drawing keeps its own heights (a tab or panel whose outline is cut by hem).
        on: only these pieces [(shape, piece)], the skin and new trousers are what it lies on (else all that is there and not named in belt)"""
        h_=lambda a:np.asarray(hem(np.asarray(a,float)),float);A0,A1=span;aa=np.linspace(A0,A1,181);lo=float(h_(aa).min());pad=3.;R=.205;w=int(np.radians(A1-A0+2*pad)*R*ppm)+2;h=int((top-lo+.012)*ppm)+2;X0,Y0=s.place(w,h)
        P=lambda p:np.stack([(p[:,0]-A0+pad)/(A1-A0+2*pad)*w-.5,(top+.006-p[:,1])*ppm-.5],-1);C=Canvas(w,h,P,fabric,ppm);draw(C);s.lay(C,X0,Y0);part=Part(name,[]);part.sk=True;begin=top-.05 if begin is None else begin
        y=np.arange(lo-.02,top+.021,.01)[::-1];t=np.arange(0,360,5.);G=s.bodyunder(np.repeat(y[:,None],72,1),np.repeat(t[None],len(y),0)) if on is None else s.hips(y,t,on);G=np.maximum(G,.05)
        X=G*np.sin(np.radians(t));Z=G*np.cos(np.radians(t))   # cloth spans from thigh to thigh: the hull of what is under it, a little softened
        for i in range(len(y)):
            H=np.array(shapely.MultiPoint(np.c_[X[i],Z[i]]).convex_hull.exterior.coords);d=np.c_[np.sin(np.radians(t)),np.cos(np.radians(t))];n=np.stack([H[1:,1]-H[:-1,1],-(H[1:,0]-H[:-1,0])],1);c=(n*H[:-1]).sum(1);f=np.sign(c)[:,None];n=n*f;c=c*f[:,0];q=d@n.T;G[i]=np.where(q>1e-9,c/np.maximum(q,1e-9),9.).min(1)
        G=np.maximum.accumulate(G,0);G=gaussian_filter(G,(1.5,1.2),mode=('nearest','wrap'));G=np.pad(G[::-1],((0,0),(2,2)),mode='wrap')
        rad=lambda y_,a:map_coordinates(G,[np.clip((y_-(lo-.02))/.01,0,len(G)-1),(a%360)/5+2],order=1)
        for l,(da,dy) in enumerate(((min(2.5,360/max(pleats,1)/6) if pleats else 3.,.011),(3.75,.016),(7.5,.025),(12.,.04),(20.,.07))):
            na=max(int(round((A1-A0)/da)),4);nv=max(int(round((top-lo)/dy)),3);a=np.linspace(A0,A1,na+1);v=np.linspace(0,1,nv+1);V,A_=np.meshgrid(v,a,indexing='ij');hh=h_(A_);y_=top+(hh-top)*V;fall=np.clip(begin-y_,0,None);r=rad(y_,A_)+lift+flare*fall-(max(lift-.003,0)*np.clip(1-(top-y_)/.04,0,1) if snug else 0)   # snug: its upper edge lies on the waist
            if pleats and l<4:r=r+depth*(np.clip(fall/.10,0,1))*np.cos(np.radians(A_)*pleats)
            if shape is not None:r=shape(y_,A_,rad(y_,A_),hh)   # Atelier.gown: a cut of its own
            tx=y_ if level else y_-(hh-lo);k=lambda i,j:i*(na+1)+j;i,j=np.meshgrid(np.arange(nv),np.arange(na),indexing='ij');i,j=i.ravel(),j.ravel();F=np.r_[np.stack([k(i,j),k(i+1,j),k(i+1,j+1)],1),np.stack([k(i,j),k(i+1,j+1),k(i,j+1)],1)];uv=P(np.c_[A_.ravel(),np.maximum(tx,lo).ravel()])+[X0,Y0];Q=[];i0=0;n=len(uv);rim=[k(nv,x) for x in range(na+1)]
            if A0>0:rim=[k(x,0) for x in range(nv+1)]+rim[1:]
            if A1<180:rim=rim+[k(x,na) for x in range(nv-1,-1,-1)]
            rim=np.array(rim)
            for sd in side:
                o=s.bodypoint(y_,A_*sd,r).reshape(-1,3);b=s.bodypoint(y_,A_*sd,r-thick).reshape(-1,3);f=F if sd>0 else F[:,[0,2,1]];nf=s._mean(o,f,A_.ravel(),(A0<=0,A1>=180));U=[uv,uv];VV=[o,b];NN=[nf,-nf];FF=[f,f[:,::-1]+n];m=len(rim)
                if l<3:
                    e=o[rim];g=np.gradient(e,axis=0);rn=np.cross(g,nf[rim]);rn/=np.maximum(np.linalg.norm(rn,axis=1,keepdims=True),1e-9);rn*=np.sign((rn*(e-o.mean(0))).sum()or 1);x=np.arange(m-1);z=np.r_[np.stack([x,x+1,x+m],1),np.stack([x+1,x+m+1,x+m],1)]+2*n;VV+=[np.r_[e,b[rim]]];NN+=[np.r_[rn,rn]];U+=[np.r_[uv[rim],uv[rim]]];c=np.concatenate(VV);cr=np.cross(c[z[:,1]]-c[z[:,0]],c[z[:,2]]-c[z[:,0]]);z=z if (cr*np.concatenate(NN)[z[:,0]]).sum()>=0 else z[:,::-1];FF+=[z]
                v_=np.concatenate(VV);f=np.concatenate(FF);x=np.cross(v_[f[:,1]]-v_[f[:,0]],v_[f[:,2]]-v_[f[:,0]]);N_=np.concatenate(NN);assert ((x*N_[f].mean(1)).sum(1)<0).mean()<.10,(name,'faces turned inside out')
                Q.append(dict(P=v_,N=N_,uv=np.concatenate(U),F=f+i0,W=None));i0+=len(v_)
            part.L.append(_joinp(Q))
        if belt:
            T=legfit.inside(s.e,False,True)
            for q in part.L:s._within(q['P'],T,belt,.0015)
        s._cl=None
        for q in part.L:q['W']=s.cloth(q['P'],swing) if weights is None else weights(q['P'])
        s._cl=None;s.parts.append(part);part.back=True;part.rect=(X0,Y0,w,h);return part
    @staticmethod
    def ahead(P):
        """1 before and at the side, 0 behind (there the back bends the other way)"""
        a=np.abs(np.degrees(np.arctan2(P[:,0],P[:,2])));return np.clip((115-a)/50,0,1)
    def hips(s,y,t,on):
        """like bodyunder(), of the body, the new trousers and the given pieces alone; where the outfit has left the body out, the measures of the game's own bodies"""
        u=np.stack(np.meshgrid(*[np.arange(9)]*2),-1).reshape(-1,2)/8.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)];Q=[np.einsum('ij,fjk->fik',u,p.L[0]['P'][p.L[0]['F']]).reshape(-1,3) for p in s.parts if p.name in('trousers','thigh')]
        for n,q in s.e.sh.items():
            f=s.e.faces(n,0)
            if 'hadow' in n or 'Grad' in n or not len(f):continue
            if 'Body' in n:f=f[(s.e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb')[f]<.1).all(1)]
            else:f=f[np.isin(s.e.pieces(n)[f[:,0]],[i for x,i in on if s.e.named(x)[0]==n])&(q['drop'][f]!=9).all(1)]
            if len(f):Q.append(np.einsum('ij,fjk->fik',u,q['P'][f]).reshape(-1,3))
        d=0 if s.sex=='F' else .086;m=getattr(s,'slimwaist',1.);a=np.interp(y-d,[.95,1.06,1.12],[.158,.122*m,.118*m])[:,None];b=np.interp(y-d,[.95,1.06,1.12],[.118,.094*m,.092*m])[:,None];r_=np.radians(t);G=1/np.sqrt((np.sin(r_)/a)**2+(np.cos(r_)/b)**2)
        if Q:P=np.concatenate(Q);r=np.hypot(P[:,0],P[:,2]);i=np.round((y[0]-P[:,1])/.01).astype(int);k=(i>=0)&(i<len(y))&(r<.32);np.maximum.at(G,(i[k],np.round(np.degrees(np.arctan2(P[k,0],P[k,2]))/5).astype(int)%72),r[k])
        return G
    @staticmethod
    def _mean(P,F,a,closed):
        """normals of one half; where the other half goes on (front, behind) they lie in the middle plane"""
        n=vnormals(P,F);n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        for c,e in zip(closed,(a.min(),a.max())):
            if c:k=np.abs(a-e)<1e-6;n[k,0]=0
        return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
    def _panelw(s,sd,rigid,bone,V):
        if bone:return {b.replace('S_','LR'[sd<0]+'_'):np.full(len(V),x) for b,x in bone.items()}
        if rigid is not None:
            y=np.array([rigid]);at=np.degrees(np.arctan2(*(lambda c,ax:((c[0]*sd-ax[0]),(c[2]-ax[1])))(V.mean(0),s.axis(V[:,1].mean()))));q=s.point(np.array([sd]),y,np.array([at]),s.under(y,np.array([at])));w=s.weights(q);return {b:np.full(len(V),x[0]) for b,x in w.items()}
        _,r,al=s.polar(V,np.full(len(V),sd));u=s.under(V[:,1],al);return s.weights(s.point(sd,V[:,1],al,np.minimum(u,r)))
    def own(s,shape,ids,move,W=None,sides=(1,),src=None,uvold=True,name=None,flip=False):
        """pieces of the outfit itself (or of src) once more in another place: move(P, side) gives the new places; W(P,side) the shares of the bones (default: as the leg under it)"""
        o=s.e if src is None else edit(src);n=o.named(shape)[0];q=o.sh[n];pc=o.pieces(n);N0=unpack(np.ascontiguousarray(raw(bytes(o.d),o.S[n][0]['_n0'],o.S[n][1],4)))[0];L=[]
        for l in range(len(o.S[n][2])):
            f=o.faces(n,l);f=f[np.isin(pc[f[:,0]],ids)]
            if not len(f):continue
            v,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);Q=[];i0=0
            for sd in sides:
                P0=q['P0'][v];P=move(P0.copy(),sd);nn=move(P0+N0[v]*1e-3,sd)-P;nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12);t=P[f];x=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*nn[f].sum(1)).sum();g=f if x>0 else f[:,[0,2,1]];Q.append(dict(P=P,N=nn,uv=q['uv'][v]*S,F=g+i0,W=(W or (lambda P,sd:s.near(P,sd)))(P,sd),src=v));i0+=len(P)
            L.append(_join(Q))
        p=Part(name or 'own',L,old=True);s.parts.append(p);return p
    def near(s,P,sd,rigid=True):
        """shares of the leg's bones under the points"""
        if rigid:c=P.mean(0)[None];_,r,a=s.polar(c,np.array([sd]));w=s.weights(s.point(np.array([sd]),c[:,1],a,np.minimum(r,s.under(c[:,1],a))));return {b:np.full(len(P),x[0]) for b,x in w.items()}
        _,r,a=s.polar(P,np.full(len(P),sd));return s.weights(s.point(sd,P[:,1],a,np.minimum(r,s.under(P[:,1],a))))
    def frame(s,sd,y,a,lift=0.):
        """a place on the leg: (point, matrix with the columns across, up, out)"""
        h=lambda yy,aa:s.point(np.array([sd]),np.array([yy]),np.array([aa]),s.under(np.array([yy]),np.array([aa])))[0];d=.02;p=h(y,a);up=h(y+d,a)-h(y-d,a);ac=(h(y,a+12)-h(y,a-12))*sd;o=np.cross(ac,up);o/=np.linalg.norm(o);o=o if (o@(p-np.array([sd*s.axis(y)[0],y,s.axis(y)[1]])))>0 else -o;up-=o*(o@up);up/=np.linalg.norm(up);x=np.cross(up,o);return p+o*lift,np.stack([x,up,o],1)
    def borrow(s,donor,ids,dye,shape='Dress',fit_=True,move=None,W=None,name=None,scale_=1.,lift=0.,draw=None):
        """pieces of another vanilla outfit on this unit's legs, repainted: dye(region, colour picture) -> colours; the pictures are copied to the new sheet"""
        o=edit(donor);n=next((k for k in o.named(shape) if k.endswith('Mat_Dress')),o.named(shape)[0]);q=o.sh[n];pc=o.pieces(n);dk=donorkind(donor);f0=o.faces(n,0);f0=f0[np.isin(pc[f0[:,0]],ids)];pic=pictures(donor)
        # islands of the picture
        import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
        v=np.unique(f0);u=q['uv'][v]*S;m=np.zeros((S//4,S//4),np.uint8)
        for t in f0:cv2.fillPoly(m,[np.round(q['uv'][t]*S/4*16).astype(np.int32)],1,cv2.LINE_8,4);cv2.polylines(m,[np.round(q['uv'][t]*S/4*16).astype(np.int32)],True,1,1,cv2.LINE_8,4)
        m=cv2.dilate(m,np.ones((3,3),np.uint8));k,lb=cv2.connectedComponents(m);rects=[]
        for i in range(1,k):ys,xs=np.nonzero(lb==i);rects.append([xs.min()*4,ys.min()*4,min(xs.max()*4+4,S),min(ys.max()*4+4,S)])
        put=[]
        for x0,y0,x1,y1 in rects:
            w,h=x1-x0,y1-y0;w2,h2=int(round(w*scale_)),int(round(h*scale_));X0,Y0=s.place(w2,h2);R=[pic[c][y0:y1,x0:x1].copy() for c in('BC','NM','MU')];cm=pic['CM'][y0:y1,x0:x1] if 'CM' in pic else np.zeros((h,w,4),np.uint8);R=dye(R,cm)
            if draw:R=draw(R,(x0,y0,x1,y1))
            if scale_!=1:R=[cv2.resize(r,(w2,h2),interpolation=cv2.INTER_AREA) for r in R]
            s.lay(R,X0,Y0);put.append((x0,y0,x1,y1,X0,Y0))
        def uvm(uv,f):
            o_=np.zeros((len(f),3,2));U=uv[f]*S;c=U.mean(1);i=lb[np.clip((c[:,1]/4).astype(int),0,S//4-1),np.clip((c[:,0]/4).astype(int),0,S//4-1)];
            if (i==0).any():
                cs=np.array([[(r[0]+r[2])/2,(r[1]+r[3])/2] for r in put]);i=np.where(i==0,1+((c[:,None]-cs[None])**2).sum(2).argmin(1),i)
            A=np.array(put,float)[i-1];return (np.clip(U,A[:,None,:2],A[:,None,2:4])-A[:,None,:2])*scale_+A[:,None,4:6]
        N0=unpack(np.ascontiguousarray(raw(bytes(o.d),o.S[n][0]['_n0'],o.S[n][1],4)))[0];L=[]
        for l in range(len(o.S[n][2])):
            f=o.faces(n,l);f=f[np.isin(pc[f[:,0]],ids)]
            if not len(f):continue
            v,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3);P=q['P0'][v].copy();nn=N0[v]
            if fit_:
                sv=np.where(P[:,0]>=0,1,-1);_,r,a=s.polar(P,sv);d=skin(s.kind,P[:,1],a)-skin(dk,P[:,1],a);P2=s.point(sv,P[:,1],a,r+d+lift);P=P2
            if move:P1=move(P.copy());nn=move(P+nn*1e-3)-P1;nn/=np.linalg.norm(nn,axis=1,keepdims=True);P=P1
            i,uv,g=corners(f,uvm(q['uv'][v],f))
            if W:w=W(P[i])
            else:
                w={}
                for j in range(q['W'].shape[1]):
                    for b in np.unique(q['bone'][q['I'][v,j]]):
                        k_=(q['bone'][q['I'][v,j]]==b)*q['W'][v,j]
                        if k_.max()>0:t=str(b) if str(b) in s.e.pal else _bone(s.e,str(b));w[t]=w.get(t,0)+k_[i]
            L.append(dict(P=P[i],N=nn[i],uv=uv,F=g,W=w))
        p=Part(name or donor,L);s.parts.append(p);return p
def _bone(e,b):
    for t in(re.sub('Leg1Twist','Leg1',b),re.sub('Leg1$','Leg1Twist',b),re.sub('Knee|Foot','Leg2',b),re.sub('Hip$','Leg1',b)):
        if t in e.pal:return t
    return 'Jnt_C_Hip'
def _ring(g,st):
    """points along the outline: its corners stay"""
    c=np.array(g.exterior.coords)[:-1];o=[]
    for a,b in zip(c,np.roll(c,-1,0)):
        k=max(1,int(np.ceil(np.linalg.norm(b-a)/st)));o+=[a+(b-a)*i/k for i in range(k)]
    return np.array(o)
def _join(Q):
    w={}
    n=[len(q['P']) for q in Q];a=np.r_[0,np.cumsum(n)]
    for i,q in enumerate(Q):
        for b,x in (q['W'] or {}).items():w.setdefault(b,np.zeros(a[-1]))[a[i]:a[i+1]]+=x
    o={k:np.concatenate([q[k] for q in Q]) for k in('P','N','uv','F')};o['W']=w or None
    if 'src' in Q[0]:o['src']=np.concatenate([q['src'] for q in Q])
    return o
