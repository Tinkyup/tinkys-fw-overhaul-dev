"""Original Difficulty keeps the base game's Part 3 skirmish groups, native 1.2 code (with p1rec/part3_mix_data.py, owner,
2026-12-23: "I would like half full map battles half dungeon encounters. Also make enemy type more varied").

The data script puts more forces in the spots' 敵勢力_3部 lists, the base game's own first, and stores how many those are in
the スポット row's padding byte +0x52. 0xaf89a0 lists a spot's forces for the draw; in Part 3 it reads the count at SITE.
SITE now calls a stub: with Original Difficulty on (the pack's own switch routine) the count is at most that byte (0 = no
limit), so only the base game's forces are drawn. Off: the whole list. Groups already on the map are not touched."""
from skirmish_relevel import DUNGEON,ins,target
SITE=0xaf89c8
COUNT=0x52
PURPOSE='Part 3 groups under Original Difficulty'
EXPECT={0xaf89a0:'pacibsp',0xaf89a4:'stp x29, x30, [sp, #-0x40]!',0xaf89bc:'mov x20, x0',0xaf89c0:'cmp w1, #3',0xaf89c4:'b.ne #0xaf8b18',
        SITE:'ldrh w21, [x20, #0xe0]',SITE+4:'cbz x21, #0xaf8c58',0xaf89e0:'ldr x8, [x20, #0xe8]',0xaf8b00:'add x22, x22, #1',0xaf8b04:'cmp x22, x21'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def code(switch):
    # x30 is free at SITE (saved by the function); the switch routine keeps every register but w16.
    return [('L','Count'),'stp x29,x30,[sp,#-0x10]!','mov x29,sp','ldrh w21,[x20,#0xe0]',f'bl @{switch:#x}','cbz w16,{Out}',
            f'ldrb w16,[x20,#{COUNT:#x}]','cbz w16,{Out}','cmp w21,w16','csel w21,w21,w16,lo',
            ('L','Out'),'ldp x29,x30,[sp],#0x10','ret']
def add(composed,reserved,modules,extra,path):
    from growth_hooks import assemble
    gap=composed['gapasm'];main=modules[path]
    check(bytes(gap.mem))
    call=target(main[DUNGEON],DUNGEON);switch=target(main[call],call)
    assert main[call]>>31 and ins(main[switch],switch)=='stp x29, x30, [sp, #-0xb0]!',hex(switch)
    taken=set(reserved)|{a for words in modules.values() for a in words}
    gap.used=lambda:taken
    labels,words=assemble(code(switch),gap)
    assert SITE not in taken and not set(words)&taken
    words[SITE]=gap.b(SITE,labels['Count'],True)
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
