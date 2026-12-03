import capstone,struct,sys
mem=open('main.mem','rb').read()
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
T=int(sys.argv[1],16); lo=int(sys.argv[2],16) if len(sys.argv)>2 else T-0x20000; hi=lo+0x40000
for ins in md.disasm(mem[lo:hi],lo):
    if ins.op_str.endswith('#0x%x'%T) and ins.mnemonic[0] in 'bct': print(hex(ins.address),ins.mnemonic,ins.op_str)
