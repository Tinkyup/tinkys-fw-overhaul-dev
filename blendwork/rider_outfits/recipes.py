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
    return f
def drop(n,k):
    """a step before: pieces k go, and the cloth under them shows"""
    def f(e,s):
        hide(n,k)(e,s)
        for m in s:
            if n in m:s[m]=s[m][~np.isin(e.pieces(m)[s[m]],k)]
        for m in [m for m in s if not len(s[m])]:del s[m]
    return f
def steps(*a):
    def f(e,s):
        for x in a:x(e,s)
    return f
def smyrnos(e,s):
    """below the belt nothing of the blue sash is left (owner, 2026-12-24)"""
    n='CD_005_Dress__Mat_Dress';P0=e.sh[n]['P0'];pc=e.pieces(n);v=(pc==3)&(P0[:,1]<np.where(P0[:,2]<0,1.045,1.03))|(P0[:,1]<.30)&(np.abs(P0[:,0])<.13)&(pc!=2)&(e.on(n,'Ap_|Apron|Sk_|Skirt')>.3);e.hide(n,np.flatnonzero(v));s[n]=np.setdiff1d(s[n],np.flatnonzero(v))
R={
'CD_095':(None,dict(hem=.56,narrow=.12,wide=.006,tint=(-.24,.75,0))),
'CD_087':(None,dict(tint=(-.2,.6,0))),
'CD_006':(dict(parts={'Dress':[1]}),None),
'CD_020':(dict(more='_Ca'),dict(cuts=[('Base',None,.88),('Dress',[1,11],.86)])),
'CD_020y':(None,dict(cuts=[('Keep',[2,3,4,5,6,7],.88)])),
'CD_025y':(dict(more='__(Us|Rr|Lr|Me)_'),dict(cuts=[('Dress',[1,13],.86)])),
'CD_024y':(None,dict(plain=(.93,0),tint=(0,.3,.1)),steps(drop('Dress',[1,2,10,11]),limb('Dress','Apron|_Ep|_Ap',[0]),drop('Keep',[0]),drop('Pants',[0]))),
'CD_x06':(None,dict(cuts=[('Keep',[0],.33),('Dress',[1],.82)])),
'CD_050y':(None,dict(slits=False,plain=(.90,1,[0]),tint=(.12,.3,.15))),
'CD_030':(dict(skip={'Dress':[7,9,19,23,34,35]}),None,steps(loose('Dress',.66),stiff('Dress',[7,9,34,35]),cut('Dress',[19,23],.86))),
'CD_093':(dict(more='_S[lr]|_Te'),None,None),
'CD_048y':(dict(skip={'PartsB':None}),None,small('PartsB',None,(0,1.05,0),.8)),
'CD_090y':(dict(skip={'PartsB':None}),dict(cuts=[('Dress',[1],.54)]),drop('Dress',[2,11]),small('PartsB',None,(0,1.05,0),.8)),
'CD_047y':(None,dict(hem=.45,slits=False)),
'CD_052':(dict(parts={'Dress':[2]}),dict(hem=.25),off('Dress',[4],.27)),
'CD_052y':(None,dict(gap=.012,slits=False,cuts=[('Dress',[0],.72),('Dress',[12],.88)])),
'CD_051y':(dict(parts={'Dress':[0]}),dict(hem=.29,wide=.02,cuts=[('Keep',[0,1],.84)])),
'CD_007':(dict(parts={'Keep':range(9)},on=('Dress',.8),skip={'Dress':[5]}),dict(ease=40,slits=False,lift=[('Keep',range(1,9),.006)]),steps(nobeads('Dress',.8),loose('Dress',.6),drop('Keep',[7]),drop('Dress',[92,99,100])),hide('Dress',[5,8,10])),
'CD_x07':(dict(parts={'Dress':[0]},more='__S[lr]_'),dict(hem=.25)),
'CD_002':(dict(parts={'Dress':[0]}),dict(hem=.17,cuts=[('Keep',[1],.88),('Dress',[0],.45)])),
'CD_004':(dict(parts={'Dress':[1]}),dict(tint=(.15,.6,.1))),
'CD_x04':(dict(parts={'Dress':[1]}),dict(cuts=[('Dress',[2],.80)])),
'CD_005x':(dict(parts={'Dress':[1,9,10,13]}),None),
'CD_023y':(dict(parts={'Keep':[0]}),None),
'CD_031y':(dict(more='__(Cl|St)_',parts={'Dress':[0,1]}),None),
'CD_107':(dict(more='_A[abcd]_?|_A[abcd]$'),dict(cuts=[('Dress_Keep',range(1,8),.86)]),hide('Dress__',[32,33,34,35])),
'CD_136':(dict(more='__Sc_'),dict(tint=(-.2,.7,0),wide=.008),steps(stiff('Dress',[13,41]),hide('Dress',[11,33,39,55,116]),cut('Dress',[13],.86))),
'CD_035':(dict(skip={'Dress':[1]}),dict(tint=(-.2,.72,0),wide=.012,thick=.004),stiff('Dress',[1])),
'CD_035y':(dict(more='__A[c-m]_'),dict(orn=.21,wide=.012,hem=.58)),
'CD_046':(None,dict(tint=(.1,.6,.1),wide=.012,thick=.004,slits=False)),
'CD_051':(None,dict(tint=(.2,.75,.05),wide=.015,thick=.004)),
'CD_025':(None,dict(depth=.02,thick=.002,ease=30,gap=.003,layers=2,cuts=[('Dress',[3],.62)])),
'CD_028':(dict(more='_Bk|_Bl'),dict(hem=.80,lay=0,hide=False,cuts=[('Dress',[0,9],.84)]),None,steps(limb('Dress','_Bl'),stiff('Dress',[9]))),
'CD_101':(dict(parts={'Dress':[2,3,4,20,25,30]}),dict(slits=False,cuts=[('Dress',[20,30],.86)])),
'CD_100':(dict(parts={'Dress':[1,20]}),dict(lift=[('Dress',[0,20],.009)])),
'CD_042':(None,dict(tint=(-.15,.75,.15),wide=.012,thick=.004)),
'CD_047':(None,dict(thick=.004)),
'CD_019y':(dict(more='_Ep'),None),
'CD_005':(None,None,smyrnos),
'CD_113':(None,dict(slits=False,tint=(.25,.6,.1),cuts=[('Keep',[2],.88)]),cut('Dress',[1],.92,'_R[lr]')),
'CD_010':(None,dict(slits=False,orn=.2,cuts=[('Dress',[0],.13)])),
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
