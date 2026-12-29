"""CD_091: her own tan pleated skirt and the cream overskirt open before it, with its olive zigzag, only shorter, under the corset as on foot; her own boots; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;S=next(k for k in g.e.sh if '_Skirt_' in k and 'hadow' not in k)
    ol=g.fabric(700,1500,860,1800,size=90).dyed((118,122,72));tan=g.fabric(720,1500,860,1800,size=90).dyed((190,170,128));cr=g.fabric(400,860,460,1040,size=90);zz=g.cut(449,1155,668,1248,only=((146,144,92),62),soft=26);H=.725
    a.drop([15,18,19,22])   # small ends of the corset's laces stood through the skirt behind
    a.shorts(ol,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
    a.mine(tan,([0],dict(y0=.95,sew=.02)),([1],dict(y0=.96,relief=.4,out=.007,low=.30,fold=True)),sh=S,H=.65,front=.04,back=.18,flare=.20)
