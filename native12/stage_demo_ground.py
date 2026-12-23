"""Stage the title demo ground fix (jobintro.py GROUND, 2026-12-23: units rising out of the ground on some demo
maps) on a copy of the latest stage, like stage_helptext.py.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new
demoground-* stage and points latest.txt at it. Run relocate.py afterwards (it writes the stage's Candidates with
the new hook), then `stage_demo_ground.py table <stage>` (JobIntro.bin with the two camera spots, romfs.csv row),
verify.py, test_jobintro.py, and at install package.py, update.py and setup_live.py (the main IPS changes).
argv: expected latest stage name, or `table` and the demoground stage."""
from common import *
import shutil,tempfile
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    new=Path(tempfile.mkdtemp(prefix='demoground-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and not d.name.startswith('before-'):shutil.copytree(d,new/d.name)
    if (prior/'before-jobintro').is_dir():shutil.copytree(prior/'before-jobintro',new/'before-jobintro')
    a={p.relative_to(prior).as_posix() for p in (prior/'Mods').rglob('*') if p.is_file()}
    b={p.relative_to(new).as_posix() for p in (new/'Mods').rglob('*') if p.is_file()}
    assert a==b and all((prior/q).read_bytes()==(new/q).read_bytes() for q in a)
    latest.write_text(new.name+'\n')
    print('Copied',len(a),'Mods files. Previous stage',prior.name,flush=True)

REL='romfs/GameData/JobIntro.bin'
def table(expect):
    """Rebuild the stage's JobIntro.bin with the two camera spots (jobintro_maps.CAMFIX). Stops unless latest.txt
    names the expected demoground stage, a build without those two entries gives its JobIntro.bin byte for byte, and
    only that file changes. Rewrites its romfs.csv row. Idempotent."""
    import csv,jobintro_maps,jobintro_table
    latest=work/'latest.txt';st=work/latest.read_text().strip()
    assert st.name==expect and st.name.startswith('demoground-'),(st.name,expect)
    raw=(st/'before-jobintro'/REL).read_bytes();cur=(st/'Mods'/REL).read_bytes()
    gd=st/'Mods/romfs/GameData'
    new,info=jobintro_table.build(raw,gd)
    if new==cur:print('Already staged',st.name);return
    keep={m:jobintro_maps.STANDFIX.pop(m) for m in jobintro_maps.CAMFIX}
    try:assert jobintro_table.build(raw,gd)[0]==cur,'the stage table is not the one without the camera spots'
    finally:jobintro_maps.STANDFIX.update(keep)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit=[r for r in rows[1:] if r[:2]==['Mods',REL]]
    assert len(hit)==1 and hit[0][-1]==sha(cur)
    hit[0][-1]=sha(new)
    shutil.copy2(st/'Mods'/REL,st/'before-camfix-JobIntro.bin')
    (st/'Mods'/REL).write_bytes(new)
    with (st/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(st/'preview-romfs.csv',work/'romfs.csv')
    print('groups',info['groups'],'; JobIntro.bin sha256',sha(new),flush=True)

if __name__=='__main__':(table if sys.argv[1:2]==['table'] else stage)(sys.argv[-1])
