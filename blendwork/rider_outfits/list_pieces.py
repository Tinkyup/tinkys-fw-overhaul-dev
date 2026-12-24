"""Pieces of an outfit below the chest, to write a recipe from: python3 list_pieces.py CD_005 [least vertices] -> shape, piece, size, box, bones."""
import sys,collections
from rideredit import *
e=Edit(sys.argv[1]);least=int(sys.argv[2]) if len(sys.argv)>2 else 60
for n,q in e.sh.items():
    pc=e.pieces(n);P=q['P0'];print(n,len(P))
    for k in np.flatnonzero(np.bincount(pc)>=least):
        v=np.flatnonzero(pc==k)
        if P[v,1].min()>1.0:continue
        w=np.bincount(q['I'][v].ravel(),q['W'][v].ravel(),minlength=len(q['bone']))/len(v);o=np.argsort(-w)[:4]
        print('  %d n=%d'%(k,len(v)),P[v].min(0).round(2).tolist(),P[v].max(0).round(2).tolist(),' '.join('%s %.2f'%(q['bone'][i].replace('Jnt_','').replace('ClothCD1__',''),w[i]) for i in o if w[i]>.03))
