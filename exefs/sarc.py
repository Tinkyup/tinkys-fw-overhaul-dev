import struct
def parse(d):
    assert d[:4]==b'SARC'; hl,bom,fs,doff=struct.unpack_from('<HHII',d,4)
    p=hl; assert d[p:p+4]==b'SFAT'; n=struct.unpack_from('<H',d,p+6)[0]; mult=struct.unpack_from('<I',d,p+8)[0]
    ents=[struct.unpack_from('<IIII',d,p+12+16*i) for i in range(n)]
    q=p+12+16*n; assert d[q:q+4]==b'SFNT'; nb=q+8
    out=[]
    for h,attr,s,e in ents:
        name=None
        if attr&0x01000000:
            o=nb+(attr&0xFFFF)*4; name=d[o:d.index(b'\0',o)].decode()
        out.append((name,h,doff+s,doff+e))
    return out,doff,mult
if __name__=='__main__':
    import sys
    d=open(sys.argv[1],'rb').read(); out,doff,mult=parse(d)
    print(len(out),'files, data at',hex(doff),'mult',mult)
    for n,h,s,e in out:
        if len(sys.argv)<3 or sys.argv[2].lower() in (n or '').lower(): print(n,hex(s),e-s,d[s:s+8])
