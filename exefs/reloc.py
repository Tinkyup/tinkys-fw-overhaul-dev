import struct
mem=bytearray(open('main.mem','rb').read())
mod0=struct.unpack_from('<I',mem,4)[0]; assert mem[mod0:mod0+4]==b'MOD0',mem[mod0:mod0+4]
dyn=mod0+struct.unpack_from('<i',mem,mod0+4)[0]
D={}
i=dyn
while True:
    tag,val=struct.unpack_from('<qQ',mem,i); i+=16
    if tag==0: break
    D.setdefault(tag,[]).append(val)
rela=D[7][0]; relasz=D[8][0]; print('rela',hex(rela),relasz//24,'relr' ,D.get(36),D.get(35))
n=0
for k in range(relasz//24):
    off,info,add=struct.unpack_from('<QQq',mem,rela+24*k)
    if info&0xffffffff==1027:
        struct.pack_into('<Q',mem,off,add); n+=1
print('applied relative',n)
# RELR (DT_RELR=36, DT_RELRSZ=35)
if 36 in D:
    relr=D[36][0]; sz=D[35][0]; where=0; m=0
    for k in range(sz//8):
        e=struct.unpack_from('<Q',mem,relr+8*k)[0]
        if e&1==0:
            where=e; v=struct.unpack_from('<Q',mem,where)[0]; struct.pack_into('<Q',mem,where,v); where+=8; m+=1
        else:
            b=e>>1; p=where
            while b:
                if b&1: m+=1
                b>>=1; p+=8
            where+=63*8
    print('relr entries',m)
open('main.rel','wb').write(mem)
