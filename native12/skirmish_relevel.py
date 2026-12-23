"""Old skirmish groups fight at the army's current level, native 1.2 code (owner, 2026-12-23: "Fix both" on the enemy
level audit, "old skirmish groups move up to your current average when the battle starts").

A skirmish group's units are built once, when the group appears (0x136e080: level = stored average + 1), and kept with
the group. The deployment copies each unit to the map (0x6c56e0) and adds the Hard bonus (0x6d8480), so a group made
long ago still fought at its old level (Lv 107 groups at average 130 in all three saves of the audit).

DEPLOY (0x73eb40 the encounter's own units, 0x744d18 the Animal / Mummy units of the same battle: `bl 0x6d8480` on the
fresh map copy) now call Relevel first. It takes the level a new group would get, the larger of the stored average
([state+0x44]) and the average computed at that moment (0x12382c0, nothing stored) + 1, at most 255. When the copy is
below it: the level is set, the growths of the missing levels are added with the game's own routine 0x6d8f60 (the one
the Hard bonus uses), and current HP gains what maximum HP gained. Then the replaced call runs, so the Hard bonus and
the turn 1 stat match work as before. Only the map copy changes, so a battle started again levels from the group's own
units and nothing adds up. It never lowers a level. Roster persons (person +0x31 bit 0) are left alone.

ENTRY: after Part 1 the game fights most groups as a dungeon-style encounter instead (0x88ae00: not in Part 1, the force
has no 強制BMAP and two flags are clear). 0x88b160 fills that encounter's request: one enemy per メンバー_ショートバトル row at
the level of the group's leader unit (0x88b4a4), or the group's own units at their own levels (0x88b5a8). Both level reads
now give the same current level; the encounter builds its units fresh from it, so no growths need adding.

PLATE (0x1036544, already a branch to preview_level_code.py's PC stub) shows the troop's own level field (+0x50) on the
world map. The stub's first word, the load of that field, now branches to Plate, which shows the level the group will fight at: the larger of that field and stored average + 1, at most
255; the rest of the PC stub then adds the Hard bonus as before.

Original Difficulty on (the pack's own switch routine, the one dungeon_scale_code.py calls at 0xe07bb0): both leave the
game's path alone."""
DEPLOY=(0x73eb40,0x744d18)
ENTRY=(0x88b4a4,0x88b5a8)
PLATE=0x1036544
DUNGEON=0xe07bb0
BONUS=0x6d8480
AVERAGE=0x12382c0
STAT=0x6dec90
GROW=0x6d8f60
PURPOSE='old skirmish groups relevelled'
EXPECT={0x73eb24:'mov x0, x23',0x73eb28:'bl #0x6c56e0',0x73eb38:'strb w8, [x23, #0x270]',0x73eb3c:'mov x0, x23',0x73eb40:'bl #0x6d8480',
        0x744cfc:'mov x0, x21',0x744d00:'bl #0x6c56e0',0x744d10:'strb w8, [x21, #0x270]',0x744d14:'mov x0, x21',0x744d18:'bl #0x6d8480',
        0x71b050:'adrp x19, #0x224a000',0x71b054:'ldr x8, [x19, #0xb10]',0x71b05c:'ldr x0, [x8, #0x18]',0x71b064:'bl #0x12382c0',
        0x71b078:'str w0, [x8, #0x44]',0x136e0e0:'ldr w8, [x8, #0x44]',0x136e0e4:'add w20, w8, #1',0x136e144:'str w20, [x19, #0x50]',
        0x6d84ec:'mov w2, #1',0x6d84f0:'strb wzr, [x29, #0x1c]',0x6d84f8:'bl #0x6dec90',0x6d856c:'mov x0, x19',0x6d8570:'bl #0x6d8f60',
        0x6d8f60:'cbz w1, #0x6d930c',0x6d8fdc:'strh w8, [x19, #0x1d4]',0x6c57a0:'strb w8, [x19, #0x1f2]',0x6c57b4:'strh w8, [x19, #0x1ec]',
        0x88b49c:'ldr x0, [x21, x24, lsl #3]',0x88b4a0:'bl #0x136f240',0x88b4a4:'ldrb w8, [x0, #0x1f2]',0x88b4a8:'strb w19, [sp, #0x4c]',
        0x88b4b0:'str w8, [sp, #0x48]',0x88b5a4:'str x8, [sp, #0x10]',0x88b5a8:'ldrb w8, [x22, #0x1f2]',0x88b5ac:'strb w19, [sp, #0x4c]',0x88b5b4:'str w8, [sp, #0x48]',
        PLATE:'ldr w21, [x8, #0x50]',PLATE+4:'bl #0x15ac400'}

def ins(w,a):
    import capstone
    i=next(capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM).disasm(int(w).to_bytes(4,'little'),a))
    return (i.mnemonic+' '+i.op_str).strip()
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)

