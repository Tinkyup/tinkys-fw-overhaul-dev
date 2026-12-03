"""Stats page (Common_UnitInfoFull_Page00): 4th class-ability row L_Job03.
The page keeps 3 row objects at +0x520..0x530 with the equipped rows right behind, so the 4th row object is hung off the
3rd one: row 3 is allocated 8 bytes larger (0x50) and the 4th row's pointer lives at row3+0x48."""
import gapasm
from gapasm import *
_asm=gapasm.asm
gapasm.asm=lambda t: 0xf8290108 if t=='ldadd x9,x8,[x8]' else _asm(t)
def chk(a,t):
    i=next(md.disasm(bytes(mem[a:a+4]),a)); assert (i.mnemonic+' '+i.op_str)==t,(hex(a),i.mnemonic,i.op_str)
G=Gaps(); code={}
def put(items):
    n0=G.i; labels,c=G.assemble(items); code.update(c); return G.G[n0]
# 1) init 0x163C2E0: row 3 gets 8 extra bytes; once it is stored, build the row for pane L_Job03 the same way the game
#    builds L_Job02 (same calls, same scratch slots), and keep it at row3+0x48
chk(0x163c9d4,'mov w1, #0x48'); code[0x163c9d4]=_asm('mov w1,#0x50')
chk(0x163ca48,'adrp x8, #0x1ae7000'); chk(0x163ca24,'ldr x0, [x25, #0x530]'); chk(0x163c9ac,'mov w1, #2')
s=put([
 'ldr x0,[x25,#0x530]','str xzr,[x0,#0x48]',
 'adrp x0,0x1b24000','add x0,x0,#0xac9','mov w1,#3','bl @0x7abde0',
 'stur x0,[x29,#-0x38]','bl @0x1a41fd0',
 'sub x8,x29,#0x10','sub x1,x29,#0x38','stur x0,[x29,#-0x30]','mov x0,x21','bl @0x163ea40',
 'ldr x0,[x24]','mov w1,#0x48','mov w2,#0x10','mov w3,wzr','bl @0x652310',
 'ldp x8,x23,[x29,#-0x10]','mov x22,x0','stp x8,x23,[x29,#-0x38]',
 'cbz x23,{nolock}',
 'add x8,x23,#0x10','mov w9,#1','sub x1,x29,#0x38','mov x0,x22','ldadd x9,x8,[x8]','bl @0x1638be0','mov x0,x23','bl @0x1a41fb0','b {st}',
 ('L','nolock'),'sub x1,x29,#0x38','mov x0,x22','bl @0x1638be0',
 ('L','st'),'ldr x0,[x25,#0x530]','str x22,[x0,#0x48]',
 'ldur x0,[x29,#-8]','cbz x0,{fin}','bl @0x1a41fb0',
 ('L','fin'),'adrp x8,0x1ae7000','b @0x163ca4c'])
code[0x163ca48]=b(0x163ca48,s,False); S_INIT=s
# 2) class-skill callback 0x1644590: 4th (and later) class skill -> the extra row instead of the first equipped row
chk(0x16445bc,'ldr x20, [x11, #0x520]'); chk(0x16445b4,'add w10, w10, #1')
s=put(['cmp w10,#3','b.gt {far}','ldr x20,[x11,#0x520]','ret',
 ('L','far'),'ldr x16,[x9,#0x530]','ldr x20,[x16,#0x48]','cbnz x20,{ok}','mov x20,x16',('L','ok'),'ret'])
code[0x16445bc]=b(0x16445bc,s,True); S_CB=s
# 3) page update 0x163EC40: the "blank the unused class rows" loop runs to index 3 and takes the extra row for it
chk(0x16400b4,'cmp w8, #2'); chk(0x16400f0,'cmp w9, #2'); chk(0x16400f8,'ldr x22, [x19, w8, sxtw #3]'); chk(0x16400bc,'add x19, x27, #0x520')
code[0x16400b4]=_asm('cmp w8,#3'); code[0x16400f0]=_asm('cmp w9,#3')
s=put(['cmp w8,#3','b.ge {far}','ldr x22,[x19,w8,sxtw #3]','ret',
 ('L','far'),'ldr x16,[x19,#0x10]','ldr x22,[x16,#0x48]','cbnz x22,{ok}','mov x22,x16',('L','ok'),'ret'])
code[0x16400f8]=b(0x16400f8,s,True); S_EMPTY=s
# 4) destructor 0x163B7A0: delete the extra row before row 3 goes
chk(0x163bd14,'ldr x0, [x19, #0x530]')
s=put(['ldr x0,[x19,#0x530]','cbz x0,{out}','ldr x16,[x0,#0x48]','cbz x16,{out}','str xzr,[x0,#0x48]',
 'stp x30,x0,[sp,#-0x10]!','mov x0,x16','ldr x8,[x0]','ldr x8,[x8,#8]','blr x8','ldp x30,x0,[sp],#0x10',
 ('L','out'),'ret'])
code[0x163bd14]=b(0x163bd14,s,True); S_DTOR=s
# 5) Abilities menu (SkillUnitMenu 0x15EC920): the section table's cap for class skills (kind 11) 3 -> 4, and the
#    blank-row filler keeps padding the class section to 3 only, so units with <= 3 class skills look as before
chk(0x15efddc,'mov w9, #3'); chk(0x15efe18,'str w9, [x0, #0x58]'); code[0x15efddc]=_asm('mov w9,#4')
chk(0x15ecbf0,'str w24, [sp, #0x1c]'); chk(0x15ecbf4,'subs w26, w24, w23'); chk(0x15ecbec,'ldur w23, [x29, #-8]')
s=put(['cmp w22,#0xb','b.ne {n}','mov w24,#3','cmp w23,#3','b.le {n}','mov w24,w23',('L','n'),'str w24,[sp,#0x1c]','b @0x15ecbf4'])
code[0x15ecbf0]=b(0x15ecbf0,s,False); S_MENU=s
# 6) help-cursor navigation (0x16474A0): the right column is an explicit list of pane paths
#    (L_Page00/L_Person00, L_Job00..02, L_Equip01..05, L_Ride00); add L_Page00/L_Job03 after L_Job02.
#    The list buffer is allocated for exactly 10 entries of 0x60 bytes -> room for 11.
chk(0x1647e54,'mov w1, #0x3c0'); chk(0x1647e6c,'add x8, x0, #0x3c0'); chk(0x1647ec8,'adrp x1, #0x1acf000'); chk(0x1647ec4,'bl #0x1639d60')
code[0x1647e54]=_asm('mov w1,#0x420'); code[0x1647e6c]=_asm('add x8,x0,#0x420')
gs=G.G[G.i]; G.i+=1; name=b'L_Page00/L_Job03\0'.ljust(20,b'\0')
for k in range(5):
    assert struct.unpack_from('<I',mem,gs+4*k)[0]==0; code[gs+4*k]=struct.unpack_from('<I',name,4*k)[0]
s=put(['adrp x1,%#x'%(gs&~0xfff),'add x1,x1,#%#x'%(gs&0xfff),'add x0,sp,#0x30','mov w2,#0x10','bl @0x1639d60','adrp x1,0x1acf000','b @0x1647ecc'])
code[0x1647ec8]=b(0x1647ec8,s,False); S_NAV=s
if __name__=='__main__':
    for n,s in (('nav',S_NAV),): print(n); show(dict(code),s,70)
    U=used(); assert not any((a+k) in U for a in code for k in range(4))
    write_ips('Mods',code); print(len(code),'records, gaps',G.i)
