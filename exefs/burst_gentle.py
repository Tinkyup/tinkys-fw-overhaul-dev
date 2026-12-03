import struct,subprocess,capstone,os
exec(open('charge_nocam.py').read().split("HOOK=")[0])   # reuse asm helpers (asm, b, bcond, cbz, adrp, mem, bid, md)
HOOK=0x6df100; G1,G2,G3=0x712ee4,0x717cc4,0x719964; BACK=G3+16; NORMAL=G3+4
code={}
def put(a,w): code[a]=w
assert struct.unpack_from('<I',mem,HOOK)[0]==asm('mul w23,w8,w24')
put(G1+0,asm('mul w23,w8,w24')); put(G1+4,adrp(G1+4,0x2219000,9)); put(G1+8,asm('ldr w9,[x9,#0x87c]'))
put(G1+12,asm('ldr x10,[x0,#0x6d0]')); put(G1+16,asm('ldr x11,[x0,#0x6d8]')); put(G1+20,asm('sub x11,x11,x10')); put(G1+24,b(G1+24,G2))
put(G2+0,asm('ubfx x12,x9,#5,#7')); put(G2+4,asm('add x13,x12,#1')); put(G2+8,asm('cmp x13,x11,asr #2'))
put(G2+12,bcond(G2+12,NORMAL,8)); put(G2+16,asm('ldr w12,[x10,x12,lsl #2]')); put(G2+20,asm('lsr w12,w12,w9')); put(G2+24,b(G2+24,G3))
tbnz=0x37000000|(0<<19)|((((BACK-G3)>>2)&0x3fff)<<5)|12
put(G3+0,tbnz); put(G3+4,asm('mov w9,#3')); put(G3+8,asm('lsl w23,w23,#1')); put(G3+12,asm('sdiv w23,w23,w9')); put(G3+16,b(G3+16,HOOK+4))
put(HOOK,b(HOOK,G1))
recs=[]
for a in sorted(code):
    old=struct.unpack_from('<I',mem,a)[0]
    if a!=HOOK: assert old==0,hex(a)
    struct.pack_into('<I',mem,a,code[a]); ins=next(md.disasm(bytes(mem[a:a+4]),a))
    print('%08x -> %s %s'%(a,ins.mnemonic,ins.op_str)); recs.append((a,code[a]))
ips=bytearray(b'IPS32')
for a,w in recs: ips+=struct.pack('>IH',a+0x100,4)+struct.pack('<I',w)
ips+=b'EEOF'; os.makedirs('out/burst',exist_ok=True); open('out/burst/'+bid+'.ips','wb').write(ips); print(len(recs))
