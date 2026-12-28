"""CD_044: her skirt with its flames as it is, over her own red leg armour; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    nv=g.fabric(880,1080,1060,1220,size=90);pe=g.fabric(1300,130,1880,160,size=20);zz=g.cut(50,1808,1080,1905,key=(208,138,86),tol=60,soft=24)
    a.shorts(nv,decos=[a.ring(.786,4,pe),a.seam(90),a.seam(270)])
    q=g.e.sh[D];P=q['P0'];X=q['P'];v=np.flatnonzero((a.pc()==0)&(P[:,1]<.99));t=1-.014*np.clip((.99-P[v,1])/.04,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True   # the shirt's end came through the skirt
    a.skinned([15,18,34]);v=np.flatnonzero(np.isin(a.pc(),[15,18,34]));sd,r_,an=g.polar(X[v]);X[v]=g.point(sd,X[v,1],an,r_+.007)   # the bands round her bare thigh lie on the full leg
    a.above([14,4,5],over=[0,2],gap=.005);a.above([22],over=[0,2,14],gap=.005)   # bandages and belt lie on the skirt
    v=np.flatnonzero((a.pc()==2)&(P[:,1]<.96));t=1+.006*np.clip((.96-P[v,1])/.04,0,1)/np.maximum(np.hypot(X[v,0],X[v,2]),.05);X[v,0]*=t;X[v,2]*=t;q['done'][v]=True
