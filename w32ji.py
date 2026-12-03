import sys,struct; sys.path.insert(0,'/home/claude')
from isfile import IsFile
def dump(fn):
    f=IsFile(open(fn,'rb').read()); d=f.data; out=[]
    def tv(a):
        if a in f.ptr:
            k,v=f.ptr[a]
            if k=='s': return f.pstr(v)
            # data: key string at v+8?
            return tv(v+8) or '@%d'%v
        return None
    for g in range(11):
        o=352+48*g; n=struct.unpack_from('<H',d,o+18)[0]; base=f.ptr[o+32][1]
        for k in range(n):
            e=base+136*k
            arr=[]
            cnt=struct.unpack_from('<H',d,e+88)[0]
            if cnt: b=f.ptr[e+96][1]; arr=[tv(b+8*j) or tv(b+16*j) for j in range(cnt)]
            out.append(dict(g=g,k=k,at=e,chara=tv(e+32),job=tv(e+48),wep=tv(e+64),route=d[e+80],part=d[e+81],ch=d[e+82],flags=arr,cond=d[e+104:e+106].hex(),field=tv(e+112),x=d[e+128],z=d[e+129]))
    return out
