import struct,subprocess,capstone,os
mem=bytearray(open('main.mem','rb').read())
bid=open('in/main','rb').read()[0x40:0x60].hex().upper()
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
def asm(s):
    out=subprocess.run(['llvm-mc','-triple=aarch64','-show-encoding'],input=s,capture_output=True,text=True).stdout
    enc=out.split('encoding: [')[1].split(']')[0]
    return struct.unpack('<I',bytes(int(x,16) for x in enc.split(',')))[0]
def b(src,dst,link=False): return ((0x94 if link else 0x14)<<24)|(((dst-src)>>2)&0x3ffffff)
def bcond(src,dst,cond): return 0x54000000|((((dst-src)>>2)&0x7ffff)<<5)|cond
def cbz(src,dst,rt,x=False): return (0xB4000000 if x else 0x34000000)|((((dst-src)>>2)&0x7ffff)<<5)|rt
def adrp(src,page,rd):
    imm=((page>>12)-(src>>12))&0x1fffff
    return 0x90000000|((imm&3)<<29)|((imm>>2)<<5)|rd
HOOK=0x7b3ce0; G1,G2,G3=0x70a344,0x70e684,0x712244; START=0x7baa40
ORIG=G3+20
MARK_OFF=0x27a; MARK=0xEE        # Skill.bin 配置確率 (u8) = 0xEE marks "play this skill on the map"
code={}
def put(a,w): code[a]=w
put(G1+0,asm('ldr x8,[x0,#0xa8]')); put(G1+4,cbz(G1+4,ORIG,8,True)); put(G1+8,asm('ldr w9,[x8,#0x28]'))
put(G1+12,asm('and x9,x9,#0xfff')); put(G1+16,cbz(G1+16,ORIG,9)); put(G1+20,adrp(G1+20,0x2209000,8)); put(G1+24,b(G1+24,G2))
put(G2+0,asm('add x8,x8,#0x9f0')); put(G2+4,asm('ldr x8,[x8]')); put(G2+8,asm('ldr x8,[x8,#0x40]')); put(G2+12,asm('ldr x8,[x8,x9,lsl #3]'))
put(G2+16,cbz(G2+16,ORIG,8,True)); put(G2+20,asm('ldrb w9,[x8,#%d]'%MARK_OFF)); put(G2+24,b(G2+24,G3))
put(G3+0,asm('cmp w9,#%d'%MARK)); put(G3+4,bcond(G3+4,ORIG,1)); put(G3+8,asm('mov w1,#0')); put(G3+12,asm('mov w2,#0')); put(G3+16,b(G3+16,START))
put(G3+20,asm('mov w8,#0x59f8')); put(G3+24,b(G3+24,HOOK+4))
assert struct.unpack_from('<I',mem,HOOK)[0]==asm('mov w8,#0x59f8')
put(HOOK,b(HOOK,G1))
recs=[]
for a in sorted(code):
    old=struct.unpack_from('<I',mem,a)[0]
    if a!=HOOK: assert old==0,(hex(a),hex(old))
    struct.pack_into('<I',mem,a,code[a]); ins=next(md.disasm(bytes(mem[a:a+4]),a))
    print('%08x %08x -> %s %s'%(a,old,ins.mnemonic,ins.op_str)); recs.append((a,code[a]))
ips=bytearray(b'IPS32')
for a,w in recs: ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',w)
ips+=b'EEOF'
os.makedirs('out/charge',exist_ok=True)
open('out/charge/'+bid+'.ips','wb').write(ips); print(bid, len(recs))
