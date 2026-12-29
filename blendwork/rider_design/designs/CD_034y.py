"""CD_034y: her own outfit; the sword in its sheath hangs stiff from the hip beside the thigh (it bent over the raised leg like a folded umbrella)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];B=g.e.named('PartsB')[0];n=a.pc(B).max()+1;a.rigid(list(range(n)),B,turn=60,lean=42,move=(.012,0,0),pivot=(.15,1.0,.08))
    a.drop([3],sh=B)   # the loose end of the strap that held the sword on foot
    g.last=[*getattr(g,"last",[]),lambda:a.onleg([0],.004,skin=False,band=(.64,.70))]   # specks of skin beside the slit
