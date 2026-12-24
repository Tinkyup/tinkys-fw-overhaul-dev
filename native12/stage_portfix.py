"""Stage the losses the port audit found (2026-12-23): what stage.py's merges now keep, put into the live stage.

1. Messages: the lines the overhaul removed and 1.2 left untouched go again (the port had brought them back as blank
   pages), and the labels stage_speakers.py passed over (files without speakers: skill names in Skill.msbt) get their own
   attributes and text style again. Every language.
2. AssetTable_P0.bin: the game's 1.2 table with the overhaul's flying Breidablik rows (tables12.py, flying_gun()). The port
   shipped no P0, so the game's row for women overrode the flying one.
Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new portfix-*
stage, writes those files and their romfs.csv rows and points latest.txt at the new stage. Run relocate.py afterwards; no
code changes. Then the tests, package.py, update.py.
Inputs: the 131072 and 1.2 game files and the 131072 WIP archive stage.py was run on (common.py).
argv: expected latest stage name."""
from common import *
import shutil,tempfile
import msbtx
from isfile import IsFile
from resources import attributes,drop,fields,removed,style_map
from stage_speakers import fix as speakers,read
from tables12 import flying_gun,values
P0='romfs/GameData/AssetTable_P0.bin'
def fix(live,a,b,m):
    """decoded live file, 131072 file, 1.2 file, overhaul file -> (new file, removed labels, restyled labels)"""
    old,new,mod,out,was=map(read,(a,b,m,live,live))
    gone=[k for k in removed(old,new,mod) if k in out.labels]
    for k in gone:
        # A line some later edit filled is not a leftover.
        assert out.texts[out.labels[k]]==new.texts[new.labels[k]],k
        drop(out,k)
    styled=attributes(old,new,mod,out,style_map(old,new))
    if not gone and not styled:return live,[],[]
    data=out.encode()
    now=read(data)
    assert now.labels.keys()==was.labels.keys()-set(gone)
    for k,j in now.labels.items():
        i=was.labels[k]
        assert now.texts[j]==was.texts[i],k
        if k in styled:continue
        if was.atr:assert fields(now,k)==fields(was,k),k
        if was.tsy is not None:assert now.tsy[j]==was.tsy[i],k
    return data,gone,styled
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    index={r[1]:r for r in rows[1:] if r[0]=='Mods'}
    result={}
    with zipfile.ZipFile(source) as z:
        names=set(z.namelist())
        for p in sorted((prior/'Mods/romfs/Msg').glob('*/*.msbt.zst')):
            rel=p.relative_to(prior/'Mods').as_posix()
            us=rel.replace('/EUen/','/USen/')
            n=title+'/Mods/'+us
            if n not in names or not (native/us).is_file() or not ancestor(us).is_file():continue
            live=decode(p.read_bytes())
            assert index[rel][-1]==sha(live),rel
            a,b,m=decode(ancestor(us).read_bytes()),decode((native/us).read_bytes()),decode(z.read(n))
            if a==m or b==m:continue
            data,gone,styled=fix(live,a,b,m)
            if gone or styled:
                assert fix(data,a,b,m)==(data,[],[]) and speakers(data,a,b,m)==(data,[]),rel
                result[rel]=data
                print(rel,'removed',gone,'style',len(styled),flush=True)
        gun=flying_gun(IsFile((native/P0).read_bytes()),IsFile(z.read(title+'/Mods/'+P0))).encode()
    assert index[P0][-1]=='-' and not (prior/'Mods'/P0).exists()
    # Every other row and field of the game's table stays.
    was,now=values(IsFile((native/P0).read_bytes()),0),values(IsFile(gun),0)
    assert len(now)==len(was)+1 and [r for r in range(len(was)) if was[r]!=now[r]]==[5]
    result[P0]=gun
    print(P0,was[5][1][0],'->',now[5][1][0],'| new',now[-1][1][0],now[-1][1][11])
    for rel,data in result.items():
        if '/EUen/' in rel:assert data==result[rel.replace('/EUen/','/USen/')],rel
        if '/USen/' in rel:assert rel.replace('/USen/','/EUen/') in result,rel
    new=Path(tempfile.mkdtemp(prefix='portfix-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    for rel,data in result.items():
        (new/'Mods'/rel).write_bytes(zstandard.ZstdCompressor(level=6).compress(data) if rel.endswith('.zst') else data)
        assert decode((new/'Mods'/rel).read_bytes())==data
        index[rel][-1]=sha(data)
    index[P0][2]='native P0 with the flying Breidablik rows'
    files=lambda s:{p.relative_to(s).as_posix() for p in (s/'Mods').rglob('*') if p.is_file()}
    assert files(new)-files(prior)=={'Mods/'+P0} and files(prior)<=files(new)
    differ={q for q in files(prior) if (prior/q).read_bytes()!=(new/q).read_bytes()}
    assert differ=={'Mods/'+q for q in result if q!=P0},differ
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Changed',len(result),'files. Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
