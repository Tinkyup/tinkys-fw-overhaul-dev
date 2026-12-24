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
def few(n,lo,hi,x=0.,size=.25):
    """a step: the small pieces whose middle lies between the heights lo and hi, further than x from the middle, go"""
    def f(e,s):
        for m in e.sh:
            if n in m and 'hadow' not in m:
                pc=e.pieces(m);P=e.sh[m]['P0'];k=[i for i in range(pc.max()+1) if (pc==i).any() and np.ptp(P[pc==i],axis=0).max()<size and lo<P[pc==i,1].mean()<hi and abs(P[pc==i,0].mean())>=x];drop(n,k)(e,s)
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
def tongues(n,depth,lo=0,hi=180,seed=None):
    """a hem in n tongues round each leg (see dip); seed: torn, no two alike"""
    a=np.linspace(lo,hi,n*4+1);h=depth*(1-np.abs(np.sin(np.pi*n*(a-lo)/(hi-lo)))**.6)
    if seed is not None:h=np.random.default_rng(seed).uniform(0,depth,len(a));h[1::2]*=.2
    return a,h
R={
'CD_145':(None,dict(flare=([0,.7],[0.035,0]),pleat=(6,.006,.5))),
'CD_119':(None,dict(skin=dict(mirror=-1,blur=(10,.8),amap=([0,45,68,112,135,180],[45,0,80,112,180,135])),)),
'CD_031':(None,dict(skin=dict(mirror=1),flare=([0,.7],[0.02,0]))),
'CD_024':(None,dict(skin=dict(mirror=-1),flare=([0,.7],[0.045,0]),pleat=(7,.008,.7),)),
'CD_037':(None,dict(skin=dict(mirror=1),flare=([0,.12,.16,.7],[.05,.045,.02,0]),pleat=(12,.006,.25),),loose('Dress',.6)),
'CD_094':(None,dict(skin=dict(mirror=1,skip=[('PartsA',[0,1,2,3,4,5,6]),('Dress',[35])],vmap=([0,1],[.06,1]),paint=[(0, [(-1, 0), (17, 0), (10, 0.2)], (0.02, 0.62, 0.14, 0.74)), (0, [(17, 0), (39, 0), (30, 0.3)], (0.02, 0.62, 0.14, 0.74)), (0, [(38, 0), (56, 0), (49, 0.17)], (0.02, 0.62, 0.14, 0.74)), (0, [(56, 0), (76, 0), (68, 0.26)], (0.02, 0.62, 0.14, 0.74)), (0, [(76, 0), (100, 0), (90, 0.33)], (0.02, 0.62, 0.14, 0.74)), (0, [(100, 0), (120, 0), (112, 0.19)], (0.02, 0.62, 0.14, 0.74)), (0, [(120, 0), (140, 0), (132, 0.28)], (0.02, 0.62, 0.14, 0.74)), (0, [(141, 0), (163, 0), (154, 0.22)], (0.02, 0.62, 0.14, 0.74)), (0, [(163, 0), (181, 0), (174, 0.27)], (0.02, 0.62, 0.14, 0.74))]),flare=([0,0.7],[0.015,0]),dip=tongues(9,.03,seed=3))),
'CD_053y':(None,dict(hem=.44,skin=dict(blur=(3,2),skip=[('Dress',[12,27])],paint=[(0, [(27, 0.36), (63, 0.36), (63, 1), (27, 1)], (0.757, 0.385, 0.8, 0.515))]),dip=tongues(9,.035,seed=5))),
'CD_091y':(None,dict(flare=([0,.7],[0.03,0]),skin=dict(vmap=([0,.2,.225,1],[0,.16,.262,1]))),loose('Dress',.6)),
'CD_091':(None,dict(flare=([0,.7],[0.04,0]),pleat=(9,.006,.35),skin=dict(blur=(3,2)),)),
'CD_050':(dict(parts={'Dress':[14]}),dict(skin=dict(blur=(3,2),least=.02,skip=[('Dress',[4,5,19])],paint=[(0, [(26, 0), (64, 0), (64, 1), (26, 1)], (0.745, 0.24, 0.835, 0.44)), (0, [(23, 0), (29, 0), (29, 1), (23, 1)], (0.655, 0.17, 0.69, 0.43)), (0, [(61, 0), (67, 0), (67, 1), (61, 1)], (0.655, 0.17, 0.69, 0.43)), (0, [(45, 0.12499999999999999), (60, 0.24), (45, 0.355), (30, 0.24)], (0.012, 0.65, 0.108, 0.755))]),flare=([0,0.7],[0.04,0]),waist=(.965,.035,50,[1]),put=[('Dress',14,-1,.44,.25)],dip=tongues(8,.02)),dye('Dress',tone((210,210,220),50,.3,.97))),
'CD_049':(None,dict(flare=([0,.7],[0.025,0]),skin=dict(amap=([0,45,135,180],[45,0,172,135])))),
'CD_010x':(None,dict(skin=dict(mirror=-1,skip=[('Dress',[14])]),flare=([0,0.7],[0.045,0]),pleat=(6,.007,.6),),dye('Dress',tone((210,210,215),36,.45,.97,True,[0]))),
'CD_095':(None,dict(hem=.44,narrow=.12,wide=.006),limb('Dress','_[LR]_(Leg|Knee)',[0])),
'CD_087':(None,dict(flare=([0,.08,.3,.7],[-.02,.03,.03,0]),hem=.26,skin=dict(blur=(4,2),least=.02,vmap=([0,1],[.08,1]))),drop('Dress',[5,6])),
'CD_006':(dict(parts={'Dress':[1]}),dict(flare=([0,.7],[0.03,0]),skin=dict(only=[('Dress',[1])],paint=[(0, [(68, 0.36), (180, 0.36), (180, 1), (68, 1)], (0.5, 0.63, 0.66, 0.66)), (0, [(68, 0.36), (180, 0.36), (180, 0.45), (68, 0.45)], (0.47, 0.964, 0.8, 0.986)), (0, [(86, 0.45), (94, 0.45), (90, 0.62)], (0.47, 0.964, 0.8, 0.986)), (0, [(68, 0.36), (74, 0.36), (74, 1), (68, 1)], (0.47, 0.964, 0.8, 0.986)), (0, [(30, 0.5), (60, 0.5), (60, 0.72), (30, 0.72)], (0.857, 0.6, 0.918, 0.72))])),drop('Dress',[3,27,45,38,41,86,90])),
'CD_020':(dict(more='_Ca'),dict(cuts=[('Base',None,.94),('Dress',[1,11],.92)],skin=dict(mirror=-1,skip=[('Dress',[1,11]),('Base',[0,2,3])],paint=[(0, [(45.0, 0.42), (61, 0.52), (61, 1), (29, 1), (29, 0.52)], (0.48, 0.008, 0.68, 0.044)), (0, [(45.0, 0.45), (58, 0.55), (58, 1), (32, 1), (32, 0.55)], (0.725, 0.15, 0.765, 0.25)), (0, [(37, 0.6), (53, 0.6), (53, 0.66), (37, 0.66)], (0.48, 0.008, 0.68, 0.044)), (0, [(45, 0.7), (50, 0.75), (45, 0.8), (40, 0.75)], (0.48, 0.008, 0.68, 0.044)), (0, [(112, 0.42), (158, 0.42), (158, 1), (112, 1)], (0.79, 0.4, 0.88, 0.55)), (0, [(112, 0.42), (158, 0.42), (158, 0.54), (112, 0.54)], (0.072, 0.865, 0.165, 0.905))]),flare=([0,0.7],[0.04,0]),pleat=(6,.007,.6))),
'CD_020y':(None,dict(flare=([0,.7],[0.045,0]),pleat=(6,.006,.6),skin=dict(blur=(3,2),least=.01,mirror=-1,skip=[('Keep',[1,2,3,5,6,7])],amap=([0,45,135,180],[60,24,180,135]),paint=[(0, [(45.0, 0.36), (63, 0.45999999999999996), (63, 1), (27, 1), (27, 0.45999999999999996)], (0.48, 0.008, 0.68, 0.044)), (0, [(45.0, 0.39), (60, 0.49), (60, 1), (30, 1), (30, 0.49)], (0.03, 0.48, 0.12, 0.55)), (0, [(45.0, 0.48), (50, 0.53), (50, 1), (40, 1), (40, 0.53)], (0.725, 0.15, 0.765, 0.25)), (0, [(45, 0.71), (49, 0.75), (45, 0.79), (41, 0.75)], (0.48, 0.008, 0.68, 0.044))])),steps(drop('Keep',[4,5,6,7]),loose('Keep',.93))),
'CD_025y':(dict(more='__(Us|Rr|Lr|Me)_'),dict(flare=([0,.7],[0.035,0]),pleat=(7,.006,.6),cuts=[('Dress',[1,13],.90)],skin=dict(blur=(3,1.8),skip=[('Dress',[13])]),),drop('Dress',[74,75,90,91])),
'CD_024y':(None,dict(flare=([0,.7],[0.03,0]),skin=dict(blur=(3,2),least=.015,vmap=([0,1],[.13,1]),amap=([0,45,90,135,180],[135,180,100,180,135]),paint=[(0, [(33, 0.0), (39, 0.0), (39, 1), (33, 1)], (0.838, 0.862, 0.912, 0.878)), (0, [(51, 0.0), (57, 0.0), (57, 1), (51, 1)], (0.838, 0.862, 0.912, 0.878)), (0, [(39, 0.0), (51, 0.0), (51, 1), (39, 1)], (0.2, 0.04, 0.25, 0.16)), (0, [(45, 0.76), (50, 0.8), (45, 0.8400000000000001), (40, 0.8)], (0.838, 0.862, 0.912, 0.878)), (0, [(45, 0.62), (50, 0.66), (45, 0.7000000000000001), (40, 0.66)], (0.838, 0.862, 0.912, 0.878)), (0, [(45, 0.48000000000000004), (50, 0.52), (45, 0.56), (40, 0.52)], (0.838, 0.862, 0.912, 0.878))])),steps(drop('Dress',[1,2,10,11]),limb('Dress','Apron|_Ep|_Ap',[0]),drop('Keep',[0]),drop('Pants',[0]))),
'CD_x06':(None,dict(flare=([0,.7],[0.03,0]),hem=.25,cuts=[('Keep',[0],.33),('Dress',[1],.92)],skin=dict(skip=[('Dress',[3,4])],amap=([0,45,90,135,180],[135,180,90,180,135])))),
'CD_050y':(None,dict(skin=dict(mirror=-1,least=.03,blur=(3,2),paint=[(1, [(10, 0), (62, 0), (62, 1), (10, 1)], (0.73, 0.3, 0.785, 0.42)), (1, [(60, 0.03), (68, 0.03), (68, 1), (60, 1)], ((0.02, 0.935), (0.02, 0.975), (0.42, 0.935)))]),flare=([0,.7],[0.04,0]),pleat=(6,.006,.6),slits=False,cuts=[('Dress',[5,6],.84)],waist=(.965,.035,50,[0]))),
'CD_030':(dict(skip={'Dress':[7,9,19,23,34,35,*range(83,90)]}),dict(flare=([0,0.7],[0.02,0]),skin=dict(paint=[(1, [(26, 0.44), (64, 0.44), (64, 1), (26, 1)], (0.41, 0.395, 0.503, 0.675)), (0, [(112, 0.6), (162, 0.6), (162, 1), (112, 1)], (0.845, 0.18, 0.98, 0.38))])),steps(loose('Dress',.66),stiff('Dress',[7,9,34,35]),hide('Dress',[19,23]))),
'CD_093':(dict(more='_S[lr]|_Te'),dict(skin=dict(mirror=-1,skip=[('Dress',[3,8,9,38])],paint=[(0, [(35.0, 0.66), (44, 0.74), (44, 1), (26, 1), (26, 0.74)], (0.51, 0.27, 0.565, 0.42)), (0, [(55.0, 0.6), (64, 0.6799999999999999), (64, 1), (46, 1), (46, 0.6799999999999999)], (0.58, 0.24, 0.65, 0.42))]))),
'CD_048y':(dict(skip={'PartsB':None}),dict(flare=([0,0.7],[0.03,0])),small('PartsB',None,(0,1.05,0),.8)),
'CD_090y':(dict(skip={'PartsB':None}),dict(cuts=[('Dress',[1],.60)],skin=dict(vmap=([0,1],[.5,1]),paint=[(0, [(0, 0), (180, 0), (180, 0.24), (0, 0.24)], (0.01, 0.002, 0.375, 0.074)), (0, [(45.0, 0.0), (62, 0.08), (62, 1), (28, 1), (28, 0.08)], (0.922, 0.1, 0.982, 0.355))])),steps(drop('Dress',[2,11,*range(37,61)]),loose('Dress',.62)),small('PartsB',None,(0,1.05,0),.8)),
'CD_047y':(None,dict(hem=.45,slits=False,skin=dict(blur=(3,2),least=.01,mirror=-1,amap=([0,45,90,135,180],[130,175,120,175,130])),)),
'CD_052':(dict(parts={'Dress':[2]}),dict(hem=.17,skin=dict(mirror=-1,skip=[('Dress',[6])],paint=[(0, [(0, 0), (180, 0), (180, 0.13), (0, 0.13)], (0.78, 0.56, 0.97, 0.67)), (0, [(0, 0.12), (180, 0.12), (180, 0.15), (0, 0.15)], ((0.37, 0.86), (0.37, 0.96), (0.385, 0.86))), (0, [(42, 0.13), (48, 0.13), (48, 1), (42, 1)], (0.375, 0.85, 0.392, 0.96))]),flare=([0,.06,.12,.7],[-.015,.02,.02,0])),hide('Dress',[4])),
'CD_052y':(None,dict(flare=([0,.7],[0.04,0]),pleat=(6,.006,.5),gap=.012,slits=False,cuts=[('Dress',[12],.92)],skin=dict(blur=(3,2),least=.02)),dye('Dress',tone((33,58,60),18,k=[0]))),
'CD_051y':(dict(parts={'Dress':[0]}),dict(flare=([0,.7],[0.02,0]),hem=.29,wide=.02,cuts=[('Keep',[0],.93)]),steps(drop('Keep',[1]),loose('Dress',.95))),
'CD_007':(dict(parts={'Keep':range(9),'Dress':[66,93,101,102,104,106,108,109,113,114,115,116,117,137]},on=('Dress',.8),skip={'Dress':[5]}),dict(skin=dict(skip=[('Keep',[*range(1,10)]),('Dress',[8])]),flare=([0,.7],[0.05,0]),pleat=(6,.009,.7),ease=40,slits=False,waist=(.97,.03,60,[0]),lift=[('Keep',[1,2,3,4,6,8,9],.006)],put=[('Dress',109,-1,0.8,0.2),('Dress',108,-1,0.71,0.23),('Dress',106,-1,0.62,0.27),('Dress',113,-1,0.53,0.32),('Dress',104,-1,0.44,0.37),('Dress',102,-1,0.35,0.42),('Dress',101,-1,0.26,0.47),('Dress',66,-1,0.74,0.3),('Dress',93,-1,0.66,0.2),('Dress',115,-1,0.65,0.34),('Dress',117,-1,0.57,0.25),('Dress',114,-1,0.55,0.39),('Dress',116,-1,0.48,0.3),('Dress',68,-1,0.4,0.45),('Dress',137,-1,0.38,0.35),('Dress',67,-1,0.3,0.4)]),steps(drop('Dress',[65,92,99,100,111]),drop('Keep',[5,7])),steps(hide('Dress',[5,8,10]),bare(.84,1.))),
'CD_x07':(dict(parts={'Dress':[0]},more='__S[lr]_'),dict(flare=([0,.7],[0.03,0]),dip=tongues(8,.03),hem=.44,skin=dict(paint=[(0, [(0, 0), (180, 0), (180, 0.78), (0, 0.78)], (0.02, 0.408, 0.3, 0.497))]))),
'CD_002':(dict(parts={'Dress':[0]}),dict(flare=([0,.7],[0.05,0]),pleat=(5,.009,.6),hem=.17,cuts=[('Keep',[1],.88)])),
'CD_004':(dict(parts={'Dress':[1]}),dict(ease=30,skin=dict(mirror=1))),
'CD_x04':(dict(parts={'Dress':[1]}),dict(cuts=[('Dress',[2],.95)],skin=dict(mirror=1))),
'CD_005x':(dict(parts={'Dress':[1,9,10,13]}),dict(flare=([0,.7],[0.03,0]),skin=dict(blur=(4,2.5),least=.01,paint=[(0, [(24, 0), (66, 0), (66, 1), (24, 1)], (0.192, 0.12, 0.275, 0.565))]))),
'CD_023y':(dict(parts={'Keep':[0]}),dict(skin=dict(mirror=-1,skip=[('Keep',[4])]),flare=([0,.7],[0.025,0])),steps(drop('Mat_CDAcc',range(4,14)),drop('Dress__Mat_Dress',[*range(39,50),*range(138,175),*range(206,216),*range(223,284)]),loose('Dress',.90),dye('Dress__Mat_Dress',patch([0],.955,x=.16))),bare(.84,.98)),
'CD_031y':(dict(more='__(Cl|St)_',parts={'Dress':[0,1]}),dict(flare=([0,.7],[0.045,0]),pleat=(5,.008,.6),skin=dict(mirror=-1,skip=[('Dress',[4])])),drop('Dress',[36])),
'CD_107':(dict(more='_A[abcd]_?|_A[abcd]$',skip={'Dress__':[13]}),dict(cuts=[('Dress_Keep',[1],.86)],skin=dict(mirror=-1),waist=(.89,-.02,30)),steps(hide('Dress_',range(32,45)),drop('Dress_Keep',range(2,8)),drop('PartsA',[*range(9,25),*range(27,53)]),stiff('Dress__',[13]))),
'CD_136':(dict(more='__Sc_'),dict(skin=dict(mirror=-1,vmap=([0,1],[.35,1]),skip=[('Dress',[3,7,36,103,125,126,127,128])],paint=[(0, [(0, 0), (180, 0), (180, 0.18), (0, 0.48)], (0.06, 0.03, 0.28, 0.13))]),wide=.008,hem=.44),steps(hide('Dress',[11,13,33,39,41,55,116]),drop('Dress',[103,125,126]))),
'CD_035':(dict(skip={'Dress':[1]}),dict(wide=.012,thick=.004,skin=dict(mirror=-1,blur=(3,2),skip=[('Dress',[17,18,19])],paint=[(0, [(18, 1), (72, 1), (45, 0.42)], (0.2, 0.435, 0.3, 0.54)), (0, [(108, 1), (162, 1), (135, 0.42)], (0.2, 0.435, 0.3, 0.54))])),stiff('Dress',[1])),
'CD_035y':(None,dict(wide=.012,hem=.44,skin=dict(skip=[('Dress',[18,22,40,*range(45,56)])],paint=[(0, [(45.0, 0.2), (68, 0.55), (68, 1), (22, 1), (22, 0.55)], (0.02, 0.69, 0.155, 0.885)), (0, [(74, 0.3), (86, 0.3), (86, 1), (74, 1)], (0.198, 0.27, 0.225, 0.55)), (0, [(94, 0.3), (106, 0.3), (106, 1), (94, 1)], (0.198, 0.27, 0.225, 0.55))])),drop('Dress',[*range(45,56),*range(60,77),81,84,87,88,89,90])),
'CD_046':(None,dict(wide=.012,thick=.004,slits=False,hem=.44,cuts=[('Dress',[21,24,25,27],.95)],),hide('Dress',[22,23,47,48])),
'CD_051':(None,dict(skin=dict(mirror=1,skip=[('Dress',[24,34,35,36])]),wide=.015,thick=.004,hem=.44,waist=(.89,-.02,30))),
'CD_025':(None,dict(depth=.02,thick=.002,ease=30,gap=.003,layers=2,hem=.44,skin=dict(blur=(4,2),least=.03,paint=[(0, [(0, 0.48), (60, 0.48), (60, 1), (0, 1)], (0.045, 0.33, 0.2, 0.485)), (0, [(60, 0.48), (120, 0.48), (120, 1), (60, 1)], (0.045, 0.33, 0.2, 0.485)), (0, [(120, 0.48), (180, 0.48), (180, 1), (120, 1)], (0.045, 0.33, 0.2, 0.485)), (0, [(0, 0), (180, 0), (180, 0.045), (0, 0.045)], (0.906, 0.815, 0.993, 0.842))]),dip=tongues(6,.02)),steps(drop('Dress',[1,2]),loose('Dress',.93))),
'CD_028':(dict(more='_Bk|_Bl'),dict(hem=.80,lay=0,hide=False,cuts=[('Dress',[0,9],.84)],skin=None),None,steps(limb('Dress','_Bl'),stiff('Dress',[9]))),
'CD_101':(dict(parts={'Dress':[2,3,4,20,25,30]}),dict(flare=([0,.7],[0.03,0]),slits=False,cuts=[('Dress',[20,30],.90)],skin=dict(blur=(4,2.5),least=.02,only=[('Dress',[4])],paint=[(0, [(23, 0.12), (67, 0.12), (67, 1), (23, 1)], (0.003, 0.24, 0.054, 0.365)), (0, [(30, 0.18), (60, 0.18), (60, 1), (30, 1)], (0.8, 0.33, 0.835, 0.54)), (0, [(74, 1), (180, 1), (180, 0.1), (104, 0.22)], (0.52, 0.6, 0.66, 0.73)), (0, [(70, 1), (79, 1), (111, 0.2), (103, 0.17)], ((0.671, 0.6), (0.696, 0.6), (0.694, 0.8))), (0, [(103, 0.17), (180, 0.05), (180, 0.13), (106, 0.25)], ((0.671, 0.6), (0.694, 0.8), (0.696, 0.6)))]))),
'CD_100':(dict(parts={'Dress':[1,20]}),dict(skin=dict(mirror=-1,skip=[('Dress',[20])]),flare=([0,0.7],[0.04,0]),)),
'CD_042':(None,dict(wide=.012,thick=.004,hem=.44,cuts=[('Dress',[17],.93)],skin=dict(blur=(3,2.5),paint=[(0, [(0, 0), (180, 0), (180, 0.4), (0, 0.4)], (0.17, 0.69, 0.42, 0.808))])),steps(drop('Dress',[37,38]),dye('Dress',inside([2],1.02)),dye('Dress',patch([4],9,.93))),bare(.84,.98)),
'CD_047':(None,dict(skin=dict(mirror=1,skip=[('Dress',[5,9])]),thick=.004,wide=.012,hem=.36,dip=tongues(6,.05)),drop('Dress',[5]),bare(.84,1.)),
'CD_019y':(dict(more='_Ep'),dict(flare=([0,.7],[0.02,0]),skin=dict(mirror=1,paint=[(0, [(45.0, 0.22), (62, 0.38), (62, 1), (28, 1), (28, 0.38)], (0.622, 0.6425, 0.76, 0.65)), (0, [(45.0, 0.26), (58.5, 0.42000000000000004), (58.5, 1), (31.5, 1), (31.5, 0.42000000000000004)], (0.735, 0.734, 0.835, 0.747)), (0, [(86, 0), (94, 0), (94, 1), (86, 1)], (0.622, 0.6425, 0.76, 0.65)), (0, [(0, 0.03), (180, 0.03), (180, 0.07), (0, 0.07)], (0.622, 0.6425, 0.76, 0.65))])),loose('Dress',.96)),
'CD_033y':(None,dict(skin=dict(mirror=-1))),
'CD_032':(None,dict(flare=([0,.7],[.015,0]),skin=dict(mirror=-1),)),
'CD_005':(None,dict(skin=dict(mirror=1,skip=[('Dress',[3])],amap=([0,90,180],[80,180,80]))),smyrnos),
'CD_113':(None,dict(slits=False,cuts=[('Keep',[2],.90)],skin=dict(blur=(4,2),only=[('Keep',[0])],paint=[(0, [(30, 0.09), (60, 0.09), (60, 1), (30, 1)], (0.38, 0.7, 0.5, 0.94)), (0, [(30, 0), (60, 0), (60, 0.1), (30, 0.1)], (0.36, 0.955, 0.6, 0.985))]),flare=([0,.12,.2,.7],[.045,.03,.045,0]),pleat=(8,.007,.5)),steps(drop('Keep',[1]),cut('Dress',[1],.92,'_R[lr]'))),
'CD_010':(None,dict(slits=False,orn=.2,skin=dict(mirror=-1,blur=(3,2),small=.35,only=[('Dress',[0])],amap=([0,45,90,135,180],[135,178,130,178,135])),flare=([0,0.7],[0.04,0]),pleat=(5,.007,.5),put=[('Dress',24,-1,0.6,0.27),('Dress',13,-1,0.63,0.36),('Dress',15,-1,0.655,0.45),('Dress',28,-1,0.66,0.54),('Dress',27,-1,0.65,0.63),('Dress',22,-1,0.62,0.72),('Dress',26,1,0.6,0.27),('Dress',14,1,0.63,0.36),('Dress',17,1,0.655,0.45),('Dress',30,1,0.66,0.54),('Dress',29,1,0.65,0.63),('Dress',23,1,0.62,0.72)])),
}
def build(m,out):
    p,r,before,after=(list(R.get(m,()))+[None]*4)[:4];e=Edit(m)
    s=pick(e,**(p or {}))
    r=dict(r or {});k=r.pop('skin',{});wa=r.pop('waist',(.965,.035,50));r.setdefault('taper',.06 if wa[0]>.93 else .13)
    if k is not None:r.update(plain=(wa[0],0,*wa[3:]),utop=wa[1],fit=wa[2],gusset=0);a_=after;after=steps(*([a_] if a_ else []),bare(.84,wa[0]+.03))
    if k is not None:k=dict(k);src=k.pop('src',None);e.skin=r['sk']=Skin(e,src(e,s) if src else s,**{'top':r.get('crotch',(.84,.97))[1]+r.get('utop',-.035),**k})
    if before:before(e,s)
    ys=min(np.percentile(e.sh[k]['P0'][v,1],.5) for k,v in s.items());r.setdefault('hem',max(ys,.17) if ys<.45 else max(ys,.62))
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
