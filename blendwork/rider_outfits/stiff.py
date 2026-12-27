"""Hard things keep their shape: a sheath, a pouch, a chain link or a ring is one stiff body that hangs from one spot. Laid round the leg with the cloth they bent like cloth. Every small piece that keeps
its shape on the normal outfit in the saddle and lost it in the rider version, and is thick or tiny (not cloth), gets one set of joints for the whole of it, those of its fastened (upper) end, and its own shape,
put where the cloth took it.
python3 stiff.py DIR CD_...   works on DIR/CD_xxx.zst in place"""
import sys
import numpy as np
import tview
def fit(a,c,w):
    """the turn and shift that bring a onto c best"""
    w=w/w.sum();ma,mc=w@a,w@c;U,S,Vt=np.linalg.svd(((a-ma)*w[:,None]).T@(c-mc));R=U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt;return (a-ma)@R+mc
def seat(m,path):
    """the outfit in the saddle: points of every shape"""
    from contact import P,tune,armours
    b=tview.rider(m,path);a=next(x for x in ('CD_290','CD_276',*armours(m)) if x in armours(m));tview.TUNE_FOR=tune(a);V=tview.mounted(b,m,P,a,'IdleLoop',[.35],settle=60)[0][0];o,r=0,{}
    for n,p,uv,f,at in tview.X.B.bfres_shapes(bytes(b.d)):
        if 'hadow' not in n:r[n]=V[o:o+len(p)];o+=len(p)
    return r
def stiff(m,path,tiny=.10,big=.42,thick=.016,was=.012,now=.018,skip={}):
    from rideredit import Edit
    A,B=Edit(m),Edit(m,path);S0,S1=seat(m,None),seat(m,path);done={}
    for n,q in A.sh.items():
        if 'hadow' in n or 'Body' in n or 'Gradation' in n or n not in B.sh:continue
        r=B.sh[n];r['done'][:]=False;pc=A.pieces(n);F=A.faces(n,0);G=B.faces(n,0)[:len(F)];M=min(len(S0[n]),len(S1[n]));same=(F==G).all(1)
        for i in np.unique(pc[F[:,0]]):
            k=pc[F[:,0]]==i;v=np.unique(F[k])
            if k.sum()<8 or v.max()>=M or (k&same).sum()<.6*k.sum() or i in skip.get(n[len(m)+1:].split('__')[0],[]):continue
            P=q['P0'][v];z=np.ptp(P,axis=0).max()
            if not .012<z<big or P[:,1].max()<.35 or P[:,1].min()>1.25:continue
            sv=np.linalg.svd(P-P.mean(0),compute_uv=False)*2/np.sqrt(len(v))
            if z>tiny and (sv[2]<thick or sv[1]>.13):continue
            one=np.ones(len(v));lim=.4 if z<.05 else 1.
            if np.abs(fit(P,S0[n][v],one)-S0[n][v]).max()>was*lim or np.abs(fit(P,S1[n][v],one)-S1[n][v]).max()<now*lim:continue
            C=r['P'][v].copy()
            if np.abs(fit(P,C,one)-C).max()>.6*z+.05:continue
            x=np.flatnonzero(pc[:len(r['P'])]==i);top=P[:,1]>P[:,1].max()-max(.25*z,.01);b=r['bone'][r['I'][v[top]]].astype(str);ww=r['W'][v[top]];W={j:float(np.where(b==j,ww,0).sum(1).mean()) for j in np.unique(b)}
            W=dict(sorted(W.items(),key=lambda a:-a[1])[:4]);s=sum(W.values());w=np.where(top,3.,1.);w=w/w.sum();ma,mc=w@P,w@C;U,_,Vt=np.linalg.svd(((P-ma)*w[:,None]).T@(C-mc));R=U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt
            r['P'][x]=(q['P0'][x]-ma)@R+mc;r['W'][x]=0;r['I'][x]=B.pal[next(iter(W))]
            for h,(j,t) in enumerate(W.items()):r['W'][x,h]=t/s;r['I'][x,h]=B.pal[j]
            r['done'][x]=True;done.setdefault(n[len(m)+1:].split('__')[0],[]).append(int(i))
    if done:B.save(path);print(m,'stiff again',done)
