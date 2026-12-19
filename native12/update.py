"""Apply a verified native archive on top of an earlier native manifest."""
from package import *

def update(previous):
    def manifest(path):
        with path.open(encoding='utf-8-sig') as f:
            return {r['File']:r['SHA256'] for r in csv.DictReader(f)}
    before=manifest(previous)
    after=manifest(work/'manifest.csv')
    assert before.keys()<=after.keys()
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
        print('changed',changed,flush=True)
        if not changed or '--install' not in sys.argv:return
        backup=Path(tempfile.mkdtemp(prefix='before-update-',dir=dest))
        print(backup,flush=True)
        for n in ['ObeliskChamber.exe','build/done.json','build/state.json']+['mods/'+n for n in changed]:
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
        for n,h in after.items():assert sha((mods/n).read_bytes())==h,n
        print('Verified',len(after),'files')
if __name__=='__main__':update(Path(sys.argv[1]))
