"""CD_091: her tan pleated skirt short, and over it the cream overskirt, open before, with its olive zigzag and lozenges along the hem; her own boots; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;S=next(k for k in g.e.sh if '_Skirt_' in k and 'hadow' not in k);a.drop([0,1],S)
    ol=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));tan=g.fabric(720,1500,860,1800,size=90).dyed((190,170,128));cr=g.fabric(400,860,460,1040,size=90);zz=g.cut(449,1155,668,1248,only=((146,144,92),62),soft=26);H=.725
    a.drop([15,18,19,22])   # small ends of the corset's laces stood through the skirt behind
    a.shorts(ol,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
    S=[a.skirt(tan,H,top=1.0,front=.05,back=.125,flare=.18,lift=.001,on=[],over=[0,*range(15,23)],pleats=32,depth=.006,decos=[a.pleats(32,1.0,H+.01,(120,100,66))])]
    S+=[a.skirt(cr,lambda x:H+.050+.13*np.clip((60-x)/34,0,1)**1.4+.082*np.exp(-((180-x)/48)**2),top=.985,name="skirt over",span=(26.,180.),flare=.21,lift=.007,on=[],over=[0,*range(15,23)],pleats=14,depth=.007,decos=[a.pleats(14,1.0,H+.11,(170,162,120)),a.frieze(zz,H+.115,H+.068,r=.21)])]
    a.asis([0,16,17,20,21],out=.010,parts=S,gap=.004,step=.002)
    a.above([11,12],gap=.012,low=.70,top=1.2)   # the ends of the scarf lie on corset and skirts
