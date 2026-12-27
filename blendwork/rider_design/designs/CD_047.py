"""CD_047: grey trousers like his own, with the violet border, the tan tongues and the red-rimmed drops of his tunic above the knee; the tunic and its scalloped white shirt end over the thighs"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5);D=g.shape;a.ready({D:[2,3,5,9]},keep=[24]);a.drop([5]);a.coat(2,.80,slim=.5);a.tier(3,[(0,1600,1100,2047),(110,930,230,1000)],.835,k=.66,on=[2])
    gr=g.fabric(640,700,880,820,size=90);vio=g.fabric(250,1930,900,2000,size=50);tan=g.fabric(240,1500,420,1580,size=60);red=g.fabric(1740,1640,1780,1800,size=30).dyed((200,30,30))
    p=a.pants('regular',gr,hem=.31,decos=[a.drops(vio,red,tan,.70,.55,n=6),a.seam(270,ink=(90,88,104))],under=[12,13,23,25])
    a.sash([9],.76,False,gap=.012)
