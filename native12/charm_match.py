"""Charm of enemies that lead a battalion, native 1.2 code (owner, 2026-12-24: "Anyone enemy with a battalion should have a
good cha stat calculated by same same criteria").

p1rec/army_match_code.py scales an enemy's HP and Str..Res to the deployed army's average and leaves Charm (stat 8) alone. The
first word of its match MA(x0 unit, w1 army average, w2 guest) now branches here: MA runs as before, then an enemy with a battalion (unit +0x798; the game fills it only for a class with 配備 1, 0x6d3d88) gets the Charm of the
same rule: the average Charm, with gear, of the units that made the army average, x 100% for named persons (+0x22e) or 90% for
all others, plus the growth of its own level offset and the boon levels. Monster classes are only raised. The difference goes
into the unit's stat block (+0x1d4 + 2*8, the Hard bonus writes the same word), within +-255; running it again changes nothing.
Same exceptions as MA: roster persons, morphed units, no army average. Guests are not enemies and keep their Charm. The gate
(Elite Enemies, Original Difficulty) is the callers' own.

The party: army list 0 on a map (turn 1 phase start, units that arrive later); a command battle's party requests when MA was
called from there (its return address is REQUEST + 4).

PARTY (owner, 2026-12-24: "why dungeon encounters are not buffed"): both the army average of a command battle (CV) and the Charm
one look the party up with the game's 0x6ec940(person, list mask). CV passed the game's own mask at 0x21e772c, 0x10: only army
list 4, the squad that waits. A battle builds its party first (0xf59120, request type 0) and moves it to list 0 (0x6c6510), then
its enemies (0xf5b0a0, type 1), so nobody was found, the average was 0 and no enemy of a command battle was matched. The first
of CV's two words that load the mask now branches to Lists, which passes 0x11: lists 0 and 4."""
from skirmish_relevel import ins,target
MASK,LOOKUP=0xf86034,0xf86fc8      # 131072 addresses in CV: load of the mask's address, `bl 0x6ec820`
REQUEST=0xf36470      # 131072 address of the command battle's `bl MA` (army_match_code.py, S3)
PURPOSE='Charm of enemies with a battalion, party of command battles'
STAT,GROWTH,FIND=0x6dec90,0x6d77a0,0x6ec940
EXPECT={0x6defe4:'ldrsh w11, [x11, #0x1d4]',0x6d92f8:'strh w8, [x19, #0x1e4]',0x6d3d8c:'ldrb w10, [x10, #0x60]',0x6d3d90:'cmp w10, #1',
        0x6d3d94:'b.ne #0x6d3ecc',0x6ec998:'ldr w8, [x19]',0x6ec99c:'mov w11, #0x7be0',
        0xf58e94:'mov w8, #0x10',0xf5917c:'mov w8, #1',0xf5b0b4:'ldr w8, [x1, #0x40]',0x6d3e64:'ldrb w8, [x8, #0x10]',0x6d3e74:'strh w8, [x19, #0x798]',STAT:'mov w8, w2'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def code(match,levels,request,lookup):
    charm=lambda u:['mov w8,#8','strb w8,[sp,#0x50]',f'mov x0,{u}','add x1,sp,#0x50','mov w2,#1',f'bl @{STAT:#x}']
    party=['mov w1,#0x11','str w1,[sp,#%#x]','add x1,sp,#%#x']
    return [('L','Lists'),party[0],party[1]%0x60,party[2]%0x60,f'b @{lookup:#x}',   # CV leaves [sp+0x60] unused
        ('L','Match'),'stp x29,x30,[sp,#-0x80]!',f'b @{match+4:#x}',
        ('L','Charm'),f'adrp x16,{request+4&~4095:#x}',f'add x16,x16,#{request+4&4095:#x}','cmp x30,x16','cset w16,eq',
        'stp x29,x30,[sp,#-0x60]!','mov x29,sp','stp x19,x20,[sp,#0x10]','stp x21,x22,[sp,#0x20]','stp x23,x24,[sp,#0x30]','str x25,[sp,#0x40]',
        'mov x19,x0','mov w20,w16','orr w8,w2,wzr','cmp w1,#0','csinc w25,w8,wzr,ne','bl {Match}',
        'cbnz w25,{Out}','cbz x19,{Out}','ldrb w8,[x19,#0x798]','cbz w8,{Out}',
        'ldr x21,[x19,#0x188]','cbz x21,{Out}','ldrb w8,[x21,#0x31]','and w8,w8,#1','cbnz w8,{Out}','ldr x22,[x19,#0x190]','cbz x22,{Out}',
        'ldr x8,[x19,#0x198]','cbnz x8,{Out}','ldrb w8,[x19,#0x324]','cbnz w8,{Out}',
        # w23 = sum, w24 = count, x25 = unit or request
        'mov w23,#0','mov w24,#0','cbnz w20,{Requests}',
        'adrp x8,0x224a000','ldr x8,[x8,#0x358]','cbz x8,{Out}','ldr x8,[x8,#0x38]','cbz x8,{Out}','add x8,x8,#0x80,lsl #12','ldr x25,[x8,#0x7be0]',
        ('L','Unit'),'cbz x25,{Have}','ldr x8,[x25,#0x188]','cbz x8,{Have}','ldrb w8,[x8,#0x31]','and w8,w8,#1','cbz w8,{Next}',
        *charm('x25'),'add w23,w23,w0','add w24,w24,#1',('L','Next'),'ldr x25,[x25,#0x1b0]','b {Unit}',
        ('L','Requests'),'adrp x8,0x2296000','ldrb w9,[x8,#0xc28]','and w9,w9,#1','cbz w9,{Out}','add x8,x8,#0xb98','ldr x25,[x8]',
        ('L','Party'),'adrp x8,0x2296000','add x8,x8,#0xb98','ldr x8,[x8,#8]','cmp x25,x8','b.hs {Have}','ldr w8,[x25,#0x40]','cbnz w8,{Skip}',
        'ldrb w8,[x25,#0x4c]','and w8,w8,#1','cbz w8,{Skip}','ldr x8,[x25]','cbz x8,{Skip}','ldrb w9,[x8,#0x31]','and w9,w9,#1','cbz w9,{Skip}',
        'str x8,[sp,#0x58]','add x0,sp,#0x58',party[0],party[1]%0x54,party[2]%0x54,f'bl @{FIND:#x}','cbz x0,{Skip}',
        *charm('x0'),'add w23,w23,w0','add w24,w24,#1',('L','Skip'),'add x25,x25,#0x58','b {Party}',
        # w23 = wanted Charm
        ('L','Have'),'cbz w24,{Out}','udiv w23,w23,w24','ldrh w8,[x21,#0x22e]','cbnz w8,{Named}','mov w8,#90','mul w23,w23,w8','mov w8,#100','udiv w23,w23,w8',
        ('L','Named'),'mov w24,#0','ldrb w8,[x21,#0x1ba]','cbnz w8,{Boon}','ldrsb w24,[x21,#0x1bb]',
        ('L','Boon'),'ldrb w8,[x19,#0x270]','cbz w8,{Levels}',f'bl @{levels:#x}','add w24,w24,w16',
        ('L','Levels'),'cbz w24,{Shown}','mov w8,#8','strb w8,[sp,#0x50]','mov x0,x19','add x1,sp,#0x50','mov x2,x21','mov x3,x22','mov w4,#1',f'bl @{GROWTH:#x}',
        'mul w8,w0,w24','mov w9,#100','sdiv w8,w8,w9','add w23,w23,w8',
        ('L','Shown'),*charm('x19'),'sub w8,w23,w0','ldrb w9,[x22,#0x31]','cbnz w9,{Write}','cmp w8,#0','b.le {Out}',
        ('L','Write'),'ldrsh w9,[x19,#0x1e4]','add w8,w8,w9','mov w9,#0xff','cmp w8,w9','csel w8,w9,w8,gt','neg w9,w9','cmp w8,w9','csel w8,w9,w8,lt','strh w8,[x19,#0x1e4]',
        ('L','Out'),'ldr x25,[sp,#0x40]','ldp x23,x24,[sp,#0x30]','ldp x21,x22,[sp,#0x20]','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x60','ret']
def add(composed,reserved,modules,result,extra,path,labels):
    """labels: p1rec/bak_armymatch/labels.json"""
    from growth_hooks import assemble
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    rows={int(r[1],16):i for i,r in enumerate(result) if r[0]==path and r[2] not in ('','-')}
    at=lambda old:int(result[rows[old]][2],16)
    match,levels,request=at(labels['MA']),at(labels['ELV']),at(REQUEST)
    assert ins(main[match],match)=='stp x29, x30, [sp, #-0x80]!' and ins(main[levels],levels)=='stp x29, x30, [sp, #-0xc0]!'
    assert main[request]>>31 and target(main[request],request)==match
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    mask,lookup=at(MASK),at(LOOKUP)
    assert ins(main[mask],mask)=='adrp x1, #0x21b3000' and target(main[lookup],lookup)==FIND
    names,words=assemble(code(match,levels,request,lookup),gap)
    assert not set(words)&taken
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
    for old,site,name in ((labels['MA'],match,'Charm'),(MASK,mask,'Lists')):
        i=rows[old];assert result[i][-1]==hex(main[site]) and not result[i][4],result[i]
        main[site]=gap.b(site,names[name])
        result[i]=(*result[i][:-1],hex(main[site]))
