import numpy as np,sys,capstone
mem=open('main.mem','rb').read()
Z=np.load('adrp.npz'); idx,page,rd=Z['idx'],Z['page'],Z['rd']
w=np.frombuffer(mem[:27546352],dtype='<u4')
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
for t in [int(x,16) for x in sys.argv[1:]]:
    for i in idx[page==(t&~0xfff)]:
        for k in range(1,6):
            x=int(w[i+k])
            if (x&0xFFC00000)==0x91000000 and ((x>>5)&31)==int(rd[idx.tolist().index(i)] if False else (int(w[i])&31)) and ((x>>10)&0xFFF)==(t&0xfff):
                print(hex(t),'ref at',hex((i+k)*4)); break
