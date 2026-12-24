"""Textures of a bfres as arrays (ASTC / BC through texture2ddecoder)."""
import sys;import os;sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..',p) for p in('p1rec','capework')]
import bfresw as B
import numpy as np,texture2ddecoder as T,glob
from PIL import Image
def textures(p,want=(b'_BC',b'_AL')):
    d=B.zread(p);_,o,n=B.bfres_bntx(d);o_={}
    for t in B.bntx_parse(d[o:o+n])['texs']:
        o_[t.name.decode()]=t
    return d,o_
def rgb(t):
    f=t.fmt>>8;D={0x2d:(4,4),0x2f:(5,5),0x31:(6,6),0x34:(8,8),0x20:'bc7',0x1a:'bc1',0x1c:'bc3',0x1e:'bc5',0x1d:'bc4'}.get(f)
    bw,bh=D if isinstance(D,tuple) else (4,4);bpp=8 if D in('bc1','bc4') else 16
    w,h,W,H,b=B.level_geom(t,0,bw,bh);a=B.addrs(W,H,b,bpp) if bpp==16 else B.addrs(W,H,b,8);r=np.frombuffer(t.data,'u1');bl=np.stack([r[a+c] for c in range(bpp)],-1).tobytes()
    o=T.decode_astc(bl,w,h,bw,bh) if isinstance(D,tuple) else getattr(T,'decode_'+D)(bl,w,h)
    return np.frombuffer(o,'u1').reshape(h,w,4)[:,:,[2,1,0,3]]
