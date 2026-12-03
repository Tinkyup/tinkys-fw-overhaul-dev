import sys,struct,collections; sys.path.insert(0,'/home/claude')
from isbin import Bin
b=Bin(open(sys.argv[1],'rb').read()); P=set(b.p1)
MAG=bytes.fromhex('0112252001000000')
def s(v): return b.cstr_raw(b.at(v))
types={}
o=b.data.find(MAG)
while o>=0:
    if o%8==0:
        name=s(b.q(o+8)); rs,nf=struct.unpack_from('<II',b.data,o+16); fp=b.q(o+24)
        flds=[]
        for k in range(nf):
            fo=fp+32*k
            fn=s(b.q(fo)); ft=s(b.q(fo+8)); mn,mx=struct.unpack_from('<ff',b.data,fo+16); sz,off=struct.unpack_from('<II',b.data,fo+24)
            flds.append((fn,ft,sz,off,fo+16 in P))
        types[o]=(name,rs,nf,fp,flds)
    o=b.data.find(MAG,o+1)
print('type headers',len(types))
tc=collections.Counter()
for o,(name,rs,nf,fp,flds) in types.items():
    for f in flds: tc[f[1]]+=1
    print(hex(o),name,'rowsize',hex(rs),'fields',nf,'fp',hex(fp),[ (f[0],f[1],f[2],hex(f[3])) for f in flds if f[1] in ('data','ref','data[]') or f[4]][:8])
print(tc)
# instances: struct with ptr to a type header at +0x20
inst=[]
for t in b.p1:
    v=b.q(t)
    if v in types and (t-0x20)%8==0:
        io=t-0x20
        if io>=0 and io+0x30<=b.dsize and b.q(io)==0:
            nm=s(b.q(io+8)) if (io+8) in P else None; cnt=struct.unpack_from('<I',b.data,io+16)[0]; rows=b.q(io+0x28)
            inst.append((io,nm,cnt,types[v][0],rows))
for i in inst: print('instance',hex(i[0]),i[1],'count',i[2],'type',i[3],'rows',hex(i[4]))
