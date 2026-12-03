import struct,json,capstone,os
exec(open('charge_nocam.py').read().split("HOOK=")[0])   # asm, b, mem, md, bid
RECALC_FN=0x71ace0
HOOKS=[0x1364aa0,0x16af5e0,0x6d2ff0,0x6d8ad0,0x6d8d30,0x6d9c40,0x13658a0]
PAC=asm('pacibsp')
for h in HOOKS: assert struct.unpack_from('<I',mem,h)[0]==PAC,hex(h)
G=json.load(open('gaps_free.json'))
def ok(a,l):
    prev=struct.unpack_from('<I',mem,a-4)[0]
    ins=next(md.disasm(mem[a-4:a],a-4),None)
    return l>=7 and ins is not None and ins.mnemonic in ('ret','retab','b','br') and 0x600000<a<0x800000
G=[a for a,l in G if ok(a,l)]
code={}
def lay(seq,gaps):
    """seq: list of ints or ('bl'|'b',target); 7-word gaps, last word chains"""
    i=0; start=gaps[0]
    for gi,g in enumerate(gaps):
        for k in range(6):
            if i==len(seq): return start
            a=g+4*k; x=seq[i]
            code[a]=x if isinstance(x,int) else b(a,x[1],x[0]=='bl'); i+=1
        if i<len(seq):
            if i==len(seq)-1:   # last instruction fits in the 7th word
                a=g+24; x=seq[i]; code[a]=x if isinstance(x,int) else b(a,x[1],x[0]=='bl'); return start
            code[g+24]=b(g+24,gaps[gi+1])
    assert i==len(seq); return start
gi=0
def take(n):
    global gi; r=G[gi:gi+n]; gi+=n; return r
rec=[asm('stp x29,x30,[sp,#-0x60]!'),asm('stp x0,x1,[sp,#0x10]'),asm('stp x2,x3,[sp,#0x20]'),asm('stp x4,x5,[sp,#0x30]'),
     asm('stp x6,x7,[sp,#0x40]'),asm('str x8,[sp,#0x50]'),('bl',RECALC_FN),
     asm('ldp x0,x1,[sp,#0x10]'),asm('ldp x2,x3,[sp,#0x20]'),asm('ldp x4,x5,[sp,#0x30]'),asm('ldp x6,x7,[sp,#0x40]'),
     asm('ldr x8,[sp,#0x50]'),asm('ldp x29,x30,[sp],#0x60'),asm('ret')]
R=lay(rec,take(3))
for h in HOOKS:
    S=lay([asm('str x30,[sp,#-16]!'),('bl',R),asm('ldr x30,[sp],#16'),PAC,('b',h+4)],take(1))
    code[h]=b(h,S)
recs=[]
for a in sorted(code):
    old=struct.unpack_from('<I',mem,a)[0]
    if a not in HOOKS: assert old==0,hex(a)
    recs.append((a,code[a]))
for a,w in recs:
    ins=next(md.disasm(struct.pack('<I',w),a)); print('%08x  %s %s'%(a,ins.mnemonic,ins.op_str))
json.dump(recs,open('live_levels_recs.json','w'))
print(len(recs))
