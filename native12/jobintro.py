"""Random title demo battles (JobIntro), native 1.2 code.

The title demo (ProcJobIntroScene) takes the next JobIntro group in order and
plays its rows in table order, skipping rows whose 条件 bits the save's
progress mask does not satisfy (0x14ca7d0). Nothing is random.

GROUP (0xa24558, `str x8,[x20,#0xc0]` right after the group is chosen) now
calls Shuffle. Shuffle stores the group as before, shuffles the group's rows
1..n-1 in memory with the game's own xorshift under its own lock (the same
draw as RandomGetInt 0xb4cf10) mixed with an LCG seeded from nn::os::GetSystemTick
(the game's RNG starts the same at every boot, so on its own the title showed
the same order each boot), then moves the rows the save may show to the
front, keeping their shuffled order. Row 0 holds the map settings and stays
first. The scene is the only reader of these rows (loader 0x6b4240, group
choice 0xa2442c, group advance 0xa27450), so reordering them is safe.

END (0xa25314, in the test that ends a group's sequence) caps the sequence at
CAP rows, the size of a vanilla group, so a group with a large pool still
plays about as many showings as before.

The rows themselves (unit, class, weapon, outfit flags, 条件) come from the
JobIntro table that jobintro_table.py builds.

GROUND (0xa257b8 for the player, 0xa25c34 for the training enemy: `ldr x10,[x10,#0xbf0]`, the load of the
ground-grid singleton's slot just before the demo reads the stand cell's height) calls Ground. The demo reads
the height once from the singleton's corner grid ([S+0xf018], cell cx+32*cz, record of 5 floats: +0 player,
+8 enemy). The game fills that grid only where the map's collision pieces register cells (0x7daa20), so a
stand cell outside them still holds the grid's zeros and the unit stands at y=0 until the per-frame ground
follow lifts it (test copy 2026-12-23, live memory: SC12_00 (29,9), SC12_01 (25,12), DB_07 (26,11) outside the
filled area, the units start at 0 and rise to about 2.9 m within a second; cells inside it stand right).
Ground does the load as before and, when the cell's record is all zero, the cell is on the grid (cx, cz < 32)
and no grid jobs are pending ([S+0xf0b8] < 1, the game's own test at 0x7daabc before it fills a cell at once,
0x7dab24), fills that one cell with the game's fill 0x7c88b0(S, cx, cz): the same raycasts the game makes for
its other cells (mask 0xb0000 from y=200; no hit stores -100). Every caller-saved register is kept.
"""
GROUP=0xa24558
GROUND=(0xa257b8,0xa25c34)
FILL=0x7c88b0
# PICK (0xa24428, `ldr w25,[x21,#0x950]`): the scene's group choice starts from the
# group index at INDEX (.bss, so 0 at every boot; the scene end 0xa2747c stores
# index+1) and takes the first group with a cast row the save may show. The hook
# loads a random such group instead (the same tick-mixed draw as Shuffle), never the
# group that played last when another is eligible, and stores it at INDEX, which the
# choice reads back at 0xa2453c. LAST (the padding word after INDEX: nothing in the
# code reads or writes 0x2279954; 0x2279948 is a static-init guard, 0x2279958 the
# next object) keeps the last pick + 1, 0 before the first pick of a boot.
PICK=0xa24428
INDEX=0x2279950
LAST=0x2279954
TABLE=0x21b0b88
END=0xa25314
CAP=7
# One showing per run of the demo, each on a new random group and so a new map (owner,
# 2026-12-22: "randomize all maps each scene with a class", reload inside the demo). The
# demo's map is loaded once per ProcJobIntro (row 0's 戦場, read only at the scene's
# start), so a new map needs a new run. ProcMainSeq (*0x2249640) runs the state number
# in +0x98 when the demo's ProcJobIntro ends (0x664c20): 1 is the title (0xa241e0 writes
# it at the demo's start), 0xf the demo (the title writes it at 0x9bbeb4). CapEnd writes
# 0xf at a group's normal end while fewer than RUN showings have played since the title,
# so the game's own sequence builds the next run with its own load and teardown. The
# count is kept in LAST's upper 16 bits. The scene's row index starts at 1 (row 0 is the
# map row), so SHOW=2 ends a group after one showing. While rows remain, the scene runs
# its own early-end test every frame (0xa25320; it leaves through 0xa253b0, the same
# child walk as the normal end at 0xa25358); that path never reaches CapEnd, so it goes
# to the title as before and leaves the count as it is (the next demo continues it).
SHOW=2
RUN=7
MAINSEQ=0x2249640
ELIGIBLE=0x14ca7d0
LOCK,UNLOCK=0x1a72740,0x1a72750
TICK=0x1a72770  # import stub of nn::os::GetSystemTick (49 callers in main)
EXPECT={GROUP:'str x8, [x20, #0xc0]',PICK:'ldr w25, [x21, #0x950]',PICK-0x10:'adrp x21, #0x2279000',
        PICK+4:'ldr x24, [x24, #0xb88]',0xa2453c:'ldrsw x9, [x21, #0x950]',0xa2747c:'str w8, [x9, #0x950]',END:'lsr x9, x9, #3',
        END+4:'cmp w8, w9',GROUP+4:'ldr x8, [x19, #0x9c8]',
        0xb4cf24:'adrp x20, #0x21e6000',0xb4cf28:'add x20, x20, #0x898',
        0xb4cf34:'bl #0x1a72740',0xb4cf38:'adrp x8, #0x21b0000',
        0xb4cf40:'ldr x8, [x8, #0xc40]',0xb4cf44:'ldp w9, w10, [x8, #0x10]',
        0xb4cf6c:'bl #0x1a72750',0x7f0094:'bl #0x7efba0',TICK+12:'br x17',0xa252b8:'add x1, x19, #0xb8',0xa252bc:'bl #0x14ca7d0',
        0xa25320:'adrp x8, #0x226e000',0xa25324:'ldr x8, [x8, #0x400]',0xa2532c:'ldrb w9, [x8, #0x98]',
        0xa2533c:'ldr w9, [x8, #0x9c]',0xa25344:'tst w9, #8',0xa2534c:'tst w10, w9',0xa25388:'ldrb w9, [x0, #0xcc]',
        0xa241f4:'adrp x8, #0x2249000',0xa241f8:'ldr x8, [x8, #0x640]',0xa24204:'str w9, [x8, #0x98]',
        0x664c30:'ldr w8, [x0, #0x98]',0x9bbeb4:'mov w9, #0xf',
        0xa2579c:'ldrb w9, [x19, #0x80]',0xa257a0:'ldrb w8, [x19, #0x81]',0xa257b4:'adrp x10, #0x21b0000',
        0xa257b8:'ldr x10, [x10, #0xbf0]',0xa257c0:'ldr x10, [x10]',0xa257d4:'ldr x10, [x10, x11]',0xa257e8:'ldr s3, [x10, x9]',
        0xa25c14:'ldrb w9, [x19, #0x80]',0xa25c18:'ldrb w8, [x19, #0x81]',0xa25c30:'adrp x10, #0x21b0000',
        0xa25c34:'ldr x10, [x10, #0xbf0]',0xa25c3c:'ldr x10, [x10]',0xa25c50:'ldr x10, [x10, x11]',0xa25c64:'ldr s3, [x9, #8]',
        0x7c88b4:'sub sp, sp, #0xe0',0x7c890c:'add w8, w1, w2, lsl #5',0x7daab8:'ldr w9, [x8, #0xb8]',0x7daabc:'cmp w9, #1',
        0x7dab1c:'mov w1, w20',0x7dab24:'bl #0x7c88b0'}
