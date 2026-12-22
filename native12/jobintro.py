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
"""
GROUP=0xa24558
END=0xa25314
CAP=7
ELIGIBLE=0x14ca7d0
LOCK,UNLOCK=0x1a72740,0x1a72750
TICK=0x1a72770  # import stub of nn::os::GetSystemTick (49 callers in main)
EXPECT={GROUP:'str x8, [x20, #0xc0]',END:'lsr x9, x9, #3',
        END+4:'cmp w8, w9',GROUP+4:'ldr x8, [x19, #0x9c8]',
        0xb4cf24:'adrp x20, #0x21e6000',0xb4cf28:'add x20, x20, #0x898',
        0xb4cf34:'bl #0x1a72740',0xb4cf38:'adrp x8, #0x21b0000',
        0xb4cf40:'ldr x8, [x8, #0xc40]',0xb4cf44:'ldp w9, w10, [x8, #0x10]',
        0xb4cf6c:'bl #0x1a72750',0x7f0094:'bl #0x7efba0',TICK+12:'br x17',0xa252b8:'add x1, x19, #0xb8',0xa252bc:'bl #0x14ca7d0'}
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
        ('L','Cap'),'lsr x9,x9,#3',f'cmp x9,#{CAP}',f'mov x10,#{CAP}','csel x9,x9,x10,lo',f'b @{END+4:#x}']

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

def build(composed,reserved,modules,extra,path):
    from growth_hooks import assemble
    gap=composed['gapasm']
    check(bytes(gap.mem))
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    labels,words=assemble(code()+avatar(),gap)
    main=modules[path]
    hooks={GROUP:gap.b(GROUP,labels['Shuffle'],True),END:gap.b(END,labels['Cap']),AVATAR:gap.b(AVATAR,labels['Ism'],True)}
    for a,w in {**words,**hooks}.items():
        assert a not in taken and a not in main,hex(a)
        main[a]=w
        extra.append((path,hex(a),hex(w),'random title demo'))
    return labels,words,hooks
