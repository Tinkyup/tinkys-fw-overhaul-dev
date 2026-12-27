"""CD_047y: black trousers with the violet border and red-rimmed drops of his skirt, in his own knee guards and greaves; the skirt ends over the thighs with its fringe"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;k=[17,18,30,31,35,36,37,38,66,67];a.ready({D:[1,5]},keep=[8, 32, 46, 49]);a.drop([5]);a.coat(1,.80,slim=.5,cut=False)
    bl=g.fabric(680,1640,860,1800,size=90);vio=g.fabric(420,1720,600,1900,size=60);tan=g.fabric(330,1000,370,1200,size=36);red=g.fabric(1880,1230,1920,1400,size=30).dyed((200,30,30));fr=g.fabric(1100,620,1500,700,size=50)
    p=a.pants('regular',bl,hem=.43,decos=[a.drops(vio,red,tan,.775,.655,n=6),a.ring(.652,5,fr),a.seam(270)],under=k)