SAVED=[(0,1),(2,3),(4,5),(6,7),(8,9),(10,11),(12,13),(14,15),(16,17),(21,22),(23,24),(25,30)]

# Ishmal (the avatar) in the demo. The unit key build 0x7effe0 calls 0x7efba0 at
# AVATAR with the save's avatar look (+0x20 sex, +0x21 body, +0x22 head,
# +0x23 skin, +0x24 hair), which adds 男/女, 身体A-E, 頭部A-D, 肌色1-12 and 髪色1-8.
# Demo rows for Ishmal carry MARK and their own look keys. When MARK is in the key
# set, the call gets a copy of the look built from those keys instead, so the
# demo shows the row's look and the save is never written.
AVATAR=0x7f0094
AVATAR_KEYS=0x7efba0
MARK='FW_デモ主人公'
LOOK=[('身体',[f'身体{c}' for c in 'ABCDE'],0x51),('頭部',[f'頭部{c}' for c in 'ABCD'],0x52),
      ('肌色',[f'肌色{i}' for i in range(1,13)],0x53),('髪色',[f'髪色{i}' for i in range(1,9)],0x54)]

def check(text):
    import capstone
    md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
    for a,ins in EXPECT.items():
        i=next(md.disasm(text[a:a+4],a))
        assert i.mnemonic+' '+i.op_str==ins,(hex(a),i.mnemonic,i.op_str)