def code(switch,stub):
    return [# w0 = the level the unit in x0 fights at (its own, or the current one when that is higher).
        ('L','Level'),'stp x29,x30,[sp,#-0x20]!','mov x29,sp','stp x19,x20,[sp,#0x10]','ldrb w19,[x0,#0x1f2]',
        f'bl @{switch:#x}','cbnz w16,{Own}',
        'ldr x8,[x0,#0x188]','cbz x8,{Own}','ldrb w8,[x8,#0x31]','and w8,w8,#1','cbnz w8,{Own}',
        'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{Own}','ldr w20,[x8,#0x44]','ldr x0,[x8,#0x18]','cbz x0,{Stored}',
        f'bl @{AVERAGE:#x}','cmp w0,w20','csel w20,w0,w20,gt',
        ('L','Stored'),'add w20,w20,#1','mov w9,#0xff','cmp w20,w9','csel w20,w20,w9,lt',
        'cmp w20,w19','csel w19,w20,w19,gt',
        ('L','Own'),'mov w0,w19','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x20','ret',
        # Encounter entries: w8 = level. Nothing else in a caller-saved register is live at either site.
        ('L','EntryUnit'),'mov x0,x22',('L','Entry'),'stp x29,x30,[sp,#-0x10]!','mov x29,sp','bl {Level}','mov w8,w0',
        'ldp x29,x30,[sp],#0x10','ret',
        ('L','Relevel'),'stp x29,x30,[sp,#-0x40]!','mov x29,sp','stp x19,x20,[sp,#0x10]','str x21,[sp,#0x20]','mov x19,x0',
        'bl {Level}','mov w20,w0','ldrb w8,[x19,#0x1f2]','subs w21,w20,w8','b.le {Out}',
        'strb wzr,[sp,#0x28]','mov x0,x19','add x1,sp,#0x28','mov w2,#1',f'bl @{STAT:#x}','str w0,[sp,#0x2c]',
        'strb w20,[x19,#0x1f2]','mov x0,x19','mov w1,w21',f'bl @{GROW:#x}',
        'strb wzr,[sp,#0x28]','mov x0,x19','add x1,sp,#0x28','mov w2,#1',f'bl @{STAT:#x}',
        'ldr w8,[sp,#0x2c]','subs w8,w0,w8','b.le {Out}','ldrsh w9,[x19,#0x1ec]','cmp w9,#1','b.lt {Out}',
        'add w9,w9,w8','cmp w9,w0','csel w9,w9,w0,lt','strh w9,[x19,#0x1ec]',
        ('L','Out'),'mov x0,x19','ldr x21,[sp,#0x20]','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x40',f'b @{BONUS:#x}',
        # x8 = troop. x0 / x1 are the next call's arguments; the switch routine keeps every register but w16.
        ('L','Plate'),'ldr w21,[x8,#0x50]',f'bl @{switch:#x}','cbnz w16,{PlateOut}',
        'adrp x16,0x224a000','ldr x16,[x16,#0xb10]','cbz x16,{PlateOut}','ldr w16,[x16,#0x44]','add w16,w16,#1',
        'cmp w16,#0xff','b.ls {PlateMax}','mov w16,#0xff',
        ('L','PlateMax'),'cmp w21,w16','csel w21,w21,w16,hi',('L','PlateOut'),f'b @{stub+4:#x}']

def target(w,p):
    assert w&0x7c000000==0x14000000,hex(w)
    return p+4*(((w&0x3ffffff)^0x2000000)-0x2000000)
def build(gap,main,taken):
    """(new words, {address: replaced word}) on top of the Mods module's words."""
    from growth_hooks import assemble
    check(bytes(gap.mem))
    stub=target(main[PLATE],PLATE)
    assert ins(main[stub],stub)=='ldr w21, [x8, #0x50]',hex(stub)
    call=target(main[DUNGEON],DUNGEON)
    switch=target(main[call],call)
    assert main[call]>>31 and ins(main[switch],switch)=='stp x29, x30, [sp, #-0xb0]!',hex(switch)
    gap.used=lambda:taken
    labels,words=assemble(code(switch,stub),gap)
    assert not set(words)&taken
    for a,name in [(a,'Relevel') for a in DEPLOY]+list(zip(ENTRY,('Entry','EntryUnit'))):
        assert a not in taken,hex(a)
        words[a]=gap.b(a,labels[name],True)
    return words,{stub:gap.b(stub,labels['Plate'])}

def add(composed,reserved,modules,result,extra,path):
    main=modules[path]
    taken=set(reserved)|{a for words in modules.values() for a in words}
    words,replaced=build(composed['gapasm'],main,taken)
    for a,w in words.items():
        assert a not in main
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
    for a,w in replaced.items():
        i,=[i for i,r in enumerate(result) if r[0]==path and r[2]==hex(a)]
        assert result[i][-1]==hex(main[a]) and not result[i][4],result[i]
        main[a]=w
        result[i]=(*result[i][:-1],hex(w))
