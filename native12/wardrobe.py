"""1.2 wardrobe control adapters. Keep the native low byte, allocate two
independent 3-bit cosmetic choices in the same per-person integer."""
from common import *
from outfits import fnv,key
from outfit_alt_data import PIDS,P3_PIDS
from growth_hooks import assemble

def build(gap,used):
    from registry import ids,IsFile
    items=ids(IsFile((native/'romfs/GameData/Item_P2.bin').read_bytes()))
    names=['耳A_垂れ耳','耳B_バイソン','耳C_イヌ','耳D_ウサギ',
           '衣装A_ソレル系','衣装B_アガルタ系','衣装C_ハルハリ系','衣装D_戦士系']
    assert [items['IID_'+s] for s in names]==list(range(1859,1867))
    patches={}
    def put(p,w):
        assert p not in patches and p not in used,hex(p)
        patches[p]=w
    def emit(seq,hooks):
        gap.used=lambda:used|set(patches)
        labels,words=assemble(seq,gap)
        for p,w in words.items():put(p,w)
        for p,name in hooks.items():put(p,gap.b(p,labels[name.strip('+')],name.startswith('+')))
    def ins(p,*lines):
        for i,s in enumerate(lines):put(p+4*i,gap.asm(s))
    # w9 = last outfit pip, w12 = last period pip (zero means no periods).
    # Preserve the original low-byte save values for preview and rollback.
    seq=[('L','Limits'),'ldr w10,[x1]','mov w9,#1','mov w12,wzr']
    for pid in sorted(set(P3_PIDS)|set(PIDS)):
        h=fnv('衣装_'+pid[4:])
        n=4 if pid=='PID_ベルトラン' else 2*(pid in P3_PIDS)+(pid in PIDS)
        seq += [f'movz w11,#{h&65535}',f'movk w11,#{h>>16&65535},lsl #16',
                'cmp w10,w11',f'b.eq {{Type{n}}}']
    seq+=['ret']
    for i in range(1,5):
        seq+=[('L',f'Type{i}'),f'mov w9,#{1+i%2}',f'mov w12,#{i//2}','ret']
    seq+=[('L','Index'),'stp x1,x30,[sp,#-16]!','bl @0x65cd00',
          'ldr x1,[sp]','bl {Limits}','ldp x1,x30,[sp],#16','mov w10,wzr',
          'cbz x0,{Mode}','ldrb w10,[x0,#32]',('L','Mode'),
          'cmp w10,#1','cset w8,ne','cmp w10,#5','csel w8,w9,w8,eq',
          'mov w13,wzr','cmp w10,#3','b.eq {Indexed}','cmp w10,#4','b.eq {Now}',
          'cmp w10,#5','b.eq {Middle}','adrp x11,0x224a000','ldr x11,[x11,#0xb10]',
          'ldr w11,[x11,#60]','cmp w11,#3','b.ne {Indexed}',
          ('L','Now'),'mov w13,w12','ret',('L','Middle'),'mov w13,#1',
          ('L','Indexed'),'ret',
          ('L','Init'),'bl {Index}','ldp x23,x20,[x19,#0xe0]','b @0x18151d8',
          ('L','Refresh'),'bl {Index}','mov w23,w8','cmp w8,#2','b.eq {AltLabel}',
          'adrp x1,0x1c74000','add x1,x1,#0x76c','cbz w8,{Job}',
          'add x1,x1,#29',('L','Job'),'b @0x181539c',
          ('L','AltLabel'),'adrp x1,0x1b19000','add x1,x1,#0x1f2','b @0x181539c',
          ('L','Select'),'mov x1,x0','bl {Limits}','add w1,w20,#1','cmp w20,#2',
          'b.ne {Apply}','mov w1,#5',('L','Apply'),'bl {Merge}','b @0x1815594',
          ('L','PeriodInit'),'bl {Index}','mov w8,w13','mov w9,w12',
          'ldp x23,x20,[x19,#0xe0]','b @0x1814a1c',
          ('L','PeriodRefresh'),'bl {Index}','mov w22,w13','b @0x1814b90',
          ('L','PeriodLabel'),'ldr w10,[x19,#96]','cmp w23,w10','csel x1,x8,x9,eq',
          'cmp w10,#2','ccmp w23,#1,#0,eq','b.ne {LabelDone}',
          'adrp x1,0x1c74000','add x1,x1,#0x74b',('L','LabelDone'),'b @0x1814be8',
          # The shared arrows may remap w1 via row+0x70. Read the logical
          # pip directly, before the stock setter drops the row pointer.
          ('L','PeriodSelect'),'ldp w8,w9,[x0,#96]','cmp w9,w8','b.hi {Invalid}',
          'cmp w8,#2','b.hi {Invalid}','mov w1,#3','cbz w9,{Picked}',
          'cmp w9,w8','cset w1,ne','add w1,w1,#4',
          ('L','Picked'),'b @0x1814d78',('L','Invalid'),'b @0x1814e04',
          ('L','Visible'),'cbz x0,{Hidden}','ldr x8,[x0,#24]','add x1,x8,#0x570',
          'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{Hidden}',
          'ldr x0,[x8,#48]','bl {Index}','cmp w8,#1','ccmp w12,#0,#4,eq',
          'cset w0,ne','b @0x14e3720',('L','Hidden'),'mov w0,wzr','b @0x14e3720',
          ('L','Merge'),'stp x0,x30,[sp,#-32]!','str w1,[sp,#16]','mov x1,x0',
          'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{NoVar}',
          'ldr x0,[x8,#0x30]','bl @0x65cd00','cbz x0,{NoVar}',
          'ldr w1,[x0,#32]','ldr w8,[sp,#16]','bfi w1,w8,#0,#8',
          'ldp x0,x30,[sp],#32','b @0x719c00',
          ('L','NoVar'),'ldp x0,x30,[sp],#32','ret']
    emit(seq,{0x18151bc:'Init',0x1815360:'Refresh',0x181558c:'Select',
              0x18149ec:'PeriodInit',0x1814b74:'PeriodRefresh',0x1814be4:'PeriodLabel',
              0x1814d70:'PeriodSelect',0x1814dc8:'+Merge',0x14e369c:'Visible',
              **{p:'+Merge' for p in (0x14c026c,0x14c0ffc,0x14c1320,0x14c1468,
                 0x14c1790,0x14c1b1c,0x14c1c88,0x14e2684,0x14e37dc,0x14e3894)}})
    ins(0x14e3700,'ldrb w1,[x0,#32]')
    # The old boolean cannot represent Bertrand's third look.
    for p in (0x18146c4,0x1814844,0x1814904,0x18149bc,0x1814b44):
        ins(p,'add x1,x8,#0x570')
    for p in (0x18146fc,0x181487c,0x181493c):
        ins(p,'ldrb w8,[x0,#32]','nop','nop')
        ins(p+28,'nop')
    ins(0x1814730,'mov w0,#1','ret')
    ins(0x1814bbc,'mov w23,w22')
    ins(0x1814dac,'add x0,x8,#0x570')
    ins(0x18155b8,'ret')
    ins(0x1814df0,'ret')
    put(0x14e3910,gap.b(0x14e3910,0x14e39c8))
    # Enumerate runtime Item pointers by category. Local P2 row numbers
    # at +16 start at zero. Keep the cosmetic ordinal at entry +16.
    ish=fnv('衣装_イシュマール')
    seq=[('L','Catalog'),'mov x21,x0','ldr x8,[x19]','mov x0,x19',
         'ldr x8,[x8,#16]','blr x8','and w22,w0,#255','mov w20,#1','mov w23,wzr',
         'adrp x8,0x21b0000','ldr x8,[x8,#0x5e0]','ldr x8,[x8]',
         'ldp x24,x25,[x8,#64]',('L','Loop'),'add x11,x24,x20,lsl #3',
         'cmp x11,x25','b.hs {Done}','ldr x8,[x11]','cbz x8,{Next}',
         'ldrb w9,[x8,#0x49]','cmp w9,w22','b.ne {Next}','add w23,w23,#1',
         'cmp w22,#31','ccmp w23,#1,#0,eq','b.ne {Include}',
         'ldr x8,[x21,#0x188]','cbz x8,{Next}','ldr x8,[x8,#24]',
         'ldr w8,[x8,#0x570]',f'movz w9,#{ish&65535}',f'movk w9,#{ish>>16&65535},lsl #16',
         'cmp w8,w9','b.ne {Next}',('L','Include'),
         'mov w8,#1','str x20,[sp,#24]','str w8,[sp,#28]','str w23,[sp,#16]',
         'ldp x9,x10,[x19,#16]','cmp x9,x10','b.hs {Grow}',
         'ldr x8,[sp,#24]','stp x8,xzr,[x9]','str x23,[x9,#16]',
         'add x0,x9,#24','b {Inserted}',('L','Grow'),'str xzr,[sp,#32]',
         'add x0,x19,#8','add x1,sp,#24','add x2,sp,#32','add x3,sp,#16',
         'bl @0x14e3c60',('L','Inserted'),'str x0,[x19,#16]',
         ('L','Next'),'add w20,w20,#1','cmp w23,#4','b.lo {Loop}',
         ('L','Done'),'b @0x14e235c',
         ('L','Lookup'),'stp x19,x30,[sp,#-16]!','adrp x8,0x22c9000',
         'ldr x8,[x8,#0x748]','cbz x8,{Absent}','ldr x0,[x8,#8]','cbz x0,{Absent}',
         'ldr x8,[x0]','ldr x8,[x8,#32]','blr x8','cbz x0,{Absent}',
         'ldr x8,[x0,#0x188]','cbz x8,{Absent}','ldr x8,[x8,#24]',
         'add x19,x8,#0x570','ldr x8,[x19]','cbz x8,{Absent}',
         'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{Absent}',
         'ldr x0,[x8,#48]','mov x1,x19','bl @0x65cd00','mov x1,x19','b {Found}',
         ('L','Absent'),'mov x0,xzr',('L','Found'),'ldp x19,x30,[sp],#16','ret']
    hooks={0x14e14b4:'Catalog'}
    for name,shift,base in [('Dress',8,0x14e7ff0),('Ears',12,0x14e82e0)]:
        hooks[base]='Read'+name
        hooks[base+0x50]='Write'+name
        seq += [('L','Read'+name),'stp x19,x30,[sp,#-16]!','mov x19,x0','bl {Lookup}',
                'cbz x0,{None}','ldr w8,[x0,#32]',f'ubfx w8,w8,#{shift},#3',
                'cbz w8,{None}','cmp w8,#4','b.hi {None}',
                'ldp x9,x10,[x19,#8]',('L','Find'+name),'cmp x9,x10','b.hs {None}',
                'ldr w11,[x9,#16]','ldrh w12,[x9]','add x9,x9,#24','cmp w11,w8','b.ne {Find'+name+'}',
                'adrp x9,0x21b0000','ldr x9,[x9,#0x5e0]','ldr x9,[x9]',
                'ldr x9,[x9,#64]','ldr x0,[x9,x12,lsl #3]','b {Return}',
                ('L','Write'+name),'stp x19,x30,[sp,#-16]!','mov w19,wzr',
                'cbz x1,{Store'+name+'}','ldp x9,x10,[x0,#8]',
                'adrp x8,0x21b0000','ldr x8,[x8,#0x5e0]','ldr x8,[x8]','ldr x8,[x8,#64]',
                ('L','Match'+name),'cmp x9,x10','b.hs {Return}','ldrh w11,[x9]',
                'ldr x11,[x8,x11,lsl #3]','ldr w19,[x9,#16]','add x9,x9,#24',
                'cmp x11,x1','b.ne {Match'+name+'}',('L','Store'+name),'bl {Lookup}',
                'cbz x0,{Return}','ldr w8,[x0,#32]',f'bfi w8,w19,#{shift},#3',
                'mov x0,x1','mov w1,w8','bl @0x719c00','ldp x19,x30,[sp],#16',
                'stp x29,x30,[sp,#-16]!','mov x29,sp','adrp x8,0x22c9000',
                'ldr x8,[x8,#0x748]','cbz x8,{Updated'+name+'}','ldr x0,[x8,#8]',
                'cbz x0,{Updated'+name+'}','ldr x8,[x0]','ldr x8,[x8,#16]','blr x8',
                ('L','Updated'+name),'ldp x29,x30,[sp],#16','ret']
    seq += [('L','None'),'mov x0,xzr',('L','Return'),'ldp x19,x30,[sp],#16','ret']
    emit(seq,hooks)
    # Never run the inventory copy/equip/transfer code on preview or commit.
    ins(0x14e0240,'ret')
    ins(0x14e2f48,'orr w8,w8,#2','strb w8,[x0,#80]','ret')
    ins(0x14e3ac0,'mov w0,wzr','ret')
    ins(0x14e12f0,'ret')
    ins(0x14e0c60,'mov w0,#1','ret')
    put(0x14e0c04,gap.b(0x14e0c04,0x14e0c14))
    ins(0x14e0c14,'mov w0,wzr')
    put(0x14e0c18,gap.b(0x14e0c18,0x14e0bac))
    put(0x1813ad4,gap.b(0x1813ad4,0x1813b0c))
    # Hide quantity text via the same visibility function as IconEquip.
    ins(0x18142e8,'mov x0,x20','mov w2,wzr','mov w3,wzr')
    put(0x18142f4,gap.b(0x18142f4,0x15c7cc0,True))
    put(0x18142f8,gap.b(0x18142f8,0x1814360))
    return patches

def cosmetics():
    # Called after event exclusion, with the wardrobe integer in x0.
    seq=['ldr w8,[x0,#32]','str w8,[sp,#16]']
    for group,shift in [('衣装',8),('耳',12)]:
        names=(['A_ソレル系','B_アガルタ系','C_ハルハリ系','D_戦士系'] if shift==8
               else ['A_垂れ耳','B_バイソン','C_イヌ','D_ウサギ'])
        seq += ['ldr w8,[sp,#16]',f'ubfx w9,w8,#{shift},#3']
        for n,s in enumerate(names,1):
            label=f'Cos{shift}_{n}'
            seq += [f'cmp w9,#{n}','b.ne {'+label+'}']+key('IID_'+group+s)+key('特別衣装' if shift==8 else '獣耳装備')+[
                f'b {{CosDone{shift}}}',('L',label)]
        seq += [('L',f'CosDone{shift}'),'nop']
    # Do not also insert the personal period/alternate keys over a dress.
    return seq+['ldr w8,[sp,#16]','ubfx w9,w8,#8,#3','sub w9,w9,#1',
                'cmp w9,#4','and w9,w8,#255','csel w9,wzr,w9,lo']
