"""Where the cloth of every rider version has to end so that it does not go into a mount: from the exact contacts of the NORMAL outfit (contact.py OUT.pkl - CD_...) in every mounted class.
A cut does not move what is left, so cloth that ends above the highest crossing in its direction is clear. python3 autocut.py CONTACT.pkl [CD_...] writes cuts.json {outfit: {
H: [height by direction, 72 of 5 degrees, 0 = back, the same on both sides], cut: {shape: pieces that end there}, gone: {shape: hanging things that are left out while mounted},
cape: {shape: {piece: height}}}}"""
import json,os,pickle,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
from rideredit import Edit
HERE=os.path.dirname(os.path.abspath(__file__));MARGIN=.012;CAPE=1.0   # no cape is cut higher than this
def crossings(e,r):
    """per shape and piece: heights, directions and depth classes"""
    from contact import unpack
    f,y,a,k,d=unpack(np.concatenate(list(r.values())));A=np.repeat(np.arange(len(r)),[len(x) for x in r.values()]);off=0;o={}
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        z=(f>=off)&(f<off+len(q['F']))
        if z.any():
            pc=e.pieces(n);h=pc[q['F'][f[z]-off,0]]
            for i in np.unique(h):j=h==i;o[n,int(i)]=(y[z][j],a[z][j],d[z][j],k[z][j],A[z][j],len(np.unique(f[z][j][d[z][j]>0])))
        off+=len(q['F'])
    return o
def kind(e,n,i):
    """what a piece is: cape, thing (a sword, a bow at the back, a tassel: stays whole or goes), belt or cloth"""
    q=e.sh[n];pc=e.pieces(n);v=np.unique(q['F'][pc[q['F'][:,0]]==i]);P=q['P0'][v];lo,hi=P.min(0),P.max(0);x=hi-lo;b=q['I'][v,q['W'][v].argmax(1)];one=(q['W'][v].max(1)>.97).all() and len(set(b))==1
    if lo[0]*hi[0]>0 and min(abs(lo[0]),abs(hi[0]))>.12 and max(abs(lo[0]),abs(hi[0]))>.45 and hi[1]>1.2:return 'arm',lo,hi   # a sleeve
    if 'Parts' in n and x[1]>.5 and min(x[0],x[2])<.22 and max(x[0],x[2])<.5:return 'thing',lo,hi   # a sword on the back or at the hip
    if hi[1]>1.28 and x[1]>.40 and lo[2]<-.12 and hi[2]<.12:return 'cape',lo,hi
    if min(abs(lo[0]),abs(hi[0]))>.28 and lo[0]*hi[0]>0:return 'arm',lo,hi
    if e.on(n,r'Arm|Hand|Finger|Clavicle|Elbow|Wrist')[v].mean()>.5:return 'arm',lo,hi
    round_=lo[2]<-.03 and hi[2]>.03 and lo[0]<-.05 and hi[0]>.05
    if not round_ and lo[1]>.78 and x[1]<.26 and hi[1]<1.30:return 'back' if hi[2]<.03 else 'thing' if x.max()<.13 else 'cloth',lo,hi
    if lo[1]>.93 and hi[1]<1.30:return 'belt',lo,hi
    if one or x.max()<.13 or 'Parts' in n and x.max()<.8 and (x[0]<.2 or x[2]<.2):return 'thing',lo,hi
    return 'cloth',lo,hi
def reach(e,n,v):
    """how far the points v of hanging sleeves, ribbons and half capes are from where they are held: the nearest point of the same shape on the body's own bones, or the first joint of their chain"""
    import re
    q=e.sh[n];b=np.array([str(x) for x in q['bone']]);w=q['W'];on=(w*np.char.find(b,'ClothCD')[q['I']].__ge__(0)).sum(1);s=np.zeros(len(v));P=q['P0'];pc=e.lodpieces(n);top=b[q['I'][v,w[v].argmax(1)]]
    key=np.array([(lambda m:m.group(1) if m else '')(re.match(r'(Jnt_\w_ClothCD\d*__[A-Za-z]+)_\d+',x)) for x in top])
    for g in np.unique(key):
        k=key==g
        if not g:continue
        a=np.setdiff1d(v[np.isin(pc[v],np.unique(pc[v[k]]))],v[k]);a=a[on[a]<.5]
        if len(a):
            from scipy.spatial import cKDTree
            s[k]=cKDTree(P[a]).query(P[v[k]])[0]
        else:j=min(x for x in e.X if x.startswith(g+'_'));s[k]=np.linalg.norm(P[v[k]]-e.X[j],axis=1)
    return s
