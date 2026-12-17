"""Repair 2.0.1 in place without rebuilding the other hub placements."""
from pathlib import Path
import shutil
ns={}
exec(Path('p1rec/build_hub2.py').read_text().split('log=[]')[0],ns)
path=Path(ns['P'])
backup=Path('p1rec/bak_lindslots')/path.name
backup.parent.mkdir(exist_ok=True)
if not backup.exists(): shutil.copy2(path,backup)
f=ns['F']=ns['IsFile'](backup.read_bytes())
rs,slots=ns['CH']
group='キャラ_A1_3部'
o,=ns['find_rows'](group,rs,'PID_FW_リンド')
ly,=ns['find_rows']('キャラ_A1_1部',rs,'ライラー_FW')
sol,=ns['find_rows']('キャラ_A30_3部',rs,'ソレル_FW3部')
def names(x):return [ns['s'](x+a) for a,b in slots]
assert ns['s'](o+8)==group
assert names(ly)==names(sol)==['フラグチェック','!キャラ配置済','自由行動','月会話',None,None]
assert names(o)==['フラグチェック','!フラグチェック','!加入中','!キャラ配置済','自由行動','月会話']
# Shift the duplicate guard, free time and conversation into the same slots as Lyrah.
# Retain their existing argument arrays and leave all other placements in place.
for j in range(1,6):
    dst=o+slots[j][0]
    src=dst+48
    for k in [0,16]:
        f.ptr.pop(dst+k,None)
        if j<=3 and src+k in f.ptr: f.ptr[dst+k]=f.ptr[src+k]
    f.data[dst:dst+24]=f.data[src:src+24] if j<=3 else bytes(8)+bytes([0,0,8,0])+bytes(12)
out=f.encode()
ns['F']=ns['IsFile'](out)
assert names(o)==names(ly)
assert ns['get_scripts'](o,slots)==[('フラグチェック',['FW_周回']),('!キャラ配置済',['FW_リンド']),('自由行動',[]),('月会話',[])]
def outside(h):
    raw=bytearray(h.data)
    for a in h.ptr: raw[a:a+8]=bytes(8)
    return raw[:o+120]+raw[o+240:],{a:v for a,v in h.ptr.items() if not o+120<=a<o+240},h.labels
assert outside(ns['F'])==outside(ns['IsFile'](backup.read_bytes()))
assert path.read_bytes() in (backup.read_bytes(),out)
path.write_bytes(out)
print('Lind verified',names(o))
