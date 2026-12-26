"""Outfits with legwear of their own have nothing under the skirt. Cut above the saddles they need trousers there: python3 hips.py MODELS_DIR CD_... looks at the models cut without
them and writes hips.json {outfit: [lowest height of the new trousers, their picture (a plain spot of the legwear below, or of the skirt)]}"""
import json,os,sys
import numpy as np
from rideredit import Edit
from ride import texel
HERE=os.path.dirname(os.path.abspath(__file__))
H=np.arange(.12,.95,.02);N=24
CLOSED=['CD_'+m for m in '018y 028 028y 035 041 047 047y 051 089 093 094 107 108 117 133 135 142 143 164'.split()]   # covered.py: their own legwear closes the hip, no new trousers
HEM={'CD_054y':.63}   # over the garter
def rows(e):
    """how far round the leg something is there, at each height, and how much of it is skin"""
    X=np.stack([e.X['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]);C=np.zeros((len(H),2,N),bool);B=np.zeros((len(H),2,N),bool);k=9;g=(np.stack(np.meshgrid(*[np.arange(k)]*2),-1).reshape(-1,2)+1/3)/k;g=g[g.sum(1)<1];g=np.c_[g,1-g.sum(1)]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Gradation' in n:continue
        P=q['P0'];f=e.faces(n,0);f=f[(np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1)>1e-9)&(e.on(n,r'Leg|Knee|Foot|Toe|Hip')[f]>.4).all(1)]
        S=np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3);i=((S[:,1]-H[0])/.02).round().astype(int);z=(i>=0)&(i<len(H));S,i=S[z],i[z];s=(S[:,0]<0).astype(int);x=np.abs(S[:,0])-np.interp(S[:,1],X[:,1],X[:,0]);y=S[:,2]-np.interp(S[:,1],X[:,1],X[:,2]);z=np.hypot(x,y)<.16;a=(np.degrees(np.arctan2(x,y))%360/(360/N)).astype(int)%N;C[i[z],s[z],a[z]]=True
        if 'Body' in n:B[i[z],s[z],a[z]]=True
    return C.mean((1,2)),B.mean((1,2))
def look(d,m):
    e=Edit(m,f'{d}/{m}.zst');c,b=rows(e);i=np.flatnonzero(c>.9);i=i[H[i]>.3]
    if not len(i):return [None,spot(e,cloth(e,m))],'no legs of its own'
    t=i.max();Y=float(H[t]);t=t if b[t]>.6 or c[H<.80].min(initial=1,where=(H[H<.80]>.6))<.9 or b[(H>.7)&(H<.76)].max()<.6 else np.flatnonzero(H<.76).max()   # briefs over bare legs
    if b[t]>.6:return [round(max(.42,min(Y-.12,.70)),2),spot(e,cloth(e,m))],'bare %.2f'%Y
    if Y<.63:return [round(max(Y-.16,.2),2),spot(e,cloth(e,m))],'boots to %.2f'%Y
    return [round(Y-.05,2),spot(e,lambda n:legs(e,n,Y))],'legwear to %.2f'%Y
def legs(e,n,Y):
    f=e.faces(n,0);P=e.sh[n]['P0'];v=np.unique(f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])]);return v[(P[v,1]>Y-.22)&(P[v,1]<Y+.02)&(e.on(n,r'Leg|Knee|Hip')[v]>.5)]
def cloth(e,m):
    c=json.load(open(HERE+'/cuts.json')).get(m,{}).get('cut',{});o=Edit(m)
    def f(n):
        k=c.get(n[len(m)+1:],[]);pc=o.pieces(n);P=o.sh[n]['P0'];return np.flatnonzero(np.isin(pc,k)&(P[:,1]>.6)&(P[:,1]<1.05)) if k else []
    f.e=o;return f
def spot(e,pick):
    """a plain place of the colour that most of the picture has there: x0 y0 x1 y1"""
    e=getattr(pick,'e',e);T=texel(e).astype(float);h,w=T.shape[:2];U=[e.sh[n]['uv'][v]%1 for n in e.sh if not any(t in n for t in('hadow','Body','Gradation')) for v in [pick(n)] if len(v)]
    if not U:return None
    U=np.concatenate(U);y,x=(U[:,1]*h).astype(int),(U[:,0]*w).astype(int);c=np.stack([T[(y+i)%h,(x+j)%w] for i in(-3,0,3) for j in(-3,0,3)],1);dev=np.abs(c-c[:,4:5]).max((1,2));b=(c[:,4]//32).astype(int)@[1,8,64];k=b==np.bincount(b,1.*(dev<25)+1e-6).argmax();md=np.median(c[k,4],0);u=U[np.where(k,dev+np.abs(c[:,4]-md).max(1),999).argmin()]
    return [round(float(q),4) for q in(u[0]-.0015,u[1]-.0015,u[0]+.0015,u[1]+.0015)]
def go(a):
    try:return a[1],look(*a)
    except Exception:
        import traceback;return a[1],([None,None],traceback.format_exc()[-300:])
if __name__=='__main__':
    from multiprocessing import Pool
    f=HERE+'/hips.json';J=json.load(open(f)) if os.path.exists(f) else {}
    with Pool(4) as p:
        for m,(r,t) in p.imap(go,[(sys.argv[1],m) for m in sys.argv[2:]]):r[0]=HEM.get(m,r[0]);print(m,r,t);J.pop(m,0) if m in CLOSED else J.__setitem__(m,r)
    json.dump(J,open(f,'w'),sort_keys=True,separators=(',',':'))
