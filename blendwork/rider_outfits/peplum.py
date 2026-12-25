"""Rider outfits that keep the hips of the normal outfit: the belt, buckles, cages, chains and the cloth down to the height H stay as they are, on their own bones, and only
what hangs below goes; the trousers of ride.py come out from under it. python3 peplum.py OUT_DIR CD_...    KEEP {outfit: options} below.

H     the height where the cloth ends (bind pose; the crotch is at .84)
whole pieces whose lowest point is less than this below H stay whole
gone  {shape: pieces} that go wholly; stay {shape: pieces} that stay wholly
hem   (width, picture of the texture): a border along the cut edge"""
import sys,os
from ride import *
from recipes import R,LEGS,WIDE,steps
import recipes
KEEP={
'CD_005':dict(hem=(.02,(.57,.39,.78,.42))),'CD_010':dict(hem=(.008,(.8628,.1714,.8774,.186))),'CD_010x':dict(hem=(.03,(.05,.95,.68,.985))),
'CD_020y':dict(hem=(.012,(.7427,.1128,.7573,.1274))),'CD_025':dict(hem=(.01,(.9419,.8218,.9565,.8364))),
'CD_031y':dict(hem=(.007,(.814,.8892,.8286,.9038))),'CD_035y':dict(hem=(.022,(.5532,.6802,.5679,.6948))),
'CD_046':dict(whole=.03),'CD_047':dict(whole=.03),'CD_051y':dict(whole=.0,H=.93),'CD_050':dict(stay={'Dress':[4,5]},hem=(.03,(.2,.122,.72,.158))),'CD_050y':dict(stay={'Dress':[5,6]},hem=(.03,(.02,.945,.76,.972))),'CD_052':dict(hem=(.014,(.7651,.9067,.7798,.9214))),
'CD_052y':dict(hem=(.012,(.6948,.3853,.7095,.3999))),'CD_087':dict(hem=(.01,(.9399,.3276,.9546,.3423))),'CD_090y':dict(hem=(.04,(.01,.006,.375,.064))),'CD_091':dict(hem=(.012,(.8413,.0396,.856,.0542))),
'CD_091y':dict(hem=(.018,(.3,.06,.95,.075))),'CD_100':dict(hem=(.012,(.6079,.605,.6226,.6196))),'CD_113':dict(hem=(.012,(.9009,.9028,.9155,.9175))),'CD_119':dict(hem=(.012,(.3999,.4888,.4146,.5034))),
'CD_x04':dict(hem=(.012,(.0396,.1763,.0542,.1909))),'CD_x06':dict(hem=(.012,(.9487,.022,.9575,.0308)))}
for m_ in '005x 020y 025 025y 031 042 090y 101 113'.split():KEEP.setdefault('CD_'+m_,{})['legs']=False   # the skirt's own pattern on the legs, not the plain one made to lie under bands
KEEP['CD_035y']['chain']=False
KEEP['CD_030']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.09,.37,.27,.66))])
KEEP['CD_x04']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.1167,.4517,.1255,.4604)),(0,[(0,0),(90,0),(90,.52),(0,.52)],(.018,.192,.15,.297)),(0,[(90,0),(180,0),(180,.52),(90,.52)],(.018,.192,.15,.297))])
KEEP['CD_028']=dict(pick={})
KEEP['CD_042y']=dict(paint=[(0,[(0,0),(180,0),(180,1),(0,1)],(.225,.63,.285,.735)),(0,[(18,0),(72,0),(62,1),(28,1)],(.095,.41,.205,.74))])
for m_ in '050y 052y'.split():KEEP['CD_'+m_].pop('hem')   # crushed on the pleats
KEEP['CD_038y']=dict(own=True,only={'Dress':[13,14]})
KEEP['CD_089']=dict(own=True,only={})
KEEP['CD_047y']=dict(own=True,only={'Dress':[1]})
KEEP['CD_035']=dict(own=True,only={'Dress':[4,27]})
KEEP['CD_035y']=dict(own=True,only={'Dress':[8]},H=.72)
KEEP['CD_087'].update(own=True,only={'Dress':[0,1]})
KEEP['CD_042'].update(own=True,H=.74)
KEEP['CD_053y']=dict(own=True,H=.72)
KEEP['CD_002x']=dict(H=.84)
KEEP['CD_020y'].update(stay={'Dress':[3,10],'Keep':[2,3]})
KEEP['CD_024']=dict(gone={'Dress':[6,10]})
KEEP['CD_119']['gone']={'Dress':[18,19]}
KEEP['CD_049']=dict(H=.84)
KEEP['CD_024']['H']=.83
KEEP['CD_050y']['front']=0.
KEEP['CD_047']=dict(own=True,H=.74)
KEEP['CD_019y']=dict(own=True)
_p=lambda m,*i:[R[m][1]['skin']['paint'][j] for j in i]
KEEP['CD_101']['paint']=_p('CD_101',0,1,4,5,6,7)
KEEP['CD_113']['paint']=_p('CD_113',0,13,14,15)
KEEP['CD_024y']=dict(paint=_p('CD_024y',0,15,16,17,18,19,20))
KEEP['CD_002']=dict(paint=[_p('CD_002',0)[0],(1,[(45,.16),(60,.23),(60,.62),(45,.70),(30,.62),(30,.23)],(.934,.4,.992,.67))])
KEEP['CD_051']=dict(own=True,whole=.03,H=.76)
KEEP['CD_x04']['H']=.84
KEEP['CD_031']=dict(own=True)
KEEP['CD_033y']=dict(gone={'Dress':[20,21,96,97]})
KEEP['CD_048y']=dict(gone={'Dress':[11,12,21,22,52,53,69,84]})
for m_ in '005x 010x 024y 025 030 031y 033y 046 052 093 094 095 x06 002x'.split():KEEP['CD_'+m_]=dict(own=True)   # these have whole legwear, boots and guards of their own under the skirt
KEEP['CD_025']['H']=.70
KEEP['CD_031y']['gone']={'Dress':[36]}
KEEP['CD_x07']={**KEEP.get('CD_x07',{}),'gone':{'Dress':[34,35,108,109,121,122]}}
KEEP['CD_025y']['gone']={'Dress':[90,91]}
KEEP['CD_048y']['gone']['Dress']+=[3,41,42,70,83]
KEEP['CD_007']={**KEEP.get('CD_007',{}),'chain':False}
KEEP['CD_037']=dict(gone={'Dress':[5,20]})
KEEP['CD_049']=dict(H=.90,front=0.)
KEEP['CD_050y'].update(H=.86,front=.05)
KEEP['CD_101']['H']=.86
KEEP['CD_052y']['gone']={'Dress':[1]}
KEEP['CD_035y']['H']=.655
KEEP['CD_050'].pop('hem');KEEP['CD_010'].pop('hem')
KEEP['CD_087']['H']=.84
KEEP['CD_101']['front']=.12
KEEP['CD_042']['H']=.78
KEEP['CD_047y']['H']=.70
KEEP['CD_002']['H']=.76
KEEP['CD_005']['H']=.77
KEEP['CD_006']={**KEEP.get('CD_006',{}),'blot':{'Dress':(.004,.775,.056,.946,.84)}}
KEEP['CD_024']['gone']['Dress'].append(11)
KEEP['CD_007']['gone']={'Dress':[65,67,68,92,93,99,100,101,102,104,106,108,113,114,115,116,117,137]}
from fitpose import fit
def chains(P,pc,sm,gap=.012):
    """the group of each small piece sm: pieces nearer to each other than gap belong together"""
    from scipy.spatial import cKDTree
    if not len(sm):return np.zeros(0,int)
    v=np.flatnonzero(np.isin(pc,sm));ix=np.full(pc.max()+1,-1);ix[sm]=np.arange(len(sm));a=cKDTree(P[v]).query_pairs(gap,output_type='ndarray');i,j=ix[pc[v[a[:,0]]]],ix[pc[v[a[:,1]]]]
    return connected_components(sp.coo_matrix((np.ones(len(i)),(i,j)),shape=(len(sm),)*2))[1]
