"""Build a staged class-screen adaptation of the 1.2 EquipPreview selector.
Run against the current validated onepack. Never overwrite the installed IPS.
"""
import os,struct,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/d) for d in ('exefs','p1rec','','work72')]
from fwsw import make_gaps2
out=root/'deliver195/preview12'
src=root/'out143/04007EF01F8AE000/Mods'
out.mkdir(exist_ok=True)
os.chdir(root/'exefs')
import gapasm
from gapasm import mem,b,asm,md
path=next((src/'exefs').glob('DB93*.ips'))
raw=path.read_bytes()
assert raw[:5]==b'IPS32'
r={};i=5
while raw[i:i+4]!=b'EEOF':
 a,z=struct.unpack_from('>IH',raw,i);i+=6;assert z
 r[a-256]=raw[i:i+z];i+=z
assert raw[i:]==b'EEOF'
def word(a):return struct.unpack('<I',r.get(a,mem[a:a+4]))[0]
def dst(a):
 w=word(a);assert w>>26==5
 return a+((w&0x3ffffff)^0x2000000)*4-0x8000000
ft=dst(0x7f0164)
# Locate the shared FTv join in the current generated code, including the
# no-saved-variable path. Never hardcode a gap address between builds.
oc={i-256 for i in json.loads((root/'p1rec/bak_ocycle/written.json').read_text())}
ftv,=[a for a in oc if word(a)==gapasm.adrp(a,0x2273000,8)]
def hook(a,op):
 assert a not in r and word(a)==asm(op),(hex(a),hex(word(a)),op)
def L(name):return ('L',name)
def lines(s):return [i.strip() for i in s.split(';') if i.strip()]
hooks={}
def entry(addr,op,name):
 hook(addr,op);hooks[addr]=name;return [L(name)]
# Examiner owns f0, f1, f2, then alignment space before the pointer at f8.
# f3 holds the temporary value, f4..f7 the unique low word of the outfit key.
scene='adrp x12,0x2289000; ldr x12,[x12,#0x410];'
c=entry(0x1497ec4,'sturh wzr,[x21,#0xf1]','init')+lines('sturh wzr,[x21,#0xf1]; strb wzr,[x21,#0xf3]; str wzr,[x21,#0xf4]; b @0x1497ec8')
# Only the class menu's original enabled Outfit action opens a preview.
assert word(0x16eb178)==b(0x16eb178,0x14962a0,True)
hooks[0x16eb178]='open'
c+=[L('open')]+lines('mov x0,x20; mov w1,#0; b {select}')
# The former value store becomes a return from the existing per-person
# cycle. Its only other entry, the deferred examiner tick, just refreshes.
assert dst(0x149d850) in oc and dst(0x149d828) in oc
assert word(0x149d82c)==gapasm.adrp(0x149d82c,0x220a000,9)
hooks[0x149d82c]='refresh'
c+=[L('refresh')]+lines('mov x20,x0; b @0x149d880')
hook(0x149d874,'ldr x8,[x19,#0x18]')
# Vtable 20c98a8, ClassChangeJobMenu. Read pressed edges, never held input.
c+=entry(0x171391c,'ldr x8,[x22]','input')+lines('ldr x8,[x22];ldr x9,[x19];adrp x10,0x20c9000;add x10,x10,#0x8a8;cmp x9,x10;b.ne {normal};'+scene+
 'cbz x12,{normal};ldrb w10,[x12,#0xf3];cbz w10,{normal};ldr w9,[x8,#0x3b8];mov x0,x19;mov w1,#2;tst w9,#2;b.ne {use};mov w1,#1;tst w9,#1;b.ne {use};mov w1,#3;tst w9,#0x1000;b.ne {use};tst w9,#0x2000;b.ne {use};mov w1,#0;tst w9,#0x8000;b.ne {use};tst w9,#0x4000;b.ne {use};tst w9,#0x80;b.ne {use};b @0x1713f3c')
c+=[L('normal'),'b @0x1713920',L('use'),'bl {select}','mov w20,#0xd','b @0x1713f30']
c+=[L('select')]+lines('stp x29,x30,[sp,#-0x40]!;mov x29,sp;stp x19,x20,[sp,#0x10];stp x21,x22,[sp,#0x20];stp x23,x24,[sp,#0x30];mov x20,x0;mov w23,w1;'+scene+
 'mov x21,x12;cbz x21,{fail};adrp x10,0x2234000;ldr x10,[x10,#0x120];cbz x10,{clear};ldp x8,x9,[x10,#0x30];cmp x8,x9;b.eq {clear};ldr x8,[x8];cbz x8,{clear};ldr x9,[x20,#0x428];cbz x9,{clear};ldr x9,[x9,#0x188];ldr x19,[x8,#0x188];cmp x19,x9;b.ne {clear};cbz x19,{clear};ldr x10,[x19,#0x18];ldr x11,[x10,#0x570];cbz x11,{clear};ldrb w8,[x21,#0xf3];cbz w8,{first};ldr w9,[x21,#0xf4];cmp w9,w11;b.ne {clear};cmp w8,#128;b.lo {pick};and w8,w8,#0x7f;cmp w23,#2;b.eq {undialog};cmp w23,#1;b.ne {endinput};add x0,x10,#0x570;mov w1,w8;bl @0x719980;b {clear}')
