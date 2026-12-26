"""The last step of an outfit whose skirt is laid round the legs: the cloth behind the hip sits in the saddle, in front of its raised back, as on the game's own mounted outfits. A full skirt, a fur or a
sash reached through that back, and the saddle showed as spots in the cloth. Every column of cloth behind the hip is moved towards the body as far as its outermost layer needs, all layers and the skin under them by the same way,
so that none comes through another; above the saddle's back the cloth gets its fullness back over a hand's breadth.
It may lie 35 mm deep in the padding, as the game's own mounted outfits do (CD_354a: 40 mm and more): pressed clear of it, the hip got flat and belts, bows and pouches were crushed.
The sleeves of a robe in one piece stay out of it, and pieces named in `rest` (wraps.py): a belt over a bodice, a ring that holds a bow.
A braid or a train that lies far behind on the mount hangs on its own joints and stays out of it.
python3 settle.py DIR CD_...   works on DIR/CD_xxx.zst in place"""
import os,sys
import numpy as np
from scipy.ndimage import gaussian_filter,minimum_filter,maximum_filter
import tview
from wrap import _depth,upper
ARMS=('CD_290','CD_276','CD_288','CD_285','CD_283')
X0,Y0,SC,NX,NY=-.3,.78,250,150,135   # the map: 4 mm a point
def back(m,b,arms=ARMS):
    """how far back cloth can go in the hip's own space, by height and side: the front of the saddle's back"""
    from contact import P,tune,armours
    sk,h,o=b.skin,b.ix['Jnt_C_Hip'],np.full((NY,NX),-9.);b.skin=lambda W:W.copy();I=np.linalg.inv(b.W0[h])
    for a in arms:
        if a not in armours(m):continue
        tview.TUNE_FOR=tune(a)
        for cn,fr in(('IdleLoop',[.1,.6]),('RunLoop',[.3])):
            try:S=tview.mounted(b,m,P,a,cn,fr,settle=1)
            except AttributeError:continue   # this class has no such clip for the unit
            for W,(T,F),_ in S:
                A=np.linalg.inv(W[h]@I);T=T@A[:3,:3].T+A[:3,3]
                k=(T[F][:,:,2].min(1)<-.05)&(T[F][:,:,2].min(1)>-.30)&(np.cross(T[F[:,1]]-T[F[:,0]],T[F[:,2]]-T[F[:,0]])[:,2]>0);z,_=_depth(np.c_[(T[:,0]-X0)*SC,(T[:,1]-Y0)*SC,T[:,2]+10],F[k],250,4*NX,0,NY);o=np.maximum(o,np.where(z>0,z-10,-9)[:,:NX])
    b.skin=sk;return o
def hard(q,x):
    """is this piece held by one joint alone"""
    b=q['I'][x].ravel();w=q['W'][x].ravel();t=np.bincount(b.astype(int),w);return t.max()>.985*w.sum()
def push(m,path,o):
    """o {shape: [(pieces, how far at the top, at the lower end[, (height where it starts, height from which it is all of it)])]}: what lies half in the cloth under it comes out of it, away from the middle of the body"""
    if not o:return
    from rideredit import Edit
    e=Edit(m,path);o0=Edit(m)
    for q in e.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in e.named(a_):
            q=e.sh[n];P=q['P'];pc=o0.pieces(n)[:len(o0.sh[n]['P0'])];z=min(len(pc),len(P))
            for ids,a,b,*h in x_:
                v=np.flatnonzero(np.isin(pc[:z],ids));y=P[v,1];r=P[v]*[1,0,1];r/=np.maximum(np.linalg.norm(r,axis=1,keepdims=True),1e-3);t=np.clip((h[0][0]-y)/(h[0][0]-h[0][1]),0,1) if h else (y.max()-y)/max(np.ptp(y),1e-3);P[v]+=r*(a+(b-a)*t*t)[:,None];q['done'][v]=True
    e.save(path)
