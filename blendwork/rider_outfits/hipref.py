"""How the game's own trousers and bare hips bend: python3 hipref.py CD_... writes hipref.npz, a cloud of points for men and women with the shares of the hip, thigh and knee joints there
(owner, 2026-12-26: "CHECK HOW THE OTHER VANILLA MOUNTED OUTFITS (DEFAULT AND CLASS) MODEL THE LEGS AND TORSO"). Taken are pieces that lie close round hip and thighs and hang on
these joints only. weights(e, P) gives new trousers the same: with weights of their own the hip changed to the thigh within 4 cm, and the seated hip had a dent and a hard step."""
import os,sys,json
import numpy as np
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));J=['C_Spine1','C_Hip','S_Hip','S_Leg1Twist','S_Leg1','S_Knee','S_Leg2','S_Foot','O_Leg1Twist','O_Leg1','O_Hip']   # S: the leg on this side, O: the other
B=json.load(open(HERE+'/bodyleg.json'))
def sample(p):
    from rideredit import Edit
    m=os.path.basename(p).split('.')[0]
    try:e=Edit(m,p)
    except Exception:return m,[]
    out=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Grad' in n:continue
        f=e.faces(n,0);v=np.unique(f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])]);P=q['P0'][v];nm=q['bone'][q['I'][v]].astype(str);w=q['W'][v];pc=e.pieces(n)[v];S=np.where(P[:,0]>=0,'L','R');M=np.zeros((len(v),len(J)))
        for i,x in enumerate(J):
            t=np.char.add('Jnt_',x) if x[0]=='C' else np.char.add(np.char.add('Jnt_',S if x[0]=='S' else np.where(S=='L','R','L')),x[1:]);M[:,i]=((nm==np.broadcast_to(t,(len(v),))[:,None])*w).sum(1)
        good=M.sum(1)>.97
        for i in np.unique(pc):
            z=pc==i;a=z&(P[:,1]>.6)&(P[:,1]<1.)
            if a.sum()<60 or good[a].mean()<.97 or P[z,1].min()>.74 or P[z,1].max()<.90 or np.abs(P[a,0]).max()>.212 or np.abs(P[a,2]).max()>.19:continue
            k=z&good&(P[:,1]>.10)&(P[:,1]<1.14)&(np.abs(P[:,0])<.23);out.append((i,np.abs(P[k])*[1,0,0]+P[k]*[0,1,1],M[k]/M[k].sum(1,keepdims=True)))
    return m,out
_T={}
def cloud(sex):
    if sex not in _T:
        z=np.load(HERE+'/hipref.npz');P,W=z['P'+sex].astype(float)/1e4,z['W'+sex].astype(float);_T[sex]=(cKDTree(P),W/W.sum(1,keepdims=True))
    return _T[sex]
def weights(e,P,sig=.018,k=80):
    """{bone: shares} for the points P"""
    sex=B['kind'][e.m][0];t,W=cloud(sex);d,i=t.query(np.abs(P)*[1,0,0]+P*[0,1,1],k=k);g=np.exp(-.5*(np.maximum(d-d[:,:1],0)/sig)**2);g/=g.sum(1,keepdims=True);M=(W[i]*g[:,:,None]).sum(1)
    c=np.clip(.5-np.abs(P[:,0])/.05,0,.5)[:,None]   # in the middle both legs pull alike
    for s_,o_ in((2,10),(3,8),(4,9)):T=M[:,[s_]]+M[:,[o_]];M[:,[o_]]=np.maximum(M[:,[o_]],T*c);M[:,[s_]]=T-M[:,[o_]]
    s=P[:,0]>=0;R={}
    def add(b,x,alt):
        b=next((y for y in (b,*alt) if y in e.pal),None)
        if b:R[b]=R.get(b,0)+x
    for i_,x in enumerate(J):
        if x[0]=='C':add('Jnt_'+x,M[:,i_],('Jnt_C_Hip',));continue
        for side in 'LR':
            z=(s==(side=='L')) if x[0]=='S' else (s!=(side=='L'));b=lambda y:'Jnt_%s_%s'%(side,y);y=x[2:];add(b(y),M[:,i_]*z,{'Hip':(b('Leg1Twist'),b('Leg1'),'Jnt_C_Hip'),'Leg1Twist':(b('Leg1'),b('Hip')),'Leg1':(b('Leg1Twist'),),'Knee':(b('Leg2'),b('Leg1')),'Leg2':(b('Knee'),),'Foot':(b('Leg2'),)}[y])
    return R
if __name__=='__main__':
    from multiprocessing import Pool
    from legs import mpath
    K=json.load(open('/tmp/wy/sex.json'));Q={'F':[],'M':[]}
    with Pool(4) as p:
        for m,o in p.imap(sample,[mpath(m) for m in sys.argv[1:]]):
            for i,P,W in o:Q[K[m]].append((P,W));print(m,K[m],i,len(P),P.min(0).round(2),P.max(0).round(2))
    o={}
    for s,l in Q.items():
        P=np.concatenate([a for a,_ in l]);W=np.concatenate([b for _,b in l]);r=np.random.default_rng(1).permutation(len(P))[:14000];o['P'+s]=(P[r]*1e4).round().astype(np.int16);o['W'+s]=(W[r]*255).round().astype(np.uint8)
    np.savez_compressed(HERE+'/hipref.npz',**o);print({k:v.shape for k,v in o.items()},os.path.getsize(HERE+'/hipref.npz'))
