"""Shared level, RNG and menu code. Native targets are relocated before assembly."""
items = [
    # Read the same saved level handle used by the vanilla boon menu.
    ('L','Read'), 'adrp x8,0x2238000','ldr x8,[x8,#0x620]','cbz x8,{Missing}',
    'add x1,x8,#0xaf0','ldr x8,[x1]','cbz x8,{Missing}',
    'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{Missing}',
    'ldr x0,[x8,#0x30]','cbz x0,{Missing}','stp x1,x30,[sp,#-16]!',
    'bl @0x65cd00','ldp x1,x30,[sp],#16','cbz x0,{Default}',
    'ldr w0,[x0,#0x20]','sub w8,w0,#1','cmp w8,#2','b.ls {Done}',
    'b {Default}',('L','Missing'),'mov x1,xzr',('L','Default'),'mov w0,#2',('L','Done'),'ret',
    ('L','Step'),'stp x29,x30,[sp,#-16]!','mov x29,sp','bl {Read}','cbz x1,{End}',
    'add w8,w0,w20','cbnz w8,{High}','mov w8,#3',
    ('L','High'),'cmp w8,#3','b.ls {Set}','mov w8,#1',
    ('L','Set'),'mov x0,x1','mov w1,w8','bl @0x719980',
    'mov x0,x19','bl @0x19658c0','ldr x8,[x19,#8]','ldr x8,[x8,#0x150]',
    'cmp x8,x19','cset w1,eq','mov x0,x19','bl @0x1965380',
    'mov x0,x19','bl @0x19643a0',('L','End'),'ldp x29,x30,[sp],#16','ret',
    ('L','LR'),'stp x19,x20,[sp,#-32]!','stp x29,x30,[sp,#16]',
    'mov x19,x0','mov w20,w9','bl {Step}','mov w0,#1',
    'ldp x29,x30,[sp,#16]','ldp x19,x20,[sp],#32','ret',
    ('L','Right'),'mov w9,#1','b {LR}',('L','Left'),'movn w9,#0','b {LR}',
    ('L','Confirm'),'mov x19,x0','mov w20,#1','bl {Step}','mov w0,#13','b @0x19640bc',
    ('L','Toggle'),'ldrb w20,[x0,#0x60]','cmp w20,#70','b.eq {Cycle}','b @0x1964100',
    ('L','Cycle'),'mov x19,x0','mov w20,#1','bl {Step}','mov w0,#13','b @0x19642a4',
    ('L','Draw'),'mov w0,w22','cmp w22,#70','b.eq {Value}','b @0x1964428',
    ('L','Value'),'sub w8,w1,#1','cmp w8,#2','b.ls {Show}','mov w1,#2',
    # Num_Off hides the digit-only T_Num00. Carry the row in saved x26
    # through the cost widget, then localize its value in T_Annotation.
    ('L','Show'),'bl @0x9ec300','mov x26,x0','mov x0,x20','mov x1,x21',
    'mov w2,wzr','mov x3,xzr','mov x4,xzr','mov w5,wzr','b @0x1964860',
    ('L','Annotation'),'adrp x8,0x216a000','ldrb w9,[x20,#0x60]',
    'cmp w9,#70','b.ne {Opened}','cbz x26,{Opened}','ldr x1,[x26,#0x28]',
    'mov x9,#-1','b @0x1964b50',('L','Opened'),'b @0x1964b44',
    # Replace the boolean key hint with the mode position, including on unset saves.
    ('L','Hint'),'mov w0,w22','cmp w22,#70','b.eq {Index}','b @0x1965994',
    ('L','Index'),'bl {Read}','mov w22,w0','mov x0,x20','mov w1,#1','bl @0x15915b0',
    'mov w8,#0x2f30','movk w8,#0x33,lsl #16','add w8,w8,w22','str w8,[sp]',
    'mov x0,sp','b @0x1965a7c',
    # w23 is saved by the caller and unused until after the growth callback.
    ('L','Level'),'stp x0,x8,[sp,#-16]!','bl {Read}','mov w23,w0','ldp x0,x8,[sp],#16',
    'cmp w23,#1','b.ne {NotFixed}','b @0x6e26ec',
    ('L','NotFixed'),'cmp w23,#3','b.eq {Roll}','cbz x8,{Roll}','b @0x6e26d4',
    ('L','Roll'),'b @0x6e2710',
    ('L','Seed'),'cmp w23,#3','b.eq {Fresh}','ldr w19,[x0,#0x1c0]','b @0x8ce650',
    # Same locked shared RNG draw as 0x8b761c. Feed its result to native seed expansion.
    ('L','Fresh'),'stp x0,x1,[sp,#-16]!','adrp x0,0x21a6000','add x0,x0,#0x898',
    'bl @0x1a41ed0','adrp x8,0x216a000','ldr x8,[x8,#0xf10]',
    'ldp w9,w10,[x8]','ldp w11,w12,[x8,#8]','eor w9,w9,w9,lsl #11',
    'stp w10,w11,[x8]','lsr w10,w9,#8','eor w9,w9,w12','eor w10,w10,w12,lsr #19',
    'eor w13,w10,w9','stp w12,w13,[x8,#8]','and w19,w13,#0x7fffffff',
    'adrp x0,0x21a6000','add x0,x0,#0x898','bl @0x1a41ee0','ldp x0,x1,[sp],#16','b @0x8ce650'
]

def assemble(items, gapasm):
    from fwsw import make_gaps2
    from gapasm import md, mem
    import numpy as np
    G=make_gaps2(gapasm)(0,0)
    used=gapasm.used()
    words=np.frombuffer(mem[:0x1a40000],'<u4')
    z=np.diff(np.r_[0,(words==0).astype('i1'),0])
    for a,e in zip(np.where(z==1)[0],np.where(z==-1)[0]):
     n=int(e-a);a=int(a)*4
     if not (0x1100000<a and 4<=n<=7) or any(i in used for i in range(a,a+n*4)):continue
     prev=next(md.disasm(bytes(mem[a-4:a]),a-4),None)
     if prev and prev.mnemonic in ('ret','retab','b','br'):
      G.G.append(a);G.cap[a]=n
    # Use a dense window so all conditional branches remain in range.
    G.G.sort()
    right=0
    free=0
    for left,a in enumerate(G.G):
     while right<len(G.G) and G.G[right]-a<0xf0000:
      free+=G.cap[G.G[right]]-1
      right+=1
     if free>=len(items):
      G.G=G.G[left:right]
      break
     free-=G.cap[a]-1
    else:raise ValueError(('No contiguous branch window',len(items),len(G.G)))
    return G.assemble(items)
