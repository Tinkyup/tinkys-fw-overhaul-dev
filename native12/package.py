"""Validate the native pack as a unit. Deploy only into the empty 1.2 profile."""
from relocate import *
import json,tempfile,shutil,configparser
oc=game/'ObeliskChamber-0.2.0'
dest=work/(work/'latest.txt').read_text().strip()
def audit():
    y=text_segment(native)
    used={}
    files={}
    rs=read('relocations.csv')
    assert [(r['Module'],int(r['Old'],16)) for r in rs]==[(n,p) for n,p,d in records()]
    assert sum(r['State']=='non-runtime copy' for r in rs)==20
    expected=collections.defaultdict(dict)
    for r in rs+read('extra-words.csv'):
        if not r['Word']:continue
        q=int(r.get('New',r.get('Address')),16)
        assert q not in expected[r['Module']]
        expected[r['Module']][q]=int(r['Word'],16)
    assert len(expected)==35
    for r in read('coverage.csv'):
        path=r['Module']
        if '/exefs/' not in path:
            assert path.startswith('Gentler Burst for Normal Units/') and int(r['Held'])==20
            continue
        assert int(r['Held'])==0
        name=path.split('/')[0]
        blob=(dest/'Candidates'/(name+'.ips.disabled')).read_bytes()
        k=5
        assert blob.startswith(b'IPS32')
        actual={}
        while k<len(blob)-4:
            p,n=struct.unpack_from('>IH',blob,k)
            p-=256
            assert n==(1 if name=='Blaze Never Banned' else 4)
            assert 0<=p<0x22f5000 and (n==1 or not p%4)
            assert p not in used and p not in actual
            actual[p]=int.from_bytes(blob[k+6:k+6+n],'little')
            k+=6+n
        assert blob[k:]==b'EEOF' and actual==expected[path]
        assert len(actual)==int(r['Candidates'])
        used.update(actual)
        files[name+'/exefs/'+build.ljust(64,'0')+'.ips']=blob
    assert len(files)==35
    import dungeon_party   # written for 1.2.0 itself, so it has no row in the relocation tables
    blob=dungeon_party.build((root/'deliver195/patch12/seg10').read_bytes())
    for k in range(5,len(blob)-4,10):
        p,n=struct.unpack_from('>IH',blob,k);p-=256
        assert n==4 and p not in used,hex(p)
        used[p]=struct.unpack_from('<I',blob,k+6)[0]
    files['Free Dungeon Party/exefs/'+build.ljust(64,'0')+'.ips']=blob
    seen=set()
    todo=[p for p in used if p//4<len(y) and y[p//4]]
    todo.extend([q for p,q in used.items() if p//4>=len(y) and q in used])
    def follow(p,z):
     if z in used:todo.append(z)
     elif z<0 or z//4>=len(y) or not y[z//4]:raise ValueError((hex(p),hex(z)))
    while todo:
     p=todo.pop()
     if p in seen:continue
     seen.add(p)
     w=used[p]
     if w&0x9f000000==0x90000000:
        from pages import page
        assert 0<=page(p,w)<0x22f5000,hex(p)
     if edge(w):follow(p,target(w,p))
     if w&0xfc000000!=0x14000000 and w not in (0xd65f03c0,0xd65f0fff) and w&0xfffffc1f!=0xd61f0000:follow(p,p+4)
    print(len(used),'writes and',len(seen),'reachable words checked')
    for r in read('romfs.csv'):
        name=r['Folder']+'/'+r['Path']
        assert name not in files and '..' not in name and not name.startswith('/')
        if r['Staged']=='-':
            assert not (dest/name).exists() and (native/r['Path']).is_file(),name
            continue
        data=(dest/name).read_bytes()
        assert sha(decode(data))==r['Staged']
        files[name]=data
    with zipfile.ZipFile(source) as z:
        for n in z.namelist():
            if n.endswith('/'):continue
            rel=n.split('/',1)[1]
            if '/romfs/' in n or n.endswith('.ips'):continue
            assert rel in ('README.md','CHANGES.md') or rel.startswith('Licenses/')
            files[rel]=z.read(n)
    files['README.md']=(root/'native12/README.md').read_bytes()+b'\n\n## Original 131072 documentation for reference\n\n'+(root/'out143'/title/'README.md').read_bytes()
    files['CHANGES.md']=(root/'out143'/title/'CHANGES.md').read_bytes()
    assert len(files)==len(set(s.lower() for s in files))
    return files

def main():
    files=audit()
    output=dest/'Tinkys FW Overhaul 1.2 WIP.zip'
    if '--install' not in sys.argv:
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for n,b in files.items():z.writestr(title+'/'+n,b)
    with zipfile.ZipFile(output) as z:
        assert len(z.namelist())==len(files)
        for n,b in files.items():assert z.read(title+'/'+n)==b
    print(output,len(files),sha(output.read_bytes()))
    report('manifest.csv','File SHA256',[(n,sha(b)) for n,b in sorted(files.items())])
    if '--install' not in sys.argv:return
    target=oc/'mods'
    cfg=configparser.ConfigParser()
    cfg.read(oc/'ObeliskChamber.ini',encoding='utf-8-sig')
    for k,v in [('mods',target),('romfs',old/'romfs'),('romfs_patch',native/'romfs')]:
        assert cfg['fs'][k].replace('C:/','/mnt/c/')==str(v)
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    assert not target.is_symlink() and not any(target.iterdir())
    assert (oc/'mods-131072').is_dir()
    backup=dest/'before-install'
    backup.mkdir()
    for n in ['ObeliskChamber.exe','build/done.json','build/state.json']:
        (backup/n).parent.mkdir(parents=True,exist_ok=True)
        if (oc/n).exists():shutil.copy2(oc/n,backup/n)
    shutil.copytree(oc/'exefs',backup/'exefs')
    tmp=Path(tempfile.mkdtemp(prefix='native-stage-',dir=oc))
    for n,b in files.items():
        (tmp/n).parent.mkdir(parents=True,exist_ok=True)
        (tmp/n).write_bytes(b)
        assert (tmp/n).read_bytes()==b
    assert not any(target.iterdir())
    saved=oc/(tmp.name+'-empty')
    target.rename(saved)
    try:tmp.rename(target)
    except BaseException:
        saved.rename(target)
        raise
    for n,b in files.items():assert (target/n).read_bytes()==b
    print('Installed and verified',len(files),'files',target)
if __name__=='__main__':main()
