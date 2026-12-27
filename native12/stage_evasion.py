"""Stage the flat Evasion rates (p1rec/evasion_rate.py) on top of the current stage (like stage_unitpct.py).

Copies the latest stage into a new evasion-* stage, runs the script on its Mods/romfs (Skill.bin, and Skill_P2.bin if it has
the rows) and rewrites those romfs.csv rows. No code and no text changes. The previous stage is left untouched. Run
package.py and update.py afterwards; no Set up needed."""
from common import *
import csv,shutil,subprocess,tempfile
def stage():
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and not prior.name.startswith('evasion-')
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    new=Path(tempfile.mkdtemp(prefix='evasion-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and not d.name.startswith('before-'):shutil.copytree(d,new/d.name)
    subprocess.run([sys.executable,'-B',str(root/'p1rec/evasion_rate.py'),str(new/'Mods/romfs'),'--backup',str(new/'before-evasion')],check=True)
    if (prior/'before-jobintro').is_dir():shutil.copytree(prior/'before-jobintro',new/'before-jobintro') # test_jobintro.py reads it
    changed=[]
    for p in sorted((new/'Mods').rglob('*')):
        rel=p.relative_to(new/'Mods').as_posix()
        if p.is_file() and p.read_bytes()!=(prior/'Mods'/rel).read_bytes():changed.append(rel)
    assert changed and set(changed)<={'romfs/GameData/Skill.bin','romfs/GameData/Skill_P2.bin'},changed
    for rel in changed:
        r,=[r for r in rows[1:] if r[0]=='Mods' and r[1]==rel]
        assert r[-1]==sha(decode((prior/'Mods'/rel).read_bytes())),rel
        r[-1]=sha(decode((new/'Mods'/rel).read_bytes()))
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',changed,'Saved previous stage',prior.name,flush=True)
if __name__=='__main__':stage()
