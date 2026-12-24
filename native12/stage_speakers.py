"""Stage the speakers, portraits, motions, voices and text styles of the overhaul's own dialogue lines (2026-12-23).

stage.py's message merge carried only the text of these lines into 1.2 (resources.py, attributes()). Copies the latest
stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new speakers-* stage, puts the
attributes back in every message file that has spoken lines (USen, EUen, CNzh), rewrites those romfs.csv rows and points
latest.txt at the new stage. The texts, the labels and the attributes of every other line stay the same (checked). Run relocate.py
afterwards; no code changes. Then the tests, package.py, update.py.
Inputs: the 131072 and 1.2 game files and the 131072 WIP archive stage.py was run on (common.py).
argv: expected latest stage name."""
from common import *
import shutil,tempfile
import msbtx
from resources import attributes,style_map,fields
LANGS='USen','EUen','CNzh'
SPEAKER=12
def read(raw):
    m=msbtx.Msbt(raw)
    if m.atr:m._ob=8+len(m.atr_recs)*m.atr_es
    return m
def fix(live,a,b,m):
    """decoded live file, 131072 file, 1.2 file, overhaul file -> (new file, changed labels)"""
    old,new,mod,out,was=map(read,(a,b,m,live,live))
    if not out.atr or SPEAKER not in out.atr_pos or not any(fields(mod,k)[SPEAKER] for k in mod.labels):return live,[]
    changed=attributes(old,new,mod,out,style_map(old,new))
    if not changed:return live,[]
    data=out.encode()
    now=read(data)
    assert now.labels==was.labels and now.texts==was.texts and now.atr_pos==was.atr_pos
    rest=now.labels.keys()-set(changed)
    assert all(fields(now,k)==fields(was,k) for k in rest)
    if now.tsy is not None:assert all(now.tsy[now.labels[k]]==was.tsy[was.labels[k]] for k in rest)
    # The speaker of every overhaul line is the one the overhaul gave it.
    for k in changed:assert fields(now,k)[SPEAKER]==fields(mod,k)[SPEAKER],k
    again=read(data)
    assert not attributes(old,new,mod,again,style_map(old,new))
    return data,changed
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    index={r[1]:r for r in rows[1:] if r[0]=='Mods'}
    result={}
    with zipfile.ZipFile(source) as z:
        names=set(z.namelist())
        for lang in LANGS:
            for p in sorted((prior/'Mods/romfs/Msg'/lang).glob('*.msbt.zst')):
                rel=p.relative_to(prior/'Mods').as_posix()
                us=rel.replace('/EUen/','/USen/')
                n=title+'/Mods/'+us
                if n not in names or not (native/us).is_file() or not ancestor(us).is_file():
                    print('no source, kept',rel)
                    continue
                live=decode(p.read_bytes())
                assert index[rel][-1]==sha(live),rel
                data,changed=fix(live,decode(ancestor(us).read_bytes()),decode((native/us).read_bytes()),decode(z.read(n)))
                if changed:
                    result[rel]=data
                    print(rel,len(changed),flush=True)
    assert result
    for rel,data in result.items():
        if '/EUen/' in rel:assert data==result[rel.replace('/EUen/','/USen/')],rel
    new=Path(tempfile.mkdtemp(prefix='speakers-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    for rel,data in result.items():
        (new/'Mods'/rel).write_bytes(zstandard.ZstdCompressor(level=6).compress(data))
        assert decode((new/'Mods'/rel).read_bytes())==data
        index[rel][-1]=sha(data)
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(prior)==files(new)
    differ={q for q in files(new) if (prior/q).read_bytes()!=(new/q).read_bytes()}
    assert differ=={'Mods/'+q for q in result},differ
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',len(result),'files. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