def dome(m,path,o):
    """o {shape: [(pieces, how much)]}: a panel over the lap that lay flat between the thighs while they came through at its sides: its sides rise over them"""
    if not o:return
    from rideredit import Edit
    e=Edit(m,path);o0=Edit(m)
    for q in e.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in e.named(a_):
            q=e.sh[n];P=q['P'];pc=o0.pieces(n)[:len(o0.sh[n]['P0'])];z=min(len(pc),len(P))
            for ids,a in x_:
                v=np.flatnonzero(np.isin(pc[:z],ids));t=np.clip((np.abs(P[v,0])-.03)/.09,0,1);t=t*t*(3-2*t)*np.clip((P[v,1].max()-P[v,1])/.05,0,1);P[v,1]+=.7*a*t;P[v,2]+=.7*a*t;q['done'][v]=True
    e.save(path)
def stick(m,path,o):
    """o {shape: [(point, to point)]}: a point that strayed from its hem goes where the other one of the same hem is, and with its joints"""
    if not o:return
    from rideredit import Edit
    e=Edit(m,path)
    for q in e.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in e.named(a_):
            q=e.sh[n];i,j=np.array(x_).T
            for k in('P','W','I'):q[k][i]=q[k][j]
            q['done'][i]=True
    e.save(path)
def even(m,path,o,band=.14,snap=.035):
    """o {shape: [(pieces, height or None[, how far up])]}: the hem of these pieces, taken together, becomes one even line round each leg: what is above it moves along, less and less. None: the slanted line that fits the hem best; ('as', d): the line of the entry before it, d higher: a lining"""
    if not o:return
    from rideredit import Edit
    e=Edit(m,path);o0=Edit(m)
    for q in e.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in e.named(a_):
            q=e.sh[n];P=q['P'];pc=o0.pieces(n)[:len(o0.sh[n]['P0'])];z=min(len(pc),len(P));f=e.faces(n,0);f=f[e.kept(n,0)];f=f[(f<z).all(1)];f=f[np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)>1e-7]
            line={}
            for ids,T,*w in x_:
                bd=w[0] if w else band;on=np.zeros(len(P),bool);on[:z]=np.isin(pc[:z],ids);g=f[on[f].all(1)]
                ix=np.unique(P.round(4),axis=0,return_inverse=True)[1].ravel();ed=np.concatenate([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]);_,j,c_=np.unique(np.sort(ix[ed],1),axis=0,return_inverse=True,return_counts=True);fr=np.zeros(len(P),bool);fr[ed[c_[j.ravel()]==1]]=True   # points on a free edge
                for s in(1,-1):
                    h=g[(P[g][:,:,0]*s>.005).all(1)]
                    if not len(h):continue
                    E=np.unique(np.sort(np.concatenate([h[:,[0,1]],h[:,[1,2]],h[:,[2,0]]]),1),axis=0);t=np.linspace(0,1,9)[:,None,None];S=(P[E[:,0]][None]*(1-t)+P[E[:,1]][None]*t).reshape(-1,3);lo=np.percentile(S[:,1],1);r=S[S[:,1]<lo+.10];c=(r.min(0)+r.max(0))/2;N=48
                    A=lambda p:np.arctan2(p[:,0]-c[0],p[:,2]-c[2]);S=S[S[:,1]<lo+bd];b=((A(S)+np.pi)/(2*np.pi)*N).astype(int)%N;y=np.full(N,9.);np.minimum.at(y,b,S[:,1]);ok=np.flatnonzero(y<8);x=(np.arange(N)+.5)/N*2*np.pi-np.pi
                    if len(ok)<6:continue
                    y=np.interp(x,x[ok],y[ok],period=2*np.pi);M=np.c_[np.ones(N),np.cos(x),np.sin(x)]
                    if isinstance(T,tuple):t_=lambda a,g_=line[s],d_=T[1]:g_(a)+d_
                    elif T is None:
                        k=np.ones(N,bool)
                        for _ in range(4):co=np.linalg.lstsq(M[k],y[k],rcond=None)[0];d=np.abs(y-M@co);k=d<=np.sort(d)[int(N*.7)]
                        t_=lambda a,co=co:co[0]+co[1]*np.cos(a)+co[2]*np.sin(a)
                    else:t_=lambda a:np.full(len(a),float(T))
                    if not isinstance(T,tuple):line[s]=t_
                    if np.median(np.abs(y[ok]-t_(x[ok])))>.12:continue   # these end elsewhere
                    v=np.unique(h);a=A(P[v]);yl=np.interp(a,x,y,period=2*np.pi);tg=t_(a);tg=np.where(np.abs(tg-yl)<.08,tg,yl);Y=P[v,1];top=np.maximum(tg,yl)+bd;u=np.clip((top-Y)/(top-yl),0,1);new=Y+(tg-yl)*u;new=np.where(fr[v]&(new<tg+snap),tg,new);new=np.maximum(new,tg);k=np.abs(new-Y)>1e-4;P[v[k],1]=new[k];q['done'][v[k]]=True
                    print(m,'hem even',n,ids,s,'most %.3f'%np.abs(new-Y).max(),int(k.sum()))
    e.save(path)
