"""ELITE ENEMIES boon (owner 2026-12-01: NG+ elite enemies tied to NG+ as a boon, 1000 karma shards; takes effect only
with a route clear in the clear data - elite_code.py). Built from nolvcap_boon.py.
Original notes of that script: "remove level cap" = units can level past 99 (owner chose max 255), as a Boon of Salvation costing
10000 karma shards, listed above the recruit switches. (First version wrongly tied it to the early-chapter EXP lock,
which is back to always off.) The menu (0x19627D0) lists the table's row vector in order, so the row is moved in front
of the first recruit row.
Data: Reward.bin 因果報酬 one row, kind 62 (the next free kind after the recruit switches 33-61; its variables are
因果報酬_レベル_2章以降 / 因果報酬_状態_2章以降: static name list 0x1FD9C48 index 30), copy of the Dungeon Evasion row
(one level), cost (因果値) 10000, no clear requirement. Achievement.msbt USen / CNzh name + help.
Code: level_cap_code.py checks that boon. Growth.bin rows: level_table.py. Run after recruit_boons_data.py (which rebuilds Reward.bin / Achievement.msbt
from the base files). Idempotent."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
KIND, SUF, COST = 63, '3章以降', 1000
P = R + 'GameData/Reward.bin'; K = IsFile(open(P, 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return S, x, S.types[x['type']]
S, x, t = inst(); rs = t['rs']; cnt = x['count']; rows = x['rows']
keys = [key(K, rows + rs * r) for r in range(cnt)]
assert all(K.data[rows + rs * r + 0x38] != KIND or keys[r] == SUF for r in range(cnt))
if SUF not in keys:
    tm = rows + rs * keys.index('迷宮回避')
    gmax = max(struct.unpack_from('<H', K.data, rows + rs * r + 0x16)[0] for r in range(cnt)); end = rows + rs * cnt
    K.insert(end, rs); S, x, t = inst(); rows = x['rows']; tm = rows + rs * [key(K, rows + rs * r) for r in range(cnt)].index('迷宮回避')
    assert end == rows + rs * cnt
    K.data[end:end + rs] = K.data[tm:tm + rs]
    for sl, v in list(K.ptr.items()):
        if tm <= sl < tm + rs: K.ptr[end + sl - tm] = v; K.slot_order.append(end + sl - tm)
    K.set_ptr(end + 8, ('s', SUF)); K.labels.append([end, SUF]); K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, end + 0x10, cnt); struct.pack_into('<H', K.data, end + 0x16, gmax + 2)
    K.set_ptr(end + 0x20, ('s', 'MATID_Reward_FW_Elite')); K.set_ptr(end + 0x30, ('s', 'MATID_H_Reward_FW_Elite'))
    K.data[end + 0x38] = KIND; K.data[end + 0x39] = 1; K.data[end + 0x3a] = 1; K.data[end + 0x3b] = 0; struct.pack_into('<H', K.data, end + 0x3c, COST)
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + 1)
    open(P, 'wb').write(K.encode())
K = IsFile(open(P, 'rb').read()); S, x, t = inst(); rows = x['rows']; cnt = x['count']
keys = [key(K, rows + rs * r) for r in range(cnt)]
rec = [r for r in range(cnt) if 33 <= K.data[rows + rs * r + 0x38] <= 61]
me = keys.index(SUF); first = keys.index('2章以降') + 1 if '2章以降' in keys else min(rec)
if me > first:                                   # rotate rows first..me so ours comes first
    order = [me] + list(range(first, me))
    blob = {r: (bytes(K.data[rows + rs * r: rows + rs * (r + 1)]),
                {sl - (rows + rs * r): K.ptr[sl] for sl in K.ptr if rows + rs * r <= sl < rows + rs * (r + 1)},
                [l[1] for l in K.labels if l[0] == rows + rs * r]) for r in order}
    for sl in [sl for sl in K.ptr if rows + rs * first <= sl < rows + rs * (me + 1)]: del K.ptr[sl]
    K.labels = [l for l in K.labels if not (rows + rs * first <= l[0] < rows + rs * (me + 1))]
    for pos, r in enumerate(order, first):
        a = rows + rs * pos; d, pt, lb = blob[r]
        K.data[a:a + rs] = d
        for o, v in pt.items(): K.ptr[a + o] = v
        for n in lb: K.labels.append([a, n])
        struct.pack_into('<H', K.data, a + 0x10, pos)
    K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
    K.labels.sort(key=lambda l: l[0])
    open(P, 'wb').write(K.encode())
K = IsFile(open(P, 'rb').read()); S, x, t = inst(); F = t['fields']
print('order', [(r, key(K, x['rows'] + rs * r), K.data[x['rows'] + rs * r + 0x38]) for r in range(79, 85)])
r = [r for r in range(x['count']) if key(K, x['rows'] + rs * r) == SUF][0]
print('row', r, 'of', x['count'], [cell(K, x['rows'] + rs * r, f) for f in F])
TX = {'USen': ('Elite Enemies', 'With clear data: elite enemies (classes, weapons,\nskills, boss HP), stats matched to your team, rivals,\nboss spoils, and x20 karma shards per chapter.'),
      'CNzh': ('精英敌人', '有通关数据时：精英敌人（职阶、武器、技能、\n首领HP）、能力值与出击部队相当、敌方复制体、\n首领掉落武器、每章因果碎片×20。')}
C = zstandard.ZstdCompressor(level=19)
for lang, (name, hlp) in TX.items():
    assert max(len(l) for l in hlp.split('\n')) <= (55 if lang == 'USen' else 24)
    p = R + 'Msg/%s/Achievement.msbt.zst' % lang; M, _ = msbtx.load(p)
    for lab, txt, tmpl in (('MATID_Reward_FW_Elite', name, 'MATID_Reward_DungeonChasePlus'), ('MATID_H_Reward_FW_Elite', hlp, 'MATID_H_Reward_ExpUp')):
        if lab in M.labels: i = M.labels[lab]; M.texts[i] = txt.encode() + b'\0'
        else: M.add(lab, txt.encode() + b'\0', tmpl)
    open(p, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(p); print(lang, [M2.texts[M2.labels[l]].split(b'\0')[0].decode() for l in ('MATID_Reward_FW_Elite', 'MATID_H_Reward_FW_Elite')])
