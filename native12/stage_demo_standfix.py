"""Stage the title demo table with the moved stand cells (jobintro_maps.STANDFIX and DROP, 2026-12-23: units shown
under the ground on some demo maps) on top of a named live stage.

Builds JobIntro.bin with jobintro_table.build from the original table (before-jobintro, taken from the given
backup stage when the live stage has none) and the live GameData. Stops unless: latest.txt names the expected
stage; a build with STANDFIX and DROP cleared gives the live JobIntro.bin byte for byte (so only the moved cells differ);
and the new table differs from it. Only Mods/romfs/GameData/JobIntro.bin changes; every other file of the stage is
copied byte for byte, and the new stage keeps before-jobintro. Idempotent: an already-staged table is reported.
argv: expected live stage name, stage that holds before-jobintro."""
import csv,json,shutil,sys,tempfile
from pathlib import Path
from common import game,build as main_build,sha,work
import jobintro_maps,jobintro_table

REL='romfs/GameData/JobIntro.bin'

def main(live,backup):
    if not __debug__:raise RuntimeError('Enable assertions')
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==main_build
    latest=work/'latest.txt';old=work/latest.read_text().strip()
    assert old.name==live,(old.name,live)
    bj=(old if (old/'before-jobintro').is_dir() else work/backup)/'before-jobintro'
    raw=(bj/REL).read_bytes();cur=(old/'Mods'/REL).read_bytes()
    assert (oc/'mods/Mods'/REL).read_bytes()==cur,'live JobIntro.bin differs from the stage'
    new,info=jobintro_table.build(raw,old/'Mods/romfs/GameData')
    if new==cur:print('Already staged',old);return
    keep=dict(jobintro_maps.STANDFIX);drop=set(jobintro_maps.DROP)
    try:
        jobintro_maps.STANDFIX.clear();jobintro_maps.DROP.clear()
        assert jobintro_table.build(raw,old/'Mods/romfs/GameData')[0]==cur,'old cells do not rebuild the live table'
    finally:
        jobintro_maps.STANDFIX.clear();jobintro_maps.STANDFIX.update(keep);jobintro_maps.DROP.update(drop)
    assert jobintro_table.build(raw,old/'Mods/romfs/GameData')[0]==new
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit=[r for r in rows[1:] if r[:2]==['Mods',REL]]
    assert len(hit)==1 and hit[0][-1]==sha(cur)
    hit[0][-1]=sha(new)
    stage=Path(tempfile.mkdtemp(prefix='jobintro-',dir=work))
    print('Stage',stage,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,stage/('before-'+name))
    shutil.copytree(oc/'save',stage/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):shutil.copytree(old/name,stage/name)
    shutil.copytree(bj,stage/'before-jobintro')
    (stage/'Mods'/REL).write_bytes(new);assert (stage/'Mods'/REL).read_bytes()==new
    a={p.relative_to(old).as_posix() for p in (old/'Mods').rglob('*') if p.is_file()}
    b={p.relative_to(stage).as_posix() for p in (stage/'Mods').rglob('*') if p.is_file()}
    assert a==b
    changed=[q for q in sorted(b) if (old/q).read_bytes()!=(stage/q).read_bytes()]
    assert changed==['Mods/'+REL],changed
    with (stage/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(stage/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(stage.name+'\n')
    print('groups',info['groups'],'; JobIntro.bin sha256',sha(new),'; previous stage',old.name,flush=True)

if __name__=='__main__':main(sys.argv[1],sys.argv[2])