def dye(m,path,o):
    """o {shape: [(piece, (x from, to), (y from, to), (z from, to), (x, y, z))]}: the points of a piece in this box (places of the normal outfit) take the colour the piece has at the last place: a lining that shows in a gap"""
    if not o:return
    from rideredit import Edit
    from scipy.spatial import cKDTree
    e=Edit(m,path);o0=Edit(m)
    for q in e.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in e.named(a_):
            q=e.sh[n];P=o0.sh[n]['P0'];pc=o0.pieces(n);z=min(len(q['P0']),len(P))
            for i,uv in [t for t in x_ if len(t)==2]:e.paint(n,np.array(i),np.array(uv));q['done'][list(i)]=True   # these points take this place in the picture
            for i,x,y,z_,c,*w in [t for t in x_ if len(t)>2]:   # one more: only the points of another colour (more than that far off), and each takes the nearest point's place in the picture that has the right one
                k=np.flatnonzero(pc[:z]==i);j=k[np.linalg.norm(P[k]-c,axis=1).argmin()] if len(c)==3 else 0;g=k[np.all([(P[k,a]>=r[0])&(P[k,a]<=r[1]) for a,r in enumerate((x,y,z_))],0)]
                if w:
                    b=tview.rider(m,path);T=b.tex.astype(float);C=lambda v:T[(q['uv'][v,1]%1*T.shape[0]).astype(int)%T.shape[0],(q['uv'][v,0]%1*T.shape[1]).astype(int)%T.shape[1]]
                    t0=C(np.array([j])) if len(c)==3 else T[int(c[1]%1*T.shape[0]),int(c[0]%1*T.shape[1])];far=np.linalg.norm(C(k)-t0,axis=1)>w[0];ok=k[~far];g=np.intersect1d(g,k[far]);uv=np.array(c) if len(c)==2 else q['uv'][ok[cKDTree(P[ok]).query(P[g])[1]]] if len(g) else np.zeros((0,2))
                else:uv=q['uv'][j] if len(c)==3 else np.array(c)   # two numbers: a place in the picture
                e.paint(n,g,uv);q['done'][g]=True;print(m,'dyed',n,i,len(g))
    e.save(path)
def limbs(m,path):
    """names of the joints of capes and of hanging sleeves, with all that hangs on them: they are not part of the skirt"""
    b=tview.rider(m,path);c=tview.Cloth(b);gs=set(tview.cape_groups(b,c));js={int(i) for i,g in zip(c.i,c.gid) if g in gs}|{i for i,n in enumerate(b.name) if any(t in n for t in('Arm','Hand','Wrist','Elbow'))}
    for i,p in enumerate(b.par):
        if p in js:js.add(i)
    return np.array([b.name[i] for i in js])
def legwear(e,n):
    """pieces that go right round each leg and never cross the middle between them: tights and trousers, also when they reach the waist"""
    g=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2);g=(g+1/3)/5;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];pc=e.pieces(n);f=e.faces(n,0);P=e.sh[n]['P0'];o=[]
    for i in np.unique(pc[f[:,0]]):
        S=np.einsum('ij,fjk->fik',g,P[f[pc[f[:,0]]==i]]).reshape(-1,3);c=[]
        if ((S[:,1]>.40)&(S[:,1]<.66)&(np.abs(S[:,0])<.008)).any():continue
        for t in 'LR':
            a,b=e.X['Jnt_%s_Leg1'%t],e.X.get('Jnt_%s_Knee'%t,e.X['Jnt_%s_Leg2'%t])
            for y in np.linspace(b[1]+.06,a[1]-.14,4):
                k=np.abs(S[:,1]-y)<.03;d=S[k][:,[0,2]]-(a+(b-a)*(a[1]-y)/(a[1]-b[1]))[[0,2]];k=np.hypot(*d.T)<.13;c.append(len(np.unique(((np.arctan2(d[k,1],d[k,0])+np.pi)/(2*np.pi)*16).astype(int)%16))/16)
        if min(c)>.9:o.append(int(i))
    return o
