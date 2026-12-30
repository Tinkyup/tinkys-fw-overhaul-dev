"""CD_047y: his own violet tunic with its tongues, drops and fringe, only shorter, the waist as on foot; blue-black trousers as he wears them"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;k=[17,18,30,31,35,36,37,38,66,67];a.ready({D:[1,5],'PartsA':range(8)},keep=[8, 32, 46, 49]);a.drop([5])
    bl=g.fabric(680,1640,860,1800,size=90);vio=g.fabric(420,1720,600,1900,size=60);tan=g.fabric(330,1000,370,1200,size=36);red=g.fabric(1880,1230,1920,1400,size=30).dyed((200,30,30));fr=g.fabric(1100,620,1500,700,size=50)
    a.pants('regular',bl,hem=.43,decos=[a.seam(90),a.seam(270)],under=k);H=.79
    a.mine(vio,([1],dict(y0=1.06,low=('half',.55,95,145))),H=.66,front=.11,back=.27)
    a.above([8],over=[32],gap=.005);a.above([46,49],over=[8,32],gap=.004)   # the leather behind came through the belt, the green cord sank into both
    a.drop([0,1,2,3,4,5,6,7],sh=g.e.named('PartsA')[0])   # his sword: at the belt it went into the saddle, beside the saddle it stood in the air, clear of him (critics, 2026-12-30); it is no weapon he fights with
