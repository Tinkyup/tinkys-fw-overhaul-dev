"""CD_114: his own tunic with its gold borders as the game made it; only the pouches keep clear of the raised thighs"""
from atelier import *
def build(g):
    a=A(g)
    for i,m in((10,(-.010,0,.016)),(16,(-.022,.02,0)),(11,(-.012,0,-.014))):a.rigid([i],move=m)
