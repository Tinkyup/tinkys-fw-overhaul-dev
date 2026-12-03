"""Code patch 'Part 3 Trio From Clear Data'.
When the game state's Part (+0x3C) becomes 3 (chapter-change routine 0x718380, hook at 0x718690), Eshmel (serial 39),
Hong Hua (40) and Troy (41) are merged with their Part 2 clear-data record, if one of the 8 route rosters has one:
Unit::Merge 0x6E47A0(unit, record, 1) - the routine the game uses for clear data (mode 1 = class, mount, battalion,
items too; mode 0 is what the Obelisk 'inherit' uses)."""
import os,glob,sys
sys.path.insert(0,'/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME='Part 3 Trio From Clear Data'
def chk(a,t):
    i=next(md.disasm(bytes(mem[a:a+4]),a)); assert (i.mnemonic+' '+i.op_str)==t,(hex(a),i.mnemonic,i.op_str)
for f in glob.glob(R+NAME+'/exefs/*.ips'): os.remove(f)
SITE=0x718690
chk(SITE,'bl #0x897f40'); chk(SITE+4,'tbnz w24, #0, #0x7187b8'); chk(0x7183b8,'ldp w26, w8, [x0, #0x3c]'); chk(0x718414,'stp w27, w8, [x19, #0x3c]')
chk(0x9cc148,'bl #0x6e47a0'); chk(0x9cc11c,'bl #0x8fd4e0'); chk(0x6ec38c,'ldr x9, [x9, #0x350]'); chk(0x6ec390,'ldr x9, [x9, #0x38]'); chk(0x6eb56c,'subs x22, x22, #0x8b0')
G=Gaps()
items=[
 'bl @0x897f40',
 'cmp w27,#3','b.ne {out}','cmp w26,#3','b.eq {out}',
 'sub sp,sp,#0x20',
 'adrp x8,0x220a000','ldr x8,[x8,#0x350]','cbz x8,{done}','ldr x8,[x8,#0x38]','cbz x8,{done}',
 'str x8,[sp,#0x10]','mov w9,#255','str w9,[sp,#8]',
 ('L','uloop'),
 'ldr x0,[sp,#0x10]','ldr x1,[x0,#0x188]','cbz x1,{unext}',
 'ldrb w9,[x1,#0x30]','sub w9,w9,#39','cmp w9,#2','b.hi {unext}',
 'str wzr,[sp,#0x18]',
 ('L','slot'),
 'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{unext}','ldr x8,[x8,#0xb0]','cbz x8,{unext}',
 'ldr w9,[sp,#0x18]','mov w10,#0xd8','umaddl x8,w9,w10,x8','add x0,x8,#0x100',
 'ldr x1,[sp,#0x10]','ldr x1,[x1,#0x188]','bl @0x8fd4e0','cbnz x0,{found}',
 'ldr w9,[sp,#0x18]','add w9,w9,#1','str w9,[sp,#0x18]','cmp w9,#8','b.lo {slot}','b {unext}',
 ('L','found'),
 'mov x1,x0','ldr x0,[sp,#0x10]','mov w2,#1','bl @0x6e47a0',
 ('L','unext'),
 'ldr x8,[sp,#0x10]','add x8,x8,#0x8b0','str x8,[sp,#0x10]','ldr w9,[sp,#8]','subs w9,w9,#1','str w9,[sp,#8]','b.ne {uloop}',
 ('L','done'),
 'add sp,sp,#0x20',
 ('L','out'),'b @0x718694']
n0=G.i; labels,code=G.assemble(items); START=G.G[n0]
code[SITE]=b(SITE,START,False)
U=used(); assert not any((a+k) in U for a in code for k in range(4)),'overlap'
show(dict(code),SITE,90)
write_ips(NAME,code); print(len(code),'records, gaps',G.i-n0)
