"""CD_103: her ball gown short: the navy pleated skirt with the gold lilies along its hem, over it the blue overskirt with its chain border, open in front as before; navy riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([2,5,6]);g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.085)))
    nv=g.fabric(60,60,180,240,size=90);bl=g.fabric(1250,1480,1700,1700,size=60).dyed((52,56,138));gold=g.fabric(860,1880,1060,1960,size=40)
    a.legfrom=.38;a.shorts(nv,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    lil=g.cut(510,515,624,602,key=(44,44,64),tol=50,soft=24);ch=g.cut(36,30,196,50,key=(44,46,66),tol=45,soft=24);H=.735
    S=[a.skirt(nv,H,top=1.105,over=[],front=.05,back=.170,pleats=36,depth=.005,on=[],flare=.20,name='skirt',decos=[a.pleats(36,1.1,H-.01,(18,18,30)),*[a.emblem(lil,x,H+.036,.056,r=.23) for x in range(9,180,18)]])]
    h2=lambda x:.80+.12*np.clip((50-x)/25,0,1)+.135*np.exp(-((180-x)/60)**2)
    S+=[a.skirt(bl,h2,top=1.115,over=[],name='skirt over',span=(22.,180.),on=[],flare=.20,lift=.008,decos=[a.pleats(18,1.1,.70,(30,32,90)),a.frieze(ch,.826,.806,r=.23)])]
    a.asis([1],out=.005,parts=S,gap=.004)
    def close():   # as above, for the overskirt behind
        for p in S:
            for l in p.L:P=l['P'];t=.022*np.clip((.99-P[:,1])/.07,0,1)*np.clip((.17-np.abs(P[:,0]))/.05,0,1)*(P[:,2]<-.06);P[:,2]+=t
    g.late.append(close)
