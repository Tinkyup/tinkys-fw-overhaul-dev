"""800 of every material in the convoy of every Chapter_* save and Auto (owner's upload in /home/claude/in205/000).
Materials = kind 14 items with use 13 (smithing stones / metals), 20 (ingredients), 22 (coins, pearls, other materials)
or 23 (magic echo rocks) that have a name; the mod's deed / contract items are left out."""
import sys, collections, os, shutil
for p in ('/home/claude','/home/claude/work72','/home/claude/p1rec','/home/claude/gd','/home/claude/repo/fefw-editor'): sys.path.insert(0,p)
from sk import SK
import msbtx, fefw_core as core
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
I=SK(G+'GameData/Item.bin'); N=[f[0] for f in I.t['fields']]
M,_=msbtx.load(G+'Msg/USen/Item.msbt.zst')
def nm(k):
    l=I.get(k,0); return M.texts[M.labels[l]].split(b'\0')[0].decode('utf8','replace') if l in M.labels else ''
kd=N.index('種類'); u=N.index('用途')
MATS=[k for k in I.rows if I.get(k,kd)==14 and I.get(k,u) in (13,20,22,23) and nm(k) and not k.startswith('IID_FW_Mount') and not k.startswith('IID_FW_Legion')]
H={core.id_hash(k)&0xFFFFFFFF:k for k in I.rows}; MH={core.id_hash(k)&0xFFFFFFFF:k for k in MATS}
SRC='/home/claude/in205/000/'; OUT='/home/claude/out205/000/'
APPLY='apply' in sys.argv
if APPLY:
    shutil.rmtree('/home/claude/out205',ignore_errors=True); shutil.copytree(SRC,OUT)
names=sorted(n for n in os.listdir(SRC) if n.startswith('Chapter_') and not n.endswith('.bak'))+['Auto']
print('materials',len(MATS),collections.Counter(I.get(k,u) for k in MATS))
for sv in names:
    raw=open(SRC+sv,'rb').read(); p=bytearray(core.unpack(raw)); f=core.SaveFile(p); at=core.convoy_at(f)
    if at<0: print(sv,'no convoy'); continue
    sl=core.convoy_read(f,at)
    if not sl: sl=[core.Slot(0,None) for _ in range(1329)]   # convoy not opened yet in this save: same size as the next saves
    have={}
    for i,s in enumerate(sl):
        if s.item and (s.item.id&0xFFFFFFFF) in MH and not s.item.extra: have.setdefault(s.item.id&0xFFFFFFFF,[]).append(i)
    free=[i for i,s in enumerate(sl) if not s.item]
    miss=[h for h in MH if h not in have]
    line=(sv,len(sl),'filled',len(sl)-len(free),'have',len(have),'missing',len(miss),'free',len(free))
    if not APPLY: print(*line); continue
    for h,idx in have.items():
        for i in idx[:1]: sl[i].qty=max(sl[i].qty,800)
    tmpl=None
    for h,fi in zip(miss,free): sl[fi]=core.Slot(800,core.Item(h,b''))
    q=core.convoy_write(f,at,sl)
    open(OUT+sv,'wb').write(core.pack(raw,bytearray(q)))
    # verify
    p2=bytearray(core.unpack(open(OUT+sv,'rb').read())); f2=core.SaveFile(p2); s2=core.convoy_read(f2,core.convoy_at(f2))
    got={s.item.id&0xFFFFFFFF:s.qty for s in s2 if s.item and (s.item.id&0xFFFFFFFF) in MH and not s.item.extra}
    ok=len(s2)==len(sl) and all(got.get(h,0)>=800 for h in list(MH)[:len(have)+min(len(miss),len(free))] if h in got) and len(got)==len(have)+min(len(miss),len(free))
    other=sum(1 for a,b in zip(sl,s2) if (a.item is None)!=(b.item is None))
    print(*line,'->',len(got),'stacks at 800+',min(got.values()),'ok',ok,'not placed',max(0,len(miss)-len(free)))
