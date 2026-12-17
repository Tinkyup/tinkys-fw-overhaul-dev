"""Allow repeated non-shield accessories in manual and automatic equipment."""
from pathlib import Path
import json, os, struct, shutil
root = Path('/home/claude')
os.chdir(root/'exefs')
exec(Path('charge_nocam.py').read_text().split('HOOK=')[0])
ips = root/'out143/04007EF01F8AE000/Mods/exefs'/(bid+'.ips')
bak = root/'p1rec/bak_accessory_slots'
bak.mkdir(exist_ok=True)
if not (bak/'base.ips').exists():
    shutil.copyfile(ips, bak/'base.ips')
patch = {}
def replace(a, old, *words):
    data = struct.pack('<'+'I'*len(words), *words)
    assert mem[a:a+len(data)] == bytes.fromhex(old)
    patch[a+256] = data
    for i in md.disasm(data, a):
        print(hex(i.address), i.mnemonic, i.op_str)

# Only shields need the old slot cleared. 712d40 already checks bit zero.
replace(0x7154a0,'3f3500714101005401254139f30300aa24f6ff97c000f837684e208b093d40386900003629191f1209010039',
    asm('ldrb w1,[x8,#0x49]'),asm('cmp w9,#13'),asm('ccmp w1,#26,#0,eq'),
    bcond(0x7154ac,0x7154cc,1),asm('mov x19,x0'),b(0x7154b4,0x712d40,True),
    asm('tbnz w0,#31,20'),asm('add x8,x19,w0,uxtw #3'),asm('ldrb w9,[x8,#3]!'),
    asm('and w9,w9,#0xfe'),asm('strb w9,[x8]'))
# Replace the automatic pass's bookkeeping with a fresh shield lookup.
# Reuse the space after a successful equip. x20 is the inventory base.
replace(0x6df8bc,'e90240f9c802407938008052292140f9287968f8e93f40b9082541392801082ae83f00b9',
    asm('mov w24,#1'),b(0x6df8c0,0x6df8e0),
    asm('mov x0,x20'),asm('mov w1,#26'),b(0x6df8cc,0x712d40,True),
    asm('cmp w0,#0'),bcond(0x6df8d4,0x6df91c,11),b(0x6df8d8,0x6df8e0),asm('nop'))
replace(0x6df90c,'e93f40b9082541392825c81a48fe0737',
    asm('ldrb w8,[x8,#0x49]'),asm('cmp w8,#26'),bcond(0x6df914,0x6df8c4,0),asm('nop'))

def read(path):
    raw = path.read_bytes()
    assert raw.startswith(b'IPS32') and raw.endswith(b'EEOF')
    rec = {}
    p = 5
    while p < len(raw)-4:
        a,n = struct.unpack_from('>IH',raw,p)
        assert n and a not in rec
        rec[a] = raw[p+6:p+6+n]
        p += 6+n
    assert p == len(raw)-4
    return rec
rec = read(ips)
for a,v in patch.items():
    for k,d in rec.items():
        if k < a+len(v) and a < k+len(d):
            assert k == a and v == d, hex(k)
    rec[a] = v
data = b'IPS32'+b''.join(struct.pack('>IH',a,len(v))+v for a,v in sorted(rec.items()))+b'EEOF'
if ips.read_bytes()!=data:
    ips.write_bytes(data)
(bak/'written.json').write_text(json.dumps(sorted(patch))+'\n')
assert read(ips) == rec
before = read(bak/'base.ips')
print('Changed offsets vs first backup:',[hex(a) for a in rec if rec[a]!=before.get(a)])