def code():
    swap=lambda i,j:[f'ldr x11,[x22,{i},lsl #3]',f'ldr x12,[x22,{j},lsl #3]',
                     f'str x12,[x22,{i},lsl #3]',f'str x11,[x22,{j},lsl #3]']
    save=['sub sp,sp,#0xd0']+[f'stp x{a},x{b},[sp,#{16*k}]' for k,(a,b) in enumerate(SAVED)]
    load=[f'ldp x{a},x{b},[sp,#{16*k}]' for k,(a,b) in enumerate(SAVED)]+['add sp,sp,#0xd0']
    return [('L','Shuffle'),'str x8,[x20,#0xc0]',*save,
        'ldr x21,[x8,#0x28]','ldp x22,x23,[x21]','sub x23,x23,x22','lsr x23,x23,#3',
        'cmp x23,#3','b.lo {Part}',
        f'bl @{TICK:#x}','str x0,[sp,#0xc0]',
        'adrp x0,0x21e6000','add x0,x0,#0x898',f'bl @{LOCK:#x}',
        'adrp x8,0x21b0000','ldr x25,[x8,#0xc40]','sub x24,x23,#1','ldr x13,[sp,#0xc0]',
        'movz x14,#0x7f2d','movk x14,#0x4c95,lsl #16','movk x14,#0xf42d,lsl #32','movk x14,#0x5851,lsl #48',
        'movz x15,#0x814f','movk x15,#0xf767,lsl #16','movk x15,#0x7b7e,lsl #32','movk x15,#0x1405,lsl #48',
        ('L','Draw'),
        'ldp w9,w10,[x25,#0x10]','ldp w11,w12,[x25,#0x18]','eor w9,w9,w9,lsl #11',
        'stp w10,w11,[x25,#0x10]','lsr w10,w9,#8','eor w9,w9,w12','eor w10,w10,w12,lsr #19',
        'eor w9,w10,w9','stp w12,w9,[x25,#0x18]','and w9,w9,#0x7fffffff',
        # Mix in a step of a 64-bit LCG seeded from the system tick, so each boot differs.
        'madd x13,x13,x14,x15','eor x9,x9,x13,lsr #33',
        # j = 1 + r % i, for i = n-1 down to 2.
        'udiv w10,w9,w24','msub w10,w10,w24,w9','add w10,w10,#1',
        *swap('x24','x10'),'sub x24,x24,#1','cmp x24,#2','b.hs {Draw}',
        'adrp x0,0x21e6000','add x0,x0,#0x898',f'bl @{UNLOCK:#x}',
        ('L','Part'),'mov x24,#1','mov x25,#1',
        ('L','Scan'),'cmp x24,x23','b.hs {Done}',
        'ldr x0,[x22,x24,lsl #3]','add x1,x20,#0xb8',f'bl @{ELIGIBLE:#x}',
        'and w0,w0,#1','cbz w0,{Next}',*swap('x24','x25'),'add x25,x25,#1',
        ('L','Next'),'add x24,x24,#1','b {Scan}',
        ('L','Done'),*load,'ret',
        ('L','Cap'),'lsr x9,x9,#3',f'cmp x9,#{SHOW}',f'mov x10,#{SHOW}','csel x9,x9,x10,lo',
        'cmp w8,w9','b.ge {CapEnd}',f'b @{END+4:#x}',
        # The group ends after its showing(s): the next run of the demo starts at once
        # (ProcMainSeq+0x98 = 0xf, the state the title sets to start the demo) until RUN
        # showings have played, then the title returns (the 1 that 0xa241e0 wrote stays).
        ('L','CapEnd'),'adrp x10,0x2279000','ldr w11,[x10,#0x954]','lsr w12,w11,#16','add w12,w12,#1',
        'and w11,w11,#0xffff',f'cmp w12,#{RUN}','b.hs {CapTitle}',
        'adrp x13,0x2249000','ldr x13,[x13,#0x640]','cbz x13,{CapTitle}','mov w14,#0xf','str w14,[x13,#0x98]',
        'orr w11,w11,w12,lsl #16',
        ('L','CapTitle'),'str w11,[x10,#0x954]',f'b @{END+4:#x}']

