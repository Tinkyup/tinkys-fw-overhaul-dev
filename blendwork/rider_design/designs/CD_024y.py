"""CD_024y: under the feathered peplum her own train, ruffles and apron, only shorter, so that the waist is that of the outfit on foot; white riding shorts with a gold edge over her own white and gold leg armour"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();K=g.e.named('Keep')[0];k=(pc==0)&(P[:,1]<.93)&(g.e.on(D,'Sk|Apron|Cloth')>.3);wh=g.fabric(1700,520,1780,690,size=50).dyed((232,232,236));gold=g.fabric(1220,1780,1370,1980,size=60)
    a.shorts(wh,hem=.79,least=.008,most=.016,decos=[a.ring(.80,5,gold),a.seam(90),a.seam(270)])
    ft=k&(np.abs(P[:,0])<.17)&(P[:,2]>.02)
    a.mine(wh,([0],dict(where=k&~ft,low=.67,fold=True,y0=1.01,lining=False)),([1,2],dict(y0=1.03,out=.006,relief=.9,low=.67,fold=True)),H=.72,front=.03)
    a.drop([0],K)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([0],y0=.95,k=.32,tilt=.46,out=.014,at=.10,narrow=.15,mask=ft),a.lap([11],y0=.95,k=.24,tilt=.42,out=.004,at=.10,narrow=.45),a.lap([],y0=.95,k=.40,tilt=.42,out=.026,at=.10,narrow=0,on=[([10],.60)]))]   # the pleated front and the panel with the emblem, whole over the lap
