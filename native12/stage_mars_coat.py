"""Stage Mars's special outfit CD_x04 with the inner wrap kept inside the coat and a looser coat (mars_coat.py).

Only Mods/romfs/Character/CD/x04/CD_x04.bfres.zst changes; every other file of the stage is copied byte for byte.
Stops unless latest.txt names the expected live stage, manifest.csv has its hash, and the staged CD_x04 is the
one the study used. Backup of the model: deliver195/native12/mars-coat/before/ (written on the first run, never
overwritten). Idempotent: a stage whose CD_x04 is already fitted is reported and left alone. No code change.
argv: expected live stage name, expected manifest.csv sha256."""
import csv,json,shutil,sys,tempfile,hashlib
from pathlib import Path
import zstandard
from common import game,build,decode,sha,work
import mars_coat

REL='Mods/romfs/Character/CD/x04/CD_x04.bfres.zst'
STUDIED='fe1d11cffb470f05fbe53d048fc8d129480f8d097b134548c011a665169e91c8'

def main(live,manifest):
    if not __debug__:raise RuntimeError('Enable assertions')
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    latest=work/'latest.txt';old=work/latest.read_text().strip()
    assert old.name==live,(old.name,live)
    assert hashlib.sha256((work/'manifest.csv').read_bytes()).hexdigest()==manifest
    prev=(old/REL).read_bytes();body=decode(prev)
    assert (oc/'mods'/REL).read_bytes()==prev,'live CD_x04 differs from the stage'
    bak=work/'mars-coat/before';bak.mkdir(parents=True,exist_ok=True)
    if not (bak/'CD_x04.bfres.zst').exists():(bak/'CD_x04.bfres.zst').write_bytes(prev)
    if sha(body)!=STUDIED:
        assert mars_coat.fitted(body),('CD_x04 is neither the studied model nor already fitted',sha(body))
        print('Already fitted',old);return
    new_body=mars_coat.fit(body)
    move=mars_coat.check(body,new_body)
    raw=zstandard.ZstdCompressor(level=8).compress(new_body)
    assert decode(raw)==new_body
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit=[r for r in rows[1:] if '/'.join(r[:2])==REL]
    assert len(hit)==1 and hit[0][2]=='divine battle outfit' and hit[0][-1]==STUDIED
    hit[0][-1]=sha(new_body)
    stage=Path(tempfile.mkdtemp(prefix='mars-coat-',dir=work))
    print('Stage',stage,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,stage/('before-'+name))
    shutil.copytree(oc/'save',stage/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):shutil.copytree(old/name,stage/name)
    if (old/'before-jobintro').is_dir():shutil.copytree(old/'before-jobintro',stage/'before-jobintro')
    (stage/REL).write_bytes(raw);assert (stage/REL).read_bytes()==raw
    # Every other staged file is the live stage's own.
    a={p.relative_to(old).as_posix() for p in (old/'Mods').rglob('*') if p.is_file()}
    b={p.relative_to(stage).as_posix() for p in (stage/'Mods').rglob('*') if p.is_file()}
    assert a==b
    changed=[q for q in sorted(b) if (old/q).read_bytes()!=(stage/q).read_bytes()]
    assert changed==[REL],changed
    with (stage/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(stage/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(stage.name+'\n')
    print('largest vertex move',round(move*100,1),'cm; CD_x04 decoded sha256',sha(new_body),'; previous stage',old.name,flush=True)

if __name__=='__main__':main(sys.argv[1],sys.argv[2])
