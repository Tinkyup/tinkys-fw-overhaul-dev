"""Elite Enemies upgrades for dungeon encounters and world map groups, native 1.2 code (owner, 2026-12-24: "i want those
added too").

p1rec/elite_code.py upgrades an enemy's class, weapons and skills only where a unit is made from a map row (0x6d7ca0). Two
other places make enemies:
- BATTLE 0x105a51c: the end of the builder of an encounter or command battle (x20 unit, x23 request, w25 = 1 when the unit
  was built new), just before its items are checked and the stat match runs. Enemy requests (type 1), new units only.
- DEPLOY 0x73eb44: a world map group's stored unit has been copied to the map (x23) and has its final level. The stored unit
  is not touched, so a restarted battle gives the same result.
Both call Elite(x0 unit): the switch of elite_code.py (its own E), then its rules, tables and routines, which are found in the
built code by following its two stubs:
- only the persons the encounters use, by ID: PID_DN_ (dungeons), PID_GM_ (short battles of the world map), PID_EN_ (groups).
  Scripted battles with other persons are left alone;
- class: persons without a level list and without a roster number, rank 2 / 3 / 4 from Lv 20 / 35 / 45. Nearly all of them
  have a level list, which already promotes them, so this is for a few dungeon persons;
- weapons: the ladder (silver +1 / +2 / +3 at Lv 50 / 55 / 60) on the unit's six weapon slots, not on drops. A weapon that the
  unit could no longer use is put back;
- skills: one per tier (Lv 50 / 75 / 99) by role. The role routine reads a map row, so it gets a made-up one with the unit's
  first weapon. Great Sniper Evasion (archers, Lv 99) is for named enemies (owner, 2026-12-07); nobody here is one.
Then the game's own refresh after a change of items, and current HP grows with max HP."""
from skirmish_relevel import ins,target
BATTLE,DEPLOY=0x105a51c,0x73eb44
CLASS_SITE,ITEM_SITE,INIT,ADD=0x6d7c88,0x6d7d14,0x6d3480,0x6d41c0
HASH,STAT,JOB,MOUNT,USABLE=0x7acc80,0x6dec90,0x6ca390,0x93d3d0,0x6ea760
REFRESH=(0x6c6370,0x6d4b80,0x6df660,0x6df7e0)
PURPOSE='Elite Enemies in encounters and world map groups'
EXPECT={BATTLE:'mov x0, x20',BATTLE+4:'bl #0x6c9c70',DEPLOY-8:'mov x0, x23',DEPLOY-4:'bl #0x6d8480',DEPLOY:'ldrb w8, [x23, #0x1a2]',
        DEPLOY+4:'tbz w8, #5, #0x73eb5c',CLASS_SITE:f'bl #{INIT:#x}',ITEM_SITE:f'bl #{ADD:#x}',0x6c9c84:'bl #0x6c6370',0x6c9c8c:'bl #0x6d4b80',
        0x6c9c94:'bl #0x6df660',0x6c9c9c:'bl #0x6df7e0',HASH:'cbz x0, #0x7ace24',STAT:'mov w8, w2',JOB:'pacibsp',MOUNT:'pacibsp',USABLE:'ldrh w8, [x0]'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def reach(word,start,within):
    """calls made by the injected routine at start, in address order of discovery"""
    todo=[start];seen=set();calls=[]
    while todo:
        a=todo.pop()
        while a in within and a not in seen:
            seen.add(a);t=ins(word(a),a);op=t.split()[0]
            if op=='bl':calls.append((a,target(word(a),a)))
            if op=='ret':break
            if op=='b':a=target(word(a),a);continue
            if op.startswith('b.') or op in('cbz','cbnz'):todo.append(int(t.rsplit('#',1)[1],16))
            a+=4
    return calls,seen
def routines(main):
    """the routines and tables of elite_code.py in the built code"""
    word=main.__getitem__;within=main
    cls,item=target(main[CLASS_SITE],CLASS_SITE),target(main[ITEM_SITE],ITEM_SITE)
    def run(a,n):
        out=[]
        while len(out)<n:
            t=ins(main[a],a)
            if t.startswith('b '):a=target(main[a],a);continue
            out.append(t);a+=4
        return out
    ours=lambda calls:{t for _,t in calls if t in main}
    c,cs=reach(word,cls,within);w,ws=reach(word,item,within)
    c,w=ours(c),ours(w)
    pick=lambda pool,test:next(iter(found)) if len(found:={a for a in pool if test(run(a,3))})==1 else None
    look=pick(c,lambda t:t[0]=='ldr x10, [x0]')
    post=pick(c,lambda t:t[0]=='str x30, [sp, #0x50]')
    gate=pick(c&w,lambda t:t[0]=='stp x29, x30, [sp, #-0x20]!' and t[2].startswith('adrp x8,'))
    path=pick(c-{look,post,gate},lambda t:t[0].startswith('mov x9, #'))
    p=ours(reach(word,post,within)[0])
    ladder=pick(w-p,lambda t:t[0].startswith('adrp x10,') and t[1].startswith('add x10, x10,'))
    assert None not in (look,post,gate,path,ladder) and look in w and len(c)==4 and len(w)==4,(look,post,gate,path,ladder,c,w)
    def table(seen):   # adrp x0 / add x0 before the lookup
        out=set()
        for a in seen:
            t=ins(main[a],a)
            if t.startswith('adrp x0, #'):
                n=a+4
                if ins(main[n],n).startswith('b '):n=target(main[n],n)
                out.add(int(t.split('#')[1],16)+int(ins(main[n],n).split('#')[1],16))
        assert len(out)==1,out
        return out.pop()
    return {'gate':gate,'look':look,'path':path,'ladder':ladder,'skills':post,'jobs':table(cs),'items':table(ws)}
def code(r):
    P=lambda t,reg:[f'adrp x{reg},{t&~4095:#x}',f'add x{reg},x{reg},#{t&4095:#x}']
    tag=lambda s:int.from_bytes(s.encode(),'little')
    who=[]
    for s in ('_DN_','_GM_','_EN_'):who+=[f'movz w10,#{tag(s)&0xffff:#x}',f'movk w10,#{tag(s)>>16:#x},lsl #16','cmp w9,w10','b.eq {Mine}']
    item=lambda index,reg:[*P(r['items'],reg),f'ldr x{reg},[x{reg}]',f'ldr x{reg},[x{reg},#0x40]',f'ldr x{reg},[x{reg},x{index},lsl #3]']
    maxhp=['strb wzr,[sp,#0x58]','mov x0,x24','add x1,sp,#0x58','mov w2,#1',f'bl @{STAT:#x}']
    ROW=0xb8
    return [('L','Battle'),'ldr w8,[x23,#0x40]','cmp w8,#1','b.ne {Go}','cbz w25,{Go}','mov x0,x20','bl {Elite}',('L','Go'),'mov x0,x20',f'b @{BATTLE+4:#x}',
        ('L','Deploy'),'mov x0,x23','bl {Elite}','ldrb w8,[x23,#0x1a2]',f'b @{DEPLOY+4:#x}',
        # x24 unit, w25 max HP before, w26 slots left, x27 slot. +0x10 / +0x40 / +0x50 and x20 as the skill routine wants them
        ('L','Elite'),'stp x29,x30,[sp,#-0x1a0]!','mov x29,sp','stp x19,x20,[sp,#0x60]','stp x21,x22,[sp,#0x70]','stp x23,x24,[sp,#0x80]',
        'stp x25,x26,[sp,#0x90]','stp x27,x28,[sp,#0xa0]','str x0,[sp,#0x10]','cbz x0,{Out}','mov x24,x0',
        'ldr x8,[x24,#0x188]','cbz x8,{Out}','ldr x8,[x8,#8]','cbz x8,{Out}','ldur w9,[x8,#3]',*who,'b {Out}',
        ('L','Mine'),f"bl @{r['gate']:#x}",'str w0,[sp,#0x40]','cbz w0,{Out}',*maxhp,'mov w25,w0',
        # the made-up map row: enemy force, first weapon
        f'add x9,sp,#{ROW:#x}','str x9,[sp,#0xb0]','add x20,sp,#0xb0','mov w8,#1',f'strb w8,[sp,#{ROW+0x30:#x}]',
        *[f'str xzr,[sp,#{ROW+k:#x}]' for k in (0x70,0x88,0xa0,0xb8,0xd0)],
        'add x27,x24,#0x33c','mov w26,#6','mov w22,#8',
        ('L','Find'),'ldrh w8,[x27]','cbz w8,{Later}',*item(8,9),'cbz x9,{Later}','ldrb w8,[x9,#0x49]','cmp w8,#1','b.ne {Later}','mov w10,#0','add x11,x9,#0x63',
        ('L','Kind'),'ldrb w12,[x11,x10]','cbnz w12,{Found}','add w10,w10,#1','cmp w10,#8','b.lo {Kind}',
        ('L','Later'),'add x27,x27,#8','sub w26,w26,#1','cbnz w26,{Find}','b {Weapons}',
        ('L','Found'),f'str x9,[sp,#{ROW+0x70:#x}]','mov w22,w10',
        # class
        'ldr x8,[x24,#0x188]','ldr x9,[x8,#0x130]','cbnz x9,{Weapons}','ldrb w9,[x8,#0x30]','cbnz w9,{Weapons}',
        'ldrb w8,[x24,#0x1f2]','cmp w8,#20','b.lo {Weapons}','mov w21,#2','cmp w8,#35','b.lo {Rank}','mov w21,#3','cmp w8,#45','b.lo {Rank}','mov w21,#4',
        ('L','Rank'),'ldr x19,[x24,#0x190]','cbz x19,{Weapons}','mov w23,#0',
        ('L','Step'),'ldrb w9,[x19,#0x31]','cmp w9,w21','b.hs {Set}','ldr x0,[x19,#8]','cbz x0,{Set}',f'bl @{HASH:#x}','mov w1,w22',f"bl @{r['path']:#x}",'cbz x0,{Up}',
        'mov x1,x0',*P(r['jobs'],0),f"bl @{r['look']:#x}",'cbnz x0,{Next}',('L','Up'),'ldr x0,[x19,#0x50]','cbz x0,{Set}',
        ('L','Next'),'ldrb w9,[x19,#0x31]','ldrb w10,[x0,#0x31]','cmp w10,w9','b.ls {Set}','cmp w10,#5','b.hs {Set}','ldrb w9,[x19,#0x30]','ldrb w10,[x0,#0x30]',
        'cmp w9,w10','b.eq {Same}','sub w9,w9,#1','cmp w9,#3','b.hi {Set}','sub w10,w10,#1','cmp w10,#3','b.hi {Set}',
        ('L','Same'),'add x9,x0,#0x18e','ldrsb w10,[x9,x22]','cmp w10,#0','b.lt {Set}','mov x19,x0','add w23,w23,#1','cmp w23,#5','b.lo {Step}',
        ('L','Set'),'cbz w23,{Weapons}','ldr x1,[x19,#0x70]','add x0,x24,#0x758',f'bl @{MOUNT:#x}','str x19,[x24,#0x190]','mov x0,x24',f'bl @{JOB:#x}',
        # weapons
        ('L','Weapons'),'str w22,[sp,#0x5c]','add x27,x24,#0x33c','mov w26,#6',
        ('L','Slot'),'ldrh w8,[x27]','cbz w8,{Past}','ldrb w9,[x27,#3]','and w9,w9,#2','cbnz w9,{Past}',*item(8,9),'cbz x9,{Past}','ldr x0,[x9,#8]','cbz x0,{Past}',
        f'bl @{HASH:#x}','mov x21,x0','mov x22,x0',
        ('L','Climb'),'mov x0,x21',f"bl @{r['ladder']:#x}",'cbz x0,{Top}','ldrb w9,[x24,#0x1f2]','cmp w1,w9','b.hi {Top}','mov x21,x0','b {Climb}',
        ('L','Top'),'cmp x21,x22','b.eq {Past}','mov x1,x21',*P(r['items'],0),f"bl @{r['look']:#x}",'cbz x0,{Past}','ldrh w23,[x0,#0x10]',
        'mov x0,x27','mov x1,x24',f'bl @{USABLE:#x}','and w21,w0,#1','ldrh w22,[x27]','strh w23,[x27]','cbz w21,{Past}',
        'mov x0,x27','mov x1,x24',f'bl @{USABLE:#x}','and w0,w0,#1','cbnz w0,{Past}','strh w22,[x27]',
        ('L','Past'),'add x27,x27,#8','sub w26,w26,#1','cbnz w26,{Slot}',
        # skills (keeps x24 and up), refresh, HP
        # an archer on foot counts as Lv 98 for it: the Lv 99 skill is for named enemies, and it takes a level list for a name
        'ldrb w28,[x24,#0x1f2]','cmp w28,#99','b.lo {Skills}','ldr w8,[sp,#0x5c]','cmp w8,#3','b.ne {Skills}','ldr x9,[x24,#0x190]','cbz x9,{Skills}',
        'ldrb w8,[x9,#0x31]','cbz w8,{Skills}','ldrb w8,[x9,#0x30]','cmp w8,#3','b.eq {Skills}','sub w8,w8,#1','cmp w8,#3','b.hi {Skills}','mov w8,#98','strb w8,[x24,#0x1f2]',
        ('L','Skills'),f"bl @{r['skills']:#x}",'strb w28,[x24,#0x1f2]',*[x for f in REFRESH for x in ('mov x0,x24',f'bl @{f:#x}')],
        *maxhp,'ldrsh w8,[x24,#0x1ec]','cmp w8,#0','b.le {Out}','sub w9,w0,w25','cmp w9,#0','b.le {Out}','add w8,w8,w9','strh w8,[x24,#0x1ec]',
        ('L','Out'),'ldp x27,x28,[sp,#0xa0]','ldp x25,x26,[sp,#0x90]','ldp x23,x24,[sp,#0x80]','ldp x21,x22,[sp,#0x70]','ldp x19,x20,[sp,#0x60]','ldp x29,x30,[sp],#0x1a0','ret']
def place(items,gap,taken):
    """growth_hooks.assemble only looks above 0x1100000, where too little is left. This takes the padding of 4 to 7 words between
    two functions (a return or jump before it, an entry after it) in the 0xf0000 bytes with the most room, anywhere in the code."""
    import bisect
    import numpy as np
    from fwsw import make_gaps2
    words=np.frombuffer(bytes(gap.mem)[:0x1a40000],'<u4');edge=np.flatnonzero(np.diff((words==0).astype(int),prepend=0,append=0)).reshape(-1,2)
    free={}
    for a,e in edge:
        a,e=int(a),int(e);last=int(words[a-1])
        if not 4<=e-a<=7 or e%4 or e>=len(words) or words[e]!=0xd503237f:continue
        if not (last in (0xd65f03c0,0xd65f0fff) or last&0xfc000000==0x14000000 or last&0xfffffc1f==0xd61f0000):continue
        if not any(4*k in taken for k in range(a,e)):free[4*a]=e-a
    at=sorted(free);room=[0]
    for a in at:room.append(room[-1]+free[a]-1)
    size,start=max((room[bisect.bisect_left(at,a+0xf0000)]-room[k],-k) for k,a in enumerate(at));need=sum(isinstance(x,str) for x in items)
    print('Elite encounters:',need,'words, room for',size,'from',hex(at[-start]))
    assert size>need+20
    G=make_gaps2(gap)(0,0);G.G=at[-start:];G.cap=free
    return G.assemble(items)
def add(composed,reserved,modules,extra,path):
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    labels,words=place(code(routines(main)),gap,taken)
    assert not {BATTLE,DEPLOY}&taken and not set(words)&taken
    words[BATTLE]=gap.b(BATTLE,labels['Battle']);words[DEPLOY]=gap.b(DEPLOY,labels['Deploy'])
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
