"""What each outfit needs beyond the general recipe of ride.py. {outfit: (arguments of pick, arguments of ride, a step before, a step after)}; hem None: as low as the
cloth hangs, but at least 17 cm above the ground for long skirts, and above the knee for short ones.   python3 recipes.py OUT_DIR CD_... """
import sys,os
from ride import *
def hide(n,k):
    """a step: pieces k of the shape with n in its name go"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:pc=e.pieces(m);e.hide(m,np.flatnonzero(np.isin(pc,k)))
    return f
def stiff(n,k=None,bone='Jnt_C_Hip'):
    """a step: pieces k (None: all) of the shape keep their form and hang on one bone"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:rigid(e,m,np.flatnonzero(np.isin(e.pieces(m),k)) if k is not None else np.arange(len(e.sh[m]['P0'])),bone)
    return f
def small(n,k,pivot,scale,turn=0.):
    """a step: pieces k made smaller, stiff on the hips"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:v=np.flatnonzero(np.isin(e.pieces(m),k)) if k is not None else np.arange(len(e.sh[m]['P0']));shrink(e,m,v,pivot,scale,turn);rigid(e,m,v)
    return f
def cut(n,k,h,pat=None):return lambda e,s:trim(e,n,k,h,pat)
def off(n,k,lo):
    """a step: what of the pieces k lies above the height lo goes, with every face it touches"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:e.hide(m,np.flatnonzero(np.isin(e.pieces(m),k)&(e.sh[m]['P0'][:,1]>lo)))
    return f
def limb(n,pat,k=None):
    """a step: what of the pieces k hangs on the bones pat goes"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:e.hide(m,np.flatnonzero((e.on(m,pat)>.5)&(np.isin(e.pieces(m),k) if k is not None else True)))
    return f
def nobeads(n,h):
    """a step before: the small pieces on the cloth that lie wholly below the height h go"""
    def f(e,s):
        for m in s:
            if n in m:
                pc=e.pieces(m);P=e.sh[m]['P0'];k=[i for i in np.unique(pc[s[m]]) if np.ptp(P[pc==i],axis=0).max()<.2 and P[pc==i,1].max()<h];v=np.flatnonzero(np.isin(pc,k));e.hide(m,v);s[m]=np.setdiff1d(s[m],v)
    return f
def loose(n,h):
    """a step: the small pieces below the height h that do not hang on the legs go"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:
                pc=e.pieces(m);P=e.sh[m]['P0'];c=np.maximum(np.bincount(pc),1);leg=np.bincount(pc,e.on(m,r'Leg|Knee|Foot|Toe')>.5)/c;big=np.array([np.ptp(P[pc==i],axis=0).max() if (pc==i).any() else 9 for i in range(len(c))]);top=np.array([P[pc==i,1].max() if (pc==i).any() else 9 for i in range(len(c))])
                src=np.array([m in s and np.isin(np.flatnonzero(pc==i),s[m]).any() for i in range(len(c))]);v=np.flatnonzero(np.isin(pc,np.flatnonzero((big<.25)&(top<h)&((leg<.5)|src))));e.hide(m,v)
                if m in s:s[m]=np.setdiff1d(s[m],v)
                if m in s and not len(s[m]):del s[m]
    return f
def drop(n,k):
    """a step before: pieces k go, and the cloth under them shows"""
    def f(e,s):
        hide(n,k)(e,s)
        for m in s:
            if n in m:s[m]=s[m][~np.isin(e.pieces(m)[s[m]],k)]
        for m in [m for m in s if not len(s[m])]:del s[m]
    return f
def tone(rgb,tol,lo=-9,hi=9,front=False,k=None):
    """a mask for plain: the vertices with the colour rgb (0..255, each channel within tol) between the heights lo and hi"""
    def f(e,m):
        T=texel(e);q=e.sh[m];uv=q['uv'];c=T[((uv[:,1]%1)*T.shape[0]).astype(int),((uv[:,0]%1)*T.shape[1]).astype(int)].astype(int);P=q['P0'];x=(np.abs(c-rgb).max(1)<tol)&(P[:,1]>lo)&(P[:,1]<hi)
        if front:x&=P[:,2]>.03
        if k is not None:x&=np.isin(e.pieces(m),k)
        return x
    return f
