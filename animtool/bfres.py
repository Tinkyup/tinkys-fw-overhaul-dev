"""Minimal reader for Switch BFRES v9 skeletal animations (FSKA)."""
import struct
def u8(d,o): return d[o]
def u16(d,o): return struct.unpack_from('<H',d,o)[0]
def u32(d,o): return struct.unpack_from('<I',d,o)[0]
def u64(d,o): return struct.unpack_from('<Q',d,o)[0]
def sstr(d,o):
    n=u16(d,o); return d[o+2:o+2+n].decode('utf8','replace')
class Curve:
    SIZE=0x30
    def __init__(s,d,o):
        s.o=o; s.frames_off=u64(d,o); s.keys_off=u64(d,o+8)
        s.flags=u16(d,o+0x10); s.nkeys=u16(d,o+0x12); s.target=u32(d,o+0x14)
        s.start,s.end,s.scale,s.offset,s.delta=struct.unpack_from('<5f',d,o+0x18)
        s.ftype=s.flags&3; s.ktype=(s.flags>>2)&3; s.ctype=(s.flags>>4)&7
class BoneAnim:
    SIZE=0x38
    def __init__(s,d,o):
        s.o=o; s.name=sstr(d,u64(d,o)); s.curves_off=u64(d,o+8); s.base_off=u64(d,o+0x10)
        s.flags=u32(d,o+0x28); s.beg_rot,s.beg_trans,s.ncurves,s.beg_basetrans=d[o+0x2c:o+0x30]
        s.beg_curve=u32(d,o+0x30)
        s.curves=[Curve(d,s.curves_off+Curve.SIZE*i) for i in range(s.ncurves)]
class FSKA:
    def __init__(s,d,o):
        s.o=o; s.name=sstr(d,u64(d,o+8)); s.bind_off=u64(d,o+0x20); s.ba_off=u64(d,o+0x28)
        s.flags,s.frames,s.baked,s.nbones,s.nud=struct.unpack_from('<IIIHH',d,o+0x40)
        s.bones=[BoneAnim(d,s.ba_off+BoneAnim.SIZE*i) for i in range(s.nbones)]
def load(path):
    d=open(path,'rb').read()
    if d[:4]!=b'FRES':
        import zstandard; d=zstandard.ZstdDecompressor().decompress(d,max_output_size=100_000_000)
    return d
def fskas(d):
    arr=u64(d,0x58); out=[]; o=arr
    while d[o:o+4]==b'FSKA': out.append(FSKA(d,o)); o+=0x50
    return out

def rlt(d):
    o=u32(d,0x18); assert d[o:o+4]==b'_RLT'
    nsec=u32(d,o+8); secs=[]
    for k in range(nsec):
        so=o+0x10+0x18*k
        secs.append(dict(ptr=u64(d,so),off=u32(d,so+8),size=u32(d,so+12),idx=u32(d,so+16),cnt=u32(d,so+20)))
    eo=o+0x10+0x18*nsec; locs=[]
    for s in secs:
        for e in range(s['idx'],s['idx']+s['cnt']):
            a=eo+8*e; off=u32(d,a); sc=u16(d,a+4); oc=d[a+6]; pad=d[a+7]
            p=off
            for _ in range(sc):
                for _ in range(oc): locs.append(p); p+=8
                p+=8*pad
    return o,secs,locs

def ext_files(d):
    arr=u64(d,0xb8); out=[]; k=0
    while True:
        off,sz=struct.unpack_from('<QI',d,arr+16*k)
        if not(0<off<len(d)) or sz>1000000: break
        out.append((arr+16*k,off,sz)); k+=1
    return out
def events(d):
    import re
    res=[]
    for _,off,sz in ext_files(d):
        t=d[off:off+sz].decode('utf8','replace')
        if 'm_duration' not in t: continue
        dur=float(re.search(r'm_duration"\s*:\s*([\d.]+)',t).group(1))
        sig=[(a,float(f)) for a,f in re.findall(r'"(Signal_\w+)"\s*:\s*\{\s*"Frame"\s*:\s*([\d.]+)',t)]
        res.append((dur,sig))
    return res
