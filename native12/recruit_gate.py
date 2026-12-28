"""The recruit switches of Lind and Nomved also hold for the random free-roam placement, native 1.2 code (with p1rec/nomved_data.py,
owner, 2026-12-28: "Create recruit switch for Lind and nomved same as other ones and group then together").

The random placement asks 0xfbb3c0 for every person whether they may be placed; the call at SITE already goes to the pack's gate for the
other recruits (p1rec/roam_switch_code.py, orpheus_roam_code.py). Its first word now goes to a stub that runs before it. For a person of PEOPLE who is not on
the player's side: the recruit switch is OFF -> not placed; the festival flag, where one is named, is not set -> not placed. Everybody
else, and these two otherwise, goes on to the existing gate with every argument unchanged."""
from skirmish_relevel import ins,target
SITE=0xfbe110
HASH,ARMY,VARIABLE,GAME=0x7acc80,0x6ec940,0x65cd00,0x224ab10
FEST='進行_開始_ダグシオン大剣闘祭_開催'
PEOPLE={'PID_FW_リンド':('因果報酬_状態_11章以降',None),'PID_ノムヴェデ':('因果報酬_状態_12章以降',FEST)}
FIRST='stp x29, x30, [sp, #-0x50]!'       # of the older gate, replaced by a branch to the stub
PURPOSE='recruit switches of Lind and Nomved'
EXPECT={SITE:'bl #0xfbb3c0',SITE+4:'tbz w0, #0, #0xfbe5f4',HASH:'cbz x0, #0x7ace24',ARMY+4:'stp x29, x30, [sp, #-0x20]!',VARIABLE:'ldr x8, [x1]'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def fnv(text):
    h=0xcbf29ce484222325
    for c in text.encode():h=h*0x100000001b3&0xffffffffffffffff^c
    return h
def load(reg,v):return [f'movz x{reg},#{v&0xffff:#x}']+[f'movk x{reg},#{v>>s&0xffff:#x},lsl #{s}' for s in (16,32,48) if v>>s&0xffff]
def code(gate):
    out=[('L','Gate'),'stp x29,x30,[sp,#-0x50]!','mov x29,sp','stp x0,x1,[sp,#0x10]','stp x2,x3,[sp,#0x20]','str x4,[sp,#0x30]',
         'cbz x1,{Go}','ldr x0,[x1,#8]','cbz x0,{Go}',f'bl @{HASH:#x}']
    for n,pid in enumerate(PEOPLE):out+=load(9,fnv(pid))+['cmp x0,x9','b.eq {P%d}'%n]
    out+=['b {Go}']
    for n,(switch,flag) in enumerate(PEOPLE.values()):
        out+=[('L','P%d'%n)]+load(9,fnv(switch))+['str x9,[sp,#0x38]']+(load(9,fnv(flag)) if flag else ['mov x9,xzr'])+['str x9,[sp,#0x40]','b {Side}']
    out+=[('L','Side'),'mov w8,#0xf1','str w8,[sp,#0x48]','add x0,sp,#0x18','add x1,sp,#0x48',f'bl @{ARMY:#x}','cbnz x0,{Go}',
          'add x1,sp,#0x38','bl {Value}','cbnz w0,{No}','ldr x8,[sp,#0x40]','cbz x8,{Go}','add x1,sp,#0x40','bl {Value}','cbz w0,{No}',
          ('L','Go'),'ldp x0,x1,[sp,#0x10]','ldp x2,x3,[sp,#0x20]','ldr x4,[sp,#0x30]','ldp x29,x30,[sp],#0x50','stp x29,x30,[sp,#-0x50]!',f'b @{gate+4:#x}',
          ('L','No'),'ldp x29,x30,[sp],#0x50','mov w0,wzr','ret',
          # value of the variable whose name hash is at [x1]; 0 when it does not exist yet
          ('L','Value'),'stp x29,x30,[sp,#-0x10]!',f'adrp x8,{GAME&~0xfff:#x}',f'ldr x8,[x8,#{GAME&0xfff:#x}]','mov x0,xzr','cbz x8,{End}',
          'ldr x0,[x8,#0x30]','cbz x0,{End}',f'bl @{VARIABLE:#x}','cbz x0,{End}','ldr w0,[x0,#0x20]',('L','End'),'ldp x29,x30,[sp],#0x10','ret']
    return out
def build(gap,main,taken):
    """(new words with the changed first word of the older gate, address of that gate)"""
    from growth_hooks import assemble
    check(bytes(gap.mem));gate=target(main[SITE],SITE)
    assert main[SITE]>>31 and ins(main[gate],gate)==FIRST and ins(main[gate+4],gate+4)=='mov x29, sp',hex(gate)
    gap.used=lambda:taken
    labels,words=assemble(code(gate),gap)
    assert not set(words)&taken
    words[gate]=gap.b(gate,labels['Gate'],False)
    return words,gate
def add(composed,reserved,modules,result,extra,path):
    main=modules[path];words,gate=build(composed['gapasm'],main,set(reserved)|{a for w in modules.values() for a in w})
    i,=[i for i,r in enumerate(result) if r[0]==path and r[2]==hex(gate) and r[-1]]
    assert result[i][-1]==hex(main[gate]) and not result[i][4],result[i]
    result[i]=(*result[i][:-1],hex(words[gate]))
    for a,w in words.items():
        main[a]=w
        if a!=gate:extra.append((path,hex(a),hex(w),PURPOSE))
    print('Recruit gate: before',hex(gate),len(words),'words')
