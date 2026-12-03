import capstone,sys
mem=open('main.mem','rb').read()
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def dis(a,b):
    for ins in md.disasm(mem[a:b],a):
        print('%08x  %-8s %s'%(ins.address,ins.mnemonic,ins.op_str))
if __name__=='__main__':
    dis(int(sys.argv[1],16),int(sys.argv[2],16))
