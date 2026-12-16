"""Only Original Difficulty is built. The kind 65 description below documents the old migration.

Historical implementation notes follow.
Owner 2026-12-03 (one pack with in-game switches; design/pack_switch_design.md): two Boons of Salvation used as switches,
copies of the Carry-Over row (one level, cost 0, no clear requirement), listed right after Clear Data Carry-Over:
- kind 65, key 5章以降 (variables 因果報酬_レベル_5章以降 / 因果報酬_状態_5章以降): Original Outfits
- kind 66, key 6章以降 (variables 因果報酬_レベル_6章以降 / 因果報酬_状態_6章以降): Original Difficulty
Kinds 65-79 are inside the N = 80 tables of recruit_boons_code.py; static name list 0x1FD9C48[k-32] gives 5章以降 / 6章以降.
Switch ON = owned (レベル >= 1) and 状態 != 1 (the game's test 0x9EC5AC); not bought = the mod's default (outfits and
difficulty changes on). Read in code by the switch hooks (pack_switch_*.py). Achievement.msbt USen / CNzh name + help.
Based on carry_boon.py. Idempotent. Run after recruit_boons_data.py / carry_boon.py if those are re-run.
Owner 2026-12-03 (the outfit button replaces the Original Outfits switch): only the kind 66 row is built now, right after
4章以降. When the files still hold the kind 65 row (5章以降), they are first restored from bak_switchboons (checked: the
result equals the previous files minus the 5章以降 row and its two Achievement labels). Previous version
switch_boons.before_nooutfit.py."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
import os, shutil
BK = '/home/claude/p1rec/bak_switchboons/'; os.makedirs(BK, exist_ok=True)
for f in ('GameData/Reward.bin', 'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst'):
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
COST = 0
_K0 = IsFile(open(R + 'GameData/Reward.bin', 'rb').read()); _S0 = Schema(_K0); _x0 = [x for x in _S0.inst if x['name'] == '因果報酬'][0]
if '5章以降' in [key(_K0, _x0['rows'] + _S0.types[_x0['type']]['rs'] * r) for r in range(_x0['count'])]:
    for f in ('GameData/Reward.bin', 'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst'):
        shutil.copy(BK + f.replace('/', '_'), R + f)
    print('restored from bak_switchboons (Original Outfits row removed)')
ROWS = [(66, '6章以降', 'FW_OrigDiff', '4章以降')]
for KIND, SUF, TAG, AFTER in ROWS:
  if True:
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
        K.set_ptr(end + 0x20, ('s', 'MATID_Reward_%s' % TAG)); K.set_ptr(end + 0x30, ('s', 'MATID_H_Reward_%s' % TAG))
        K.data[end + 0x38] = KIND; K.data[end + 0x39] = 1; K.data[end + 0x3a] = 1; K.data[end + 0x3b] = 0; struct.pack_into('<H', K.data, end + 0x3c, COST)
        struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + 1)
        open(P, 'wb').write(K.encode())
    K = IsFile(open(P, 'rb').read()); S, x, t = inst(); rows = x['rows']; cnt = x['count']
    keys = [key(K, rows + rs * r) for r in range(cnt)]
    rec = [r for r in range(cnt) if 33 <= K.data[rows + rs * r + 0x38] <= 61]
    me = keys.index(SUF); first = keys.index(AFTER) + 1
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
    print('order', [(r, key(K, x['rows'] + rs * r), K.data[x['rows'] + rs * r + 0x38]) for r in range(79, 86)])
    r = [r for r in range(x['count']) if key(K, x['rows'] + rs * r) == SUF][0]
    print('row', r, 'of', x['count'], [cell(K, x['rows'] + rs * r, f) for f in F])
TX = {'USen': {'FW_OrigDiff': ('Original Difficulty', 'Enemies follow the base game: no Hard bonuses, enemy\nclass skills, larger skirmishes or AI changes.\nApplies from the next map.')},
      'CNzh': {'FW_OrigDiff': ('原版难度', '敌军按原版难度：无困难加成、\n敌军职阶技能、扩大遭遇战及\n战术调整。下一张地图起生效。')}}
C = zstandard.ZstdCompressor(level=19)
for lang, d in TX.items():
    p = R + 'Msg/%s/Achievement.msbt.zst' % lang; M, _ = msbtx.load(p)
    for TAG, (name, hlp) in d.items():
        assert len(hlp.split('\n')) <= 3 and max(len(l) for l in hlp.split('\n')) <= (55 if lang == 'USen' else 24), (lang, TAG)
        if lang == 'CNzh': assert not any(c.isascii() and c.isalpha() for c in name + hlp), 'English in CNzh'
        for lab, txt, tmpl in (('MATID_Reward_' + TAG, name, 'MATID_Reward_DungeonChasePlus'), ('MATID_H_Reward_' + TAG, hlp, 'MATID_H_Reward_ExpUp')):
            if lab in M.labels: i = M.labels[lab]; M.texts[i] = txt.encode() + b'\0'
            else: M.add(lab, txt.encode() + b'\0', tmpl)
    open(p, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(p); print(lang, [M2.texts[M2.labels[l]].split(b'\0')[0].decode()[:30] for t_ in d for l in ('MATID_Reward_' + t_, 'MATID_H_Reward_' + t_)])