c+=[L('endinput'),'mov w0,#1','b {end}',L('pick')]+lines('cmp w23,#2;b.eq {clear};cmp w23,#1;b.ne {browse};orr w8,w8,#128')+[L('undialog')]+lines('strb w8,[x21,#0xf3];b {paint}')
c+=[L('first')]+lines('cbnz w23,{clear};mov w23,#4;str w11,[x21,#0xf4];adrp x9,0x220a000;ldr x9,[x9,#0xb10];cbz x9,{fail};ldr x0,[x9,#0x30];add x1,x10,#0x570;bl @0x65cd00;mov w8,#0;cbz x0,{browse};ldrb w8,[x0,#0x20]')
c+=[L('browse')]+lines('mov w22,w8;mov w24,#4')+[L('loop')]+lines('mov w13,w8;bl @0x149d850;cmp w23,#3;b.ne {next};cmp w1,w22;b.eq {prev};mov w8,w1;subs w24,w24,#1;b.ne {loop};b {clear}')
c+=[L('prev'),'mov w1,w13',L('next'),'strb w1,[x21,#0xf3]','b {paint}',L('clear'),'strb wzr,[x21,#0xf3]',L('paint')]
# Render the scene only on entry. Reuse 131072's native unit/stat binders.
def address(s):
 a=bytes(mem).find(s.encode()+b'\0',0x1a46000)
 assert 0x1a46000<=a<0x2000000,s
 return f'adrp x1,{a&~4095:#x};add x1,x1,#{a&4095}'
def name(s):
 assert len(s)==2
 return f'mov w9,#{int.from_bytes(s.encode(),"little")};str w9,[sp];mov x1,sp'
def show(layout,key,test):
 return lines(f'{name(key)};mov x0,{layout};{test};bl @0x1593c40')
def lookup(layout,key):
 return lines(f'{name(key) if len(key)==2 else address(key)};mov x0,{layout};bl @0x1592960')
c+=lines('sub sp,sp,#0x20;add x22,x20,#0x350;ldrb w24,[x21,#0xf3]')
c+=show('x22','K0','cmp w24,#0;cset w2,eq')
for key in ['F0','M0','D0']:
 c+=show('x22',key,'cmp w24,#128;cset w2,hs' if key=='D0' else 'cmp w24,#0;cset w2,ne')
c+=lines('cbz w24,{donepaint};cmp w24,#128;b.hs {dialog};cmp w23,#4;b.ne {menuonly}')
c+=lookup('x22','F0')+lines('mov x23,x0;ldr x24,[x20,#0x428]')
for key,target,extra in [('L_UnitInfo',0x15a45e0,'mov w2,#1;mov w3,#1;mov w4,wzr;mov w5,wzr'),
 ('L_MasteryInfo',0x15a89f0,'mov w2,wzr;mov x3,xzr;mov w4,wzr;mov x5,xzr')]:
 c+=lookup('x23',key)+lines(f'mov x1,x24;{extra};bl @{target:#x}')
# Common_ItemList uses Common_IconTxtNum. Match the item binder at
# 0x15c76e8 and hide empty slots before looking up an Item row.
c+=lines('str wzr,[sp,#0x10]')+[L('slot')]+lines('adrp x0,0x1ac8000;add x0,x0,#0x3df;ldr w1,[sp,#0x10];bl @0x7abde0;mov x1,x0;mov x0,x23;bl @0x1592960;mov x22,x0;ldr w8,[sp,#0x10];add x9,x24,#0x33c;add x9,x9,x8,lsl #3;str x9,[sp,#0x18];ldrh w8,[x9];cmp w8,#0;cset w1,ne;bl @0x15915b0;ldr x1,[sp,#0x18];ldrh w8,[x1];cbz w8,{skipitem};mov x0,x22;mov w2,wzr;mov w3,#1;mov x4,xzr;adrp x5,0x1acb000;add x5,x5,#0xd15;adrp x6,0x1af5000;add x6,x6,#0x2b4;mov w7,#1;bl @0x15ac040')+[L('skipitem')]+lines('ldr w8,[sp,#0x10];add w8,w8,#1;str w8,[sp,#0x10];cmp w8,#6;b.lo {slot};add x22,x20,#0x350')
c+=[L('stats')]+lookup('x23','L_Status')+['mov x23,x0']
for key,target in [('L_BattleStatus',0x15bffe0),('L_BasicStatus',0x15b9dd0)]:
 c+=lookup('x23',key)+lines(f'mov x1,x24;bl @{target:#x}')
