"""Run after roster writers. Normalize only restored empty entries in USen and CNzh."""
from pathlib import Path
import sys,shutil,zstandard
sys.path[:0]=['.','work72','gd']
import msbtx
from sk import SK
root=Path('out143/04007EF01F8AE000/Mods/romfs')
van=Path('/mnt/user-data/uploads/131072/romfs')
bak=Path('p1rec/bak_rostervisible')
stage=Path('deliver195/rostervisible')
p=SK(root/'GameData/Person.bin')
q=SK(root/'GameData/Profile.bin')
profiles={p.get(k,21) for k in p.rows if k and p.get(k,3)&1}
assert len(profiles)==90
changed=None
def norm(folder,lang):
    rel=Path('Msg')/lang/'Roster.msbt.zst'
    return msbtx.load(str(folder/rel))[0]
for lang in ['USen','CNzh']:
    rel=Path('Msg')/lang/'Roster.msbt.zst'
    for folder in [bak,stage]: (folder/rel).parent.mkdir(exist_ok=True,parents=True)
    if not (bak/rel).exists():shutil.copy2(root/rel,bak/rel)
    m=norm(bak,lang)
    v=norm(van,lang)
    assert m.atr_es==v.atr_es==74 and 69 not in m.atr_pos
    edits=set()
    for key,i in m.labels.items():
        if m.atr_recs[i][69]!=2 or not m.texts[i].strip(b'\0'):continue
        j=v.labels[key]
        assert v.atr_recs[j][69]==2 and not v.texts[j].strip(b'\0')
        kind=key.split('_')[2]
        assert kind in ('Like','Dislike','Hobby','Position','Career')
        assert any(k.startswith('MID_Roster_'+kind+'_') and v.atr_recs[z][69]==1 and v.texts[z].strip(b'\0') for k,z in v.labels.items())
        m.atr_recs[i][69]=1
        edits.add(key)
    assert len(edits)==53 and len([k for k in edits if '_Like_' in k])==9
    assert changed is None or changed==edits
    changed=edits
    blob=zstandard.ZstdCompressor(level=19,write_checksum=True).compress(m.encode())
    (stage/rel).write_bytes(blob)
    check=norm(stage,lang)
    assert check.labels==m.labels and check.texts==m.texts and check.atr_recs==m.atr_recs
    for k in profiles:
        for j in (12,13,14):
            i=check.labels[q.get(k,j)]
            assert check.atr_recs[i][69]==1 and check.texts[i].strip(b'\0')
    assert (root/rel).read_bytes() in ((bak/rel).read_bytes(),blob)
    print(lang,len(edits),'restored records, 90 profiles verified')
for lang in ['USen','CNzh']:
    rel=Path('Msg')/lang/'Roster.msbt.zst'
    shutil.copy2(stage/rel,root/rel)
