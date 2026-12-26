"""Check an installed native build against ObeliskChamber's mod loading rules."""
from common import *
import re,json
if not __debug__:raise RuntimeError("Live audit requires Python assertions")
oc=game/'ObeliskChamber-0.2.0'
mods=oc/'mods'
proof=work/'proof'
manifest_bytes=(work/'manifest.csv').read_bytes()
manifest={r['File']:r['SHA256'] for r in csv.DictReader(manifest_bytes.decode('utf-8-sig').splitlines())}
paths=set()
writes={}
modules=set()
records=0
# ObeliskChamber 0.5.1 (2026-12-23 update) bundles the Trinity Core plugin into the mods folder. These exact paths are
# Obelisk's own, not the pack's: they are listed separately and must be the only files outside the manifest.
OBELISK_OWN={'.trinity-bundled','TrinityCore/.nxp-settings.ini','TrinityCore/LICENSE','TrinityCore/README.md',
             'TrinityCore/exefs/Trinity.dll','TrinityCore/plugin.json'}
# Followers Follow, somebody else's mod ported to 1.2.0 for the owner's PC only (CHANGES.md, 2026-12-25). Never package it.
LOCAL_ONLY={'Followers Follow/exefs/FollowersFollow.dll','Followers Follow/exefs/FollowersFollow.sites',
            'Followers Follow/settings.ini'}
_found={str(p.relative_to(mods)) for p in mods.rglob('*') if p.is_file()}
_pack=_found-OBELISK_OWN-LOCAL_ONLY
assert _pack==manifest.keys(),(sorted(_pack-manifest.keys())[:20],sorted(manifest.keys()-_found)[:20])
assert not (OBELISK_OWN|LOCAL_ONLY)&manifest.keys()
print('Local only, never packaged:',sorted(_found&LOCAL_ONLY))
print("Obelisk's own files in the mods folder (not the pack's):",sorted(_found&OBELISK_OWN))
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
patched=(proof/'mod_patched.txt').read_text()
for line in patched.splitlines():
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
    exe_hash=sha((oc/'ObeliskChamber.exe').read_bytes())
    print('Applied modules verified. Executable SHA256',exe_hash)

    # The next stage replaces the working ledgers. Retain the exact manifest
    # and compiler evidence from each completed check outside the pack.
    from datetime import datetime, timezone
    import tempfile
    history=work/'history'
    history.mkdir(exist_ok=True)
    now=datetime.now(timezone.utc)
    summary=dict(checked_utc=now.isoformat(),main_id=build,files=len(manifest),
                 romfs_paths=len(paths),modules=len(modules),records=records,
                 patched_bytes=byte_count,reserved_sites=len(reserved),
                 executable_sha256=exe_hash,
                 manifest_sha256=sha(manifest_bytes),
                 scope='Installed bytes and compiler evidence only')
    evidence=[work/n for n in ('manifest.csv','proof/module_main.cpp','proof/mod_patched.txt')]
    # Only the manifest and compiler proof above were audited. Other CSVs
    # are workspace context and can be older than the installed build.
    evidence.extend(work/n for n in ('romfs.csv','overlay.csv','layers.csv','p2-keys.csv',
        'coverage.csv','relocations.csv','extra-words.csv','native-skills.csv',
        'hook-context.csv','branch-check.csv','page-check.csv') if (work/n).is_file())
    with tempfile.NamedTemporaryFile(dir=history) as tmp:
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('audit.json',json.dumps(summary,indent=2))
            for p in evidence:z.write(p,p.relative_to(work))
        with zipfile.ZipFile(tmp) as z:
            assert z.testzip() is None
            assert sha(z.read('manifest.csv'))==summary['manifest_sha256']
            assert z.read('proof/mod_patched.txt').decode().splitlines()==patched.splitlines()
            assert z.read('proof/module_main.cpp').decode().replace('\r\n','\n')==compiled
        out=history/(now.strftime('%Y%m%dT%H%M%S%fZ')+'-'+build[:8]+'.zip')
        # Link only the completed archive. TemporaryFile cleans up its name.
        os.link(tmp.name,out)
    print('Local audit history',out)
