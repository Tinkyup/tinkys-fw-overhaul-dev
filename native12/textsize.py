"""One size for English menu text, native 1.2 code (owner, 2026-12-22: "One size for all English").

The fit function (0x196df20, 131072 0x193eca0) measures a text and, when its widest line is wider than the
box, narrows every letter of that text to fit (down to 0.745). So two texts in the same kind of box get two
sizes. FIT (0x196e234, `ldr s0,[x20]`) is where every measured text arrives before that test. The hook first
sets one size per kind of box, in width and height, so nearly every text fits and is not narrowed at all:

  help boxes  font width 22.05, box at least 64 high: box width / HELP, never above 1. HELP is the width
              of 961 units, the longest line the game's own English help uses (p1rec/help_wrap.py wraps ours to
              it). 368-wide boxes get 0.85, the 346-wide box of the unit status screen 0.80.
  name rows   font width 24.5, box 35-36 high and 192-240 wide: 0.755 (508 units, the longest vanilla
              ability name, in the narrowest row). The 230-wide row is the battle key help, left alone.

Only when the text language (u64 code at LANG, "en-US" / "en-GB") starts with "en"; Chinese and every other
language keep the stock size. A text still wider than its box is narrowed by the game as before.

The function keeps the layout's own values packed in x25 (built at 0x196dd80 from pane +0x50 / +0xf8 / +0xfc
/ +0x104, 1/64 steps: font width bits 0-14, height 15-29, box width 30-47), so nothing shrinks twice.
Live there: x19 = letter spacing out, x20 = measured size out, x21 = pane, x29-0x28 = font size, s8 = lower bound.
"""
FIT=0x196e234
LANG=0x21f5ba8
HELP=round(961*22.05/49*64)
EXPECT={FIT:'ldr s0, [x20]',FIT+4:'fmov s1, #1.00000000',0x196e258:'ubfx x8, x25, #0x1e, #0x12',
        0x196e26c:'ldur s2, [x29, #-0x28]',0x196e290:'ldr s0, [x19]',0x196e1ec:'mov x0, x21',
        0x196df88:'ldur x25, [x21, #0xc9]',0x196dd6c:'ldr s0, [x19, #0x50]',0x196dd74:'ldp s2, s3, [x19, #0xf8]',
        0x196dd90:'ubfiz x10, x10, #0x1e, #0x12',0x196dda4:'bl #0x58dbb0',0x58dbb4:'stur x8, [x0, #0xc9]',
        0xa63fd8:'adrp x8, #0x21f5000',0xa63fdc:'add x8, x8, #0xba8',0xa63fe8:'bl #0xa63aa0'}

def check(text):
    import capstone
    md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
    for a,ins in EXPECT.items():
        i=next(md.disasm(text[a:a+4],a))
        assert i.mnemonic+' '+i.op_str==ins,(hex(a),i.mnemonic,i.op_str)

def code():
    return [('L','Size'),f'adrp x8,{LANG&~0xfff:#x}',f'ldrh w8,[x8,#{LANG&0xfff:#x}]','mov w9,#0x6e65','cmp w8,w9','b.ne {SizeOut}',
        'ldr s1,[x21,#0x54]','fcvtzu w11,s1','and w8,w25,#0x7fff','ubfx x9,x25,#30,#18',
        'cmp w8,#1568','b.eq {SizeName}','mov w10,#1411','cmp w8,w10','b.ne {SizeOut}',
        'cmp w11,#64','b.lo {SizeOut}',f'mov w10,#{HELP}','cmp w9,w10','b.hs {SizeOut}',
        'ucvtf s1,w9','ucvtf s2,w10','fdiv s1,s1,s2','b {SizeSet}',
        ('L','SizeName'),'sub w11,w11,#35','cmp w11,#1','b.hi {SizeOut}',
        f'mov w10,#{230*64}','cmp w9,w10','b.eq {SizeOut}',
        f'mov w10,#{192*64}','sub w9,w9,w10',f'cmp w9,#{(240-192)*64}','b.hi {SizeOut}',
        'movz w10,#0x47ae','movk w10,#0x3f41,lsl #16','fmov s1,w10',
        ('L','SizeSet'),'ldp s2,s3,[x20]','fmul s2,s2,s1','fmul s3,s3,s1','stp s2,s3,[x20]',
        'ldp s2,s3,[x29,#-0x28]','fmul s2,s2,s1','fmul s3,s3,s1','stp s2,s3,[x29,#-0x28]',
        'ldr s2,[x19]','fmul s2,s2,s1','str s2,[x19]',
        ('L','SizeOut'),'ldr s0,[x20]',f'b @{FIT+4:#x}']

def build(gap,taken):
    from growth_hooks import assemble
    check(bytes(gap.mem))
    gap.used=lambda:taken
    labels,words=assemble(code(),gap)
    words[FIT]=gap.b(FIT,labels['Size'])
    assert not set(words)&set(taken)
    return words

def add(composed,reserved,modules,extra,path):
    taken=set(reserved)|{a for words in modules.values() for a in words}
    for a,w in build(composed['gapasm'],taken).items():
        modules[path][a]=w
        extra.append((path,hex(a),hex(w),'one English text size'))
