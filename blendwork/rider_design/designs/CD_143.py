"""CD_143: his own trousers, closed at the hips with the same cloth; the loincloth whole and short before and behind, with its violet lozenges and meander; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.legs([1,8,12,13,14,15]) if 0 else None;a.drop([7,10])
    gr=g.fabric(1640,320,1760,440,size=70);bk=g.fabric(1100,120,1160,260,size=30)
    a.tube('hips',gr.dyed(k=.8),1.09,.80,out=.0085,over=False)
    t=g.cut(1026,84,1186,466,key=(188,188,188),tol=22,soft=10)
    a.tab(bk,t,0,.775,w=17.,top=1.055,lift=.018,flare=.13,on=[(D,1)],over=[18,24,29,98,99]);a.tab(bk,t,180,.90,w=19.,top=1.04,lift=.018,flare=.13,on=[(D,1)],over=[18,29,36])
    a.charm([24,98,99],group=True,bone={'Jnt_C_Hip':1.},move=(0,0,.012))   # the rosette of the belt with its clasps, whole
    a.asis([18,29,36,100,101,102,103,104,*range(110,115),*range(122,127)],out=.012)   # the three belts whole, as the game made them
