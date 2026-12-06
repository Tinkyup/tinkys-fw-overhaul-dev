import zstandard,struct
class Font:
    def __init__(s,path):
        d=zstandard.ZstdDecompressor().decompress(open(path,'rb').read(),max_output_size=1<<31); s.d=d
        hl=struct.unpack_from('<H',d,6)[0]; p=hl; secs=[]
        while p+8<=len(d):
            m=d[p:p+4]; sz=struct.unpack_from('<I',d,p+4)[0]
            if sz==0 or m not in (b'FINF',b'TGLP',b'CWDH',b'CMAP',b'KRNG'): break
            secs.append((m,p,sz)); p+=sz
        f=[p for m,p,sz in secs if m==b'FINF'][0]
        s.height,s.width,s.ascent=d[f+9],d[f+10],d[f+11]
        s.alt=struct.unpack_from('<H',d,f+0xe)[0]; s.dflt=d[f+0x10:f+0x13]
        s.widths={}
        for m,p,sz in secs:
            if m==b'CWDH':
                a,b=struct.unpack_from('<HH',d,p+8)
                for i in range(a,b+1): s.widths[i]=struct.unpack_from('<bBB',d,p+0x10+3*(i-a))
        s.cmap={}
        for m,p,sz in secs:
            if m!=b'CMAP': continue
            cb,ce,meth=struct.unpack_from('<IIH',d,p+8); q=p+0x18
            if meth==0:
                off=struct.unpack_from('<H',d,q)[0]
                for c in range(cb,ce+1): s.cmap[c]=off+c-cb
            elif meth==1:
                for c in range(cb,ce+1):
                    v=struct.unpack_from('<H',d,q+2*(c-cb))[0]
                    if v!=0xffff: s.cmap[c]=v
            else:
                n=struct.unpack_from('<I',d,q)[0]
                for k in range(n):
                    c,v=struct.unpack_from('<II',d,q+4+8*k)
                    s.cmap[c]=v
    def cw(s,ch):
        i=s.cmap.get(ord(ch))
        if i is None: return None
        return s.widths.get(i,s.dflt)[2]
    def measure(s,t,fb=None):
        w=0; miss=[]
        for ch in t:
            x=s.cw(ch)
            if x is None and fb: x=fb.cw(ch)
            if x is None: miss.append(ch); x=s.dflt[2]
            w+=x
        return w,miss
