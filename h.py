import zlib,xxhash,mmh3,crcmod.predefined
names={'PID_アウロラ':0xFAA47DF3,'PID_ソフィア':0xAAF85C8D}
crcs={n:crcmod.predefined.mkPredefinedCrcFun(n) for n in ['crc-32','crc-32c','crc-32-bzip2','crc-32-mpeg','jamcrc','posix']}
def fnv1a(b):
    h=0x811c9dc5
    for c in b: h=((h^c)*0x01000193)&0xffffffff
    return h
for n,t in names.items():
  for enc in ['utf-8','utf-16-le','shift_jis']:
    b=n.encode(enc)
    r={k:f(b) for k,f in crcs.items()}
    r['xxh32']=xxhash.xxh32(b).intdigest(); r['mmh3']=mmh3.hash(b,signed=False); r['fnv1a']=fnv1a(b)
    x=xxhash.xxh64(b).intdigest(); r['xxh64lo']=x&0xffffffff
    for k,v in r.items():
      if v==t or v^0xffffffff==t: print('HIT',n,enc,k)
print('done')
