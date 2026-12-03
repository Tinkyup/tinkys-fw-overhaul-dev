import struct,json,sys
sys.path.insert(0,'/home/claude')
from isfile import IsFile
from isschema import Schema
def load(fn):
    raw=open(fn,'rb').read(); f=IsFile(raw); return f,Schema(f)
def key(f,o): return f.target(o+8)[1] if (o+8) in f.ptr else None
def cell(f,o,fld):
    fn,ft,sz,off=fld; d=f.data; a=o+off
    def tv(y):
        q=f.target(y)
        if q[0]=='s': return q[1]
        return key(f,q[1]) or hex(q[1])
    if ft.endswith('[,]'):
        cnt,es=struct.unpack_from('<HH',d,a)
        if not cnt: return []
        b=f.target(a+8)[1]; out=[]
        for k in range(cnt):
            c2,e2=struct.unpack_from('<HH',d,b+k*es); 
            if not c2: out.append([]); continue
            b2=f.target(b+k*es+8)[1]; out.append([tv(b2+j*e2) for j in range(c2)])
        return out
    if ft.endswith('[]'):
        cnt,es=struct.unpack_from('<HH',d,a)
        if not cnt: return []
        b=f.target(a+8)[1]; return [tv(b+k*es) if (b+k*es) in f.ptr else d[b+k*es:b+k*es+es].hex() for k in range(cnt)]
    if a in f.ptr: return tv(a)
    if ft in('data','string','ref'): return None
    return int.from_bytes(d[a:a+sz],'little',signed=ft.startswith('s'))
