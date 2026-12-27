"""Apply a verified native archive on top of an earlier native manifest."""
from package import *

def update(previous):
    def manifest(path):
        with path.open(encoding='utf-8-sig') as f:
            return {r['File']:r['SHA256'] for r in csv.DictReader(f)}
    before=manifest(previous)
    after=manifest(work/'manifest.csv')
    from rider_outfits import OLD_COPIES,RIDERS,NEAR,WHOLE
    spare={f'Mods/romfs/Character/CD/{n[3:]}/{n}.{e}.zst' for n in OLD_COPIES-{*RIDERS,*NEAR,*WHOLE} for e in ('bfres','matb')}   # models of rider copies that no row uses any more
    gone=sorted(before.keys()-after.keys());assert spare>=set(gone),sorted(set(gone)-spare)
    mods=oc/'mods'
    assert not mods.is_symlink() and (oc/'mods-131072').is_dir()
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    changed=[]
    with zipfile.ZipFile(dest/'Tinkys FW Overhaul 1.2 WIP.zip') as z:
        for n,h in after.items():
            p=mods/n
            assert p.resolve().is_relative_to(mods.resolve())
            assert sha(z.read(title+'/'+n))==h
            current=sha(p.read_bytes()) if p.exists() else None
            if current!=h:
                assert current==before.get(n),(n,current)
                changed.append(n)
        gone=[n for n in gone if (mods/n).exists()]
        for n in gone:assert (mods/n).resolve().is_relative_to(mods.resolve()) and sha((mods/n).read_bytes())==before[n],n
        print('changed',changed,'taken out',gone,flush=True)
        if not changed+gone or '--install' not in sys.argv:return
        backup=Path(tempfile.mkdtemp(prefix='before-update-',dir=dest))
        print(backup,flush=True)
        for n in ['ObeliskChamber.exe','build/done.json','build/state.json']+['mods/'+n for n in changed+gone]:
            if (oc/n).exists():
                (backup/n).parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(oc/n,backup/n)
        shutil.copytree(oc/'exefs',backup/'exefs')
        tmp=Path(tempfile.mkdtemp(prefix='native-update-',dir=oc))
        for n in changed:
            (tmp/n).parent.mkdir(parents=True,exist_ok=True)
            (tmp/n).write_bytes(z.read(title+'/'+n))
            assert sha((tmp/n).read_bytes())==after[n]
        for n in changed:
            (mods/n).parent.mkdir(parents=True,exist_ok=True)
            (tmp/n).replace(mods/n)
        for n in gone:   # only files with a copy in the backup
            assert sha((backup/'mods'/n).read_bytes())==before[n]
            (mods/n).unlink()
            if not any((mods/n).parent.iterdir()):(mods/n).parent.rmdir()
        for n,h in after.items():assert sha((mods/n).read_bytes())==h,n
        print('Verified',len(after),'files')
if __name__=='__main__':update(Path(sys.argv[1]))
