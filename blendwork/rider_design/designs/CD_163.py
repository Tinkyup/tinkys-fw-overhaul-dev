"""CD_163: her own white tunic skirt, only shorter: cord, bow, cut-outs at the hips and the deep gold fringe, on the thigh and before the back of the saddle; the cape ends above it (capelist.py); riding shorts in the cream of the tunic with its gold braid"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;wh=g.fabric(1434,594,1740,778,size=110).dyed((214,196,186));gold=g.fabric(26,500,54,1900,size=26).dyed((224,178,120));P=g.e.sh[D]['P0'];pc=a.pc()
    a.shorts(wh,hem=.76,top=1.0,decos=[a.ring(.772,6,gold),a.seam(90),a.seam(270)])
    b=next(k for k in g.e.sh if 'Mat_Body' in k and 'hadow' not in k);Q=g.e.sh[b]['P0'];g.e.cover(b,np.flatnonzero((Q[:,1]>.6)&(Q[:,1]<.87)&(np.abs(Q[:,0])<.25)&(g.e.on(b,'Arm|Hand|Finger|Wrist|Thumb|Elbow')<.1)))
    a.drop([0,1],sh=next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k));
    g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<.99)&(P[:,2]>.02)));a.drop([i for i in (43,) if (pc==i).any()])   # the short red flap under the cape came through the skirt in rags
    a.mine(wh,([0],dict(y0=1.06,band=.075,mid=.16)),over=[1],H=.67,front=.04,back=.17,flare=.16)   # her own skirt with its cord, bow, cut-outs and deep gold fringe, one piece with the waist as she wears it on foot
    def sides():   # through the cut-outs one sees her hip, not the shorts
        for p in g.parts:
            if p.name=='trousers':
                for L in {id(l):l for l in p.L}.values():X=L['P'];d=np.abs(np.degrees(np.arctan2(X[:,0],X[:,2])));L['F']=L['F'][((X[L['F'],1]<.885)|(d[L['F']]<48)|(d[L['F']]>135)).any(1)]
    def hip():
        for p in g.parts:
            if p.name =='thigh':
                for L in {id(l):l for l in p.L}.values():X=L['P'];d=np.abs(np.degrees(np.arctan2(X[:,0],X[:,2])));k=np.clip((d-40)/15,0,1)*np.clip((165-d)/20,0,1)*np.clip((X[:,1]-.80)/.04,0,1)*np.clip((1.02-X[:,1])/.04,0,1);t=1+.020*k/np.maximum(np.hypot(X[:,0],X[:,2]),.05);X[:,0]*=t;X[:,2]*=t   # close behind the cut-outs
    g.last=[hip]
    g.late=[*getattr(g,'late',[]),sides]
    N=g.e.named('PartsA')[0];q=g.e.sh[N];P=q['P0'];v=np.flatnonzero((a.pc(N)==0)&(P[:,1]>.95)&(P[:,1]<1.20)&(P[:,2]>.04)&(P[:,0]<.14));q['P'][v,2]+=.016;q['done'][v]=True   # its gold edge came through the red flap
    g.e.cover(N,np.flatnonzero((a.pc(N)==0)&(P[:,0]<.035)&(P[:,2]>.05)&(P[:,1]<1.075)))
    a.forward(y0=1.0,k=.64,tilt=.52)
    g.last=[*g.last,lambda:a.asis([8,9,18,19])]   # the gold knee armour keeps the game's own shape and joints: its two halves touch between the knees on foot and had been sewn together
