"""Native key-set hooks. Preserve native Change Appearance and event handling."""
from common import *
import json
def replaced():
    return set().union(*({k-256 for k in json.loads((root/f'p1rec/bak_{name}/written.json').read_text())}
                        for name in ('ocycle','pswoutc','gateeishet')))
def fnv(s):
    h=0xcbf29ce484222325
    for c in s.encode():h=((h*0x100000001b3)&(2**64-1))^c
    return h or 2**64-1
def mov(r,v):
    return [f'movz x{r},#{v&65535}']+[f'movk x{r},#{(v>>s)&65535},lsl #{s}' for s in (16,32,48)]
def key(s):
    return mov(1,fnv(s))+['adrp x0,0x2259000','add x0,x0,#0xdb0','bl @0x7f0960']
def has(s,yes,no):
    return mov(14,fnv(s))+['and x15,x14,#0xfff','ldr x15,[x13,x15,lsl #3]',('L',s),
        'cbz x15,{'+no+'}','ldr x16,[x15]','cmp x16,x14','b.eq {'+yes+'}',
        'ldr x15,[x15,#8]','b {'+s+'}']
def build_hooks(composed,reserved):
    from growth_hooks import assemble
    import wardrobe
    gap=composed['gapasm']
    gap.used=lambda:reserved
    # Native values 1/2 are class/personal. Treat 3-5 as personal, then
    # insert the part override using the original, unmodified saved value.
    code=[('L','Value'),'ldrb w8,[x0,#0x20]','adrp x9,0x22b3000','ldr x9,[x9,#0xbf0]',
          'cbnz x9,{Unchanged}',
          # A dress uses the class path to avoid personal body overrides.
          'ldr w9,[x0,#32]','ubfx w9,w9,#8,#3','sub w9,w9,#1','cmp w9,#4',
          'mov w9,#1','csel w8,w9,w8,lo','cmp w8,#1','mov w9,#2',
          'csel w8,w8,w9,eq',('L','Unchanged'),'b @0x7f03a8',('L','Legacy'),
          'adrp x9,0x22b3000','ldr x9,[x9,#0xbf0]','cbnz x9,{LegacyRead}',
          'ldr w8,[x0,#32]','cbz w8,{Ignore}','mov x0,x21','add x1,x22,#0x570',
          'bl @0x65cd00','cbz x0,{Keep}','ldrb w8,[x0,#32]','cbnz w8,{Ignore}',
          ('L','LegacyRead'),'ldr w8,[x0,#32]','b @0x7f0210',('L','Keep'),'b @0x7f0214',('L','Ignore'),'b @0x7f0334',('L','Part'),
          'stp x29,x30,[sp,#-0x20]!','mov x29,sp','str wzr,[sp,#0x10]',
          'ldr x10,[x19,#0x18]','ldr x11,[x10,#0x570]','cbz x11,{Default}',
          'ldr x8,[x24,#0xb10]','cbz x8,{Default}','mov w0,#0x28','bl @0x9b16a0',
          'mov x1,x0','ldr x8,[x24,#0xb10]','ldr x0,[x8,#0x30]','bl @0x65cd00',
          'cbz x0,{Lookup}','ldr w8,[x0,#0x20]','cbnz w8,{Default}',('L','Lookup'),
          'ldr x8,[x24,#0xb10]','ldr x0,[x8,#0x30]','ldr x10,[x19,#0x18]',
          'add x1,x10,#0x570','bl @0x65cd00','cbz x0,{Default}',
          'adrp x8,0x22b3000','ldr x8,[x8,#0xbf0]','cbnz x8,{Default}',
          ('L','CosSite'),'nop','cmp w9,#3','b.eq {Early}','cmp w9,#4','b.eq {Late}',
          'cmp w9,#5','b.ne {Default}']+key('FWALT')+['b {Late}',('L','Default'),
          'ldr x9,[x19,#0x18]','ldr x9,[x9,#0x570]']+mov(10,fnv('衣装_FW_ライラー'))+[
          'cmp w9,w10','b.eq {Late}','ldr x8,[x24,#0xb10]','cbz x8,{Done}',
          'ldr w9,[x8,#0x3c]','cmp w9,#3','b.ne {Done}',('L','Late')]+key('FWT3')+[
          'b {Done}',('L','Early')]+key('FWP12')+[('L','Done'),'ldp x29,x30,[sp],#0x20',
          'ldr w10,[x23,#0xe8c]','b @0x7f03fc',('L','Global')]+key('FWSW')+key('FWTS')+[
          'ldp x20,x19,[sp,#0x60]','b @0x7f0944']
    # Retain the native spill sequence. Suppress only the single Eishet list.
    first,last=struct.unpack('<QI',b'AB_103FA_W#\0')
    code += [('L','Anim'),'ldrb w8,[x22,#0x163]','cmp w8,#1','b.ne {Resume}',
          'stp x13,x14,[sp,#-0x20]!','stp x15,x16,[sp,#0x10]',
          'ldrh w13,[x26,#0x80]','cmp w13,#1','b.ne {Go}','ldr x13,[x26,#0x88]',
          'cbz x13,{Go}','ldr x13,[x13]','cbz x13,{Go}','ldr x14,[x13]']+mov(15,first)+[
          'cmp x14,x15','b.ne {Go}','ldr w14,[x13,#8]']+mov(15,last)+[
          'cmp w14,w15','b.ne {Go}','adrp x13,0x2259000','ldr x13,[x13,#0xe10]',
          'cbz x13,{Skip}']+has('SID_歩兵','Armor','Skip')+[('L','Armor')]+has('重装移動','Skip','Exam')+[
          ('L','Exam')]+has('資格試験','Skip','Go')+[('L','Skip'),'mov w8,wzr',('L','Go'),
          'ldp x15,x16,[sp,#0x10]','ldp x13,x14,[sp],#0x20',('L','Resume'),'b @0x7f16fc']
    # The native normal-outfit enumerator saves x28 and never uses it.
    # Run its own resolve/hash/destroy loop for the available variants.
    # The vector insert at 14c0740 also de-duplicates identical model hashes.
    from divine_roster import PIDS,P3_PIDS
    def allow(pids,label):
        seq=['ldr x9,[x19,#0x18]','ldr w9,[x9,#0x570]']
        for pid in pids:
            h=fnv('衣装_'+pid.split('_',1)[1])
            seq += [f'movz w10,#{h&65535}',f'movk w10,#{(h>>16)&65535},lsl #16',
                    'cmp w9,w10','b.eq {'+label+'}']
        return seq+['b {Finish}']
    code += [('L','Start'),'mov w28,#3','cbnz x23,{Try}','mov w28,#2',
             ('L','Try'),'ldr x8,[x19,#0x18]','mov w1,w28','b @0x14c131c',
             ('L','Add'),'cmp w28,#2','b.eq {Stock}','mov x0,x23','mov x1,x19',
             'mov w2,w28','mov w3,wzr','mov x4,x22','bl @0x14c0740',
             'cmp w28,#5','b.eq {Finish}','cmp w28,#4','b.eq {CheckAlt}']
    code += allow(P3_PIDS,'Advance')[:-1]+[('L','CheckAlt'),'mov w28,#4']+allow(PIDS,'Advance')+[
             ('L','Finish'),'mov w28,#1',('L','Advance'),'add w28,w28,#1',
             'mov w22,#0x3f800000','b {Try}',('L','Stock'),'cmp x21,x22','b @0x14c13c0']
    split=code.index(('L','Start'))
    labels,words=assemble(code[:split],gap)
    gap.used=lambda:reserved|set(words)
    more,extra=assemble(code[split:],gap)
    assert not words.keys()&extra.keys()
    labels.update(more)
    words.update(extra)
    for p,name in {0x14c1314:'Start',0x14c13bc:'Add',0x7f020c:'Legacy',0x7f03a4:'Value',0x7f03f8:'Part',0x7f0940:'Global',0x7f16f8:'Anim'}.items():
        words[p]=gap.b(p,labels[name])
    assert not reserved.intersection(words)
    gap.used=lambda:reserved|set(words)
    cos,cwords=assemble([('L','Cosmetics'),'str x30,[sp,#24]']+wardrobe.cosmetics()+['ldr x30,[sp,#24]','ret'],gap)
    site=labels['CosSite']
    words[site]=gap.b(site,cos['Cosmetics'],True)
    words.update(cwords)
    words.update(wardrobe.build(gap,reserved|set(words)))
    return words
