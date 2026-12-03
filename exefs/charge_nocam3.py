import struct,os
src=open('/home/claude/exefs/charge_nocam.py').read()
g={}; exec(src.split("HOOK=0x7b3ce0")[0],g)
asm,b,bcond,cbz,adrp,mem,md,bid=[g[k] for k in ('asm','b','bcond','cbz','adrp','mem','md','bid')]
code={}
def put(a,w): code[a]=w
START=0x7baa40
# hook 1 (unchanged): normal fights, 0x7b3ce0
HOOK=0x7b3ce0; G1,G2,G3=0x70a344,0x70e684,0x712244; ORIG=G3+20
put(G1+0,asm('ldr x8,[x0,#0xa8]')); put(G1+4,cbz(G1+4,ORIG,8,True)); put(G1+8,asm('ldr w9,[x8,#0x28]'))
put(G1+12,asm('and x9,x9,#0xfff')); put(G1+16,cbz(G1+16,ORIG,9)); put(G1+20,adrp(G1+20,0x2209000,8)); put(G1+24,b(G1+24,G2))
put(G2+0,asm('add x8,x8,#0x9f0')); put(G2+4,asm('ldr x8,[x8]')); put(G2+8,asm('ldr x8,[x8,#0x40]')); put(G2+12,asm('ldr x8,[x8,x9,lsl #3]'))
put(G2+16,cbz(G2+16,ORIG,8,True)); put(G2+20,asm('ldrb w9,[x8,#0x27a]')); put(G2+24,b(G2+24,G3))
put(G3+0,asm('cmp w9,#0xee')); put(G3+4,bcond(G3+4,ORIG,1)); put(G3+8,asm('mov w1,#0')); put(G3+12,asm('mov w2,#0')); put(G3+16,b(G3+16,START))
put(G3+20,asm('mov w8,#0x59f8')); put(G3+24,b(G3+24,HOOK+4)); put(HOOK,b(HOOK,G1))
# hook 2: skill-command path, 0x7b4244 (forced scene). Map-only if the used skill's byte +0x27A == 0xEE
# or the action's item (Item.bin 味, +0x5F) == 0xEE.
H=0x7b4244; H1,H2,H3,H4,H5=0x706944,0x707604,0x70a5e4,0x710b24,0x711fa4
MAP=H5+4; OR=H5+16; ITEM=H3+8
assert struct.unpack_from('<I',mem,H)[0]==asm('mov w1,#1')
put(H1+0,asm('ldr x8,[x0,#0xa8]')); put(H1+4,cbz(H1+4,OR,8,True)); put(H1+8,asm('ldr w9,[x8,#0x28]'))
put(H1+12,asm('and x9,x9,#0xfff')); put(H1+16,cbz(H1+16,ITEM,9)); put(H1+20,adrp(H1+20,0x2209000,10)); put(H1+24,b(H1+24,H2))
put(H2+0,asm('add x10,x10,#0x9f0')); put(H2+4,asm('ldr x10,[x10]')); put(H2+8,asm('ldr x10,[x10,#0x40]')); put(H2+12,asm('ldr x10,[x10,x9,lsl #3]'))
put(H2+16,cbz(H2+16,ITEM,10,True)); put(H2+20,asm('ldrb w9,[x10,#0x27a]')); put(H2+24,b(H2+24,H3))
put(H3+0,asm('cmp w9,#0xee')); put(H3+4,bcond(H3+4,MAP,0))          # b.eq MAP
put(H3+8,asm('ldrh w9,[x8,#0x20]')); put(H3+12,cbz(H3+12,OR,9)); put(H3+16,adrp(H3+16,0x2209000,10))
put(H3+20,asm('add x10,x10,#0x9f8')); put(H3+24,b(H3+24,H4))
put(H4+0,asm('ldr x10,[x10]')); put(H4+4,asm('ldr x10,[x10,#0x40]')); put(H4+8,asm('ldr x10,[x10,x9,lsl #3]'))
put(H4+12,cbz(H4+12,OR,10,True)); put(H4+16,asm('ldrb w9,[x10,#0x5f]')); put(H4+20,asm('cmp w9,#0xee')); put(H4+24,b(H4+24,H5))
put(H5+0,bcond(H5+0,OR,1))                                          # b.ne OR
put(MAP,asm('mov w1,#0')); put(MAP+4,asm('mov w2,#0')); put(MAP+8,b(MAP+8,START))
put(OR,asm('mov w1,#1')); put(OR+4,asm('mov w2,#1')); put(OR+8,b(OR+8,START))
put(H,b(H,H1))
for a in sorted(code):
    if a not in (HOOK,H): assert struct.unpack_from('<I',mem,a)[0]==0,hex(a)
    struct.pack_into('<I',mem,a,code[a])
for a in sorted(code):
    if 0x706944<=a<0x712000 or a==H:
        i=next(md.disasm(bytes(mem[a:a+4]),a)); print('%08x %s %s'%(a,i.mnemonic,i.op_str))
ips=bytearray(b'IPS32')
for a in sorted(code): ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',code[a])
ips+=b'EEOF'
os.makedirs('/home/claude/exefs/out/charge3',exist_ok=True)
open('/home/claude/exefs/out/charge3/'+bid+'.ips','wb').write(ips); print(len(code))