def dye(n,m_):
    """a step before: the vertices of the shape n in the mask m_ (see tone) go"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:
                v=np.flatnonzero(m_(e,m));e.hide(m,v)
                if m in s:s[m]=np.setdiff1d(s[m],v)
    return f
def patch(k,hi,lo=-9,x=9):
    """a mask for dye: the pieces k between the heights lo and hi, no further than x from the middle"""
    return lambda e,m:np.isin(e.pieces(m),k)&(e.sh[m]['P0'][:,1]>lo)&(e.sh[m]['P0'][:,1]<hi)&(np.abs(e.sh[m]['P0'][:,0])<x)
def inside(k,hi):
    """a mask for dye: the vertices of the pieces k below hi that face the body"""
    def f(e,m):
        P=e.sh[m]['P0'];N=sum(vnormals(P,g) for g in lods(e,m));return np.isin(e.pieces(m),k)&(N[:,0]*P[:,0]+N[:,2]*(P[:,2]+.02)<0)&(P[:,1]<hi)
    return f
def bare(lo=.84,hi=1.,x=.3):
    """a step after: the body goes there, behind the raised seat of the trousers"""
    def f(e,s):
        for m in e.sh:
            if 'Body' in m or 'Gradation' in m:P=e.sh[m]['P0'];e.cover(m,np.flatnonzero((P[:,1]>lo)&(P[:,1]<hi)&(np.abs(P[:,0])<x)&(e.on(m,'Arm|Hand|Finger|Wrist|Elbow')<.2)))
    return f
def steps(*a):
    def f(e,s):
        for x in a:x(e,s)
    return f
def smyrnos(e,s):
    """below the belt nothing of the blue sash is left (owner, 2026-12-24)"""
    n='CD_005_Dress__Mat_Dress';P0=e.sh[n]['P0'];pc=e.pieces(n);v=(pc==3)&(P0[:,1]<np.where(P0[:,2]<0,1.045,1.03))|(P0[:,1]<.30)&(np.abs(P0[:,0])<.13)&(pc!=2)&(e.on(n,'Ap_|Apron|Sk_|Skirt')>.3);e.hide(n,np.flatnonzero(v));s[n]=np.setdiff1d(s[n],np.flatnonzero(v))
R={
'CD_145':(None,dict(plain=(.86,0),tint=(100,190,200))),
'CD_119':(None,dict(plain=(.90,0))),
'CD_031':(None,dict(plain=(.95,0),utop=.015,tint=(140,120,85)),None,bare(.84,1.01)),
'CD_024':(None,dict(plain=(.92,0),tint=(.15,.5,.1))),
'CD_037':(None,dict(gusset=.1,tint=(.2,.7,0))),
'CD_094':(None,dict(plain=(.84,0),tint=(45,42,62))),
'CD_053y':(None,dict(plain=(.82,0),hem=.44,tint=(225,220,205))),
'CD_091y':(None,dict(plain=(.86,0),tint=(160,165,110)),loose('Dress',.6)),
'CD_091':(None,dict(plain=(.86,0),tint=(235,230,205))),
'CD_050':(None,dict(gusset=.2,tint=(60,130,230)),dye('Dress',tone((210,210,220),50,.3,.97))),
'CD_049':(None,dict(plain=(.88,0),tint=(127,60,80))),
'CD_010x':(None,dict(gusset=.13),dye('Dress',tone((210,210,215),36,.45,.97,True,[0]))),
'CD_095':(None,dict(hem=.44,narrow=.12,wide=.006,tint=(-.24,.75,0),plain=(.80,0)),limb('Dress','_[LR]_(Leg|Knee)',[0])),
'CD_087':(None,dict(hem=.26,plain=(.80,0),tint=(-.2,.6,0)),drop('Dress',[5,6])),
'CD_006':(dict(parts={'Dress':[1]}),dict(plain=(.90,0),tint=(75,55,75)),drop('Dress',[3,27,45,38,41,86,90])),
'CD_020':(dict(more='_Ca'),dict(cuts=[('Base',None,.94),('Dress',[1,11],.92)])),
'CD_020y':(None,dict(tint=(.2,.6,.05),plain=(.90,0)),steps(drop('Keep',[4,5,6,7]),loose('Keep',.93))),
'CD_025y':(dict(more='__(Us|Rr|Lr|Me)_'),dict(plain=(.86,0),tint=(75,120,200),cuts=[('Dress',[1,13],.90)]),drop('Dress',[74,75,90,91])),
'CD_024y':(None,dict(plain=(.93,0),utop=.02,tint=(0,.3,.1)),steps(drop('Dress',[1,2,10,11]),limb('Dress','Apron|_Ep|_Ap',[0]),drop('Keep',[0]),drop('Pants',[0]))),
'CD_x06':(None,dict(plain=(.90,0),hem=.25,tint=(235,235,245),cuts=[('Keep',[0],.33),('Dress',[1],.92)])),
'CD_050y':(None,dict(slits=False,plain=(.90,1,[0]),tint=(-.2,.5,.0),cuts=[('Dress',[5,6],.84)])),
'CD_030':(dict(skip={'Dress':[7,9,19,23,34,35]}),None,steps(loose('Dress',.66),stiff('Dress',[7,9,34,35]),cut('Dress',[19,23],.86))),
'CD_093':(dict(more='_S[lr]|_Te'),dict(gusset=.1,tint=(125,155,125)),None),
'CD_048y':(dict(skip={'PartsB':None}),dict(gusset=.12),small('PartsB',None,(0,1.05,0),.8)),
'CD_090y':(dict(skip={'PartsB':None}),dict(cuts=[('Dress',[1],.60)]),steps(drop('Dress',[2,11,*range(37,61)]),loose('Dress',.62)),small('PartsB',None,(0,1.05,0),.8)),
'CD_047y':(None,dict(hem=.45,slits=False,plain=(.88,0))),
'CD_052':(dict(parts={'Dress':[2]}),dict(hem=.20),off('Dress',[4],.27)),
'CD_052y':(None,dict(gap=.012,slits=False,plain=(.89,0),tint=(235,232,222),cuts=[('Dress',[12],.92)]),dye('Dress',tone((33,58,60),18,k=[0]))),
'CD_051y':(dict(parts={'Dress':[0]}),dict(hem=.29,wide=.02,plain=(.93,0),utop=.02,tint=(58,56,58),cuts=[('Keep',[0],.93)]),steps(drop('Keep',[1]),loose('Dress',.95))),
'CD_007':(dict(parts={'Keep':range(9)},on=('Dress',.8),skip={'Dress':[5]}),dict(ease=40,slits=False,plain=(.97,0),utop=.03,fit=60,tint=(175,205,210)),steps(nobeads('Dress',.8),loose('Dress',.6),drop('Keep',range(1,10)),drop('Dress',[65,92,99,100,111])),steps(hide('Dress',[5,8,10]),bare(.84,1.))),
'CD_x07':(dict(parts={'Dress':[0]},more='__S[lr]_'),dict(hem=.44,plain=(.88,0),tint=(85,195,195))),
'CD_002':(dict(parts={'Dress':[0]}),dict(hem=.17,plain=(.90,0),tint=(.1,.8,.1),cuts=[('Keep',[1],.88)])),
'CD_004':(dict(parts={'Dress':[1]}),dict(gusset=.06,ease=30,tint=(.15,.6,.1))),
'CD_x04':(dict(parts={'Dress':[1]}),dict(gusset=.1,cuts=[('Dress',[2],.95)])),
'CD_005x':(dict(parts={'Dress':[1,9,10,13]}),dict(plain=(.95,0),utop=.02,tint=(235,215,150))),
'CD_023y':(dict(parts={'Keep':[0]}),dict(plain=(.93,0),utop=.02,tint=(30,25,45)),steps(drop('Mat_CDAcc',range(4,14)),drop('Dress__Mat_Dress',[*range(39,50),*range(138,175),*range(206,216),*range(223,284)]),loose('Dress',.90),dye('Dress__Mat_Dress',patch([0],.955,x=.16))),bare(.84,.98)),
'CD_031y':(dict(more='__(Cl|St)_',parts={'Dress':[0,1]}),dict(plain=(.84,0)),drop('Dress',[36])),
'CD_107':(dict(more='_A[abcd]_?|_A[abcd]$',skip={'Dress__':[13]}),dict(gusset=.06,cuts=[('Dress_Keep',[1],.86)]),steps(hide('Dress_',range(32,45)),drop('Dress_Keep',range(2,8)),drop('PartsA',[*range(9,25),*range(27,53)]),stiff('Dress__',[13]))),
'CD_136':(dict(more='__Sc_'),dict(tint=(-.2,.7,0),wide=.008,hem=.44,plain=(.84,0)),steps(hide('Dress',[11,13,33,39,41,55,116]),drop('Dress',[103,125,126]))),
'CD_035':(dict(skip={'Dress':[1]}),dict(tint=(-.2,.72,0),wide=.012,thick=.004),stiff('Dress',[1])),
'CD_035y':(None,dict(wide=.012,hem=.44,plain=(.84,0),tint=(35,75,110)),drop('Dress',[*range(45,56),*range(60,77),81,84,87,88,89,90])),
'CD_046':(None,dict(tint=(.1,.6,.1),wide=.012,thick=.004,slits=False,hem=.44,utop=-.01,plain=(.92,0),cuts=[('Dress',[21,24,25,27],.95)]),None,bare(.84,.99)),
'CD_051':(None,dict(tint=(150,140,130),wide=.015,thick=.004,utop=-.02,plain=(.89,0),hem=.44),None,bare(.84,.98)),
'CD_025':(None,dict(depth=.02,thick=.002,ease=30,gap=.003,layers=2,hem=.44,utop=-.01,plain=(.92,0)),steps(drop('Dress',[1,2]),loose('Dress',.93))),
'CD_028':(dict(more='_Bk|_Bl'),dict(hem=.80,lay=0,hide=False,cuts=[('Dress',[0,9],.84)]),None,steps(limb('Dress','_Bl'),stiff('Dress',[9]))),
'CD_101':(dict(parts={'Dress':[2,3,4,20,25,30]}),dict(slits=False,plain=(.90,0),tint=(42,40,40),cuts=[('Dress',[20,30],.90)])),
'CD_100':(dict(parts={'Dress':[1,20]}),dict(gusset=.08,lift=[('Dress',[0,20],.009)])),
'CD_042':(None,dict(tint=(-.15,.75,.15),wide=.012,thick=.004,hem=.44,plain=(.92,0),utop=.02,cuts=[('Dress',[17],.93)]),steps(drop('Dress',[37,38]),dye('Dress',inside([2],1.02)),dye('Dress',patch([4],9,.93))),bare(.84,.98)),
'CD_047':(None,dict(thick=.004,wide=.012,utop=.03,plain=(.95,0),hem=.36,tint=(120,55,140)),drop('Dress',[5]),bare(.84,1.)),
'CD_019y':(dict(more='_Ep'),dict(plain=(.86,0),tint=(40,38,46)),loose('Dress',.90)),
'CD_005':(None,None,smyrnos),
'CD_113':(None,dict(slits=False,gusset=.12,tint=(.25,.6,.1),cuts=[('Keep',[2],.90)]),steps(drop('Keep',[1]),cut('Dress',[1],.92,'_R[lr]'))),
'CD_010':(None,dict(slits=False,orn=.2,gusset=.13,tint=(75,100,215),cuts=[('Dress',[0],.13)]),dye('Dress',tone((225,225,235),40,.1,.93,True))),
}
def build(m,out):
    p,r,before,after=(list(R.get(m,()))+[None]*4)[:4];e=Edit(m)
    s=pick(e,**(p or {}))
    if before:before(e,s)
    r=dict(r or {});ys=min(np.percentile(e.sh[k]['P0'][v,1],.5) for k,v in s.items());r.setdefault('hem',max(ys,.17) if ys<.45 else max(ys,.62))
    if ys>=.45:r.setdefault('flat',([.55,.80],[.70,.76]))   # a short leg leaves room for the thigh in it
    ride(e,s,**r)
    if after:after(e,s)
    print(m,getattr(e,'lay',None));return finish(e,out)
def go(a):
    try:build(*a)
    except Exception:
        import traceback;print(a[0],traceback.format_exc())
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.map(go,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