def height(P,front):
    """heights, less in front of the middle: there the cloth lies over the saddle and ends higher, by front"""
    a=np.degrees(np.arctan2(np.abs(P[:,0]),P[:,2]));return P[:,1]-front*(1-smooth(a,15,50))
def border(e,n,c,hem,dry=False):
    """a strip in the picture hem[1], hem[0] wide, along the cut edge; c: the corners that were moved there"""
    q=e.sh[n];C=np.zeros(len(q['P0']),bool);C[c]=True;w,pic=hem;need={};x0,y0,x1,y1=pic;A=q.setdefault('add',{});nv=q.setdefault('newn',{});src=q.setdefault('newsrc',{})
    for l in range(min(4,len(e.S[n][2]))):
        f=e.faces(n,l);k=e.kept(n,l);nn=vnormals(q['P0'],f);f=f[k&q['hold'][f].all(1)];g=np.concatenate([f[:,:2],f[:,1:],f[:,[2,0]]]);_,ix=np.unique(q['P'].round(5),axis=0,return_inverse=True);ix=ix.ravel();s_=np.sort(ix[g],1)@[ix.max()+1,1];u,i,ct=np.unique(s_,return_index=True,return_counts=True);b=g[i[(ct==1)]];b=b[C[b].all(1)];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
        ce=q['P'][b].mean(1);out=(nn[b].mean(1)[:,0]*ce[:,0]+nn[b].mean(1)[:,2]*ce[:,2])>0;b=b[out]
        if not len(b):continue
        L=e.S[n][2];end=L[l+1][2] if l+1<len(L) else e.S[n][1];us=np.zeros(e.S[n][1],bool);us[e.faces(n,l)[e.kept(n,l)]]=True;us[np.array(A.get(l,[]),int).reshape(-1)]=True;us[np.fromiter(nv,int,len(nv))]=True;fr=np.arange(L[l][2],end);fr=fr[~us[fr]];room=int((~e.kept(n,l)).sum())-len(A.get(l,[]))
        u=np.unique(b);nv2=2*len(np.unique(ix[u]));sides=2 if room>=4*len(b) else 1
        if dry:need[l]=(nv2,4*len(b));continue
        if len(fr)<nv2 or room<2*len(b):print(e.m,'level',l,'no room for the border',len(fr),nv2,room,2*len(b));continue
        nx={ix[a_]:i_ for i_,(a_,b_) in enumerate(b)};pv={ix[b_] for a_,b_ in b};seen=set();T={};asp=w*(x1-x0)/max(y1-y0,1e-6)   # metres for the whole picture; it runs to and fro along the edge
        for st in [i_ for i_,(a_,_) in enumerate(b) if ix[a_] not in pv]+list(range(len(b))):
            t=0.;sg=1
            while st is not None and st not in seen:
                seen.add(st);T.setdefault(ix[b[st,0]],t);d=np.linalg.norm(q['P'][b[st,1]]-q['P'][b[st,0]])/asp
                if not 0<=t+sg*d<=1:sg=-sg
                t=min(max(t+sg*d,0.),1.);T.setdefault(ix[b[st,1]],t);st=nx.get(ix[b[st,1]])
        dn={}
        for a_ in u:   # the cloth goes on in this direction
            d=q['P0'][a_]-q['P'][a_];d=d/max(np.linalg.norm(d),1e-6)+[0,-1.,0];dn.setdefault(ix[a_],[]).append((d/max(np.linalg.norm(d),1e-6),nn[a_],a_))
        F=[];at={}
        for i_,(k_,v) in enumerate(dn.items()):
            d=np.mean([x[0] for x in v],0);m_=np.mean([x[1] for x in v],0);m_=m_/max(np.linalg.norm(m_),1e-9);c_=v[0][2];at[k_]=(fr[2*i_],fr[2*i_+1],m_)
            for r_ in(0,1):
                x=fr[2*i_+r_];q['P'][x]=q['P'][c_]+m_*.004+d*(w*r_-.004*(1-r_));q['uv'][x]=(x0+(x1-x0)*T[k_],y0+(y1-y0)*r_);q['W'][x]=q['W'][c_];q['I'][x]=q['I'][c_];nv[int(x)]=m_;q.setdefault('trim',set()).add(int(x));src[int(x)]=int(c_)
        for a_,b_ in b:
            v0,v1,m_=at[ix[a_]];v2,v3,_=at[ix[b_]];f2=[(v0,v1,v3),(v0,v3,v2)];p_=q['P'][list(f2[1])]
            if np.cross(p_[1]-p_[0],p_[2]-p_[0])@m_<0:f2=[x[::-1] for x in f2]
            F+=f2+([x[::-1] for x in f2] if sides==2 else [])
        A[l]=[tuple(int(y) for y in x) for x in F]+list(A.get(l,[]));z=fr[:nv2];q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),z).astype(int);q['drop'][z]=9;q['done'][z]=True;q['hold'][z]=False
    return need
