"""Build an isolated, disabled native Growth Method candidate for offline tests.
The final slider port must compose the three input handlers with kinds 68/69.
"""
from common import *
from sites import text_segment
from tables12 import IsFile,Schema,values
from resources import msbtx
from growth_hooks import items,assemble

dest=work/(work/'latest.txt').read_text().strip()/'Mods/romfs'
reward=IsFile((dest/'GameData/Reward.bin').read_bytes())
idx=next(j for j,s in enumerate(Schema(reward).inst) if s['name']=='因果報酬')
rows=values(reward,idx)
modes=['MATID_FWGrowth'+s for s in ('Fixed','Mixed','Random')]
assert rows[5][0]=='10章以降' and [r[1][1] for r in rows[5:8]]==modes
assert [r[1][3] for r in rows[:8]]==['1']*5+['70']*3
for lang in ['CNzh','USen','EUen']:
    m,_=msbtx.load(str(dest/'Msg'/lang/'Achievement.msbt.zst'))
    for label in modes+['MATID_Reward_FWGrowth','MATID_H_Reward_FWGrowth']:
        assert m.texts[m.labels[label]].rstrip(b'\0')
os.chdir(root/'exefs')
import gapasm
text=text_segment(native).tobytes()
gapasm.mem=bytearray(text)
# Isolated prototype. Reallocate in the combined native build.
occupied=globals().get('occupied',set())
gapasm.used=lambda:occupied
data=(root/'deliver195/patch12/seg12').read_bytes()
ro=(root/'deliver195/patch12/seg11').read_bytes()
nso=(native/'exefs/main').read_bytes()
for j,s in enumerate((ro,data),1):
    assert hashlib.sha256(s).digest()==nso[160+32*j:192+32*j]
vt=data.index(struct.pack('<Q',0x1992b80))-25*8
assert [struct.unpack_from('<Q',data,vt+8*j)[0] for j in [27,39,40,55]]==[0x19935a0,0x875060,0x875070,0x1993870]
assert struct.unpack_from('<Q',data,0x4cdb0)[0]==0x1a76000+ro.index('10章以降'.encode()+b'\0')
# Confirm the patched instructions and native RNG globals.
for a,ins in [(0x1994010,'adrp x8, #0x21b0000'),(0x1994e50,'mov w0, w22'),(0x1992ba0,'adrp x22, #0x2278000'),(0x19935bc,'ldrb w20, [x0, #0x60]'),
              (0x19938f4,'mov w0, w22'),(0x6e27b0,'cbz x8, #0x6e27f0'),
              (0x8ceb4c,'ldr w19, [x0, #0x1c0]'),(0x8b79a4,'adrp x8, #0x21b0000'),
              (0x8b79ac,'ldr x8, [x8, #0xc40]'),(0x19938c4,'ldr x8, [x26, #0x750]')]:
    i=next(gapasm.md.disasm(text[a:a+4],a))
    assert i.mnemonic+' '+i.op_str==ins,hex(a)
targets={
    '0x2238000':'0x2278000','#0x620':'#0x750','0x220a000':'0x224a000',
    '0x719980':'0x719c00','0x19658c0':'0x1994d80','#0x150':'#0x170',
    '0x1965380':'0x1994840','0x19643a0':'0x1993870','0x19640bc':'0x199357c',
    '0x1964100':'0x19935c0','0x19642a4':'0x1993798','0x1964428':'0x19938f8',
    '0x9ec300':'0x9edce0','0x1964860':'0x1993d30',
    '0x1965994':'0x1994e54',
    '0x15915b0':'0x15ab7b0','0x19659fc':'0x1994ecc','0x19659f4':'0x1994ec4','0x6e26ec':'0x6e27cc',
    '0x6e26d4':'0x6e27b4','0x6e2710':'0x6e27f0','0x8ce650':'0x8ceb50',
    '0x21a6000':'0x21e6000','0x1a41ed0':'0x1a72740','0x1a41ee0':'0x1a72750',
    '0x216a000':'0x21b0000','#0xf10':'#0xc40'}
code=items.copy()
for a,b in targets.items():
    assert any(a in s for s in code)
    code=[s.replace(a,b) if isinstance(s,str) else s for s in code]
# Direct calls on unrelated kinds expose vtable stubs to the recompiler.
code += [('L','A'),'ldrb w8,[x0,#0x60]','cmp w8,#70','b.eq {Confirm}',
         'mov x19,x0','bl {Plus}','mov x0,x19','bl {Minus}','mov x0,x19',
         'adrp x22,0x2278000','b @0x1992ba4']
for name,action in [('Plus','Right'),('Minus','Left')]:
    code += [('L',name),'ldrb w8,[x0,#0x60]','cmp w8,#70','b.eq {'+action+'}','mov w0,wzr','ret']
# Kind 70 cycles at the last tier. Use the native true epilogue.
assert struct.unpack_from('<Q',data,vt+0x1d0)[0]==0x1994520
for a,ins in [(0x1994538,'ldrb w20, [x0, #0x60]'),(0x1994738,'mov w0, #1')]:
    i=next(gapasm.md.disasm(text[a:a+4],a))
    assert i.mnemonic+' '+i.op_str==ins
code += [('L','Selectable'),'ldrb w20,[x0,#0x60]','cmp w20,#70',
         'b.ne {TierCheck}','b @0x1994738',('L','TierCheck'),'b @0x199453c']
shared=globals().get('shared',{})
if shared:
    for name,addr in shared.items():
        code += [('L','Check'+name),'cmp w8,#70','b.eq {'+name+'}','cmp w8,#68',f'b @{addr:#x}']
labels,words=assemble(code,gapasm)
hooks={0x1994538:'Selectable',0x1994e50:'Hint',0x1992ba0:'A',0x19935bc:'Toggle',0x19938f4:'Draw',0x6e27b0:'Level',0x8ceb4c:'Seed'}
if shared:
    hooks.pop(0x1992ba0)
    hooks.update({addr-4:'Check'+name for name,addr in shared.items()})
for a,name in hooks.items():words[a]=gapasm.b(a,labels[name])
table=struct.unpack_from('<I',nso,0x34)[0]+vt
if not shared:
    for j,name in [(39,'Plus'),(40,'Minus')]:words[table+j*8]=labels[name]
out=work/('shared-growth' if shared else 'growth')
out.mkdir(exist_ok=True)
patch=out/(build.ljust(64,'0')+'.ips.disabled')
patch.write_bytes(b'IPS32'+b''.join(struct.pack('>IH',a+256,4)+struct.pack('<I',v) for a,v in sorted(words.items()))+b'EEOF')
print('Native Growth Method',len(words),'words. Reward row checked.',patch)
