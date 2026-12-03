"""1.4 batch (28 Nov):
 - Cai: 強制スキル + SID_献身の天冠 (Diadem of Constancy, the player-side row with the heal effect).
 - Eshmel, Anatolia: SID_神力の覚醒 (Divine Awakening) in LID_イシュマール / LID_アナトリア at level 1.
 - Mahna: SID_冥府の臓物 (Underworld Viscera) and a new song SID_FW_冥護の歌（マーナ） in LID_マーナ at level 1.
   The song is a copy of her Song of Passion; its effect skill SID_[e]FW_冥護の歌[効果] is a copy of the Passion effect
   (same 周期/寿命 = lasts as long as Passion does) carrying Underworld Boon's own halving fields instead of the
   Str/Mag multiplier.
 - Kalla: SID_FW_守りの歌 / SID_FW_祈りの歌 (Defense / Prayer Chant, copies of the mod's Hunting Chant pointing at the
   game's Def / Res chant effects) in LID_カーラ at level 1.
 - Stone of Lament (嘆きの飛礫): built like Shattering Fist (AssetTable AID_嘆きの飛礫 -> MagicConron_StoneCannon);
   item numbers are ours: might 8, weight 6, range 1-3, sure hit (SID_必中攻撃), 5 uses. Tome IID_FW_Kunlun_07,
   14th line at Anatolia, stock 1."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
from isfile import IsFile
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; GD = G + 'GameData/'
# ---------------- Skill.bin
S = SK(GD + 'Skill.bin'); SN = [f[0] for f in S.F]
def off(j): return S.F[j][3]
def clr_ptr(k, j):
    a = S.o(k) + off(j); S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
SONG, EFF = 'SID_FW_冥護の歌（マーナ）', 'SID_[e]FW_冥護の歌[効果]'
if EFF not in S.rows: S.clone('SID_[e]熱狂の歌_３部[効果]', EFF)
boon31 = S.get('SID_冥府の加護', 31); boon34 = S.get('SID_冥府の加護', 34)
assert S.get('SID_冥府の加護', 39) == ['3200'] and S.get('SID_冥府の加護', 38) == 25
S.sptr(EFF, 0, 'MSID_DarkProtection'); S.sptr(EFF, 2, 'MSID_H_DarkProtection'); S.strs(EFF, 3, [])
for j, v in ((19, 17), (21, 2), (37, 2847), (38, 25), (40, 1)): S.num(EFF, j, v)
S.val(EFF, 50); S.nested(EFF, 31, boon31); S.nested(EFF, 34, boon34); clr_ptr(EFF, 32)
for j in (87, 88): assert S.F[j][1] in ('f32', 'float', 'u32', 's32'), S.F[j]; struct.pack_into('<f', S.K.data, S.o(EFF) + off(j), 1.0)
S.strs(EFF, 119, ['SID_冥府の加護持ち'])
if SONG not in S.rows: S.clone('SID_FW_熱狂の歌（マーナ）', SONG)
S.sptr(SONG, 0, 'MSID_FW_BoonSong'); S.sptr(SONG, 2, 'MSID_H_FW_BoonSong'); S.strs(SONG, 3, []); clr_ptr(SONG, 7); S.strs(SONG, 120, [EFF])
for new, nm, hp, eff in (('SID_FW_守りの歌', 'MSID_TribalSongD', 'MSID_H_TribalSongD', 'SID_部族の守り歌[効果]'), ('SID_FW_祈りの歌', 'MSID_TribalSongM', 'MSID_H_TribalSongM', 'SID_部族の祈り歌[効果]')):
    assert eff in S.rows
    if new not in S.rows: S.clone('SID_FW_狩猟の歌', new)
    S.sptr(new, 0, nm); S.sptr(new, 2, hp); S.strs(new, 120, [eff])
if 'SID_FW_嘆きの飛礫' not in S.rows: S.clone('SID_FW_大地の顎', 'SID_FW_嘆きの飛礫')
S.sptr('SID_FW_嘆きの飛礫', SN.index('強制装備'), 'IID_嘆きの飛礫')
S.save(GD + 'Skill.bin'); S = SK(GD + 'Skill.bin')
for k in (EFF, SONG, 'SID_FW_守りの歌'):
    print(k, [(SN[j], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, 1065353216)])
# ---------------- Person.bin
P = SK(GD + 'Person.bin'); cur = list(P.get('PID_カイ', 13))
if 'SID_献身の天冠' not in cur:
    i = cur.index('SID_魂魄の天冠[カイ]') + 1; cur.insert(i, 'SID_献身の天冠'); P.strs('PID_カイ', 13, cur); P.save(GD + 'Person.bin')
print('Cai', SK(GD + 'Person.bin').get('PID_カイ', 13)[:6])
# ---------------- Growth.bin learn lists
K = IsFile(open(GD + 'Growth.bin', 'rb').read()); RS = 72
lab = {n: l for l, n in K.labels}
def lists():
    a = [l for l, n in K.labels if n.startswith('LID_')]; return a
def allids():
    m = 0
    for h in lists():
        m = max(m, struct.unpack_from('<H', K.data, h + 0x16)[0]); c = struct.unpack_from('<H', K.data, h + 0x12)[0]
        if c: b = K.target(h + 0x20)[1]; m = max([m] + [struct.unpack_from('<H', K.data, b + RS * q + 0x16)[0] for q in range(c)])
    return m
gid = allids()
def add(lid, skills, tmpl_skill):
    global gid
    h = lab[lid]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    have = [K.pstr(K.ptr[b + RS * q + 40][1]) for q in range(c)]
    skills = [s for s in skills if s not in have]
    if not skills: print(lid, 'already'); return
    old = [(bytes(K.data[b + RS * q:b + RS * (q + 1)]), {t - (b + RS * q): K.ptr[t] for t in K.ptr if b + RS * q <= t < b + RS * (q + 1)}) for q in range(c)]
    tq = have.index(tmpl_skill) if tmpl_skill else None
    blob = K.append(bytes(RS * (c + len(skills))))
    for q, (raw, ptrs) in enumerate(old):
        o = blob + RS * q; K.data[o:o + RS] = raw
        for rel, v in ptrs.items(): K.ptr[o + rel] = v
    for n, sk in enumerate(skills):
        o = blob + RS * (c + n); raw, ptrs = old[tq if tq is not None else 0]
        K.data[o:o + RS] = raw
        for rel, v in ptrs.items(): K.ptr[o + rel] = v
        gid += 1; struct.pack_into('<H', K.data, o + 0x10, c + n); struct.pack_into('<H', K.data, o + 0x16, gid)
        K.data[o + 32] = 1; K.data[o + 33] = 0; K.data[o + 34] = 0
        K.ptr.pop(o + 64, None); struct.pack_into('<HH', K.data, o + 56, 0, 8); struct.pack_into('<Q', K.data, o + 64, 0)
        K.set_ptr(o + 40, ('s', sk))
    struct.pack_into('<H', K.data, h + 0x12, c + len(skills)); K.set_ptr(h + 0x20, ('d', blob)); print(lid, '+', skills)
add('LID_イシュマール', ['SID_神力の覚醒'], None); add('LID_アナトリア', ['SID_神力の覚醒'], None)
add('LID_マーナ', ['SID_冥府の臓物', SONG], 'SID_FW_熱狂の歌（マーナ）'); add('LID_カーラ', ['SID_FW_守りの歌', 'SID_FW_祈りの歌'], None)
open(GD + 'Growth.bin', 'wb').write(K.encode())
K = IsFile(open(GD + 'Growth.bin', 'rb').read()); lab = {n: l for l, n in K.labels}
for lid in ('LID_イシュマール', 'LID_アナトリア', 'LID_マーナ', 'LID_カーラ'):
    h = lab[lid]; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
    print(lid, c, [(K.pstr(K.ptr[b + RS * q + 8][1]), K.pstr(K.ptr[b + RS * q + 40][1]), K.data[b + RS * q + 32], K.data[b + RS * q + 33], struct.unpack_from('<H', K.data, b + RS * q + 0x16)[0]) for q in range(c - 2, c)])
