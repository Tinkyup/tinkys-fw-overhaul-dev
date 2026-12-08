"""Owner 2026-12-06: "separate the enemy additional levels feature and add a modifier in the boon menu that controls the
additional levels enemies get (make a slider into that boon, 1 as increment)"; chose: the mod's extra on top of the game's
own Hard +5, 0..+20, default +5 (as before), Original Difficulty no longer changes it.
Reward.bin 因果報酬: kind 68 (key 8章以降, static name list 0x1FD9C48[68-32]; free, inside the N = 80 tables), 21 rows
= levels 1..21, 値 0..20 (the extra levels = レベル - 1), 演算 2, 報酬名 MID_Sys_Increase_Value ('+' + number, as the
game's +1 / +2 boons), cost 0, クリア数 0, key on the first row only, ids consecutive (as the game's multi-level boons).
Placed right after Original Difficulty (6章以降); the rows behind it move down (+0x10 = row position renumbered).
2026-12-07: help text no longer says 'on top of the +5' (the game gives Hard no level bonus; its +5 variable is for the
unused Lunatic difficulty; see pack_switch_dispos_code.py). Not bought (レベル 0) = the default +5 (enemy_level_boon_code.py / fwsw.el_sub). Achievement.msbt USen / CNzh name + help.
Backups p1rec/bak_enemylv/. Idempotent (a run on its own output changes nothing)."""
import sys, struct, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_enemylv/'; os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Reward.bin', 'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst')
for f in FILES:
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
KIND, SUF, TAG, AFTER, N = 68, '8章以降', 'FW_EnemyLv', '6章以降', 21
P = R + 'GameData/Reward.bin'; K = IsFile(open(P, 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return S, x, S.types[x['type']]
S, x, t = inst(); rs = t['rs']; cnt = x['count']; rows = x['rows']
kinds = [K.data[rows + rs * r + 0x38] for r in range(cnt)]
if KIND not in kinds:
    keys = [key(K, rows + rs * r) for r in range(cnt)]
    tm = keys.index(AFTER)                                     # template: the Original Difficulty row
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
        K.set_ptr(a + 0x20, ('s', 'MATID_Reward_%s' % TAG)); K.set_ptr(a + 0x28, ('s', 'MID_Sys_Increase_Value'))
        K.set_ptr(a + 0x30, ('s', 'MATID_H_Reward_%s' % TAG))
        struct.pack_into('<H', K.data, a + 0x16, gmax + 2 + j)
        K.data[a + 0x38] = KIND; K.data[a + 0x39] = 2; K.data[a + 0x3a] = j; K.data[a + 0x3b] = 0
        struct.pack_into('<H', K.data, a + 0x3c, 0)
    K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + N)
    # move the new rows right after AFTER
    cnt += N; first = tm + 1; mine = list(range(cnt - N, cnt))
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
    assert [new[r] for r in range(cnt) if r not in me and K.data[rows + rs * r + 0x38] != 69] == old, 'other rows changed'   # 69 = enemy_hp_boon.py
assert len(me) == N and me == list(range(me[0], me[0] + N)) and key(K, rows + rs * (me[0] - 1)) == AFTER
assert [new[r][:8] for r in me] == [['MATID_Reward_' + TAG, 'MID_Sys_Increase_Value', 'MATID_H_Reward_' + TAG, KIND, 2, j, 0, 0] for j in range(N)]
assert all(struct.unpack_from('<H', K.data, rows + rs * r + 0x10)[0] == r for r in range(cnt))
print('rows', me[0], '-', me[-1], 'of', cnt, new[me[0]])
# ---- text
TX = {'USen': ('Enemy Level Bonus', 'Extra levels for enemies on Hard.\nLeft / Right or A: change by 1 (0 to 20).\nNot set: +5. OFF: +0. Applies from the next map.'),
      'CNzh': ('敌军等级加成', '困难难度下敌军追加的等级。\n左右键或确认键调整（0～20）。\n未设定时+5，关闭时为0。')}
C = zstandard.ZstdCompressor(level=19)
for lang, (name, hlp) in TX.items():
    lim = 55 if lang == 'USen' else 24
    assert len(hlp.split('\n')) <= 3 and max(len(l) for l in hlp.split('\n')) <= lim, (lang, [len(l) for l in hlp.split('\n')])
    if lang == 'CNzh': assert not any(c.isascii() and c.isalpha() for c in name + hlp), 'English in CNzh'
    p = R + 'Msg/%s/Achievement.msbt.zst' % lang; M, _ = msbtx.load(p)
    for lab, txt, tmpl in (('MATID_Reward_' + TAG, name, 'MATID_Reward_DungeonChasePlus'), ('MATID_H_Reward_' + TAG, hlp, 'MATID_H_Reward_ExpUp')):
        if lab in M.labels: M.texts[M.labels[lab]] = txt.encode() + b'\0'
        else: M.add(lab, txt.encode() + b'\0', tmpl)
    open(p, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(p); print(lang, [M2.texts[M2.labels[l]].split(b'\0')[0].decode() for l in ('MATID_Reward_' + TAG, 'MATID_H_Reward_' + TAG)])
