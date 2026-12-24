"""Level-up quotes above level 99, native 1.2 code (owner, 2026-12-24: "credna only has one level up quote???").

The level-up screen (131072 0x177ac40) picks the kind of line: the single "great" line (MID_LevelUp_Max_*) at level 99 or when a stat
sits at its cap, the single "poor" line when at most two stats rose, else one of the three normal lines at random. The level test
is the fixed `cmp w20,#0x62; b.hi`, so with the No Level Cap boon every unit past 98 said its one "great" line at every level.
The test now asks for the level cap like the other level checks (p1rec/level_cap_code.py, CAP: 255 with the boon ON, else 99):
the great line plays at the cap. Without the boon nothing changes."""
from skirmish_relevel import ins,target
SCREEN,CAP=0x177ace8,0x1003e04      # 131072 addresses: a level cap site in the same function, and CAP
PURPOSE='level-up quotes above level 99'
def find(image,start):
    """the one `cmp wN,#0x62` followed by b.hi in the screen function"""
    word=lambda a:int.from_bytes(image[a:a+4],'little')
    hits=[a for a in range(start,start+0x400,4) if word(a)&0xfffffc1f==0x7101881f and word(a+4)&0xff00001f==0x54000008]
    assert len(hits)==1,[hex(a) for a in hits]
    return hits[0],word(hits[0])>>5&31
def code(reg,cap,site):
    assert reg not in (0,30,31)
    return [('L','Cap'),'stp x0,x30,[sp,#-0x10]!',f'bl @{cap:#x}','sub w0,w0,#1',f'cmp w{reg},w0','ldp x0,x30,[sp],#0x10',f'b @{site+4:#x}']
def add(composed,reserved,modules,result,extra,path):
    from growth_hooks import assemble
    gap=composed['gapasm'];main=modules[path]
    at={int(r[1],16):int(r[2],16) for r in result if r[0]==path and r[2] not in ('','-')}
    screen,cap=at[SCREEN],at[CAP]
    # The cap site next to it must be a branch to a stub that calls the same CAP.
    stub=target(main[screen],screen)
    assert target(main[stub+4],stub+4)==cap,hex(stub)
    site,reg=find(bytes(gap.mem),screen)
    taken=set(reserved)|{a for words in modules.values() for a in words}
    assert not {site,site+4}&taken,hex(site)
    gap.used=lambda:taken
    names,words=assemble(code(reg,cap,site),gap)
    assert not set(words)&taken
    words[site]=gap.b(site,names['Cap'])
    for a,w in words.items():
        main[a]=w
        extra.append((path,hex(a),hex(w),PURPOSE))
    print('Level-up quotes: site',hex(site),'register',reg,'CAP',hex(cap),len(words),'words')
