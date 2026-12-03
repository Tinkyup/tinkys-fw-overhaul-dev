import numpy as np,struct,capstone,sys
mem=open('/home/claude/exefs/main.mem','rb').read()
z=np.load('/home/claude/exefs/adrp.npz'); idx=z['idx']; page=z['page']
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def refs(t):
    out=[]
    for k in np.nonzero(page==(t&~0xfff))[0]:
        a=int(idx[k])*4
        for ins in md.disasm(mem[a+4:a+20],a+4):
            if ins.mnemonic=='add' and ins.op_str.endswith(', #%#x'%(t&0xfff)): out.append(a)
            if ins.mnemonic in('ldr','ldrb','str','ldrsw') and ('#%#x]'%(t&0xfff)) in ins.op_str: out.append(a)
    return out
if __name__=='__main__':
    for s in sys.argv[1:]:
        if s.startswith('0x'): t=int(s,16)
        else: t=mem.find(s.encode()+b'\0',0x1a46000)
        print(s,hex(t),[hex(x) for x in refs(t)])