def clip(e,n,cut,H,Y):
    """the faces of the pieces cut that reach over the height H end there: their lower corners move up along the edge to it, with picture and weights"""
    q=e.sh[n];P=q['P0'];hold=q['hold'];low=cut&(Y<H);v2=[]
    for l in range(len(e.S[n][2])):
        f=e.faces(n,l);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];w=low[f];k=w.any(1)&~w.all(1)&cut[f].all(1);f,w=f[k],w[k];A=[];B_=[]
        for i in range(3):
            for j in range(3):
                m=w[:,i]&~w[:,j];A.append(f[m,i]);B_.append(f[m,j])
        a,b=np.concatenate(A),np.concatenate(B_)
        if not len(a):continue
        # the nearest corner above decides
        d=np.linalg.norm(P[a]-P[b],axis=1);s=np.abs(P[a]-P[b])[:,[0,2]].sum(1)+.2*d;o=np.lexsort((s,a));a,b=a[o],b[o];i=np.unique(a,return_index=True)[1];a,b=a[i],b[i];t=((H-Y[a])/np.maximum(Y[b]-Y[a],1e-6))[:,None]
        q['P'][a]=P[a]+(P[b]-P[a])*t;q['uv']=q['uv'].copy();q['uv'][a]=q['uv'][a]*(1-t)+q['uv'][b]*t;q['uvs']=np.union1d(q.get('uvs',np.zeros(0,int)),a).astype(int);hold[a]=True;v2.append(a)
        nb=len(q['bone']);M=np.zeros((len(a),nb));np.add.at(M,(np.arange(len(a))[:,None],q['I'][a]),q['W'][a]*(1-t));np.add.at(M,(np.arange(len(a))[:,None],q['I'][b]),q['W'][b]*t);o=np.argsort(-M,1)[:,:4];W=np.take_along_axis(M,o,1);q['W'][a]=W/W.sum(1,keepdims=True);q['I'][a]=np.where(W>0,o,0)
    return np.concatenate(v2) if v2 else np.zeros(0,int)
