"""131072. Apply after the enemy sliders, before package_preview12.
All paths leave the normal unit seed update and native stat processing intact.
"""
import json, os, struct, sys, shutil
from pathlib import Path
base = Path('/home/claude')
bk = base/'p1rec/bak_growthmethod'
bk.mkdir(exist_ok=True)
ips = next((base/'out143/04007EF01F8AE000/Mods/exefs').glob('*.ips'))
if not (bk/'base.ips').exists(): shutil.copy(ips,bk/'base.ips')
os.chdir(base/'exefs')
sys.path.insert(0,os.getcwd())
import gapasm, fwsw

def parse(d):
    assert d.startswith(b'IPS32')
    p, rs = 5, {}
    while d[p:p+4] != b'EEOF':
        a,n = struct.unpack_from('>IH',d,p)
        assert n and a not in rs
        rs[a] = d[p+6:p+6+n]
        p += 6+n
    return rs

rs = parse(ips.read_bytes())
old = parse((bk/'base.ips').read_bytes())
written = bk/'written.json'
previous = json.loads(written.read_text()) if written.exists() else []
for a in previous:
    if a in old: rs[a] = old[a]
    else: rs.pop(a,None)
raw = b'IPS32'+b''.join(struct.pack('>IH',a,len(v))+v for a,v in sorted(rs.items()))+b'EEOF'
used = gapasm.used((str(ips), raw))
gapasm.used = lambda: used
from growth_hooks import items, assemble
items = items.copy()
hooks = {0x1965990:'Hint',0x19640fc:'Toggle',0x1964424:'Draw',0x6e26d0:'Level',0x8ce64c:'Seed'}
for a,name in [(0x19791f4,'Confirm'),(0x196c470,'Right'),(0x19716a8,'Left')]:
    assert rs[a+256] == struct.pack('<I',gapasm.asm('cmp w8,#68'))
    hooks[a] = 'Check'+name
    items += [('L',hooks[a]),'cmp w8,#70','b.eq {'+name+'}','cmp w8,#68','b @%#x'%(a+4)]
# Native +1D0 chooses DisableDefault when there is no higher tier.
# This one row is a cyclic selector. Return through the original epilogue.
assert gapasm.mem[0x1965078:0x196507c] == struct.pack('<I',gapasm.asm('ldrb w20,[x0,#0x60]'))
hooks[0x1965078]='Selectable'
items += [('L','Selectable'),'ldrb w20,[x0,#0x60]','cmp w20,#70',
          'b.ne {TierCheck}','b @0x1965278',('L','TierCheck'),'b @0x196507c']
labels,code = assemble(items,gapasm)
for a,name in hooks.items():
    if not name.startswith('Check'): assert not used.intersection(range(a,a+4))
    code[a] = gapasm.b(a,labels[name])
for a,w in code.items(): rs[a+256] = struct.pack('<I',w)
result = b'IPS32'+b''.join(struct.pack('>IH',a,len(v))+v for a,v in sorted(rs.items()))+b'EEOF'
assert parse(result) == rs
before = parse(raw)
assert {a for a in before if before[a] != rs.get(a)} == {a+256 for a in (0x19791f4,0x196c470,0x19716a8)}
written.write_text(json.dumps(sorted(a+256 for a in code)))
ips.write_bytes(result)
print('Growth Method',len(code),'words',hex(labels['Read']))
