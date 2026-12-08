"""Owner 2026-12-08: "create a boon switch that toggles enemies HP *1.5 on/off". Reward.bin 因果報酬: kind 69 (key 9章以降, static name
list 0x1FD9C48[69-32]; free, inside the N = 80 tables), one row copied from Original Difficulty (one level, cost 0), right after
the Enemy Level Bonus rows; the rows behind it move down (+0x10 = row position renumbered). Not bought or ON = HP x1.5 as before
(like the recruit switches); bought and OFF (因果報酬_状態_9章以降 == 1) = no HP bonus. Read by HPX in pack_switch_dispos_code.py
(fwsw.off_sub). Still Hard only, and Original Difficulty ON still removes the bonus. Achievement.msbt USen / CNzh name + help.
Backups p1rec/bak_enemyhp/. Idempotent. Run after enemy_level_boon.py."""
import sys, struct, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_enemyhp/'; os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Reward.bin', 'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst')
for f in FILES:
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
KIND, SUF, TAG, N = 69, '9章以降', 'FW_EnemyHP', 1; PREV = 68   # placed after the last row of kind 68
P = R + 'GameData/Reward.bin'; K = IsFile(open(P, 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return S, x, S.types[x['type']]
S, x, t = inst(); rs = t['rs']; cnt = x['count']; rows = x['rows']
kinds = [K.data[rows + rs * r + 0x38] for r in range(cnt)]
if KIND not in kinds:
    keys = [key(K, rows + rs * r) for r in range(cnt)]
    tm = keys.index('6章以降')                                  # template: the Original Difficulty row
    last = max(r for r in range(cnt) if kinds[r] == PREV)
    gmax = max(struct.unpack_from('<H', K.data, rows + rs * r + 0x16)[0] for r in range(cnt))
    end = rows + rs * cnt
    K.insert(end, rs * N); S, x, t = inst(); rows = x['rows']; assert end == rows + rs * cnt
    src = rows + rs * tm
    for j in range(N):
        a = end + rs * j
        K.data[a:a + rs] = K.data[src:src + rs]
        for sl, v in list(K.ptr.items()):
            if src <= sl < src + rs and sl - src != 8: K.ptr[a + sl - src] = v; K.slot_order.append(a + sl - src)
        if j == 0: K.set_ptr(a + 8, ('s', SUF)); K.labels.append([a, SUF])
        K.set_ptr(a + 0x20, ('s', 'MATID_Reward_%s' % TAG))
        K.set_ptr(a + 0x30, ('s', 'MATID_H_Reward_%s' % TAG))
        struct.pack_into('<H', K.data, a + 0x16, gmax + 2 + j)
        K.data[a + 0x38] = KIND
    K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + N)
    # move the new row right after the Enemy Level Bonus rows
    cnt += N; first = last + 1; mine = list(range(cnt - N, cnt))
    order = mine + list(range(first, cnt - N))
    blob = {r: (bytes(K.data[rows + rs * r: rows + rs * (r + 1)]),
                {sl - (rows + rs * r): K.ptr[sl] for sl in K.ptr if rows + rs * r <= sl < rows + rs * (r + 1)},
                [l[1] for l in K.labels if l[0] == rows + rs * r]) for r in order}
    for sl in [sl for sl in K.ptr if rows + rs * first <= sl < rows + rs * cnt]: del K.ptr[sl]
    K.labels = [l for l in K.labels if not (rows + rs * first <= l[0] < rows + rs * cnt)]
    for pos, r in enumerate(order, first):
        a = rows + rs * pos; d, pt, lb = blob[r]
        K.data[a:a + rs] = d
        for o, v in pt.items(): K.ptr[a + o] = v
        for n in lb: K.labels.append([a, n])
        struct.pack_into('<H', K.data, a + 0x10, pos)
    K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
    K.labels.sort(key=lambda l: l[0])
    open(P, 'wb').write(K.encode())
# ---- check against the backup: old rows unchanged except their position field, new rows as designed
K = IsFile(open(P, 'rb').read()); S, x, t = inst(); rows = x['rows']; cnt = x['count']; F = t['fields']
K0 = IsFile(open(BK + 'GameData_Reward.bin', 'rb').read()); S0 = Schema(K0); x0 = [y for y in S0.inst if y['name'] == '因果報酬'][0]
old = [[cell(K0, x0['rows'] + rs * r, f) for f in F] + [key(K0, x0['rows'] + rs * r), K0.data[x0['rows'] + rs * r + 0x16]] for r in range(x0['count'])]
new = [[cell(K, rows + rs * r, f) for f in F] + [key(K, rows + rs * r), K.data[rows + rs * r + 0x16]] for r in range(cnt)]
me = [r for r in range(cnt) if K.data[rows + rs * r + 0x38] == KIND]
if KIND not in [K0.data[x0['rows'] + rs * r + 0x38] for r in range(x0['count'])]:
    assert [new[r] for r in range(cnt) if r not in me] == old, 'other rows changed'
assert len(me) == N and me == list(range(me[0], me[0] + N)) and K.data[rows + rs * (me[0] - 1) + 0x38] == PREV
od = new[[r for r in range(cnt) if key(K, rows + rs * r) == '6章以降'][0]]
assert new[me[0]][:8] == ['MATID_Reward_' + TAG, od[1], 'MATID_H_Reward_' + TAG, KIND] + od[4:8] and key(K, rows + rs * me[0]) == SUF
assert all(struct.unpack_from('<H', K.data, rows + rs * r + 0x10)[0] == r for r in range(cnt))
print('rows', me[0], '-', me[-1], 'of', cnt, new[me[0]])
# ---- text
TX = {'USen': ('Enemy HP x1.5', 'Enemies on Hard have 1.5 times their HP.\nNot bought or ON: x1.5. OFF: normal HP.\nNeeds Original Difficulty OFF. From the next map.'),
      'CNzh': ('敌军HP 1.5倍', '困难难度下敌军的HP变为1.5倍。\n未购买或开启时生效，关闭后恢复正常。\n原版难度开启时无效。下一张地图起生效。')}
C = zstandard.ZstdCompressor(level=19)
for lang, (name, hlp) in TX.items():
    lim = 55 if lang == 'USen' else 24
    assert len(hlp.split('\n')) <= 3 and max(len(l) for l in hlp.split('\n')) <= lim, (lang, [len(l) for l in hlp.split('\n')])
    if lang == 'CNzh': assert not any(c.isascii() and c.isalpha() for c in (name + hlp).replace('HP', '')), 'English in CNzh'   # the game's CN text writes HP
    p = R + 'Msg/%s/Achievement.msbt.zst' % lang; M, _ = msbtx.load(p)
    for lab, txt, tmpl in (('MATID_Reward_' + TAG, name, 'MATID_Reward_DungeonChasePlus'), ('MATID_H_Reward_' + TAG, hlp, 'MATID_H_Reward_ExpUp')):
        if lab in M.labels: M.texts[M.labels[lab]] = txt.encode() + b'\0'
        else: M.add(lab, txt.encode() + b'\0', tmpl)
    open(p, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(p); print(lang, [M2.texts[M2.labels[l]].split(b'\0')[0].decode() for l in ('MATID_Reward_' + TAG, 'MATID_H_Reward_' + TAG)])
