"""Code patch 'Clear Data Carry-Over' (optional folder).
When the game enters Part 1 Chapter 1 of a route (chapter-change routine 0x718380, hook on its last call at 0x7187ec;
chapter really changed = x24 no longer holds the flag 1, state +0x3c Part == 1, +0x40 chapter == 1):
for every record in the rosters of the clear data (slots 1-9: Cai .. Anatolia, Part 3), take the highest-level record
of that character in slots 1-9 (9 = Part 3 roster) and
  - if the character is in the player's army (forces 0 / 4) at a lower level: Unit::Merge 0x6E47A0(unit, record, 1)
    (the game's clear-data merge: stats, level, skills, class, mount, battalion, items);
  - if the character is not on the map side at all: ClearData::Join 0x8F4970(cleardata, slot, person, force 4, 0),
    the routine the game's own scout uses for a clear-data recruit (copies the record into a free unit, sets the
    force, runs the join step 0x1231F30 that sets the joined flags).
Roster of slot n: [[0x220AB10]+0xB0] + n*0xD8 + 0x100 = vector of 0x8B0-byte unit records (begin, end);
record: person +0x188, level +0x1F2. Lookup by character 0x8FD4E0(roster, person); army lookup 0x6EC820(&person, &mask)."""
import os,glob,sys
sys.path.insert(0,'/home/claude/exefs'); os.chdir('/home/claude/exefs')
from gapasm import *
NAME='Clear Data Carry-Over'
def chk(a,t):
    i=next(md.disasm(bytes(mem[a:a+4]),a)); assert (i.mnemonic+' '+i.op_str)==t,(hex(a),i.mnemonic,i.op_str)
for f in glob.glob(R+NAME+'/exefs/*.ips'): os.remove(f)
SITE=0x7187ec
chk(SITE,'bl #0x721c00'); chk(SITE-4,'mov x0, x19'); chk(0x718694,'tbnz w24, #0, #0x7187b8'); chk(0x718724,'ldr x24, [x8]')
chk(0x718414,'stp w27, w8, [x19, #0x3c]'); chk(0x7183dc,'ldrsb w27, [x20, #0x58]'); chk(0x7183c4,'ldrsb w25, [x1, #0x59]')
chk(0x8f4970,'pacibsp '); chk(0x8f49bc,'bl #0x8fd4e0'); chk(0x8f4b48,'bl #0x6c6290'); chk(0x8f4b50,'bl #0x1231f30')
chk(0x9cc148,'bl #0x6e47a0'); chk(0x9cc0f0,'bl #0x6ec820'); chk(0xf8960c,'bl #0x6d9c40'); chk(0xf89610,'ldrb w22, [x19, #0x1f2]')
chk(0x8f98c0,'ldp x8, x20, [x0]'); chk(0x8f9688,'ldr x8, [x20, #0x188]')
G=Gaps(0x800000,0xa00000)
# frame: 0 slot, 8 rec, 0x10 end, 0x18 best rec, 0x20 best slot, 0x24 inner slot, 0x28 person, 0x30 mask, 0x38 clear data
items=[
 'bl @0x721c00',
 'tst w24,#1','b.ne {out}',
 'ldr w8,[x19,#0x3c]','cmp w8,#1','b.ne {out}','ldr w8,[x19,#0x40]','cmp w8,#1','b.ne {out}',
 'adrp x8,0x220a000','ldr x8,[x8,#0xb10]','cbz x8,{out}','ldr x8,[x8,#0xb0]','cbz x8,{out}',
 'sub sp,sp,#0x40','str x8,[sp,#0x38]','mov w9,#1','str w9,[sp]',
 ('L','slot'),
 'ldr x8,[sp,#0x38]','ldr w9,[sp]','mov w10,#0xd8','umaddl x8,w9,w10,x8','ldp x9,x10,[x8,#0x100]','stp x9,x10,[sp,#8]',
 ('L','rec'),
 'ldp x9,x10,[sp,#8]','cmp x9,x10','b.hs {nslot}',
 'ldr x1,[x9,#0x188]','cbz x1,{nrec}',
 'str x1,[sp,#0x28]','str x9,[sp,#0x18]','ldr w10,[sp]','str w10,[sp,#0x20]','mov w10,#1','str w10,[sp,#0x24]',
 ('L','best'),
 'ldr x8,[sp,#0x38]','ldr w9,[sp,#0x24]','mov w10,#0xd8','umaddl x8,w9,w10,x8','add x0,x8,#0x100','ldr x1,[sp,#0x28]','bl @0x8fd4e0',
 'cbz x0,{nbest}','ldr x9,[sp,#0x18]','ldrb w10,[x0,#0x1f2]','ldrb w11,[x9,#0x1f2]','cmp w10,w11','b.ls {nbest}',
 'str x0,[sp,#0x18]','ldr w9,[sp,#0x24]','str w9,[sp,#0x20]',
 ('L','nbest'),
 'ldr w9,[sp,#0x24]','add w9,w9,#1','str w9,[sp,#0x24]','cmp w9,#9','b.ls {best}',
 'mov w8,#0x11','str w8,[sp,#0x30]','add x0,sp,#0x28','add x1,sp,#0x30','bl @0x6ec820',
 'cbz x0,{join}',
 'ldr x1,[sp,#0x18]','ldrb w9,[x0,#0x1f2]','ldrb w10,[x1,#0x1f2]','cmp w9,w10','b.hs {nrec}',
 'mov w2,#1','bl @0x6e47a0','b {nrec}',
 ('L','join'),
 'ldr x0,[sp,#0x38]','ldr w1,[sp,#0x20]','ldr x2,[sp,#0x28]','mov w3,#4','mov w4,wzr','bl @0x8f4970',
 ('L','nrec'),
 'ldr x9,[sp,#8]','add x9,x9,#0x8b0','str x9,[sp,#8]','b {rec}',
 ('L','nslot'),
 'ldr w9,[sp]','add w9,w9,#1','str w9,[sp]','cmp w9,#9','b.ls {slot}',
 'add sp,sp,#0x40',
 ('L','out'),'b @0x7187f0']
n0=G.i; labels,code=G.assemble(items); START=G.G[n0]
code[SITE]=b(SITE,START,False)
U=used(); assert not any((a+k) in U for a in code for k in range(4)),'overlap'
show(dict(code),SITE,140)
write_ips(NAME,code); print(len(code),'records, gaps',G.i-n0)
