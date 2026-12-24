"""Stat match after a rewind to turn 1, native 1.2 code (owner, 2026-12-24: "WHY is this enemy captain only have 436 total
STATS?", autosave 008).

The match of the starting enemies (p1rec/army_match_code.py, S1) runs at the start of turn 1's Player Phase. The game keeps
two things from before it: the battle's base state and the turn's first history entry (label 6 of the map sequence, S1 is in
label 7). It stores a unit again only when the unit was touched, or at the next phase start. A rewind to the phase's start
(the end of the history menu, 0x1299ac0) goes back through label 7, so S1 runs again. A rewind to a later point of turn 1's
Player Phase goes on at label 8 or 1, and every enemy nobody had touched by then came back with the stats from before the match.

RESTORED is the last call in the restore of a history entry (function 0x1256560) that follows the units, the turn (+0x1a) and
the phase (+0x18). It now calls Rewind, which matches like S1 when that is turn 1's Player Phase (same switch, same average,
guests too), then goes on to the call it replaced. The match gives the same stats when run twice, so enemies stored after S1
keep theirs up to rounding. From the enemy's first phase on, all units are stored with their matched stats."""
from skirmish_relevel import ins,target
RESTORED,REFRESH=0x1256b34,0x1258280
PURPOSE='Stat match after a rewind to turn 1'
EXPECT={0x1256a48:'strh w9, [x8, #0x1a]',0x1256a50:'strb w9, [x8, #0x18]',RESTORED:f'bl #{REFRESH:#x}',RESTORED+4:'adrp x8, #0x224d000',REFRESH:'pacibsp'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def code(gate,average,match):
    def army(head,guest,name):
        return [f'ldr x19,[x21,#{head:#x}]',('L',name),f'cbz x19,{{{name}End}}','mov x0,x19','mov w1,w20',f'mov w2,#{guest}',f'bl @{match:#x}',
                'ldr x19,[x19,#0x1b0]',f'b {{{name}}}',('L',name+'End')]
    return [('L','Rewind'),'stp x29,x30,[sp,#-0x30]!','mov x29,sp','stp x19,x20,[sp,#0x10]','str x21,[sp,#0x20]',
        'adrp x8,0x224a000','ldr x8,[x8,#0x340]','cbz x8,{Out}','ldrb w9,[x8,#0x18]','cbnz w9,{Out}','ldrh w9,[x8,#0x1a]','cmp w9,#1','b.ne {Out}',
        f'bl @{gate:#x}','cbz w0,{Out}',f'bl @{average:#x}','cbz w0,{Out}','mov w20,w0',
        'adrp x8,0x224a000','ldr x8,[x8,#0x358]','ldr x8,[x8,#0x38]','add x21,x8,#0x80,lsl #12',
        *army(0x7bf8,0,'Enemy'),*army(0x7c10,0,'Third'),*army(0x7be0,1,'Guest'),
        ('L','Out'),'ldr x21,[sp,#0x20]','ldp x19,x20,[sp,#0x10]','ldp x29,x30,[sp],#0x30',f'b @{REFRESH:#x}']
def add(composed,reserved,modules,result,extra,path,labels):
    """labels: p1rec/bak_armymatch/labels.json. After elite_encounters.py: the same placement."""
    from elite_encounters import place
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    moved={int(r[1],16):int(r[2],16) for r in result if r[0]==path and r[2] not in ('','-')}
    gate,average,match=(moved[labels[k]] for k in ('E','AV','MA'))
    assert ins(main[gate],gate)=='stp x29, x30, [sp, #-0x20]!' and ins(main[average],average)=='stp x29, x30, [sp, #-0x80]!'
    assert ins(main[match],match).startswith('b #')   # charm_match.py
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    names,words=place(code(gate,average,match),gap,taken)
    assert RESTORED not in taken and not set(words)&taken
    words[RESTORED]=gap.b(RESTORED,names['Rewind'],True)
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
