"""Long (PID_ロン) as a recruit: skills, self-heal spell, learnset, Person/Profile, bond table, scout rows, hub row."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'

# ---------------- Skill.bin
S = SK(G + 'Skill.bin')
def clear(k, j): S.K.ptr.pop(S.o(k) + S.F[j][3], None)
def new(src, sid, name, help_):
    if sid not in S.rows: S.clone(src, sid)
    if name: S.sptr(sid, 0, name)
    else: clear(sid, 0)
    if help_: S.sptr(sid, 2, help_)
    else: clear(sid, 2)
    clear(sid, 1); S.strs(sid, 3, [])
# Qi Gong: gauntlet attack, Trigger % = Mag -> the attack counts as magical and unit makes a follow-up
new('SID_ヒールアーマー', 'SID_FW_気功', 'MSID_FW_QiGong', 'MSID_H_FW_QiGong')
S.num('SID_FW_気功', 8, 10); S.num('SID_FW_気功', 15, 0); S.num('SID_FW_気功', 140, 15)
S.nested('SID_FW_気功', 30, [['SID_格闘']]); S.nested('SID_FW_気功', 31, [['SID_個人スキル無効'], ['SID_銃装備']])
S.strs('SID_FW_気功', 120, ['SID_魔法攻撃効果', 'SID_魔法防御効果', 'SID_強制追撃効果'])
S.sptr('SID_FW_気功', 144, 'MartialArts_Attack_04'); S.sptr('SID_FW_気功', 154, 'IconSkill_FlowQigong')
# Reversing Palm / +: gauntlet hit inflicts Str/Mag Shift on the foe
for sid, plus in (('SID_FW_逆掌', False), ('SID_FW_逆掌＋', True)):
    new('SID_[e]FW_Fabio', sid, 'MSID_FW_RevPalm', 'MSID_H_FW_RevPalmP' if plus else 'MSID_H_FW_RevPalm')
    S.num(sid, 8, 1); S.num(sid, 12, 1); S.num(sid, 15, 200); S.num(sid, 140, 15)
    S.nested(sid, 30, [['SID_格闘']]); S.strs(sid, 120, ['SID_攻転'])
    S.sptr(sid, 154, 'OnMap_IconBadStatus_Invert')
    if not plus:
        S.num(sid, 27, 1016); S.num(sid, 28, 5); S.num(sid, 29, 1002)       # Trigger % = Mag
        S.nested(sid, 31, [['SID_FW_逆掌＋']])
# Yin-Yang Reversal: support art, Str/Mag Shift on self (copy of Clear Mind, which does Def/Res Shift)
new('SID_心頭滅却', 'SID_FW_陰陽転', 'MSID_FW_YinYang', 'MSID_H_FW_YinYang')
S.strs('SID_FW_陰陽転', 120, ['SID_攻転'])
# Qi Circulation: Heal that can also target the caster (range 0-1)
if 'SID_FW_内息' not in S.rows: S.clone('SID_ライブ', 'SID_FW_内息')
S.sptr('SID_FW_内息', 124, 'IID_FW_内息')
S.save(G + 'Skill.bin')

I = SK(G + 'Item.bin'); IF = [f[0] for f in I.F]
if 'IID_FW_内息' not in I.rows: I.clone('IID_ライブ', 'IID_FW_内息')
I.sptr('IID_FW_内息', 0, 'MIID_FW_QiCirc'); I.sptr('IID_FW_内息', 2, 'MIID_H_FW_QiCirc'); I.num('IID_FW_内息', IF.index('内射程'), 0)
I.save(G + 'Item.bin')

# ---------------- Growth.bin: LID_ロン
K = IsFile(open(G + 'Growth.bin', 'rb').read())
def lid_sheet():
    sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; return inst, sc.types[inst['type']]
inst, t = lid_sheet(); F = t['fields']
def hdr(name):
    inst, _ = lid_sheet()
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r
        if key(K, a) == name: return a
def rows_of(name):
    a = hdr(name); cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]; tg = K.target(a + 0x20)[1]
    return [[cell(K, tg + 72 * i, f) for f in F] for i in range(cnt)]
if hdr('LID_ロン') is None:
    base = rows_of('LID_ヨーカイ')
    rep = {(1, 0, 0): 'SID_気の熟知', (20, 0, 0): 'SID_FW_逆掌', (35, 0, 0): 'SID_FW_逆掌＋',
           (0, 4, 3): 'SID_豪拳一撃', (0, 4, 5): 'SID_FW_陰陽転', (0, 4, 7): 'SID_精霊拳', (0, 4, 9): 'SID_暗殺拳',
           (0, 6, 3): 'SID_FW_内息'}
    L = []
    for lv, ty, rk, sk, cond in base:
        if sk == 'SID_破戒僧の教え': continue
        L.append((lv, ty, rk, rep.get((lv, ty, rk), sk)))
    L += [(0, 4, 11, 'SID_バトルラッシュ'), (0, 8, 9, 'SID_調魂＋')]
    inst, _ = lid_sheet(); n = inst['count']; end = inst['rows'] + 48 * n
    ids = []
    for r in range(n):
        a = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]
        if c:
            tg = K.target(a + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, tg + 72 * i + 0x16)[0] for i in range(c)]
    nid = max(ids) + 1
    src = hdr('LID_カストール'); sub_t = bytes(K.data[K.target(src + 0x20)[1]:K.target(src + 0x20)[1] + 72]); hb = bytes(K.data[src:src + 48])
    K.insert(end, 48)
    for sl in [x for x in K.ptr if end <= x < end + 48]: K.ptr.pop(sl)
    K.data[end:end + 48] = hb
    K.set_ptr(end + 8, ('s', 'LID_ロン')); struct.pack_into('<HHHH', K.data, end + 0x10, n, len(L), 0, nid); nid += 1
    blk = K.append(bytes(72 * len(L)))
    for i, (lv, ty, rk, sk) in enumerate(L):
        o = blk + 72 * i; K.data[o:o + 72] = sub_t
        K.set_ptr(o + 8, ('s', 'LID_ロン')); struct.pack_into('<HHHH', K.data, o + 0x10, i, 1, 1, nid); nid += 1
        struct.pack_into('<BBB', K.data, o + 32, lv, ty, rk); K.set_ptr(o + 40, ('s', sk))
        struct.pack_into('<HH', K.data, o + 56, 0, 8); K.ptr.pop(o + 64, None)
    K.set_ptr(end + 0x20, ('d', blk))
    K.labels.append([end, 'LID_ロン']); K.labels.sort(key=lambda l: l[0])
    inst2, _ = lid_sheet(); struct.pack_into('<H', K.data, inst2['at'] + 0x12, n + 1)
    open(G + 'Growth.bin', 'wb').write(K.encode())

# ---------------- Reliance.bin: bond row + scout rows
R = SK(G + 'Reliance.bin'); ins = R.i; t = R.t
keys = [key(R.K, ins['rows'] + t['rs'] * r) for r in range(ins['count'])]
if 'RID_ロン' not in keys:
    SP = {'RID_アナトリア': 3, 'RID_サラン': 2, 'RID_ダイトウ': 2, 'RID_ハルヴィン': 2, 'RID_ナジャ': 2, 'RID_イシュマール': 4}
    R.clone('RID_カイ', 'RID_ロン'); N = len(keys) + 1
    def set_u8(k, vals):
        a = R.rows[k] + t['fields'][0][3]; arr = R.K.append(bytes(vals))
        struct.pack_into('<HH', R.K.data, a, len(vals), 1); R.K.set_ptr(a + 8, ('d', arr))
    for i, k in enumerate(keys):
        old = [int(x, 16) for x in cell(R.K, R.rows[k], t['fields'][0])]; assert len(old) == len(keys)
        set_u8(k, old + [SP.get(k, 1)])
    set_u8('RID_ロン', [0] * N)
    R.save(G + 'Reliance.bin')
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]; rs = st['rs']
cur = None; anna = []; have = False; ids = []
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    ids.append(struct.unpack_from('<H', K.data, o + 0x16)[0])
    if cur == 'PID_アンナ': anna.append(o)
    if cur == 'PID_ロン': have = True
if not have:
    n = si['count']; end = si['rows'] + rs * n; K.insert(end, rs * len(anna)); mg = Merger(K, K)
    for j, so in enumerate(anna):
        o = end + rs * j; mg.copy_bytes(so, o, rs); K.ptr.pop(o + 8, None)
        if j == 0: K.set_ptr(o + 8, ('s', 'PID_ロン')); K.labels.append([o, 'PID_ロン'])
        struct.pack_into('<H', K.data, o + 0x10, n + j); struct.pack_into('<H', K.data, o + 0x16, max(ids) + 1 + j)
    K.labels.sort(key=lambda l: l[0])
    sc = Schema(K); si2 = [i for i in sc.inst if i['name'] == 'スカウト'][0]; struct.pack_into('<H', K.data, si2['at'] + 0x12, n + len(anna))
    open(G + 'Reliance.bin', 'wb').write(K.encode())

# ---------------- Person.bin / Profile.bin
P = SK(G + 'Person.bin'); k = 'PID_ロン'
P.num(k, 2, 78); P.num(k, 3, 39); P.num(k, 85, 2); P.num(k, 33, 1)
for j in (34, 35, 38, 39): P.num(k, j, 0)
P.sptr(k, 20, 'RID_ロン'); P.strs(k, 12, ['LID_汎用', 'LID_ロン'])
P.strs(k, 13, ['SID_冥府値', 'SID_FW_気功', 'SID_FW_cls_バトルモンク'])
for j, v in zip(range(87, 96), [60, 55, 60, 70, 60, 40, 50, 50, 50]): P.num(k, j, v)
for j in range(98, 107): P.num(k, j, 255)
P.num(k, 113, 7); P.num(k, 115, 5); P.num(k, 114, 3)          # Brawl / White / Black ranks
P.num(k, 126, 1); P.num(k, 128, 1); P.num(k, 127, 1); P.num(k, 135, 16 | 32 | 64)
P.save(G + 'Person.bin')
Pr = SK(G + 'Profile.bin'); PF = [f[0] for f in Pr.F]; ix = PF.index; k = 'PRF_ロン'
Pr.sptr(k, ix('スカウト紹介文'), 'MID_ScoutInfo_Characteristic_Lon')
for f, v in {'肉': 1, '魚': 2, '野菜': 3, '甘味': 0, '辛味': 1, '苦味': 2, '珍味': 1}.items(): Pr.num(k, ix(f), v)
Pr.strs(k, ix('分類_好'), ['鍛錬', '旅行', '動物', '農業', '野菜']); Pr.strs(k, ix('分類_嫌'), ['甘味', '高級品'])
Pr.strs(k, ix('贈り物_好'), ['IID_武術訓練用の重り', 'IID_旅の老師の口伝録', 'IID_鍛錬用の石柱']); Pr.strs(k, ix('贈り物_嫌'), ['IID_甘いお菓子の小箱'])
Pr.save(G + 'Profile.bin')

# ---------------- Hub_000.bin: Part 1 Dagsion, Tuesdays at Anna's Friday spot
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
rs, sl = CH
if not find_rows('キャラ_A1_1部', rs, 'PID_ロン'):
    a = find_rows('キャラ_A1_1部', rs, 'アンナ_FW')[0]
    n = append_row('キャラ_A1_1部', rs, a)
    F.ptr.pop(n + 32, None); F.set_ptr(n + 32, ('s', 'PID_ロン')); F.ptr.pop(n + 40, None); F.set_ptr(n + 40, ('s', 'ロン_FW'))
    set_scripts(n, sl, [('曜日指定', ['火']), ('!キャラ配置済', ['ロン']), ('自由行動', []), ('月会話', [])])
    open(P, 'wb').write(F.encode())
print('ok')
