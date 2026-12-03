import struct
class Bin:
    def __init__(s,data):
        s.raw=bytes(data)
        s.size,s.dsize,s.np1,s.np2=struct.unpack_from('<IIII',data,0)
        s.data=s.raw[0x20:0x20+s.dsize]
        o=0x20+s.dsize
        s.p1=list(struct.unpack_from('<%dQ'%s.np1,s.raw,o)); o+=8*s.np1
        s.p2=[struct.unpack_from('<II',s.raw,o+8*k) for k in range(s.np2)]; o+=8*s.np2
        s.strbase=o
    def at(s,v):  # pointer value -> raw offset
        return 0x20+v
    def cstr_raw(s,ro):
        e=s.raw.index(b'\0',ro); return s.raw[ro:e].decode('utf-8','replace')
    def label(s,n): return s.cstr_raw(s.strbase+n)
    def q(s,o): return struct.unpack_from('<Q',s.data,o)[0]
    def is_str(s,v): return s.at(v)>=s.strbase