def slit(m,path,o):
    """o dict(h=[(height, half width), ...] from the top down, but={shape: pieces}): a riding slit in the front of a skirt. Cloth nearer to the middle than the half width at its height goes, all layers along the
    same line; the edge is cut through the faces, so it is straight, and nothing else moves. Small ornaments go or stay whole; but: pieces that stay as they are
    (panels, trousers); beads: the links of a chain across the front stay too; cut: ornaments that count as part of the skirt although they hang on the leg's bones; close: (d, r, y); only: nothing but these pieces;
    part: (over which width, pieces): the edges of an open front move aside, nothing is cut;
    more: a second slit with settings of its own, for a panel that is wider than the slit in the skirt under it"""
    if not o:return
    from rideredit import Edit
    e=Edit(m,path);o0=Edit(m);cape=limbs(m,path);hy,hw=(np.array(x,float) for x in zip(*sorted(o['h'])));no={n:[i for a,b in o.get('but',{}).items() if n in e.named(a) for i in b] for n in e.sh};hw=np.r_[hw,0.];hy=np.r_[hy,hy[-1]+1e-4]
    on={n:[i for a,b in o['only'].items() if n in e.named(a) for i in b] for n in e.sh} if o.get('only') else None
    sd=[np.array(x,float) for x in zip(*sorted(o['left']))] if o.get('left') else None   # left [(height, x)]: there the cloth goes up to that x, on the rider's left: to a slit the skirt has anyway
    W_=lambda p:np.where((p[:,0]>0)&(sd is not None),np.maximum(np.interp(p[:,1],hy,hw),np.interp(p[:,1],*sd,right=0) if sd else 0),np.interp(p[:,1],hy,hw))
    F=lambda p:np.where((p[:,2]>.0)&(p[:,1]<hy[-1]),np.abs(p[:,0])-W_(p),1.)
    for q in e.sh.values():q['done'][:]=False
    if o.get('part'):   # a skirt that is open in front: its two edges move aside with their trims instead of being cut
        for n,q in e.sh.items():
            ids=[i for a,b in o['part'][1].items() if n in e.named(a) for i in b]
            if not ids:continue
            p=q['P'];pc=o0.pieces(n)[:len(p)];w_=W_(p)*(p[:,1]<hy[-1])*np.clip(p[:,2]/.05,0,1);R_=w_+o['part'][0];ax=np.abs(p[:,0]);k=np.isin(pc,ids)&(p[:,2]>0)&(w_>0)&(ax<R_);p[:,0]=np.where(k,np.sign(p[:,0])*(w_+ax*(R_-w_)/np.maximum(R_,1e-6)),p[:,0]);q['done'][k]=True
        e.save(path);print(m,'the open front moves aside');return
    for n,q in e.sh.items():
        if 'hadow' in n or 'Body' in n or 'Parts' in n:continue
        P=q['P'].copy();pc=o0.pieces(n)
        if len(pc)<len(P):continue
        pc=pc[:len(P)];y0=o0.sh[n]['P0'];can=~np.isin(pc,no[n]);can&=np.isin(pc,on[n]) if on is not None else True
        if len(cape):can&=(q['W']*np.isin(np.array(q['bone'])[q['I']],cape)).sum(1)<.3
        if o.get('moved'):can&=np.linalg.norm(P-y0[:len(P)],axis=1)<.10   # the copy of a panel that slid up
        leg=e.on(n,'Leg|Knee|Foot|Toe')[:len(P)]
        lw_=legwear(o0,n)
        for i in np.unique(pc):   # boots, straps, knee plates, tights and trousers are not cut
            v=np.flatnonzero(pc==i)
            if i not in o.get('cut',()) and (i in lw_ or y0[v,1].max()<.60 or y0[v,1].max()<1.0 and leg[v].mean()>.6):can[v]=False
        f_=F(P);IN=can&(f_<0)
        for i in np.unique(pc[IN]):   # an ornament, or a piece that only just reaches into the slit
            v=np.flatnonzero(pc==i)
            if np.ptp(y0[v],axis=0).max()<.10:IN[v]=IN[v].mean()>(.0 if i in o.get('cut',()) else .5)
        for i in np.unique(pc[IN]):   # flaps, shorts and belts that end above the lap stay; beads: so do the links of a chain across the front
            v=np.flatnonzero(pc==i);d_=np.ptp(y0[v],axis=0).max()
            if d_>=.10 and y0[v,1].min()>.62 or d_<.10 and o.get('beads') and y0[v,1].min()>.62:IN[v]=False
        if not IN.any():continue
        small=np.zeros(pc.max()+1,bool);a_=np.full((pc.max()+1,3),9.);b_=-a_;np.minimum.at(a_,pc,y0);np.maximum.at(b_,pc,y0);small=(b_-a_).max(1)<.10
        uv0=q['uv'].copy();q['uv']=q['uv'].copy();g=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel();T={};k_=0
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);z=IN[f];e.lose(n,l,z.all(1)|z.any(1)&small[pc[f[:,0]]]);c=f[z.any(1)&~z.all(1)&~small[pc[f[:,0]]]];k_+=int(z.all(1).sum())
            for i in range(3):
                for j in range(3):
                    if i!=j:
                        for a,b in c[IN[c[:,i]]&~IN[c[:,j]]][:,[i,j]]:T.setdefault(int(a),set()).add(int(b))
        where={}
        for a,bs in T.items():
            for b in bs:
                lo,hi=0.,1.
                for _ in range(18):
                    t=(lo+hi)/2
                    if F((P[a]+(P[b]-P[a])*t)[None])[0]<0:lo=t
                    else:hi=t
                p=P[a]+(P[b]-P[a])*hi;d=float(np.linalg.norm(p-P[a]));x=where.setdefault(int(g[a]),[]);x.append((d,tuple(p)))
        for a,bs in T.items():
            to=np.array(min(where[int(g[a])])[1]);b=min(bs,key=lambda b:np.linalg.norm(np.cross(P[b]-P[a],to-P[a]))/max(np.linalg.norm(P[b]-P[a]),1e-6));t=float(np.clip((to-P[a])@(P[b]-P[a])/max(((P[b]-P[a])**2).sum(),1e-9),0,1))
            q['P'][a]=to;q['uv'][a]=uv0[a]*(1-t)+uv0[b]*t;M=np.zeros(len(q['bone']));np.add.at(M,q['I'][a],q['W'][a]*(1-t));np.add.at(M,q['I'][b],q['W'][b]*t);o_=np.argsort(-M)[:q['W'].shape[1]];w=M[o_]/M[o_].sum();q['W'][a]=w;q['I'][a]=np.where(w>0,o_,0);q['done'][a]=True
        if o.get('close'):   # the cloth beside the slit moves in again by d, over the width r: there is no leg under it
            d_,r_,yt=o['close'];p=q['P'];w_=np.interp(p[:,1],hy[:-1],hw[:-1]);k=can&(p[:,2]>0)&(p[:,1]<yt)&(np.abs(p[:,0])>=w_-1e-3);t=np.clip(1-(np.abs(p[:,0])-w_)/r_,0,1);t=t*t*(3-2*t)*np.clip((yt-p[:,1])/.08,0,1)*np.clip(p[:,2]/.06,0,1);p[:,0]=np.where(k,p[:,0]-np.sign(p[:,0])*d_*t,p[:,0]);q['done'][k&(t>0)]=True
        q['uvs']=np.array(sorted(T),int);print(m,'slit',n,k_,'faces gone,',len(T),'points on its edge')
    e.save(path)
    if o.get('more'):slit(m,path,o['more'])
