import struct,sys
mem=open('main.mem','rb').read()
T=int(sys.argv[1],16); out=[]
for off in range(0x100000,0x1a00000,4):
    w=struct.unpack_from('<I',mem,off)[0]
    if (w>>26) in (0x25,0x05):
        imm=w&0x3ffffff
        if imm&0x2000000: imm-=0x4000000
        if off+imm*4==T: out.append(hex(off))
print(out)
