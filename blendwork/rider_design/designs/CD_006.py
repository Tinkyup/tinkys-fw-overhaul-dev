"""CD_006: without the white robe (owner, 2026-12-30: "the original one for rider lose the robe"): his own wrapped plum tunic with the gold bands, one shoulder bare, short and close to the thighs, the winged belt, white breeches with the pointed bands of his stole and plum boots with gold; the hood with its cloak ends above the elbows as a short mantle and goes with the shoulders: of the long grey cloak nothing hangs (cut to the saddle it tore into folds in every blow)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.ready({D:[1]})
    plum=g.fabric(560,1700,680,1900,size=70);white=g.fabric(1180,1300,1290,1410,size=90);gold=g.fabric(980,1960,1060,2030,size=50);cream=g.fabric(1790,1880,1830,1990,size=30)
    medal=g.cut(936,280,1200,548)
    a.shift([24,54],dz=-.014)
    a.arms('CD_115',lambda P:(P[:,1]<1.50)&(np.abs(P[:,0])<.56)&((np.abs(P[:,0])>.17)&(P[:,1]>1.15)|(np.abs(P[:,0])>.30)&(P[:,1]>.80)))   # the robe hid them: arms, bare shoulder and chest
    for d in('CD_094','CD_005','CD_143'):a.arms(d,lambda P:(P[:,1]<1.50)&(np.abs(P[:,0])<.23)&((np.abs(P[:,0])>.12)&(P[:,1]>1.22)|(P[:,1]>1.33)),fill=True)
    a.drop([0,90,3,86,68,69,27,45,85,88,30,33,34,38,41,46,47,49])
    a.pants('regular',white,hem=.40,decos=[a.stripe(90,16,gold,y1=.44,edge=(2.5,plum)),a.zig(4,.70,.625,7,gold),a.seam(270)])
    a.boots(plum,.46,[a.band(.016,.010,.40,.15,white,(3.,gold)),a.zig(4,.36,.31,6,gold)],cuff=(gold,.045,[a.ring(.452,3,plum),a.ring(.418,3,plum)]));a.drop(a.find(.05,.35))
    q=g.e.sh[D];m=g.e.sh[g.e.named('Mant')[0]];v=np.flatnonzero((a.pc()==6)&(q['P'][:,1]<1.30));T=cKDTree(m['P']);d,i=T.query(q['P'][v],k=12);z=m['P'][i][...,2].min(1);q['P'][v,2]=np.minimum(q['P'][v,2],z-.004*np.clip((1.30-q['P'][v,1])/.1,0,1));q['done'][v]=True   # the plum band lies on the cloak all the way down
    v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.045));q['drop'][v]=9;q['done'][v]=True   # the wrapped tunic as it is down to the belt; below it the same cloth, short, with his gold border and the pointed band of the stole
    H,f_,b_,w_=a.short(.70,.10,.14,.02);a.skirt(plum,H,f_,b_,on=[],top=1.078,flare=w_,lift=.004,ppm=500,decos=[a.ring(H+.012,19,gold),a.ring(H+.028,3,cream),a.zig(16,H+.085,H+.045,8,cream)])
    g.last=[*getattr(g,'last',[]),lambda:(a.asis([1],out=.0),a.asis([20,21,74,75,76,25,26,28,52,53,*range(56,64),8,12,13,22,23,92],out=.014))]   # the winged clasp with its rays as the game made it
    def mantle():   # it lies on the back: the long cloak stood 15 cm off it, and that far off a short one stands like a board when the rider leans forward
        from scipy.ndimage import gaussian_filter,minimum_filter,distance_transform_edt
        G=lambda P:(np.round((P[:,0]+.6)/.02).astype(int).clip(0,60),np.round((P[:,1]-1.)/.02).astype(int).clip(0,30));C_=np.concatenate([L['P'] for p in g.parts if p.name.startswith('cape') for L in p.L[:1]]);B_=[]
        for sh,q in g.e.sh.items():
            if 'hadow' in sh or not len(q['P']):continue
            f=g.e.faces(sh,0);f=f[(q['drop'][f]!=9).all(1)];pc=g.e.pieces(sh);f=f[(pc[f[:,0]]==1)|('Body' in sh)];u=np.array([(i,j,4-i-j) for i in range(5) for j in range(5-i)])/4.;B_.append(np.einsum('ij,fjk->fik',u,np.asarray(q['P'],float)[f]).reshape(-1,3))
        for p in g.parts:
            if not p.name.startswith('cape'):B_.append(np.asarray(p.L[0]['P'],float))
        B_=np.concatenate(B_);B_=B_[(B_[:,2]<.02)&(B_[:,1]>1.)&(B_[:,1]<1.6)]
        def low(P):
            Z=np.full((61,31),9.);np.minimum.at(Z,G(P),P[:,2]);bad=Z>8;i=distance_transform_edt(bad,return_distances=False,return_indices=True);return Z[tuple(i)]
        off=gaussian_filter(np.clip(low(B_)-.036-low(C_[C_[:,2]<-.03]),0,.2),1.6);from scipy.ndimage import map_coordinates
        def lay(P):t=np.clip((1.43-P[:,1])/.14,0,1);t=t*t*(3-2*t)*np.clip((.34-np.abs(P[:,0]))/.14,0,1)*np.clip((-P[:,2]-.03)/.06,0,1);P[:,2]+=t*map_coordinates(off,[(P[:,0]+.6)/.02,(P[:,1]-1.)/.02],order=1,mode='nearest');return P
        print('MANTLE',off.max())
        m='Jnt_C_Mant0' if 'Jnt_C_Mant0' in g.e.pal else 'Jnt_C_Spine2'
        for p in g.parts:
            if p.name.startswith('cape'):
                for L in {id(l):l for l in p.L}.values():
                    L['P']=lay(np.asarray(L['P'],float))
                    for k in [k for k in L['W'] if 'ClothCD1__M' in k]:L['W'][m]=L['W'].get(m,0)+L['W'].pop(k)
        for sh,q in g.e.sh.items():
            nm=[str(x) for x in q['bone']];j=[i for i,x in enumerate(nm) if 'ClothCD1__M' in x];v=np.flatnonzero(((np.isin(q['I'],j))&(q['W']>0)).any(1)&(q['drop']!=9))
            if not len(v) or 'hadow' in sh:continue
            i_=np.unique(g.e.pieces(sh)[v]);a_=np.flatnonzero(np.isin(g.e.pieces(sh),i_)&(q['drop']!=9)&(q['P'][:,2]<-.05));q['P'][a_]=lay(np.asarray(q['P'][a_],float));q['done'][a_]=True
            W={}
            for c in range(q['I'].shape[1]):
                for b_ in np.unique(q['I'][v,c]):k=m if b_ in j else nm[b_];W[k]=W.get(k,0)+np.where(q['I'][v,c]==b_,q['W'][v,c],0)
            g.e.weigh(sh,v,{k:x for k,x in W.items() if x.max()>1e-4})
    g.last.append(mantle)