def pick():
    xs=['ldp w9,w10,[x8,#0x10]','ldp w11,w12,[x8,#0x18]','eor w9,w9,w9,lsl #11',
        'stp w10,w11,[x8,#0x10]','lsr w10,w9,#8','eor w9,w9,w12','eor w10,w10,w12,lsr #19',
        'eor w9,w10,w9','stp w12,w9,[x8,#0x18]','and w9,w9,#0x7fffffff']
    return [('L','Pick'),'stp x29,x30,[sp,#-0x60]!','mov x29,sp','stp x19,x20,[sp,#0x10]','stp x21,x22,[sp,#0x20]',
        'stp x23,x24,[sp,#0x30]','stp x27,x28,[sp,#0x40]','mov x19,x20','mov x28,x21',
        'adrp x8,0x21b0000','ldr x8,[x8,#0xb88]','ldr x8,[x8]','cbz x8,{PickOld}',
        'ldp x21,x22,[x8,#0x40]','sub x22,x22,x21','lsr x22,x22,#3','cbz x22,{PickOld}','cmp x22,#64','b.hi {PickOld}',
        'mov x23,#0','mov x24,#0',
        ('L','PickG'),'cmp x24,x22','b.hs {PickHave}','ldr x9,[x21,x24,lsl #3]','cbz x9,{PickNext}',
        'ldr x9,[x9,#0x28]','ldp x27,x20,[x9]',
        ('L','PickR'),'cmp x27,x20','b.hs {PickNext}','ldr x0,[x27]','add x1,x19,#0xb8',f'bl @{ELIGIBLE:#x}',
        'and w0,w0,#1','cbnz w0,{PickYes}','add x27,x27,#8','b {PickR}',
        ('L','PickYes'),'mov x9,#1','lsl x9,x9,x24','orr x23,x23,x9',
        ('L','PickNext'),'add x24,x24,#1','b {PickG}',
        ('L','PickHave'),'cbz x23,{PickOld}','ldr w9,[x28,#0x954]','and w9,w9,#0xffff','cbz w9,{PickAll}','sub w9,w9,#1',
        'mov x10,#1','lsl x10,x10,x9','bic x11,x23,x10','cbz x11,{PickAll}','mov x23,x11',
        ('L','PickAll'),'mov x24,#0','mov x9,x23',
        ('L','PickCount'),'cbz x9,{PickDraw}','sub x10,x9,#1','and x9,x9,x10','add x24,x24,#1','b {PickCount}',
        ('L','PickDraw'),
        f'bl @{TICK:#x}','mov x27,x0','adrp x0,0x21e6000','add x0,x0,#0x898',f'bl @{LOCK:#x}',
        'adrp x8,0x21b0000','ldr x8,[x8,#0xc40]',*xs,
        'movz x14,#0x7f2d','movk x14,#0x4c95,lsl #16','movk x14,#0xf42d,lsl #32','movk x14,#0x5851,lsl #48',
        'movz x15,#0x814f','movk x15,#0xf767,lsl #16','movk x15,#0x7b7e,lsl #32','movk x15,#0x1405,lsl #48',
        'madd x27,x27,x14,x15','eor x27,x9,x27,lsr #33',
        'adrp x0,0x21e6000','add x0,x0,#0x898',f'bl @{UNLOCK:#x}',
        'udiv w9,w27,w24','msub w9,w9,w24,w27','mov x10,#0',
        ('L','PickBit'),'lsr x11,x23,x10','and x11,x11,#1','cbz x11,{PickSkip}','cbz w9,{PickFound}','sub w9,w9,#1',
        ('L','PickSkip'),'add x10,x10,#1','b {PickBit}',
        ('L','PickFound'),'str w10,[x28,#0x950]','add w11,w10,#1','ldr w12,[x28,#0x954]','and w12,w12,#0xffff0000',
        'orr w11,w11,w12','str w11,[x28,#0x954]','mov x9,x10',
        'mov x21,x28','ldp x19,x20,[sp,#0x10]','ldp x23,x24,[sp,#0x30]','ldp x27,x28,[sp,#0x40]',
        'ldr x22,[sp,#0x28]','ldp x29,x30,[sp],#0x60','mov w25,w9','ret',
        ('L','PickOld'),'mov x21,x28','ldp x19,x20,[sp,#0x10]','ldp x23,x24,[sp,#0x30]','ldp x27,x28,[sp,#0x40]',
        'ldr x22,[sp,#0x28]','ldp x29,x30,[sp],#0x60','ldr w25,[x21,#0x950]','ret']

