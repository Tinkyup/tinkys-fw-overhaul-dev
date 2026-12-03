import numpy as np,sys
mem=open('main.mem','rb').read()
TEXT=27546352
w=np.frombuffer(mem[:TEXT],dtype='<u4')
pc=np.arange(len(w),dtype=np.int64)*4
isadrp=(w & 0x9F000000)==0x90000000
idx=np.nonzero(isadrp)[0]
ww=w[idx].astype(np.int64)
immlo=(ww>>29)&3; immhi=(ww>>5)&0x7FFFF
imm=(immhi<<2)|immlo
imm=np.where(imm&(1<<20),imm-(1<<21),imm)
page=(pc[idx]&~0xFFF)+(imm<<12)
rd=ww&31
np.savez('adrp.npz',idx=idx,page=page,rd=rd)
print('adrp count',len(idx))
