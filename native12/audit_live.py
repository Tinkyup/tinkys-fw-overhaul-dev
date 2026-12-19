"""Check an installed native build against ObeliskChamber's mod loading rules."""
from common import *
import re,json
oc=game/'ObeliskChamber-0.2.0'
mods=oc/'mods'
proof=work/'proof'
with (work/'manifest.csv').open(encoding='utf-8-sig') as f:
    manifest={r['File']:r['SHA256'] for r in csv.DictReader(f)}
paths=set()
writes={}
modules=set()
records=0
assert {str(p.relative_to(mods)) for p in mods.rglob('*') if p.is_file()}==manifest.keys()
for name,h in manifest.items():
    b=(mods/name).read_bytes()
    assert sha(b)==h,name
    if name in ('README.md','CHANGES.md') or name.startswith('Licenses/'):continue
    folder,kind,rel=name.split('/',2)
    assert not folder.startswith(('_','-','.'))
    if kind=='romfs':
        assert rel.lower() not in paths,rel
        paths.add(rel.lower())
        continue
    assert kind=='exefs' and rel==build.ljust(64,'0')+'.ips'
    assert b.startswith(b'IPS32')
    modules.add(folder)
    i=5
    while i<len(b)-4:
        p,n=struct.unpack_from('>IH',b,i)
        assert p>=256 and n in (1,4)
        for j,v in enumerate(b[i+6:i+6+n]):
            addr=p-256+j
            assert addr not in writes
            writes[addr]=v
        records+=1
        i+=6+n
    assert b[i:]==b'EEOF'
sites=(oc/'tools/build/recomp/games/fefw/builds'/build/'main.sites').read_text()
reserved={int(s,16)-0x7100000000 for s in re.findall(r'(?m)^(?:inline|entryhook|midhook|dynimm|patch|jtable)\s+(0x[\da-fA-F]+)',sites)}
assert reserved and not reserved.intersection(a&~3 for a in writes)
covered=set()
for line in (proof/'mod_patched.txt').read_text().splitlines():
    if line.startswith('#') or not line:continue
    a,b=map(lambda s:int(s,16),line.split())
    covered.update(range(a,b))
# Compiler marks the entire containing word for the one-byte text edit.
assert covered=={(a&~3)+j for a in writes for j in range(4)}
byte_count=len(writes)
staged='--building' in sys.argv
folder=oc/('build/exefs' if staged else 'exefs')
image=(folder/'main').read_bytes()
assert image[64:84].hex().upper()==build
for offset in (16,32,48):
    pos,addr,size=struct.unpack_from('<III',image,offset)
    for p in list(writes):
        if addr<=p<addr+size:assert image[pos+p-addr]==writes.pop(p),hex(p)
assert not writes
compiled=(proof/'module_main.cpp').read_text()
for pc in (0x194090c,0x19478f8):
    assert f'f_71{pc:08x}' in compiled
print(len(manifest),'files,',len(paths),'unique RomFS paths,',len(modules),'IPS modules,',records,'records,',byte_count,'bytes matched,',len(reserved),'reserved sites avoided, both menu callbacks compiled')
if not staged:
    result=(folder/'exefs_mods.txt').read_text(encoding='utf-8-sig').splitlines()
    entries=[line.split('\t') for line in result if line and not line.startswith('#')]
    assert all(r[0]=='applied' for r in entries) and {r[1] for r in entries}==modules,entries[:2]
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    print('Applied modules verified. Executable SHA256',sha((oc/'ObeliskChamber.exe').read_bytes()))