def glue(m,path,o):
    """o {shape: [(pieces, pieces of the cloth under them)]}: scales, discs and plates sewn flat on a cloth. Hung by their upper end they stood off where the cloth bends; each is one stiff body on the spot of the cloth under its middle.
    (pieces, cloth, 'hang'): tassels of a fringe, each with its bead and its strings, by their upper end; 'sewn': the same, but turned as the cloth is and moving with it alone"""
    if not o:return
    from rideredit import Edit
    from scipy.spatial import cKDTree
    A,B=Edit(m),Edit(m,path)
    for q in B.sh.values():q['done'][:]=False
    for a_,x_ in o.items():
        for n in A.named(a_):
            q,r=A.sh[n],B.sh[n];pc=A.pieces(n);z=min(len(r['P']),len(q['P0']));bn=r['bone'];nb=int(r['I'].max())+1
            for ids,cl,*hang in x_:
                c=np.flatnonzero(np.isin(pc[:z],cl));t=cKDTree(q['P0'][c])
                G=[[i] for i in ids]
                if hang:
                    M={i:q['P0'][np.flatnonzero(pc[:z]==i)].mean(0) for i in ids};G=[]
                    for i in sorted(ids,key=lambda i:-M[i][1]):
                        g=min(G,key=lambda g:np.hypot(*(M[g[0]]-M[i])[[0,2]]),default=None)
                        G.append([i]) if g is None or np.hypot(*(M[g[0]]-M[i])[[0,2]])>.014 else g.append(i)
                for i in G:
                    x=np.flatnonzero(np.isin(pc[:z],i))
                    if not len(x):continue
                    P=q['P0'][x];m_=(P.min(0)+P.max(0))/2
                    if hang:m_[1]=P[:,1].max();P=m_+(P-m_)*(hang[1] if len(hang)>1 else 1)   # a fourth number: how big they stay
                    d,k=t.query(m_,12);k=c[k];side=np.sign(r['P'][k,0]*np.sign(m_[0]));ok=(side>0)|(abs(m_[0])<.02);k,d=(k[ok],d[ok]) if ok.sum()>2 else (k,d);w=1/(d+.004)**2;w/=w.sum();h=t.query_ball_point(m_,max(.05,d[0]+.03));h=c[h];a,b=q['P0'][h],r['P'][h];U,_,Vt=np.linalg.svd((a-a.mean(0)).T@(b-b.mean(0)));R=U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt
                    if hang and hang[0]!='sewn':u,v_=(a-a.mean(0))[:,[0,2]],(b-b.mean(0))[:,[0,2]];th=np.arctan2((u[:,0]*v_[:,1]-u[:,1]*v_[:,0]).sum(),(u*v_).sum());R=np.array([[np.cos(th),0,np.sin(th)],[0,1,0],[-np.sin(th),0,np.cos(th)]])   # hangs down
                    r['P'][x]=(P-w@q['P0'][k])@R+w@r['P'][k];W=np.zeros(nb);np.add.at(W,r['I'][k].ravel(),(r['W'][k]*w[:,None]).ravel());j=np.argsort(-W)[:4];r['W'][x]=0;r['I'][x]=j[0]
                    for h_,j_ in enumerate(j):r['I'][x,h_]=j_;r['W'][x,h_]=W[j_]/W[j].sum()
                    if hang and hang[0]!='sewn':   # the strings hang along the shin when the knee bends
                        sh_=B.pal['Jnt_%s_Leg2'%('L' if (w@r['P'][k])[0]>0 else 'R')];t_=np.clip((P[:,1].max()-P[:,1])/.035,0,1);j=[j_ for j_ in j if j_!=sh_][:3];r['I'][x]=sh_;r['W'][x]=0
                        for h_,j_ in enumerate(j):r['I'][x,h_]=j_;r['W'][x,h_]=W[j_]/W.sum()*(1-t_)
                        r['W'][x,3]=1-r['W'][x].sum(1)
                    r['done'][x]=True
    B.save(path);print(m,'glued',{a:sum(len(i[0]) for i in x) for a,x in o.items()})
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:p.starmap(stiff,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]],1)
