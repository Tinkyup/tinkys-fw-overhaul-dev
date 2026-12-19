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
    # Max pip index 2,3,4,5 for base, alternate, periods, periods+alternate.
    # The standalone alternate maps index 3 to saved value 5.
    seq=[('L','Max'),'ldr w10,[x1]','mov w9,#2']
    for pid in sorted(set(P3_PIDS)|set(PIDS)):
        h=fnv('衣装_'+pid[4:])
        n=2+2*(pid in P3_PIDS)+(pid in PIDS)
        seq += [f'movz w11,#{h&65535}',f'movk w11,#{h>>16&65535},lsl #16',
                'cmp w10,w11',f'b.eq {{Max{n}}}']
    seq+=['ret']
    for i in (3,4,5):seq+=[('L',f'Max{i}'),f'mov w9,#{i}','ret']
    seq+=[('L','Index'),'stp x1,x30,[sp,#-16]!','bl @0x65cd00',
          'ldr x1,[sp]','bl {Max}','ldp x1,x30,[sp],#16','mov w8,wzr',
          'cbz x0,{Indexed}','ldrb w8,[x0,#32]','cmp w9,#3','ccmp w8,#5,#0,eq',
          'mov w10,#3','csel w8,w10,w8,eq','cmp w8,w9','csel w8,w8,wzr,ls',
          ('L','Indexed'),'ret',
          ('L','Init'),'bl {Index}','ldp x23,x20,[x19,#0xe0]','b @0x18151d8',
          ('L','Refresh'),'bl {Index}','mov w23,w8','cbz x0,{Zero}',
          'ldrb w8,[x0,#32]','cmp w8,#3','b.lo {NativeLabel}',
          'cmp w8,#4','b.eq {LateLabel}','b.hi {AltLabel}',
          'adrp x1,0x1b01000','add x1,x1,#0xd6b','b @0x181539c',
          ('L','LateLabel'),'adrp x1,0x1af2000','add x1,x1,#0x319','b @0x181539c',
          ('L','AltLabel'),'adrp x1,0x1b19000','add x1,x1,#0x1f2','b @0x181539c',
          ('L','Zero'),'b @0x1815390',('L','NativeLabel'),'b @0x1815378',
          ('L','Select'),'mov x1,x0','bl {Max}','cmp w20,w9','b.ls {Legal}',
          'mov w20,wzr',('L','Legal'),'cmp w9,#3','ccmp w20,#3,#0,eq',
          'mov w1,#5','csel w1,w1,w20,eq','bl {Merge}','b @0x1815594',
          ('L','Merge'),'stp x0,x30,[sp,#-32]!','str w1,[sp,#16]','mov x1,x0',
          'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{NoVar}',
          'ldr x0,[x8,#0x30]','bl @0x65cd00','cbz x0,{NoVar}',
          'ldr w1,[x0,#32]','ldr w8,[sp,#16]','bfi w1,w8,#0,#8',
          'ldp x0,x30,[sp],#32','b @0x719c00',
          ('L','NoVar'),'ldp x0,x30,[sp],#32','ret']
    emit(seq,{0x18151bc:'Init',0x1815360:'Refresh',0x181558c:'Select',
              **{p:'+Merge' for p in (0x14c026c,0x14c0ffc,0x14c1320,0x14c1468,
                 0x14c1790,0x14c1b1c,0x14c1c88,0x14e2684,0x14e37dc,0x14e3894)}})
    ins(0x14e3700,'ldrb w1,[x0,#32]')
    # Respect the two stock eligibility checks but decouple both rows from
    # transient preview hashes (including currently selected special clothes).
    ins(0x14e36a4,'mov w0,#1')
    put(0x14e36a8,gap.b(0x14e36a8,0x14e3720))
    put(0x14e3910,gap.b(0x14e3910,0x14e39c8))

    # Build the selector vector from the installed item definitions. A
    # temporary record is used solely for the native wearability predicate.
    seq=[('L','Catalog'),'mov x21,x0','ldr x8,[x19]','mov x0,x19',
         'ldr x8,[x8,#16]','blr x8','cmp w0,#30','mov w20,#1859',
         'mov w8,#1863','csel w20,w8,w20,eq','add w22,w20,#4',
         ('L','Loop'),'adrp x8,0x21b0000','ldr x8,[x8,#0x5e0]','ldr x8,[x8]',
         'ldp x9,x10,[x8,#64]','add x11,x9,x20,lsl #3','cmp x11,x10','b.hs {Next}',
         'ldr x8,[x11]','cbz x8,{Next}','ldrh w9,[x8,#16]','cmp w9,w20','b.ne {Next}',
         'mov w8,#1','str x20,[sp,#24]','str w8,[sp,#28]','str wzr,[sp,#16]',
         'mov x1,x21','add x0,sp,#24','bl @0x6ea760','cbz w0,{Next}',
         'ldp x9,x10,[x19,#16]','cmp x9,x10','b.hs {Grow}',
         'ldr x8,[sp,#24]','stp x8,xzr,[x9]','str xzr,[x9,#16]',
         'add x0,x9,#24','b {Inserted}',('L','Grow'),'str xzr,[sp,#32]',
         'add x0,x19,#8','add x1,sp,#24','add x2,sp,#32','add x3,sp,#16',
         'bl @0x14e3c60',('L','Inserted'),'str x0,[x19,#16]',
         ('L','Next'),'add w20,w20,#1','cmp w20,w22','b.lo {Loop}','b @0x14e235c',
         ('L','Lookup'),'stp x19,x30,[sp,#-16]!','adrp x8,0x22c9000',
         'ldr x8,[x8,#0x748]','cbz x8,{Absent}','ldr x0,[x8,#8]','cbz x0,{Absent}',
         'ldr x8,[x0]','ldr x8,[x8,#32]','blr x8','cbz x0,{Absent}',
         'ldr x8,[x0,#0x188]','cbz x8,{Absent}','ldr x8,[x8,#24]',
         'add x19,x8,#0x570','ldr x8,[x19]','cbz x8,{Absent}',
         'adrp x8,0x224a000','ldr x8,[x8,#0xb10]','cbz x8,{Absent}',
         'ldr x0,[x8,#48]','mov x1,x19','bl @0x65cd00','mov x1,x19','b {Found}',
         ('L','Absent'),'mov x0,xzr',('L','Found'),'ldp x19,x30,[sp],#16','ret']
    hooks={0x14e14b4:'Catalog'}
    for name,start,shift,base,resume in [('Dress',1863,8,0x14e7ff0,0x14e80e0),
                                         ('Ears',1859,12,0x14e82e0,0x14e83d0)]:
        hooks[base]='Read'+name
        hooks[base+0x50]='Write'+name
        seq += [('L','Read'+name),'stp x19,x30,[sp,#-16]!','mov x19,x0','bl {Lookup}',
                'cbz x0,{None}','ldr w8,[x0,#32]',f'ubfx w8,w8,#{shift},#3',
                'cbz w8,{None}','cmp w8,#4','b.hi {None}',f'add w8,w8,#{start-1}',
                'ldp x9,x10,[x19,#8]',('L','Find'+name),'cmp x9,x10','b.hs {None}',
                'ldrh w11,[x9]','add x9,x9,#24','cmp w11,w8','b.ne {Find'+name+'}',
                'adrp x9,0x21b0000','ldr x9,[x9,#0x5e0]','ldr x9,[x9]',
                'ldr x9,[x9,#64]','ldr x0,[x9,x8,lsl #3]','b {Return}',
                ('L','Write'+name),'stp x19,x30,[sp,#-16]!','mov w19,wzr',
                'cbz x1,{Store'+name+'}','ldrh w19,[x1,#16]',f'sub w19,w19,#{start-1}',
                'cmp w19,#4','b.hi {Return}',('L','Store'+name),'bl {Lookup}',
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
    return seq+['ldrb w9,[sp,#16]']