def build(m,out,**o):
    p,r,before,after=(list(R.get(m,()))+[None]*4)[:4];e=Edit(m);o={**dict(H=.79,whole=.2,front=.05),**KEEP.get(m,{}),**o};H=o['H'];s=pick(e,**(o.get('pick',p) or {}))
    r=dict(r or {});k=r.pop('skin',{});r.pop('keep',0);r.pop('waist',0);[r.pop(x,0) for x in('cuts','put','plain')]
    if m in LEGS and o.get('legs',True):k={**{a:b for a,b in (k or {}).items() if a in('blur',)},'paint':LEGS[m]}
    if 'paint' in o:k={'paint':o['paint']}
    k=dict(k or {});src=k.pop('src',None);r.update(plain=(.965,0),utop=.0,fit=8,gusset=0);r.setdefault('taper',.06);own=o.get('own',False) or 'skin' in ((list(R.get(m,()))+[None]*2)[1] or {}) and R[m][1]['skin'] is None   # with its own trousers under the skirt: no new ones
    if not own:e.skin=r['sk']=Skin(e,src(e,s) if src else s,**{'top':.97,**k})
    st={};spare=np.zeros((5,2),int)
    for n in e.sh:   # what stays
        if n not in s and not any(n in e.named(a) for a in o.get('only',{})):continue
        q=e.sh[n];s.setdefault(n,np.zeros(0,int));pc=e.lodpieces(n);P=q['P0'];Y=height(P,o['front']);lo=np.full(pc.max()+1,9.);hi=-lo;np.minimum.at(lo,pc,Y);np.maximum.at(hi,pc,Y);big=e.pieces(n)
        mn=np.full((pc.max()+1,3),9.);mx=-mn;np.minimum.at(mn,pc,P);np.maximum.at(mx,pc,P);ext=(mx-mn).max(1);whole=(hi>H)&(lo>H-np.where(ext>.3,min(.08,o['whole']),o['whole']));w=whole[pc];on=np.isin(big,[x for a,b in o['only'].items() if n in e.named(a) for x in b]) if 'only' in o else None;pk=np.bincount(big,np.isin(np.arange(len(P)),s[n]),minlength=big.max()+1)>0;w|=~pk[big] if on is None else ~on;w|=np.isin(big,[x for a,b in o.get('stay',{}).items() if n in e.named(a) for x in b]);g=np.isin(big,[x for a,b in o.get('gone',{}).items() if n in e.named(a) for x in b]);w&=~g
        for a_,bx in o.get('blot',{}).items():   # a dark lining: faces with their picture in this box go
            if n in e.named(a_):
                uv_=q['uv'].reshape(len(P),-1)[:,:2];in_=(uv_>=bx[:2]).all(1)&(uv_<=bx[2:4]).all(1)&(P[:,1]<bx[4]);e.hide(n,np.flatnonzero(in_));g|=in_;w&=~in_
        # beads and studs: those that hang together in a chain go or stay together; a stud on the cloth that goes, goes with it
        sm=np.flatnonzero((ext<(.07 if o.get('chain',True) else .13))&(ext>0)&(np.bincount(pc,pk[big] if on is None else on,minlength=pc.max()+1)>0));cl=chains(P,pc,sm) if o.get('chain',True) else np.arange(len(sm))
        for c in np.unique(cl):
            k_=sm[cl==c];keep_=hi[k_].max()>H+.03 and lo[k_].min()>H-(.32 if o.get('chain',True) else -.005)
            w[np.isin(pc,k_)&~g]=keep_
            if not keep_:w[np.isin(pc,k_[lo[k_]>H-.005])&~g]=True
        cut=~w&~g&(hi[pc]>H)&~np.isin(pc,sm);q['hold']=w|cut&(Y>=H);L4=np.arange(len(P))>=(e.S[n][2][4][2] if len(e.S[n][2])>4 else len(P));q['hold'][L4&~w&(Y<H+.07)]=False   # far away there is little room, and the trousers come first
        z=np.setdiff1d(np.flatnonzero((cut|g|np.isin(pc,sm)&~w)&~q['hold']),s[n])
        if len(z):e.hide(n,z)   # what hangs on other bones goes as well
        st[n]=dict(P=q['P0'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy());c=clip(e,n,cut,H,Y);st[n].update(P=q['P'].copy(),W=q['W'].copy(),I=q['I'].copy(),uv=q['uv'].copy(),c=c)
        if o.get('hem') and len(c):
            for l,x in border(e,n,c,o['hem'],True).items():spare[l]=np.maximum(spare[l],x)
        q['P']=q['P0'].copy();q['uv']=q['uv'].copy()
    if own:
        for n in st:e.hide(n,np.flatnonzero(~e.sh[n]['hold']))
    else:
        ys=min(np.percentile(e.sh[k_]['P0'][v,1],.5) for k_,v in s.items());r.setdefault('hem',max(ys,.17) if ys<.45 else max(ys,.62))
        if ys>=.45:r.setdefault('flat',([.55,.80],[.70,.76]))
        r.update(WIDE.get(m,{}));r.setdefault('shin',.44);r.update(o.get('ride',{}));e.spare=[tuple(int(y) for y in x) for x in spare] if spare.any() else None;ride(e,s,**r)
    for n,x in st.items():
        q=e.sh[n];q['hold'][np.fromiter(q.get('newn',{}),int)]=False;h=np.flatnonzero(q['hold']);x['c']=np.intersect1d(x['c'],h)   # corners no face used went to the trousers
        for a in('P','W','I','uv'):q[a][h]=x[a][h]
        q['drop'][h]=0;q['done'][h]=False;q['done'][x['c']]=True;q['uvs']=np.union1d(np.setdiff1d(q.get('uvs',np.zeros(0,int)),h),x['c']).astype(int)
        if o.get('hem') and len(x['c']):border(e,n,x['c'],o['hem'])
    if o.get('fit',True) and not own:fit(e,s)
    print(m,getattr(e,'lay',None));return finish(e,out)
def go(a):
    try:build(*a)
    except Exception:
        import traceback;print(a[0],traceback.format_exc())
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.map(go,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