def tails(e,r,G):
    """{shape: {piece: how far it may reach}}, and those that would have to go whole"""
    from contact import unpack
    f,y,a,k,d=unpack(np.concatenate(list(r.values())));A=np.repeat(np.arange(len(r)),[len(x) for x in r.values()]);off=0;o={};gone={}
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        i_=G.get(n)
        if i_:
            pc=e.pieces(n);h=pc[q['F'][:,0]];v=np.unique(q['F'][np.isin(h,i_)]);s=np.zeros(len(q['P0']));s[v]=reach(e,n,v);b=np.array([str(x) for x in q['bone']])[q['I'][np.arange(len(q['I'])),q['W'].argmax(1)]];b=np.array([x.rsplit('_',1)[0] if 'ClothCD' in x else '' for x in b[q['F'][:,0]]])
            for g in np.unique(b[np.isin(h,i_)]):   # everything on one chain ends at the same place
                if not g:continue
                w=np.isin(h,i_)&(b==g);z=(f>=off)&(f<off+len(w));z[z]=w[f[z]-off]
                if (z&(d>1)).sum()<9:continue
                x=s[q['F']].min(1)[f[z]-off];L=[np.percentile(x[t],4) for c in np.unique(A[z]) for l in range(3) for t in [(A[z]==c)&(k[z]==l)&(d[z]>1)] if t.sum()>8]
                if not L:continue
                T=s[q['F'][w]].max();L=min(L)-MARGIN
                if T<.2:continue   # no hanging part: the arm itself is at the saddle
                for i in np.unique(h[w]):
                    if L<.22*T and not (s[q['F'][h==i]]<.01).any():gone.setdefault(n[len(e.m)+1:],[]).append(int(i))
                    else:u=o.setdefault(n[len(e.m)+1:],{});u[int(i)]=round(float(min(u.get(int(i),9),max(L,.30*T))),3)
        off+=len(q['F'])
    return o,gone
def legwear(e,n,i):
    """its own trousers, tights, boots and guards: they lie along the leg and are not cut with the skirt"""
    import legfit
    q=e.sh[n];v=np.unique(q['F'][e.pieces(n)[q['F'][:,0]]==i]);v=v[q['P0'][v,1]<.82]
    if 'Gradation' in n:return True
    if len(v)<4 or e.on(n,r'Leg|Knee|Foot|Toe')[v].mean()<.6:return False
    P=q['P0'][v];_,_,_,r,a=legfit.polar(e,P);d=np.median(r-legfit.skin(legfit.B['kind'][e.m],P[:,1],a));return d<.012 or d<.05 and np.ptp(P[:,1])>.1
def cuts(m,r):
    e=Edit(m);H=np.zeros(72);o=dict(cut={},gone={},cape={},arm=[]);log=[];G={}
    for (n,i),(y,a,d,k,A,num) in crossings(e,r).items():
        t,lo,hi=kind(e,n,i);z=d>0
        if not z.any():continue
        s=n[len(m)+1:]
        if t=='cloth' and legwear(e,n,i):continue
        deep=len(set(A[d>1]))
        if t=='arm':G.setdefault(n,[]).append(i)
        if t=='cloth' or t=='belt' and deep>4:
            o['cut'].setdefault(s,[]).append(i);b=((a[z]+180)/5).astype(int)%72;np.maximum.at(H,b,np.minimum(y[z],hi[1] if t=='cloth' else min(hi[1],1.06)))
        elif t in('thing','back'):
            if num>=2 and (t=='thing' or num>.12*(e.pieces(n)[e.sh[n]['F'][:,0]]==i).sum() and len(set(A))>1 or t=='back' and deep>2):o['gone'].setdefault(s,[]).append(i)
        elif t=='cape':
            z=(d>1)&(y<CAPE);g=[np.percentile(y[z&(A==c)&(k==x)],98) for c in set(A[z]) for x in range(3) if (z&(A==c)&(k==x)).sum()>5]   # higher up only a swing of the arm or a wing brushes it
            if g:o['cape'].setdefault(s,{})[i]=round(float(min(max(g)+MARGIN,CAPE,hi[1]-.35)),3)
        log.append((t,s,i,num,round(float(y[z].max()),2) if z.any() else 0,len(set(A)),lo.round(2).tolist(),hi.round(2).tolist()))
    o['tail'],g=tails(e,r,G)
    for s,x in g.items():o['gone'].setdefault(s,[]).extend(x)
    if o['cape']:   # the panels and linings on a cape end with it
        h=max(x for a in o['cape'].values() for x in a.values())
        for n,q in e.sh.items():
            if 'hadow' in n:continue
            pc=e.pieces(n)
            for i in np.unique(pc[q['F'][:,0]]):
                t,lo,hi=kind(e,n,int(i))
                if t=='cape' and lo[1]<h-.03:o['cape'].setdefault(n[len(m)+1:],{})[int(i)]=round(float(min(h,hi[1]-.35)),3)
    H=np.maximum(H,H[::-1]);S=H.copy();g=H>0
    if g.any():   # smooth, never under a crossing
        x=np.flatnonzero(g);S=np.interp(np.arange(72),np.r_[x-72,x,x+72],np.tile(H[x],3)) if len(x)<72 else H
        S=maximum_filter1d(S,3,mode='wrap');T=S.copy()
        for _ in range(12):T=np.maximum(gaussian_filter1d(T,1.6,mode='wrap'),S)
        S=T+MARGIN
    o['H']=S.round(3).tolist();return o,log
def go(x):
    try:return x[0],cuts(*x)
    except Exception:
        import traceback;return x[0],({},traceback.format_exc()[-500:])
if __name__=='__main__':
    from multiprocessing import Pool
    R=pickle.load(open(sys.argv[1],'rb'));f=HERE+'/cuts.json';C=json.load(open(f)) if os.path.exists(f) else {}
    with Pool(4) as p:
        for m,(o,log) in p.imap(go,[(m,R[m]) for m in sys.argv[2:] or R]):
            C[m]=o;print('==',m)
            if isinstance(log,str):print(log);continue
            print('   H back..front',[round(x,2) for x in o['H'][:37:4]]);[print('  ',*x) for x in sorted(log,key=lambda x:-x[3])[:int(os.environ.get('TOP',9))]]
    json.dump(C,open(f,'w'),separators=(',',':'),sort_keys=True)
