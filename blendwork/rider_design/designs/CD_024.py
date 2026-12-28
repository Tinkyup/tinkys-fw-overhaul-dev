"""CD_024: a short skirt of the white gown with its border of feathers along the hem, whole all round; her braided belts, sage bands and laced shoes stay; white riding shorts with a sage edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;da=next(k for k in g.e.sh if k.endswith('Mat_DressA') and 'hadow' not in k);a.drop([1,5,6,10,11]);a.drop([0],da);a.drop([0],next(k for k in g.e.sh if 'Gradation' in k and 'hadow' not in k))   # the slit gown; the garter with its pendant lies under the skirt
    q=g.e.sh[D];v=np.flatnonzero(np.isin(a.pc(),[4]));P=q['P'];r=np.hypot(P[v,0],P[v,2]);t=1+.014*np.clip((1.0-P[v,1])/.05,0,1)/np.maximum(r,.03);P[v,0]*=t;P[v,2]*=t;q['done'][v]=True   # room for the skirt under her braided bands
    white=g.fabric(1300,1560,1420,1760,size=100);sage=g.fabric(1760,160,1900,230,size=50);feath=a.lines(1184,1830,1549,2016,tol=40,soft=40)
    a.shorts(white,top=1.04,decos=[a.ring(.786,4,sage),a.seam(90),a.seam(270)]);H=.735
    a.skirt(white,H,top=1.10,front=.05,back=.125,flare=.18,lift=.004,on=[],over=[0,4],pleats=20,depth=.004,decos=[a.pleats(20,1.0,H+.13,(196,188,196)),a.frieze(feath,H+.130,H+.002,r=.21)])
    g.bare(.80,1.03)
    # the pointed apron with its ring of feathers, whole, on the short skirt
    q=g.e.sh[D];P=q['P0'];g.e.cover(D,np.flatnonzero((a.pc()==4)&(P[:,2]>.045)&(np.abs(P[:,0])<.125)));lau=g.cut(1446,240,1612,354,key=(187,187,187),tol=22,soft=8);lil=white.dyed((205,198,206))
    ap=lambda x:.842+.0036*np.asarray(x)
    def rim(c):x=np.arange(-42,43,1.);m=c.line(np.c_[x,ap(np.abs(x))+.004],5.);c.put(m,lil,up=.7);c.ink(c.line(np.c_[x,ap(np.abs(x))+.009],1.2),1.,(120,112,124))
    a.skirt(white,ap,top=1.075,name='apron',span=(0.,42.),flare=.17,lift=.012,level=True,on=[],over=[0],decos=[a.emblem(lau,0,.925,.095,r=.19,up=2.2),rim])
