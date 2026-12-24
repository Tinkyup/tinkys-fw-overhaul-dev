"""Stage the Charm match (charm_match.py), the battalions for every medal unit on foot (p1rec/star_battalions.py) and the 90%
monster match (adapt.py) on a copy of the latest stage, like stage_shipslots.py. Replaces stage_match90.py, which was not run.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new charm-*
stage, runs star_battalions.py on its Mods/romfs (30 GameData/Dispos files; DispoN must stay as it is), rewrites those
romfs.csv rows and points latest.txt at the new stage. Run relocate.py afterwards: against the previous stage the Mods IPS
changes one word to mov w9,#90, one to a branch (the first word of MA) and gains the charm_match.py words. Then the tests,
package.py, update.py, setup_live.py. argv: expected latest stage name."""
from common import *
import shutil,subprocess,tempfile
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    new=Path(tempfile.mkdtemp(prefix='charm-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    subprocess.run([sys.executable,'-B',str(root/'p1rec/star_battalions.py'),str(new/'Mods/romfs'),'--backup',str(new/'before-charm'),
        '--log',str(new/'star-battalions-log.json')],check=True)
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(prior)==files(new)
    differ=sorted(q[5:] for q in files(new) if (prior/q).read_bytes()!=(new/q).read_bytes())
    assert len(differ)==30 and all(q.startswith('romfs/GameData/Dispos/') for q in differ),differ
    hits={r[1]:r for r in rows[1:] if r[0]=='Mods' and r[1] in differ};assert sorted(hits)==differ
    for q,hit in hits.items():
        assert hit[-1]==sha(decode((prior/'Mods'/q).read_bytes())),q
        hit[-1]=sha(decode((new/'Mods'/q).read_bytes()))
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',len(differ),'files. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
