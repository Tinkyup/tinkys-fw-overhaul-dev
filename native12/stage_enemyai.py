"""Stage the approved enemy arts, potions and captains' battalions (p1rec/enemy_ai_pass4.py) on the current stage (like
stage_helptext.py). Changes GameData/Dispos and Person.bin only; DispoN (Original Difficulty) must stay as it is.

Stops if the 1.2 tables lead to another list than the one the owner approved (p1rec/enemy_ai_pass4_approved.json), or if an
Original Difficulty row could use one of the new arts. No code changes. Run package.py and update.py afterwards."""
from common import *
import csv,json,shutil,subprocess,tempfile
from isfile import IsFile
from isschema import Schema
from dump import cell
def rows(path):
    k=IsFile(path.read_bytes());s=Schema(k);t=s.types[s.inst[0]['type']];f={x[0]:x for x in t['fields']}
    if '攻撃' not in f:return
    for lo,nm in k.labels:
        try:n=struct.unpack_from('<H',k.data,lo+18)[0];slot=k.target(lo+32)
        except Exception:continue
        if not slot or slot[0]!='d' or (nm if isinstance(nm,str) else k.pstr(nm))=='配置':continue
        for i in range(n):yield {x:cell(k,slot[1]+t['rs']*i,f[x]) for x in ('個人','軍','攻撃')}
def vanilla(folder):
    """1.2 GameData over update 131072 over the base game."""
    out=folder/'GameData'
    for src in (base,old,native):
        d=src/'romfs/GameData'
        for p in [*d.glob('*.bin'),*d.glob('Dispos/*.bin')]:
            q=out/p.relative_to(d);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
    return out
def stage():
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and not prior.name.startswith('enemyai-')
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:table=list(csv.reader(f))
    new=Path(tempfile.mkdtemp(prefix='enemyai-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and not d.name.startswith('before-'):shutil.copytree(d,new/d.name)
    if (prior/'before-jobintro').is_dir():shutil.copytree(prior/'before-jobintro',new/'before-jobintro') # test_jobintro.py reads it
    before=new/'before-enemyai'
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable,'-B',str(root/'p1rec/enemy_ai_pass4.py'),str(new/'Mods/romfs'),'--backup',str(before),
            '--vanilla',str(vanilla(Path(tmp))),'--log',str(new/'enemyai-log.json'),'--report',str(new/'enemyai-report.json')],check=True)
    got,want=(json.loads(p.read_text()) for p in (new/'enemyai-report.json',root/'p1rec/enemy_ai_pass4_approved.json'))
    for k in want:
        if got[k]!=want[k]:raise SystemExit('Not the approved list: %s\n%s\n%s'%(k,str(got[k])[:2000],str(want[k])[:2000]))
    data=new/'Mods/romfs/GameData'
    clash={r['個人'] for p in (data/'DispoN').glob('*.bin') for r in rows(p) if r['軍']==1 and 'Arts' in (r['攻撃'] or '')}&set(got['arts'])
    assert not clash,clash
    changed=[]
    for r in table[1:]:
        if r[0]!='Mods' or r[-1]=='-':continue # '-': the 1.2 file is used, nothing staged
        a,b=(d/'Mods'/r[1] for d in (prior,new))
        if not r[1].startswith('romfs/GameData/'):continue
        a,b=a.read_bytes(),b.read_bytes()
        if a==b:continue
        assert r[1]=='romfs/GameData/Person.bin' or r[1].startswith('romfs/GameData/Dispos/'),r[1]
        assert r[-1]==sha(decode(a)),r[1]
        r[-1]=sha(decode(b));changed.append(r[1])
    files={str(p.relative_to(new/'Mods')) for p in data.rglob('*') if p.is_file()}
    assert files=={str(p.relative_to(prior/'Mods')) for p in (prior/'Mods/romfs/GameData').rglob('*') if p.is_file()}
    differ={f for f in files if (prior/'Mods'/f).read_bytes()!=(new/'Mods'/f).read_bytes()}
    assert differ==set(changed),differ^set(changed)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(table)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',len(changed),'files. Saved previous stage',prior.name,flush=True)
if __name__=='__main__':stage()
