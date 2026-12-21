"""Stage fitted 1.2 meshes and targeted overrides over a verified native preview."""
import csv
import json
import shutil
import tempfile

from common import work,build,game,sha,decode,Path
from battle_fit12 import folder,names,path,bindings,check
import credna_idle
import shield_finish


def changes():
    return {credna_idle.ASSET,credna_idle.ANIM,
            *(path(k,'bfres') for k in names),
            *(shield_finish.shield(k,ext) for k in ('004','008') for ext in ('bfres','matb'))}


def verify(out):
    credna_idle.verify(out)
    for k,fn in [('004',shield_finish.verify_silver),('008',shield_finish.verify_mirror)]:
        fn(out,*(decode((out/shield_finish.shield(k,e)).read_bytes()) for e in ('bfres','matb')))
    rel,raw,_=bindings()
    assert (out/rel).read_bytes()==raw
    for k in names:
        for ext in ['matb','bfres']:
            from clearance import expected
            raw=decode((folder/f'CD_{k}.{ext}.zst').read_bytes())
            assert decode((out/path(k,ext)).read_bytes())==(expected(out,k,raw) if ext=='bfres' else raw)


def run():
    import sys
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    latest=work/'latest.txt'
    old=work/latest.read_text().strip()
    if old.name!='battle12-preview-qxkz54zm':
        verify(old/'Mods')
        print('Already staged',old.name)
        return
    if len(sys.argv)>1:
        # Optional copy made in advance while fitting the three models.
        new=work/sys.argv[1]
        assert new.resolve().parent==work.resolve() and new!=old and not new.is_symlink()
        assert new.name.startswith('battle12-preview-')
        assert (new/'before-latest.txt').read_bytes()==latest.read_bytes()
        for name in ('manifest.csv','romfs.csv'):
            assert (new/('before-'+name)).read_bytes()==(work/name).read_bytes()
    else:
        new=Path(tempfile.mkdtemp(prefix='battle12-preview-',dir=work))
        for name in ('latest.txt','manifest.csv','romfs.csv','layers.csv'):
            shutil.copy2(work/name,new/('before-'+name))
        for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):
            shutil.copytree(old/name,new/name)
    print('Staging',new,flush=True)
    with (new/'before-romfs.csv').open(encoding='utf-8-sig') as f:
        header,*ledger=csv.reader(f)
    index={r[1]:i for i,r in enumerate(ledger) if r[0]=='Mods'}
    out=new/'Mods'
    rel,raw,rows=bindings()
    for name in changes():
        prev=(old/'Mods'/name).read_bytes()
        assert (oc/'mods/Mods'/name).read_bytes()==prev
        assert sha(decode(prev))==ledger[index[name]][-1]
        if (out/name).read_bytes()!=prev:
            assert (new/'before-latest.txt').read_text().strip()==old.name
            (out/name).write_bytes(prev)
    if not (new/'before-save').exists():shutil.copytree(oc/'save',new/'before-save')
    for k in names:
        check(k,rows)
        dst=path(k,'bfres')
        data=(folder/f'CD_{k}.bfres.zst').read_bytes()
        (out/dst).write_bytes(data)
        ledger[index[dst]][-1]=sha(decode(data))
    credna_idle.expand(new,ledger)
    shield_finish.expand(new,ledger)
    verify(out)
    assert {n for n in changes() if (out/n).read_bytes()!=(old/'Mods'/n).read_bytes()}==changes()
    for name in changes():
        assert sha(decode((out/name).read_bytes()))==ledger[index[name]][-1]
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([header,*ledger])
    assert (new/'before-latest.txt').read_bytes()==latest.read_bytes()
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Verified stage',new.name)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Validation requires assertions')
    run()