def narrow(m,path,o):
    """o (height, radius, share[, shapes]): below that height, what stands further than the radius from the middle of its own leg comes in to that share of the rest. The length, the folds and the hem stay,
    small ornaments move whole: a flared train that went through an ostrich's wings"""
    if not o:return
    from rideredit import Edit
    top,R,f,*w=o;e=Edit(m,path);o0=Edit(m);ax={s:np.array([s*.10,.0]) for s in(1,-1)}   # the middle of each leg as the model stands
    cape=limbs(m,path)   # they keep their shape
    for q in e.sh.values():q['done'][:]=False
    for n in(e.sh if not w else [x for a in w[0] for x in e.named(a)]):
        if 'hadow' in n or 'Body' in n or 'Parts' in n:continue   # weapons keep their shape
        q=e.sh[n];P=q['P'];pc=o0.pieces(n)[:len(o0.sh[n]['P0'])];z=min(len(pc),len(P));D=np.zeros((len(P),2))
        for s in(1,-1):
            v=np.flatnonzero((P[:,0]*s>=0)&(P[:,1]<top));d=P[v][:,[0,2]]-ax[s];r=np.linalg.norm(d,axis=1);t=np.clip((top-P[v,1])/.25,0,1);t=t*t*(3-2*t);k=r>R;D[v[k]]=-(d[k]/r[k,None])*((r[k]-R)*(1-f)*t[k])[:,None]
        if len(cape):D*=(1-np.clip((q['W']*np.isin(np.array(q['bone'])[q['I']],cape)).sum(1)*2,0,1))[:,None]
        for i in np.unique(pc[:z]):
            v=np.flatnonzero(pc[:z]==i)
            if np.ptp(P[v],axis=0).max()<.10:D[v]=D[v].mean(0)
        k=np.abs(D).max(1)>1e-5;q['P'][k,0]+=D[k,0];q['P'][k,2]+=D[k,1];q['done'][k]=True
        if k.any():print(m,'drawn in to the leg',n,int(k.sum()),'points, most',round(float(np.linalg.norm(D,axis=1).max()),3))
    e.save(path)
