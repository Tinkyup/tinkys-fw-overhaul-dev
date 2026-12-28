"""CD_029: his own fur and leather kilt; behind, where the raised back of the saddle came through, its strips end higher, and in front two flaps instead of the apron leave its horn free. Leather shoes under his own cuffs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P'];p=a.pc()
    v=np.flatnonzero(np.isin(p,(0,13,14,16,24,95,143,161,181,190))&(P[:,2]<-.06)&(P[:,1]<1.0)&(np.abs(P[:,0])<.30));b=np.clip((-.06-P[v,2])/.10,0,1)*np.clip((.30-np.abs(P[v,0]))/.10,0,1)
    P[v,1]+=np.where(np.isin(p[v],(0,24,143,181,190)),.78,.45)*(1.0-P[v,1])*b;q['done'][v]=True
    # the horn of the saddle stood through apron and fur: instead of the apron two studded flaps of its leather hang to both sides of it, the fur in the middle ends before it
    v=np.flatnonzero((p==0)&(P[:,2]>.05)&(np.abs(P[:,0])<.14)&(P[:,1]<.95));P[v,1]+=.42*(.95-P[v,1])*np.clip((.14-np.abs(P[v,0]))/.06,0,1);P[v,2]+=.022*np.clip((.95-P[v,1])/.06,0,1);q['done'][v]=True;a.drape(D,v)
    K=next(k for k in g.e.sh if 'Keep' in k and 'hadow' not in k);q=g.e.sh[K];P=q['P'];o=a.pc(K);v=np.flatnonzero((o==0)&(P[:,1]<.94));P[v,1]=.94-.10*(.94-P[v,1]);q['done'][v]=True;g.hang(K,np.flatnonzero((o==0)&(P[:,1]<1.02)),{'Jnt_C_Hip':1.})
    y={k:P[o==k,1].mean() for k in np.unique(o)};a.drop([k for k in y if k and y[k]<.90],K)
    lea=g.fabric(300,1290,520,1470,size=120);met=g.fabric(620,1490,750,1580,size=60);dk=(28,16,18)
    for c in(23,-23):
        def draw(d,c=c):
            for x in(c-9.6,c+9.6):d.ink(d.poly([(x-.35,.94),(x+.35,.94),(x+.35,.62),(x-.35,.62)]),1.2,dk)
            a.studs([(c-4.5,.855),(c+4.5,.855),(c,.80),(c-4.5,.745),(c+4.5,.745)],9.,met)(d)
        a.tab(lea,None,c,.66,w=12.,top=.922,point=-.02,lift=.044,flare=.16,name='skirt front',decos=[draw])
    a.shoes('soft',g.fabric(60,1780,300,1840,size=80),top=.19)
    P0=g.e.sh[D]['P0'];p=a.pc();g.e.cover(D,np.flatnonzero((p==24)&(P0[:,1]<1.0)&(P0[:,2]<0)|np.isin(p,(0,24))&(P0[:,1]<.93)&(P0[:,2]<-.06)&(np.abs(P0[:,0])<.22)))   # what still hung before the back of the saddle
