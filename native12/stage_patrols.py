"""Stage the dungeon patrols (2026-12-26; p1rec/dungeon_patrols_data.py, patrols.py) on a copy of the latest stage, the way
stage_encelite.py does it (new folder patrols-*).

Every HubDispos/Dng_*.bin of the game (1.2 over 131072 over base) with patrols is written to the stage's Mods/romfs; the stage's own
file is the source where the mod already ships one (the chests). romfs.csv gets their rows. The originals the files were built from
stay in before-patrols; a stage that already has one uses those. Run relocate.py afterwards (the Mods IPS gets the patrols.py
words), then the tests (test_patrols.py), package.py, update.py, setup_live.py. argv: expected latest stage name."""
from common import *
import shutil
from stage_encelite import stage
sys.path[:0]=[str(root/'p1rec')]
import dungeon_patrols_data as D
REL='romfs/GameData/HubDispos/'
def main(expect):
    prior=work/expect;assert (work/'latest.txt').read_text().strip()==expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={r[1]:r for r in rows[1:] if r[0]=='Mods'}
    names=sorted({p.name for d in (base,old,native) for p in (d/REL).glob('Dng_*.bin')});assert names
    kept=prior/'before-patrols';source={}
    for n in names:
        q=prior/'Mods'/REL/n;p=native/REL/n
        if q.is_file():assert have[REL+n][-1]==sha(decode(q.read_bytes())),n
        p=kept/n if (kept/n).is_file() else q if q.is_file() else p if p.is_file() else ancestor(REL+n)
        source[n]=decode(p.read_bytes())
    person=prior/'Mods/romfs/GameData/Person.bin'
    stage(expect,'patrols-')
    new=work/(work/'latest.txt').read_text().strip();keep=new/'before-patrols';keep.mkdir()
    done=D.run(source,new/'Mods'/REL,person)
    for n in done:
        (keep/n).write_bytes(source[n]);digest=sha((new/'Mods'/REL/n).read_bytes())
        if REL+n in have:
            r=have[REL+n];r[-1]=digest
            if 'patrols' not in r[2]:r[2]+=' + dungeon patrols'
        else:rows.append(['Mods',REL+n,'dungeon patrols','-','-','-',digest])
    a,b=[{q.relative_to(s/'Mods').as_posix():q for q in (s/'Mods').rglob('*') if q.is_file()} for s in (prior,new)]
    differ={q for q in b if q not in a or a[q].read_bytes()!=b[q].read_bytes()}
    assert a.keys()<=b.keys() and differ<={REL+n for n in done},differ
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(done),'files,',sum(bool(x[2]) for P in done.values() for x in P),'patrols; written now:',len(differ),flush=True)
if __name__=='__main__':main(sys.argv[1])