def settle(m,path,gap=-.035,inner=.02,low=.86,say=True,least=-.135,most=.11,whole_=.26,under=None):
    """under: (arms, up to which height, how steeply it runs out upwards, how far to the sides, how far down): only the cloth under the seat, drawn in as if the rider sat on it"""
    from rideredit import Edit
    from peplum import WRAPS as WR
    if not under:stick(m,path,WR.get(m,{}).get('stick',{}));even(m,path,WR.get(m,{}).get('even',{}));push(m,path,WR.get(m,{}).get('push',{}));dome(m,path,WR.get(m,{}).get('dome',{}));dye(m,path,WR.get(m,{}).get('dye',{}));slit(m,path,WR.get(m,{}).get('slit'));narrow(m,path,WR.get(m,{}).get('narrow'))
    if WR.get(m,{}).get('clear') and not under:gap,least=.006,-.095   # a cape lies on this cloth and over the saddle's back: all of it stays clear of the saddle
    still=WR.get(m,{}).get('still',{});rest=WR.get(m,{}).get('rest',{});deep=WR.get(m,{}).get('deep') if not under else None;most=most if under else WR.get(m,{}).get('most',most);low=.79 if deep else low;R_=0;b=tview.rider(m,path);e=Edit(m,path);crush={n:[i for a_,b_ in WR.get(m,{}).get('crush',{}).items() if n in e.named(a_) for i in b_] for n in e.sh};y=Y0+(np.arange(NY)+.5)/SC;L=back(m,b,under[0]) if under else back(m,b)
    if under:L[y>under[1]]=-9.
    ok=(L>-.30)&(y[:,None]>low);L=np.where(ok,L,-9.);L=np.maximum(L,maximum_filter(np.where(L<-5,-.32,L),(7,13)));L=np.maximum(L,gaussian_filter(L,(3,6)));ok=(L>-.30)&(y[:,None]>low);L=np.where(ok,np.minimum(L+gap,least),-9.)
    names=[n for n in e.sh if 'hadow' not in n];g=np.stack(np.meshgrid(*[np.arange(5)]*2),-1).reshape(-1,2);g=(g+1/3)/5;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)];O=np.full((NY,NX),9.);K={}
    y_=.40 if under else .78
    for n in names:
        q=e.sh[n];P=q['P'];k=((e.on(n,'Arm|Hand|Finger|Wrist|Elbow|Thumb|Clavicle')<.3) if 'Body' in n else (e.on(n,'Hip|Leg1|Cloth|Skirt|Sk_|Spine[123]')>.5))&(upper(e,n)<.3)&(P[:,2]<.03)&(P[:,1]<1.31)&(P[:,1]>y_);z_=e.pieces(n);m_=min(len(z_),len(P));c_=np.bincount(z_[:m_]);h_=(P[:m_,2]<-.05)&(P[:m_,1]>.78)&(P[:m_,1]<1.31);r_=np.bincount(z_[:m_],k[:m_]&h_,minlength=len(c_))/np.maximum(np.bincount(z_[:m_],h_,minlength=len(c_)),1);C_=h_&(np.abs(P[:m_,0])<.22);ce=np.bincount(z_[:m_],(e.on(n,'Hip|Leg1|Skirt|Sk_|Spine[12]')[:m_]>.5)&C_,minlength=len(c_))/np.maximum(np.bincount(z_[:m_],C_,minlength=len(c_)),1);lo_=np.full(len(c_),9.);np.minimum.at(lo_,z_[:m_],P[:m_,1]);robe=(r_<=.5)&(ce>.5)&(lo_<.5);k[:m_]=(((r_>.5)|robe)[z_[:m_]] if 'Body' not in n else k[:m_])&(P[:m_,2]<.03)&(P[:m_,1]<1.31)&(P[:m_,1]>y_);k[:m_]&=~(robe[z_[:m_]]&(np.abs(P[:m_,0])>.27));far_=np.bincount(z_[:m_],P[:m_,2]<-.36,minlength=len(c_))>0;k[:m_]&=True if under else ~(far_[z_[:m_]]&(e.on(n,'Cloth')[:m_]>.5));k[:m_]&=~np.isin(z_[:m_],[i for a_,b_ in rest.items() if n in e.named(a_) for i in b_]);K[n]=k;f=e.faces(n,0);f=f[k[f].all(1)];f=f[~np.isin(z_[f[:,0]],[i for a_,b_ in still.items() if n in e.named(a_) for i in b_])]   # plates and chains that stay as they are do not press the cloth
        if len(f) and 'Body' not in n:p=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);j,i=((p[:,1]-Y0)*SC).astype(int),((p[:,0]-X0)*SC).astype(int);u=(j>=0)&(j<NY)&(i>=0)&(i<NX);np.minimum.at(O,(j[u],i[u]),p[u,2])
    O=minimum_filter(O,(5,5));most=np.maximum(most,np.interp(y,*zip(*deep))[:,None]) if deep else most;s=np.where((L>-5)&(O<L),np.minimum(L-O,most),0.);s0=s.max()
    s=maximum_filter(s,(11,19))
    for ax,per in((0,under[2] if under else .55),(1,2. if under else WR.get(m,{}).get('side',1.5))):   # side: how steeply it runs out to the sides; runs out over a hand's breadth upwards and to the sides: no ledge above the saddle
        t=s.copy()
        for d in range(1,60):
            for g_ in((d,) if ax==0 else(d,-d)):r=np.zeros_like(s);z=slice(max(g_,0),None) if g_>0 else slice(None,g_);w=slice(None,-g_) if g_>0 else slice(-g_,None);r[(z,) if ax==0 else(slice(None),z)]=s[(w,) if ax==0 else(slice(None),w)];t=np.maximum(t,r-d/SC*per)
        s=t
    s=gaussian_filter(s,(6,9))*np.clip((1.29-y)/.08,0,1)[:,None]
    c=0;Z0={}
    for n,k in K.items():
        q=e.sh[n];P=q['P'];v=np.flatnonzero(k&(P[:,2]<inner));q['done'][:]=False
        if not len(v):continue
        Z0[n]=P[:,2].copy()
        fy=np.clip((P[v,1]-Y0)*SC-.5,0,NY-1.001);fx=np.clip((P[v,0]-X0)*SC-.5,0,NX-1.001);j,i=fy.astype(int),fx.astype(int);a,h=fy-j,fx-i;t=(s[j,i]*(1-h)+s[j,i+1]*h)*(1-a)+(s[j+1,i]*(1-h)+s[j+1,i+1]*h)*a;t=t*np.clip(1-(Y0-P[v,1])/under[4],0,1)*np.clip((under[3]-np.abs(P[v,0]))/.06,0,1) if under else np.where(P[v,1]<Y0,0,t);z=P[v,2]+t*np.clip((inner-P[v,2])/.10,0,1);w=np.abs(z-P[v,2])>1e-5
        P[v[w],2]=z[w];q['done'][v[w]]=True;c+=w.sum()
        if 'Body' in n:continue
        z_=e.pieces(n);m_=min(len(z_),len(P))   # a sheath, a pouch, a stud: hard, held by one joint, not all round the body: it moves as one and keeps its shape
        u=v[w];u=u[u<m_]
        for i in np.unique(z_[u]):
            x=np.flatnonzero(z_[:m_]==i)
            if len(x)<3:continue
            if np.ptp(P[x,0])<.17 and hard(q,x):P[x,2]=Z0[n][x]+(P[x,2]-Z0[n][x]).max();q['done'][x]=True;continue
            A=P[x].copy();A[:,2]=Z0[n][x]
            if np.ptp(A,axis=0).max()>whole_ or i in crush.get(n,[]):continue   # a bow, a disc, a scale, a flap on the belt: turned and moved, not squashed; a little outside the cloth it lay on
            C=P[x].copy();a_,c_=A.mean(0),C.mean(0);U,_,Vt=np.linalg.svd((A-a_).T@(C-c_));D=(A-a_)@(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt)+c_ if np.ptp(A,axis=0).max()>.07 else A-a_+c_   # a bead, a link: only moved, or a chain of them fell apart
            if np.abs(D-C).max()<.002:continue
            D[:,2]-=np.clip(np.percentile(D[:,2]-C[:,2],70),0,.02);P[x]=D;q['done'][x]=True;R_+=1
    for a_,gs in WR.get(m,{}).get('one',{}).items():   # {shape: [(pieces, how far forward)]}: a tassel with its knots, of many pieces: all go the same way
        o0=Edit(m)
        for n in e.named(a_):
            q=e.sh[n];P=q['P'];z_=o0.pieces(n);m_=min(len(z_),len(P))
            if n not in Z0:continue
            for ids,z in gs:x=np.flatnonzero(np.isin(z_[:m_],ids));P[x]=q['P0'][x]+[0,0,z];q['done'][x]=True
    for a_,gs in (WR.get(m,{}).get('hang',{}) if under else {}).items():   # {shape: [(pieces, from which height down, slope)]}: ribbons keep their shape and swing in under the seat from there
        o0=Edit(m)
        for n in e.named(a_):
            q=e.sh[n];z_=o0.pieces(n)[:len(q['P'])]
            for ids,y0,g_ in gs:x=np.flatnonzero(np.isin(z_,ids));q['P'][x]=q['P0'][x];q['P'][x,2]+=np.clip(y0-q['P0'][x,1],0,1)*g_;q['done'][x]=True
    if say:print(m,'under the seat' if under else 'behind the hip','pressed by up to %.3f, %d vertices, %d pieces keep their shape'%(s0,c,R_))
    if c:e.save(path)
LEVEL={1:(-.08,.12,.84,.15,.06),2:(-.07,.16,.85,.16,.08),3:(-.06,.20,.86,.17,.12)}
def under(m,path):
    """the wyvern's saddle has a narrow raised back, 10 to 15 cm further forward than a wide skirt hangs under the seat: it cut through the cloth like a loose brown sickle. The cloth there is drawn in under
    the rider, as if they sat on it; the hips above and the sides stay. `under` in wraps.py: how far (1 to 3): the least that clears it"""
    from peplum import WRAPS as WR
    k=WR.get(m,{}).get('under')
    if k:least,most,y,x,d=LEVEL[k];settle(m,path,gap=.004,low=.70,least=least,most=most,under=(('CD_286','CD_295'),y,1.6,x,d))
def seat(m,path):
    """a copy for the wyvern: the outfit itself with only the cloth under the seat drawn in (RIDER=whole)"""
    import shutil
    from rideredit import mpath
    shutil.copy(mpath(m),path);under(m,path)
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.starmap(seat if os.environ.get('RIDER')=='whole' else settle,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
