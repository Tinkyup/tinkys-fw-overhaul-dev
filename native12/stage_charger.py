"""Stage Charger's Prt+15 (charger.py, Skill_P0.bin) on a copy of the latest stage, like stage_portfix.py.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new charger-*
stage, adds the file and its romfs.csv row and points latest.txt at the new stage. Run relocate.py afterwards; no code
changes. Then the tests, package.py, update.py.
argv: expected latest stage name."""
from common import *
import shutil,tempfile
import charger
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    assert not any(r[1]==charger.REL for r in rows[1:]) and not (prior/'Mods'/charger.REL).exists()
    new=Path(tempfile.mkdtemp(prefix='charger-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    charger.expand(new,rows)
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(new)-files(prior)=={'Mods/'+charger.REL} and files(prior)<=files(new)
    assert all((prior/q).read_bytes()==(new/q).read_bytes() for q in files(prior))
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Added',charger.REL,'. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