def avatar():
    from outfits import fnv,mov
    n=[0]
    def find(text):
        n[0]+=1;k=n[0]
        return mov(1,fnv(text))+['bl {Find}']
    code=[('L','Ism'),'stp x29,x30,[sp,#-0x80]!','mov x29,sp','stp x19,x20,[sp,#0x10]',
          'mov x19,x0',*find(MARK),'cbz w0,{IsmSave}',
          'ldr x9,[x19,#0x20]','str x9,[sp,#0x50]',*find('女'),'add w0,w0,#1','strb w0,[sp,#0x50]']
    for name,keys,off in LOOK:
        for i,t in enumerate(keys):
            code+=[*find(t),f'cbz w0,{{No{name}{i}}}',f'mov w9,#{i}',f'strb w9,[sp,#{off}]',('L',f'No{name}{i}')]
    code+=['add x0,sp,#0x30',f'bl @{AVATAR_KEYS:#x}','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x80','ret',
          ('L','IsmSave'),'mov x0,x19','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x80',f'b @{AVATAR_KEYS:#x}',
          # Find: w0=1 when hash x1 is in the unit key set (0x2259db0) or its shared keys (+0x48).
          ('L','Find'),'adrp x9,0x2259000','add x9,x9,#0xdb0',
          'ldp x10,x11,[x9,#0x30]','cmp x10,x11','b.eq {FindB}','ldr x10,[x9,#0x18]','and x11,x1,#0xfff',
          'ldr x10,[x10,x11,lsl #3]',('L','FindA'),'cbz x10,{FindB}','ldr x11,[x10]','cmp x11,x1','b.eq {Found}',
          'ldr x10,[x10,#8]','b {FindA}',
          ('L','FindB'),'ldp x10,x11,[x9,#0x78]','cmp x10,x11','b.eq {Missing}','ldr x10,[x9,#0x60]','and x11,x1,#0xfff',
          'ldr x10,[x10,x11,lsl #3]',('L','FindC'),'cbz x10,{Missing}','ldr x11,[x10]','cmp x11,x1','b.eq {Found}',
          'ldr x10,[x10,#8]','b {FindC}',('L','Found'),'mov w0,#1','ret',('L','Missing'),'mov w0,#0','ret']
    return code