c+=lines('ldrb w24,[x21,#0xf3]')
c+=[L('menuonly')]+lookup('x22','M0')+['mov x23,x0']
# The original per-person cycle sends 3 to 4 only if the unit has a
# present look, and 4 to 5 only if an extra outfit is available.
for v in [4,5]:
 c+=lines(f'mov w8,#{v-1};bl @0x149d850;mov w10,w1')
 c+=show('x23','R'+str(v),f'cmp w10,#{v};cset w2,eq')
for v in [1,3,4,5]:
 c+=show('x23','F'+str(v),f'cmp w24,#{v};cset w2,eq')
c+=['b {donepaint}',L('dialog')]+lookup('x22','D0')+['mov x23,x0']
for v in [1,3,4,5]:
 c+=show('x23','D'+str(v),f'cmp w24,#{v+128};cset w2,eq')
c+=[L('donepaint'),'add sp,sp,#0x20']
c+=lines('bl @0x14962a0;b {end}')+[L('fail'),'mov w0,#0',L('end')]+lines('ldp x23,x24,[sp,#0x30];ldp x21,x22,[sp,#0x20];ldp x19,x20,[sp,#0x10];ldp x29,x30,[sp],#0x40;ret')
# Preview only for the selected person, never while story events are running.
for tag in ['mv','ft']:
 if tag=='mv':c+=entry(0x7effa8,'add x1,x24,#0x570',tag)
 else:c+=[L(tag)]
 c+=lines(scene+f'cbz x12,{{{tag}off}};ldrb w13,[x12,#0xf3];and w13,w13,#0x7f;cbz w13,{{{tag}off}};adrp x14,0x2273000;ldr x14,[x14,#0x900];cbnz x14,{{{tag}off}};ldr x14,[x19,#0x18];ldr w14,[x14,#0x570];ldr w12,[x12,#0xf4];cmp w14,w12;b.ne {{{tag}off}}')
 if tag=='mv':c+=lines('cmp w13,#1;mov w8,#1;cinc w8,w8,ne;b @0x7effbc')+[L('mvoff'),'add x1,x24,#0x570','b @0x7effac']
 else:c+=['str w13,[sp,#0x10]',L('ftoff'),'adrp x8,0x2273000']
# A gap-chain branch can follow FTv, and remains in place.
c+=['b @%#x'%(ftv+4)]
# Use only verified padding after a terminating instruction, as in duel_code.
import numpy as np
G=make_gaps2(gapasm)(0,0)
used=gapasm.used()
words=np.frombuffer(mem[:0x1a40000],'<u4')
z=np.diff(np.r_[0,(words==0).astype('i1'),0])
for a,e in zip(np.where(z==1)[0],np.where(z==-1)[0]):
 n=int(e-a);a=int(a)*4
 if not (0x100000<a and 4<=n<=7) or any(i in used for i in range(a,a+n*4)):continue
 prev=next(md.disasm(bytes(mem[a-4:a]),a-4),None)
 if prev and prev.mnemonic in ('ret','retab','b','br'):
  G.G.append(a);G.cap[a]=n
# Use a dense window so all conditional branches remain in range.
G.G.sort()
right=0
free=0
for left,a in enumerate(G.G):
 while right<len(G.G) and G.G[right]-a<0xf0000:
  free+=G.cap[G.G[right]]-1
  right+=1
 if free>=len(c):
  G.G=G.G[left:right]
  break
 free-=G.cap[a]-1
else:raise ValueError(('No contiguous branch window',len(c),len(G.G)))
labels,code=G.assemble(c)
for a,k in hooks.items():code[a]=b(a,labels[k],k=='open')
code[ftv]=b(ftv,labels['ft'])
code[0x149d874]=asm('ret')
assert set(code)&set(r)=={ftv}
for a,w in code.items():r[a]=struct.pack('<I',w)
buf=b'IPS32'+b''.join(struct.pack('>IH',a+256,len(v))+v for a,v in sorted(r.items()))+b'EEOF'
dest=out/'Mods/exefs'/path.name
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_bytes(buf)
(out/'labels.json').write_text(json.dumps(labels))
(out/'written.json').write_text(json.dumps(sorted(a+256 for a in code)))
print('preview',len(code),'words',hex(ftv))
