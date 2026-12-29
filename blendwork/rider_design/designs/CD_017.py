"""CD_017: his own kilt, the blue flaps of his tunic before and behind and the three leather tabs, as on foot, laid over the seated legs; the bag and the green sheath are stiff"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;cr=g.fabric(540,410,710,500,size=80)
    a.mine(cr,([1],dict(y0=1.08,low=.69)),([10,30,31,32],dict(y0=1.08,wide=.20,low=.69,out=.008,lining=False)),([0],dict(y0=1.08,wide=.20,low=.69,out=.016)),H=.70,front=.06,back=.26)
    a.rigid([18,36],move=(0,.01,-.014))
    for n in g.e.sh:   # the green sheath is stiff: its middle bent over the raised thigh
        if 'Part' in n and 'hadow' not in n:a.rigid([0,1],n,turn=24,lean=11,move=(.014,.016,-.012))
