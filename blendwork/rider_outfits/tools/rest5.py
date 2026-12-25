"""rest.py OUT.jpg codes: before|after touch steps standing, back and front"""
import sys;sys.path.insert(0,'/home/user/tinkys-fw-overhaul-dev/blendwork/rider_outfits')
from tview import *
def f(m):
    o=[]
    for y in(180,-140,0):
        for r in('r17','r18'):
            b=rider(m,f'/tmp/w/{r}/{m}.zst');o.append(picture(b.V,b,None,np.array([0,.8,0]),y,5,Wd=230,H=280,sc=350))
    return label(np.concatenate(o,1),m,14)
if __name__=='__main__':
    with Pool(4) as p:r=p.map(f,['CD_'+x for x in sys.argv[2:]])
    pass
    Image.fromarray(np.concatenate([np.concatenate(r[i:i+1],1) for i in range(0,len(r),1)],0)).save(sys.argv[1],quality=88)
