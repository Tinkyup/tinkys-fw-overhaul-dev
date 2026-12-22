"""Stage the % unit-stat change (p1rec/unit_pct_data.py) on top of the current stage (like stage_jobintro.py).

Copies the latest stage into a new unitpct-* stage, runs the script on its Mods/romfs (Skill.bin and Skill.msbt in
every language) and rewrites those romfs.csv rows. No code changes: the stack and minimum +1 patches are already in
the pack. The previous stage is left untouched. Run package.py and update.py afterwards."""
from common import *
import csv,shutil,subprocess,tempfile
def stage():
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and not prior.name.startswith('unitpct-')
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    new=Path(tempfile.mkdtemp(prefix='unitpct-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and not d.name.startswith('before-'):shutil.copytree(d,new/d.name)
    subprocess.run([sys.executable,'-B',str(root/'p1rec/unit_pct_data.py'),str(new/'Mods/romfs'),'--backup',str(new/'before-unitpct')],check=True)
    changed=0
    for r in rows[1:]:
        if r[0]=='Mods' and (r[1]=='romfs/GameData/Skill.bin' or r[1].startswith('romfs/Msg/') and r[1].endswith('/Skill.msbt.zst')):
            assert r[-1]==sha(decode((prior/'Mods'/r[1]).read_bytes())),r[1]
            r[-1]=sha(decode((new/'Mods'/r[1]).read_bytes()));changed+=1
    assert changed==1+len(list((new/'Mods/romfs/Msg').glob('*/Skill.msbt.zst')))
    us,uk=((new/'Mods/romfs/Msg'/x/'Skill.msbt.zst').read_bytes() for x in ('USen','EUen'))
    assert decode(us)==decode(uk)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',changed,'files. Saved previous stage',prior.name,flush=True)
if __name__=='__main__':stage()
