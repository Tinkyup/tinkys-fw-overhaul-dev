"""Stage Nomved as a recruit and the recruit switches of Lind and Nomved (2026-12-28; p1rec/nomved_data.py, nomved_text.py,
nomved_voice.py) on a copy of the latest stage, the way stage_encelite.py does it (new folder nomved-*).

Mods/romfs: the tables and texts of nomved_data.py, EUen = USen, his battle voice and perch cue. Outfit Unlock: his row in Costume_P2.bin,
which has one row per playable person (timeskip.py). Every other file stays as it is. Run relocate.py afterwards (recruit_gate.py and
link_voice.py change the Mods IPS), then the tests, package.py, update.py, setup_live.py. argv: expected latest stage name."""
import shutil,subprocess,tempfile
from stage_encelite import stage
from common import *
sys.path[:0]=[str(root/p) for p in ('work33','orpvoice')]
from sk import SK
import nomved_voice
PID,LIKE='PID_ノムヴェデ','PID_FW_リンド'
COSTUME='romfs/GameData/Costume_P2.bin'
def listing(d):return {p.relative_to(d).as_posix():p for p in d.rglob('*') if p.is_file()}
def costume(path):
    s=SK(str(path));assert PID not in s.rows and LIKE in s.rows
    before={k:[s.get(k,j) for j in range(len(s.F))] for k in s.rows}
    s.clone(LIKE,PID);s.save(str(path));t=SK(str(path))
    assert {k:[t.get(k,j) for j in range(len(t.F))] for k in t.rows}=={**before,PID:before[LIKE]}
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]):r for r in rows[1:]}
    with tempfile.TemporaryDirectory() as t:      # on the container's own disk: many small rewrites
        t=Path(t);top=t/'romfs'
        for d in ('GameData','Msg/USen','Msg/CNzh','Script','Sound'):
            if (prior/'Mods/romfs'/d).is_dir():shutil.copytree(prior/'Mods/romfs'/d,top/d)
        for script,args in (('nomved_data.py',[top,'--backup',t/'bak']),('nomved_check.py',[top,t/'bak'])):
            subprocess.run([sys.executable,'-B',root/'p1rec'/script,*args],check=True)
        nomved_voice.write(top,old/'romfs/Sound')
        put={}
        for rel,p in listing(top).items():
            q=prior/'Mods/romfs'/rel;b=p.read_bytes()
            if q.is_file() and q.read_bytes()==b:continue
            put['Mods','romfs/'+rel]=b
            if rel.startswith('Msg/USen/'):
                uk=rel.replace('USen','EUen');assert decode((prior/'Mods/romfs'/uk).read_bytes())==decode(q.read_bytes()),uk
                put['Mods','romfs/'+uk]=b
        c=t/'Costume_P2.bin';shutil.copy2(prior/'Outfit Unlock'/COSTUME,c);costume(c);put['Outfit Unlock',COSTUME]=c.read_bytes()
    for key in put:
        assert key in have or 'Nom0' in key[1] and not ancestor(key[1]).exists() and not (native/key[1]).exists(),key
    stage(expect,'nomved-')
    new=work/(work/'latest.txt').read_text().strip()
    for (folder,rel),b in put.items():
        p=new/folder/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        if (folder,rel) in have:have[folder,rel][-1]=sha(decode(b))
        else:rows.append([folder,rel,'Nomved battle voice','-','-','-',sha(decode(b))])
    for folder in ('Mods','Outfit Unlock'):
        a,b=listing(prior/folder),listing(new/folder)
        differ={(folder,q) for q in b if q not in a or a[q].read_bytes()!=b[q].read_bytes()}
        assert a.keys()<=b.keys() and differ=={k for k in put if k[0]==folder},differ^{k for k in put if k[0]==folder}
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files changed or added',flush=True)
if __name__=='__main__':main(sys.argv[1])
