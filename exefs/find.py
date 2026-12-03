import numpy as np,sys,struct
mem=open('main.mem','rb').read()
Z=np.load('adrp.npz'); idx,page,rd=Z['idx'],Z['page'],Z['rd']
def refs(addr):
    out=[]
    pg=addr&~0xFFF; lo=addr&0xFFF
    for i in np.nonzero(page==pg)[0]:
        a=int(idx[i]); r=int(rd[i])
        for k in range(1,12):
            x=struct.unpack_from('<I',mem,(a+k)*4)[0]
            if (x & 0xFFC00000)==0x91000000 and ((x>>5)&31)==r and ((x>>10)&0xFFF)==lo:
                out.append((a*4,(a+k)*4)); break
            if (x & 0xFFC00000) in (0xF9400000,0xB9400000,0x39400000) and ((x>>5)&31)==r:   # ldr with page offset
                sc={0xF9400000:8,0xB9400000:4,0x39400000:1}[x&0xFFC00000]
                if ((x>>10)&0xFFF)*sc==lo: out.append((a*4,(a+k)*4,'ldr')); break
    return out
if __name__=='__main__':
    for s in sys.argv[1:]:
        a=mem.find(s.encode()+b'\x00')
        while a>0 and mem[a-1]!=0: a=mem.find(s.encode()+b'\x00',a+1)
        print(s,hex(a),[tuple(hex(v) if isinstance(v,int) else v for v in r) for r in refs(a)])
