"""CD_107: her own red skirt made anew for the saddle (the long one gathered up let her shorts through at the hip): straight from under the sash, with its seams and the bone-coloured ornament at the hem, the braided cord round it; over her own black shorts, stockings and bone greaves; of the four chains of bone plates the upper part stays"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;K=g.e.named('Dress_Keep')[0];n=next(k for k in g.e.sh if 'PartsA__' in k and 'hadow' not in k);P=g.e.sh[n]['P0'];pc=a.pc(n);lo=[i for i in range(9,53) if (pc==i).any() and P[pc==i,1].min()<.80];a.drop(lo,n)
    a.evenleg([2])   # the game shows only the front of her left stocking in the slit; the rest of the picture is dark with the shadow of the long skirt
    red=g.fabric(150,300,700,650,size=80);orn=g.cut(26,742,104,814,key=(116,28,28),tol=40,soft=20);ink=dark(red,.45)
    a.drop([0,1,2,3,4,5,6,7],K)   # with the fringes of her sash's end
    H,f_,b_,w_=a.short(.68,.06,.12,.20);lo_=H
    def draw(c):
        for i in range(8):c.groove(c.line([(12+i*24,1.08),(13+i*24,lo_-.02)],1.5),.8,ink)
        for i in range(8):c.stamp(orn,[(i*24-7.5,lo_+.052),(i*24+7.5,lo_+.052),(i*24+7.5,lo_+.012),(i*24-7.5,lo_+.012)],relief=.5)
        c.groove(c.line([(-9,lo_+.006),(190,lo_+.006)],1.2),.5,ink)
    a.skirt(red,H,f_,b_,on=[],top=1.09,flare=w_,lift=.002,swing=.35,ppm=560,decos=[draw])
    a.drop([i for i in range(9,53) if (pc==i).any() and i not in lo and P[pc==i,1].max()<1.0],n)
    a.asis([1,5,22,23,26,27,28,29],out=.016)   # the braided cord with its bone clasps, whole
    a.asis([13,31],out=.012)   # the red sheath is stiff: its end was sewn to the skirt and torn
    a.rigid([24,25,30,*range(32,44)],size=.86,turn=-24,move=(0,0,.012),bone={'Jnt_C_Hip':.6,'Jnt_L_Leg1Twist':.4})   # the two ends of her sash whole, before the raised thigh: their fringes sank into the skirt
