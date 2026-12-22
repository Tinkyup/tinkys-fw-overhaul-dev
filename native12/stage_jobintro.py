"""Stage the random title demo table on top of the current stage (like stage_battle_preview.py).

Copies the latest stage into a new jobintro-* stage, replaces Mods JobIntro.bin with
jobintro_table.build and rewrites its romfs.csv row. Run relocate.py afterwards so the
new stage's Candidates hold the code. The previous stage is left untouched."""
from common import *
import csv,shutil,tempfile
import jobintro_table
def stage(fresh=False):
    """fresh: once the stage is installed, rebuild the table in a new stage (the installed one stays as the backup)."""
    oc=game/'ObeliskChamber-0.2.0'
    latest=work/'latest.txt'
    old=work/latest.read_text().strip()
    assert old.resolve().parent==work.resolve()
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    staged='random title demo' in ' '.join(r[2] for r in rows[1:])
    if staged and fresh:
        new=Path(tempfile.mkdtemp(prefix='jobintro-',dir=work))
        print('Stage',new,flush=True)
        for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
        shutil.copytree(oc/'save',new/'before-save')
        for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock','before-jobintro'):shutil.copytree(old/name,new/name)
        latest.write_text(new.name+'\n')
        print('Saved previous stage',old.name,flush=True)
        old=new
    if staged:
        # Rebuild the table from the stage's own backup.
        rel='romfs/GameData/JobIntro.bin'
        raw=(old/'before-jobintro'/rel).read_bytes()
        [i]=[i for i,r in enumerate(rows) if r[:2]==['Mods',rel]]
        out,info=jobintro_table.build(raw,old/'Mods/romfs/GameData')
        (old/'Mods'/rel).write_bytes(out)
        rows[i][-1]=sha(out)
        for q in (old/'preview-romfs.csv',work/'romfs.csv'):
            with q.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
        print('Rebuilt',old.name,info['groups'],flush=True)
        return info
    new=Path(tempfile.mkdtemp(prefix='jobintro-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    shutil.copytree(oc/'save',new/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):shutil.copytree(old/name,new/name)
    ledger=[tuple(r) for r in rows[1:]]
    info=jobintro_table.expand(new,ledger)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([rows[0],*ledger])
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Saved previous stage',old.name,flush=True)
    return info
if __name__=='__main__':stage('fresh' in sys.argv[1:])
