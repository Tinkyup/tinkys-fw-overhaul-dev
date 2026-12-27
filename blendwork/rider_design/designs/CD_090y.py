"""CD_090y: teal breeches with the orange interlace of her skirt's border on the thigh, meeting her own rings, ribbons and white leggings; the skirt and its sash end over the thighs"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P'];pc=a.pc();t=[i for i in range(37,pc.max()+1) if (pc==i).any() and .44<P[pc==i][:,1].min() and P[pc==i][:,1].max()<.67 and np.ptp(P[pc==i][:,1])<.08];a.ready({D:[1,2,11]+t});a.drop([11,19,20]+t);a.coat(1,.80,slim=.45)
    te=g.fabric(1060,440,1200,640,size=100);br=g.cut(5,40,785,162);org=g.fabric(130,1450,280,1540,size=50)
    p=a.pants('tight',te,hem=.46,decos=[a.frieze(br,.805,.725,n=1,r=.090),a.ring(.60,3,org),a.ring(.592,2,org),a.stripe(90,5,org,y0=.60,y1=.47),a.seam(270,ink=(20,64,66))],most=.010,least=.002,under=[12,13,17,18,35,36])
    a.tier(2,None,.80,k=.40,on=[1],gap=.007)
