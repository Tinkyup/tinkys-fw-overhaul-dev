"""Original Difficulty keeps the base game's dungeon patrols, native 1.2 code (with p1rec/dungeon_patrols_data.py, owner,
2026-12-26: "make the patrolling dungeon enemies always have maxed size (5), make the pod diverse").

The data script stores a changed patrol as five new enemies and then the base game's own. The symbol keeps them as an array of
names, 0x18 bytes each, from [symbol+0x2d0] to [symbol+0x2d8]. Two routines walk it, for every symbol in the encounter:
0xdc3cd8 fills the battle's request, 0xdc27cc a list of the same persons on the encounter object (+0x98). Both now take, of
a list longer than five, the first five, or with Original Difficulty on (the pack's own switch routine) everything after them.
A list of up to five is walked as before. The lists themselves are not changed, so the switch counts from the next battle."""
from skirmish_relevel import DUNGEON,ins,target
SITES={0xdc3ce0:('Battle',21,22),0xdc27d4:('Persons',24,20)}      # the load of the end: label, first, end
SIZE,ENTRY=5,0x18
PURPOSE='dungeon patrols under Original Difficulty'
EXPECT={0xdc3cd8:'ldr x8, [x19, x23, lsl #3]',0xdc3cdc:'ldr x21, [x8, #0x2d0]',0xdc3ce0:'ldr x22, [x8, #0x2d8]',0xdc3ce4:'cmp x21, x22',
        0xdc3cec:'b #0xdc3ec4',0xdc3d00:'add x21, x21, #0x18',0xdc3d04:'cmp x21, x22',0xdc3d08:'b.eq #0xdc3ec0',0xdc3d0c:'ldrb w8, [x21]',0xdc3d10:'ldr x9, [x21, #0x10]',
        0xdc27cc:'ldr x8, [x28, x25, lsl #3]',0xdc27d0:'ldr x24, [x8, #0x2d0]',0xdc27d4:'ldr x20, [x8, #0x2d8]',0xdc27d8:'b #0xdc27e8',
        0xdc27e4:'add x24, x24, #0x18',0xdc27e8:'cmp x24, x20',0xdc27ec:'b.eq #0xdc27c0',0xdc27f0:'ldrb w8, [x24]',0xdc27f4:'ldr x9, [x24, #0x10]'}
def check(text):
    for a,t in EXPECT.items():
        got=ins(int.from_bytes(text[a:a+4],'little'),a)
        assert got==t,(hex(a),got,t)
def code(switch):
    # x9 and x30 are free at both sites, x8 stays; the switch routine keeps every register but w16.
    out=[]
    for name,first,end in SITES.values():
        out+=[('L',name),'stp x29,x30,[sp,#-0x10]!','mov x29,sp',f'ldr x{end},[x8,#0x2d8]',f'sub x9,x{end},x{first}',f'cmp x9,#{SIZE*ENTRY:#x}',
              'b.ls {%sOut}'%name,f'bl @{switch:#x}','cbz w16,{%sNew}'%name,f'add x{first},x{first},#{SIZE*ENTRY:#x}','b {%sOut}'%name,
              ('L',name+'New'),f'add x{end},x{first},#{SIZE*ENTRY:#x}',('L',name+'Out'),'ldp x29,x30,[sp],#0x10','ret']
    return out
def build(gap,switch,taken):
    from growth_hooks import assemble
    check(bytes(gap.mem))
    gap.used=lambda:taken
    labels,words=assemble(code(switch),gap)
    assert not (SITES.keys()|words.keys())&taken
    words.update({site:gap.b(site,labels[name],True) for site,(name,*_) in SITES.items()})
    return words
def add(composed,reserved,modules,extra,path):
    main=modules[path]
    call=target(main[DUNGEON],DUNGEON);switch=target(main[call],call)
    assert main[call]>>31 and ins(main[switch],switch)=='stp x29, x30, [sp, #-0xb0]!',hex(switch)
    for a,w in build(composed['gapasm'],switch,set(reserved)|{a for words in modules.values() for a in words}).items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
