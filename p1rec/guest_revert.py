"""Owner 2026-12-01: "If I don't have the unit in the army, use the guest copy" + chose "Copy mirrors your unit".
The 177 player-side entries that earlier named the real character (CHANGES 'Scripted guests replaced by your own units')
go back to the base game's guest copy (same map group and slot, the copy's Person アセット流用 chain ends at the
character the mod had put there). Everything else in the rows stays (positions, the SC30_03 Aswan / Tahonia force 0).
guest_mirror_code.py then makes such a copy take your own unit's data when that character is in your army.
Idempotent; backup p1rec/bak_guestrevert/."""
import sys, os, struct, shutil, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'
BK = '/home/claude/p1rec/bak_guestrevert/'; os.makedirs(BK, exist_ok=True)
P = SK(G + 'Person.bin'); rs0 = P.t['rs']; b0 = P.i['rows']; nm = [f[0] for f in P.F]
info = {}
for r in range(P.i['count']):
    o = b0 + rs0 * r; info[key(P.K, o)] = {nm[i]: cell(P.K, o, f) for i, f in enumerate(P.F) if nm[i] in ('通し番号', 'アセット流用')}
def root(p):
    n = 0
    while info.get(p, {}).get('アセット流用') and n < 8: p = info[p]['アセット流用']; n += 1
    return p
FILES = ('SC13_02 SC13_04 SC13_07 SC13_13 SC30_00 SC30_01 SC30_03 SC30_05 SC30_06 SC30_07 SC30_08 '
         'SCXX_00 SCXX_01 SCXX_02 SCXX_03 SCXX_04 SCXX_05 SCXX_06 SCXX_07 SCXX_08').split()
def groups(K):
    Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; rs = t['rs']; F = {f[0]: f for f in t['fields']}
    out = collections.OrderedDict()
    for lo, n in K.labels:
        n = n if isinstance(n, str) else K.pstr(n)
        try: c = struct.unpack_from('<H', K.data, lo + 0x12)[0]; slot = K.target(lo + 0x20)
        except Exception: continue
        if not slot or slot[0] != 'd' or n == '配置': continue
        out[n] = [slot[1] + rs * k for k in range(c)]
    return out, F
tot = 0
for f in FILES:
    p = G + 'Dispos/' + f + '.bin'
    if not os.path.exists(BK + f + '.bin'): shutil.copy(p, BK + f + '.bin')
    K = IsFile(open(p, 'rb').read()); KV = IsFile(open(V + 'Dispos/' + f + '.bin', 'rb').read())
    MG, F = groups(K); VG, FV = groups(KV); off = F['個人'][3]; n = 0
    for g, addrs in MG.items():
        for i, o in enumerate(addrs):
            if i >= len(VG.get(g, [])): continue
            cur = cell(K, o, F['個人']); was = cell(KV, VG[g][i], FV['個人'])
            if was and cur and was != cur and info.get(was, {}).get('通し番号') == 0 and root(was) == cur and cell(K, o, F['軍']) == 0:
                K.set_ptr(o + off, ('s', was)); n += 1
    if n: open(p, 'wb').write(K.encode())
    tot += n; print(f, n)
print('reverted', tot)
