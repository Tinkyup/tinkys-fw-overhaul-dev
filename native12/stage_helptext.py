"""Stage the help-text line breaks and approved shorter wording on the current stage (like stage_unitpct.py).

Runs p1rec/help_wrap.py, then p1rec/help_shorten.py --apply, on a copy of the latest stage (Skill and Item msbt; USen, EUen,
CNzh) and rewrites those romfs.csv rows. Run relocate.py afterwards (textsize.py, the
English text size, is code), then package.py, update.py and setup_live.py."""
from common import *
import csv,os,shutil,subprocess,tempfile
def stage():
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and not prior.name.startswith('helptext-')
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    new=Path(tempfile.mkdtemp(prefix='helptext-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and not d.name.startswith('before-'):shutil.copytree(d,new/d.name)
    if (prior/'before-jobintro').is_dir():shutil.copytree(prior/'before-jobintro',new/'before-jobintro') # test_jobintro.py reads it
    for script,extra in (('help_wrap.py',[]),('help_shorten.py',['--apply'])):
        subprocess.run([sys.executable,'-B',str(root/'p1rec'/script),str(new/'Mods/romfs'),'--backup',str(new/'before-helptext')]+extra,check=True)
    want={'romfs/Msg/%s/%s.msbt.zst'%(l,n) for l in ('USen','EUen','CNzh') for n in ('Skill','Item')}
    changed=0
    for r in rows[1:]:
        old,now=((d/'Mods'/r[1]) for d in (prior,new))
        if r[0]!='Mods' or r[1] not in want:continue
        assert r[-1]==sha(decode(old.read_bytes())),r[1]
        r[-1]=sha(decode(now.read_bytes()));changed+=1
    assert changed==len(want)
    for n in ('Skill','Item'):
        us,uk=((new/'Mods/romfs/Msg'/l/(n+'.msbt.zst')).read_bytes() for l in ('USen','EUen'))
        assert decode(us)==decode(uk)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',changed,'files. Saved previous stage',prior.name,flush=True)
if __name__=='__main__':stage()
