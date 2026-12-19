"""Prefer the matched recruitment and aura pair on the three god status pages."""
from tables12 import *
from registry import ids

pairs=[('神秘の加護（加入）','Aurora'),('女神の結界','Jurah'),('魔術の神智','Smyrnos')]
def build(composed,reserved,alloc):
    from growth_hooks import assemble
    gd=work/(work/'latest.txt').read_text().strip()/'Mods/romfs/GameData'
    main,overlay=[SK(gd/n) for n in ('Skill.bin','Skill_P2.bin')]
    tables=[ids(f.K) for f in (main,overlay)]
    # Test registry numbers only for tagged display skills. Never use a
    # registry number as the runtime index or replace a packed handle.
    code=[('L','Start'),'mov w24,#0','cbz w25,{Normal}',
          'ldr x8,[x19,#0x6f0]','ldr x9,[x19,#0x6f8]',
          'mov w14,wzr','mov w15,wzr','mov w16,wzr','mov w17,wzr',
          ('L','Scan'),'cmp x8,x9','b.hs {Check}','ldr w12,[x8],#4',
          'and x13,x12,#0x7fff','ldr x13,[x11,x13,lsl #3]','cbz x13,{Scan}',
          'ldrb w10,[x13,#0x27a]','cmp w10,#0xed','b.ne {Scan}',
          'ldrh w10,[x13,#0x16]']
    for i,(label,who) in enumerate(pairs,1):
        personal='SID_'+label
        aura='SID_[e]FW_disp_'+who
        for f,t in zip((main,overlay),tables):
            assert f.get(personal,130)==237 and f.get(personal,0)  # native icons can be inferred from SID
            code += [f'mov w0,#{t[personal]}','cmp w10,w0',f'b.eq {{Personal{i}}}']
        assert main.get(aura,130)==237 and main.get(aura,0) and main.get(aura,154)
        code += [f'mov w0,#{tables[0][aura]}','cmp w10,w0',f'b.eq {{Aura{i}}}']
    code+=['b {Scan}']
    for i in range(1,4):
        code += [('L',f'Personal{i}'),f'mov w14,#{i}','mov w16,w12','b {Scan}',
                 ('L',f'Aura{i}'),f'mov w15,#{i}','mov w17,w12','b {Scan}']
    code += [('L','Check'),'cbz w14,{Normal}','cmp w14,w15','b.ne {Normal}',
             'cmp w25,#1','csel w21,w16,w17,eq',f'b @{alloc[0xd5af88]:#x}',
             ('L','Normal'),f'b @{alloc[0xd419d0]+4:#x}']
    gap=composed['gapasm']
    gap.used=lambda:reserved
    labels,words=assemble(code,gap)
    assert not reserved.intersection(words)
    return gap.b(alloc[0xd419d0],labels['Start']),words
