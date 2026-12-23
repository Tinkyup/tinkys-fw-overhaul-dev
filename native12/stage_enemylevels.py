"""Stage the two enemy level fixes (2026-12-23) on a copy of the latest stage, like stage_demo_ground.py.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new
enemylevels-* stage, runs p1rec/paralogue_offset_base.py on its Mods/romfs (Person.bin only), rewrites that romfs.csv
row and points latest.txt at the new stage. Run relocate.py afterwards (it writes the stage's Candidates with
skirmish_relevel.py's words), then test_skirmish_relevel.py and the other tests, package.py, update.py, setup_live.py.
argv: expected latest stage name."""
from common import *
import shutil,subprocess,tempfile
REL='romfs/GameData/Person.bin'
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit,=[r for r in rows[1:] if r[:2]==['Mods',REL]]
    assert hit[-1]==sha(decode((prior/'Mods'/REL).read_bytes()))
    new=Path(tempfile.mkdtemp(prefix='enemylevels-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    subprocess.run([sys.executable,'-B',str(root/'p1rec/paralogue_offset_base.py'),str(new/'Mods/romfs'),'--backup',str(new/'before-enemylevels')],check=True)
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(prior)==files(new)
    differ={q for q in files(new) if (prior/q).read_bytes()!=(new/q).read_bytes()}
    assert differ=={'Mods/'+REL},differ
    hit[-1]=sha(decode((new/'Mods'/REL).read_bytes()))
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',sorted(differ),'. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
