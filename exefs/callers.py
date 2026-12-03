import numpy as np,sys
mem=open('main.mem','rb').read()
w=np.frombuffer(mem[:27546352],dtype='<u4')
pc=np.arange(len(w),dtype=np.int64)*4
m=(w&0x7C000000)==0x14000000
i=np.nonzero(m)[0]; imm=(w[i]&0x3FFFFFF).astype(np.int64); imm=np.where(imm&(1<<25),imm-(1<<26),imm); T=pc[i]+imm*4
def callers(t): return [int(pc[i[k]]) for k in np.nonzero(T==t)[0]]
if __name__=='__main__':
    sys.path.insert(0,'/home/claude/exefs')
    from ctx import fstart
    for t in sys.argv[1:]:
        c=callers(int(t,16)); print(t,[(hex(x),hex(fstart(x))) for x in c])