def ground():
    xs=[f'x{i}' for i in range(19)]+['x30']
    qs=[f'q{i}' for i in range(32)]
    save=['sub sp,sp,#0x2a0']+[f'stp {xs[2*k]},{xs[2*k+1]},[sp,#{16*k}]' for k in range(10)]+\
         [f'stp {qs[2*k]},{qs[2*k+1]},[sp,#{0xa0+32*k}]' for k in range(16)]
    load=[f'ldp {qs[2*k]},{qs[2*k+1]},[sp,#{0xa0+32*k}]' for k in range(16)]+\
         [f'ldp {xs[2*k]},{xs[2*k+1]},[sp,#{16*k}]' for k in range(10)]+['add sp,sp,#0x2a0']
    return [('L','Ground'),'ldr x10,[x10,#0xbf0]','stp x11,x12,[sp,#-0x20]!','stp x13,x14,[sp,#0x10]',
        'ldr x11,[x10]','cbz x11,{GroundRet}','cmp w9,#32','b.hs {GroundRet}','cmp w8,#32','b.hs {GroundRet}',
        'mov w12,#0xf000','add x12,x11,x12','ldr w13,[x12,#0xb8]','cmp w13,#1','b.ge {GroundRet}',
        'ldr x12,[x12,#0x18]','cbz x12,{GroundRet}',
        'add w13,w9,w8,lsl #5','mov w14,#0x14','umaddl x12,w13,w14,x12',
        'ldp x13,x14,[x12]','orr x13,x13,x14','ldr w14,[x12,#0x10]','orr x13,x13,x14','cbnz x13,{GroundRet}',
        *save,'mov x0,x11','mov w1,w9','mov w2,w8',f'bl @{FILL:#x}',*load,
        ('L','GroundRet'),'ldp x13,x14,[sp,#0x10]','ldp x11,x12,[sp],#0x20','ret']

def build(composed,reserved,modules,extra,path):
    from growth_hooks import assemble
    gap=composed['gapasm']
    check(bytes(gap.mem))
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    labels,words=assemble(code()+avatar(),gap)
    # The group pick is assembled on its own: the three do not fit one branch window.
    taken2=taken|{a+4*k for a in words for k in range(1)}
    gap.used=lambda:taken2
    labels2,words2=assemble(pick(),gap)
    assert not set(words2)&set(words)
    labels.update(labels2);words.update(words2)
    taken3=taken2|set(words2)
    gap.used=lambda:taken3
    labels3,words3=assemble(ground(),gap)
    assert not set(words3)&set(words)
    labels.update(labels3);words.update(words3)
    main=modules[path]
    hooks={GROUP:gap.b(GROUP,labels['Shuffle'],True),END:gap.b(END,labels['Cap']),AVATAR:gap.b(AVATAR,labels['Ism'],True),PICK:gap.b(PICK,labels['Pick'],True),**{a:gap.b(a,labels['Ground'],True) for a in GROUND}}
    for a,w in {**words,**hooks}.items():
        assert a not in taken and a not in main,hex(a)
        main[a]=w
        extra.append((path,hex(a),hex(w),'random title demo'))
    return labels,words,hooks
