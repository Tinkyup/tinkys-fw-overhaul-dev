"""python3 big2.py out.png name... : redrawn icons at 6x (vdesigns.REDRAW keys)"""
import sys, numpy as np
sys.path[:0]=['/home/claude/iconjob','/home/claude/iconjob/rd']
import vdesigns, bc7view
ks=sys.argv[2:]; C=[[(40,40,48,255)]*(44*len(ks)) for _ in range(40)]
for i,k in enumerate(ks):
    im=np.clip(np.round(np.asarray(vdesigns.REDRAW[k](),float)),0,255)
    for y in range(40):
        for x in range(40): al=im[y,x,3]/255; C[y][i*44+x]=tuple(int(im[y,x,j]*al+40*(1-al)) for j in range(3))+(255,)
bc7view.png(sys.argv[1],C,6)
