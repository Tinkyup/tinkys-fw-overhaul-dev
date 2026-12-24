"""Stage the ship map fix (2026-12-23: twelve enemy slots on EC_船上_2 and EC_船上_4, sea-safe groups there) on a copy of
the latest stage, like stage_part3groups.py.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new
shipslots-* stage, runs p1rec/ship_slots_data.py (Dispos/Tr022E_2.bin, Tr022E_4.bin) and p1rec/part3_mix_data.py (Gmap.bin,
built from p1rec/bak_part3mix) on its Mods/romfs, rewrites those romfs.csv rows and points latest.txt at the new stage.
Run relocate.py afterwards; no code changes, so the Mods IPS must keep its records. Then the tests, package.py, update.py.
argv: expected latest stage name."""
from common import *
import shutil,subprocess,tempfile
RELS=['romfs/GameData/%s.bin'%n for n in ('Dispos/Tr022E_2','Dispos/Tr022E_4','Gmap')]
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hits={r[1]:r for r in rows[1:] if r[0]=='Mods' and r[1] in RELS};assert sorted(hits)==RELS
    for q,hit in hits.items():assert hit[-1]==sha(decode((prior/'Mods'/q).read_bytes())),q
    new=Path(tempfile.mkdtemp(prefix='shipslots-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    keep=new/'before-shipslots';keep.mkdir()
    for q in RELS:shutil.copy2(prior/'Mods'/q,keep)
    for script,backup in (('ship_slots_data',keep),('part3_mix_data',root/'p1rec/bak_part3mix')):
        subprocess.run([sys.executable,'-B',str(root/f'p1rec/{script}.py'),str(new/'Mods/romfs'),'--backup',str(backup)],check=True)
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(prior)==files(new)
    differ={q for q in files(new) if (prior/q).read_bytes()!=(new/q).read_bytes()}
    assert differ=={'Mods/'+q for q in RELS},differ
    for q,hit in hits.items():hit[-1]=sha(decode((new/'Mods'/q).read_bytes()))
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',sorted(differ),'. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
