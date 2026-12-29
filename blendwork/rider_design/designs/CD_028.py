"""CD_028: the tail of the black coat whole and short: it goes from black into grey and ends in the red claws, clear of saddle and mount; belts, chain, dagger and the striped trousers his own"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();g.e.cover(D,np.flatnonzero((pc==0)&(P[:,1]<1.06)))
    bk=g.fabric(520,300,700,460,size=60);gr=g.fabric(560,800,620,900,size=30).dyed((150,150,152));red=g.fabric(290,950,420,1040,size=50).dyed((226,44,84));H=.765
    claw=lambda x:H+.12*np.exp(-((180-x)/48.)**2)+.055*np.abs(((x-90)/15.)%2-1)+.10*np.clip((112-x)/20,0,1)
    def claws(c):
        for x in(90,114,138,162,186):
            b=float(claw(np.array(x)));m=c.poly([(x-12,b-.09),(x-11,b+.012),(x,b+.095),(x+11,b+.012),(x+12,b-.09)]);c.put(m,red,up=.6);c.ink(m,1.3,(60,8,24))
    a.skirt(bk,claw,top=1.11,on=[(D,5)],span=(88.,180.),flare=.16,lift=.006,level=False,swing=.5,name='tail',decos=[a.grad(gr,H+.20,H+.09),claws])
    a.rigid([4],turn=20,lean=20,move=(.015,0,0),pivot=(.18,1.10,.03))   # the dagger is stiff
    for i in(10,11):a.rigid([i],lean=14,move=((-.008,.008)[i==11],0,0))   # the pointed plates of the hip stand off, clear of the striped trousers
    a.charm([28],bone={'Jnt_C_Hip':1.})
    a.above([22,27,67,68,69,71],over=[10,11,17,28],gap=.005)   # the pointed plates of the hip keep their shape, the belt lies on them
    q=g.e.sh[D];o=a.pc();P0=q['P0'];ch=[i for i in range(24,56) if (o==i).sum()>30 and P0[o==i,2].max()<-.02 and .80<P0[o==i,1].mean()<1.04 and np.ptp(P0[o==i],0).max()<.09];[print('CH',i,(o==i).sum(),P0[o==i].min(0).round(3),P0[o==i].max(0).round(3)) for i in range(24,60) if (o==i).any()];top=max(P0[o==i,1].mean() for i in ch)   # the chain behind hangs in a flatter bow above the saddle, every link whole
    for i in ch:v=np.flatnonzero(o==i);q['P'][v,1]+=(top-P0[v,1].mean())*.55;q['P'][v,2]-=.004;q['done'][v]=True
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([2,3],.004,skin=False,band=(.36,.46))]   # specks of skin under the tops of the greaves
