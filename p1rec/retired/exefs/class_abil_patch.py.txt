"""Code patch 'Class Abilities Follow Class': when a unit's skills are rebuilt (0x6C6CC0), each character-attached skill
marked with 表示 bit 15 is put into / taken out of that character's exclusion set depending on whether the unit's
current class carries the skill's required marker (first 必要スキル)."""
from gapasm import *
SITE=0x6c7014
i=next(md.disasm(bytes(mem[SITE:SITE+4]),SITE)); assert (i.mnemonic,i.op_str)==('bl','#0x853ce0')
G=Gaps()
items=[
 'ldp x8,x9,[x1,#0x20]',
 ('L','loop'),
 'cmp x8,x9','b.hs {done}',
 'ldr w10,[x8],#4',
 'and x11,x10,#0xfff',
 'adrp x12,0x216a000','ldr x12,[x12,#0x8c0]','ldr x12,[x12]','ldr x12,[x12,#0x40]',
 'ldr x13,[x12,x11,lsl #3]','cbz x13,{loop}',
 'ldrh w14,[x13,#0x2f2]','lsr w14,w14,#15','cbz w14,{loop}',
 'ldr x13,[x13,#0x18]','cbz x13,{loop}',
 'ldr x14,[x13,#0x320]','ldr x15,[x13,#0x328]','cmp x14,x15','b.eq {loop}',
 'ldr x14,[x14,#0x20]','cbz x14,{loop}','ldr w14,[x14]','and w14,w14,#0xfff',
 # class set of the unit's current job (x23 = job row in the caller)
 'cbz x23,{excl}',
 'ldr x15,[x23,#0x18]','cbz x15,{excl}',
 'ldp x16,x17,[x15]',
 'lsr w15,w14,#5','sub x17,x17,x16','cmp x15,x17,asr #2','b.hs {excl}',
 'ldr w16,[x16,x15,lsl #2]','lsr w16,w16,w14','and w16,w16,#1','cbz w16,{excl}',
 # in class: clear the exclusion bit
 'ldp x16,x17,[x2]','lsr w15,w11,#5','sub x17,x17,x16','cmp x15,x17,asr #2','b.hs {loop}',
 'ldr w17,[x16,x15,lsl #2]','mov w14,#1','lsl w14,w14,w11','bic w17,w17,w14','str w17,[x16,x15,lsl #2]','b {loop}',
 ('L','excl'),
 'ldp x16,x17,[x2]','lsr w15,w11,#5','sub x17,x17,x16','cmp x15,x17,asr #2','b.hs {loop}',
 'ldr w17,[x16,x15,lsl #2]','mov w14,#1','lsl w14,w14,w11','orr w17,w17,w14','str w17,[x16,x15,lsl #2]','b {loop}',
 ('L','done'),
 'b @0x853ce0']
labels,code=G.assemble(items)
start=min(a for a in code if a==sorted(code)[0]) if False else None
first=[a for a,t in [(k,v) for k,v in code.items()]][0]
import struct
# first instruction address = address of 'ldp x8,x9,[x1,#0x20]': the first gap used
S0=G.G[0]
code[SITE]=b(SITE,S0,True)
tmp=dict(code); show(tmp,S0,90)
write_ips('Class Abilities Follow Class',code); print(len(code),'records, gaps',G.i)
