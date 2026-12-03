import sys,struct,zlib,xxhash,mmh3,crcmod.predefined,hashlib
d=open('in/Auto','rb').read(); p=open('payload.bin','rb').read()
targets={0x1cf71017:'inner',0xf34934d7:'outer'}
def fnv1a(b):
    h=0x811c9dc5
    for c in b: h=((h^c)*0x01000193)&0xffffffff
    return h
def fnv1(b):
    h=0x811c9dc5
    for c in b: h=((h*0x01000193)&0xffffffff)^c
    return h
crcs={n:crcmod.predefined.mkPredefinedCrcFun(n) for n in ['crc-32','crc-32c','crc-32-bzip2','crc-32-mpeg','posix','jamcrc','xfer','crc-32d','crc-32q']}
def algos(b):
    r={}
    for n,f in crcs.items(): r[n]=f(b)
    r['adler']=zlib.adler32(b)
    for s in (0,):
        r['xxh32']=xxhash.xxh32(b,s).intdigest()
        x=xxhash.xxh64(b,s).intdigest(); r['xxh64lo']=x&0xffffffff; r['xxh64hi']=x>>32
        x=xxhash.xxh3_64(b).intdigest(); r['xxh3lo']=x&0xffffffff; r['xxh3hi']=x>>32
    r['mmh3']=mmh3.hash(b,0,signed=False)
    r['sum32']=sum(b)&0xffffffff
    if len(b)%4==0: r['sumw']=sum(struct.unpack('<%dI'%(len(b)//4),b))&0xffffffff
    r['md5lo']=struct.unpack('<I',hashlib.md5(b).digest()[:4])[0]
    r['sha1lo']=struct.unpack('<I',hashlib.sha1(b).digest()[:4])[0]
    return r
ranges={'comp':d[0x124:],'payload':p,'0x100-':d[0x100:],'0x104-':d[0x104:],'0x110-':d[0x110:],'0x114-':d[0x114:],'0x10c zeroed':d[0x104:0x10c]+b'\0'*4+d[0x110:],
 'whole ck0':d[:8]+b'\0'*4+d[12:], '0x0c-':d[0x0c:],'0x10-':d[0x10:]}
for rn,b in ranges.items():
    for an,v in algos(b).items():
        for t,tn in targets.items():
            if v==t or v^0xffffffff==t: print('HIT',tn,rn,an)
print('done')
