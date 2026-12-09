"""Owner 2026-12-09 (see stack_pct_code.py for the quotes and the code half): stacking stat bonuses become a % of the unit's own stat.
Reading taken: normal +5% per stack, Prestige +8% per stack (owner: "prestige should make the % higher"; the number is ours), 5 stacks
(max +25% / +40%). Every stat of these rows changes, including the +1 / +3 ones (owner approved "all of them +5% per stack"); Mov stays flat.
Rows: the effect rows below get flat stat 0, multiplier 1 + pct (base stats: float = s16 index + 11; combat Atk..AS: + 9) and 重複数 5.
stack_pct_code.py makes the multiplier grow with the stack count for rows with 重複数 5. Help texts EN + CN rewritten (base-game
Accelerate / Devil's Luck / Meridian Expansion lose their value tags: the values are now in the text). Hidden-display texts (Mars, Nydine,
Catania) also changed in hidden_display_data.py. Backups bak_stackpct/ (first run). Idempotent."""
import sys, os, struct, shutil, textwrap, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import msbtx
from sk import SK
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_stackpct/'; os.makedirs(BK, exist_ok=True)
FS = ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst')
for f in FS:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
N, P_ = 5, 8
ROWS = {'SID_[e]FW_Mars[e]': N, 'SID_[e]FW_Nydine_mag[e]': N, 'SID_FW_鉄経[h]': N, 'SID_FW_ucls_アンナ[h]': N, 'SID_FW_ucls_レダ[h]': N,
        'SID_[e]FW_ucls_ダンテ[h]': N, 'SID_[e]FW_ucls_チェイエン[h]': N, 'SID_[e]FW_Catania[e]': N, 'SID_FW_ucls_カターニャ[h]': N,
        'SID_[e]FW_ucls_カーラ[h]': N, 'SID_[e]加速[効果]': N, 'SID_[e]加速＋[効果]': N, 'SID_[e]悪運[効果]': N, 'SID_[e]悪運＋[効果]': N,
        'SID_[e]経路増築[効果]': N, 'SID_[e]FW_P_鉄経[h]': P_, 'SID_[e]FW_P_放犬[h]': P_, 'SID_[e]FW_P_銀の精神[効果]': P_, 'SID_[e]FW_P_順応[効果]': P_}
# flat stat index -> which stats each row had before (asserted on the backup), Mov (85) stays flat
BEFORE = {'SID_[e]FW_Mars[e]': {76: 2}, 'SID_[e]FW_Nydine_mag[e]': {77: 2}, 'SID_FW_鉄経[h]': {76: 2, 77: 2}, 'SID_FW_ucls_アンナ[h]': {80: 2},
          'SID_FW_ucls_レダ[h]': {83: 2}, 'SID_[e]FW_ucls_ダンテ[h]': {83: 2}, 'SID_[e]FW_ucls_チェイエン[h]': {78: 2}, 'SID_[e]FW_Catania[e]': {63: 3},
          'SID_FW_ucls_カターニャ[h]': {79: 1}, 'SID_[e]FW_ucls_カーラ[h]': {78: 1}, 'SID_[e]加速[効果]': {79: 1}, 'SID_[e]加速＋[効果]': {79: 2},
          'SID_[e]悪運[効果]': {80: 1}, 'SID_[e]悪運＋[効果]': {80: 2}, 'SID_[e]経路増築[効果]': {75: 2}, 'SID_[e]FW_P_鉄経[h]': {76: 3, 77: 3, 81: 1},
          'SID_[e]FW_P_放犬[h]': {57: 2, 58: 2, 85: 1}, 'SID_[e]FW_P_銀の精神[効果]': {81: 2, 82: 2}, 'SID_[e]FW_P_順応[効果]': {61: 2, 62: 2}}
ONE = 0x3f800000
fb = lambda x: struct.unpack('<I', struct.pack('<f', x))[0]
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
for k, b in BEFORE.items():
    nz = {i: B.get(k, i) for i in range(57, 119) if B.get(k, i) and not (B.F[i][1] == 'float' and B.get(k, i) == ONE)}
    assert nz == b, (k, nz); assert B.get(k, 19) == 2
    for i in b:
        if i == 85: continue
        fi = i + 11 if i >= 75 else i + 9
        assert S.F[fi][1] == 'float' and S.F[fi][0] == S.F[i][0] and S.F[i][1] == 's16', (i, fi)
        S.num(k, i, 0); struct.pack_into('<f', S.K.data, S.o(k) + S.F[fi][3], 1 + ROWS[k] / 100)
    S.num(k, 49, 5)
# the code gate (重複数 5, multiplier != 1) must catch only these rows
fl = list(range(66, 75)) + list(range(86, 97))
gate = sorted(k for k in S.rows if k and S.get(k, 49) == 5 and any(S.get(k, j) not in (0, ONE) for j in fl))
assert gate == sorted(ROWS), set(gate) ^ set(ROWS)
S.save(G + 'Skill.bin')
st = lambda n: '+%d%%' % n
T = {  # help label: (EN one line, wrapped at 55; CN with its line breaks)
 'MSID_H_FW_IronLitany': ('After defeating a foe, grants Str+5%, Mag+5% until the end of the map. (Max +25%)',
                          '打倒敌人时，力量+5%，魔力+5%\n（上限为+25%）。（持续到战斗地图结束）'),
 'MSID_H_FW_UCls_Ann': ("[Trickster/The Calamity] After defeating a foe, grants Lck+5% until the end of the map. (Max +25%) Halves foe's Hit during combat. Trigger % = Lck.",
                        '【欺诈师／绝祸神将】打倒敌人时，\n幸运+5%（上限为+25%）。（持续到地图结束）\n战斗时，根据幸运%几率发动。敌人的命中减半。'),
 'MSID_H_FW_UCls_Led': ("[Dancer/The Apsara] After defeating a foe, grants Cha+5% until the end of the map. (Max +25%) If unit's attack hits, inflicts Confusion. Trigger % = Cha ÷ 2.",
                        '【舞者／神乐神将】打倒敌人时，魅力+5%。\n（持续到地图结束，上限为+25%）命中时，\n根据（魅力÷2）%几率发动。使敌人陷入混乱状态。'),
 'MSID_H_FW_UCls_Dan': ("[Druid/The Avatar] Halves foe's Hit during combat. Trigger % = Cha. After defeating a foe, grants Cha+5% until the end of the map. (Max +25%)",
                        '【德鲁伊／圣转神将】战斗时，根据魅力%几率发动。\n敌人的命中减半。打倒敌人时，\n魅力+5%（上限为+25%）。（持续到地图结束）'),
 'MSID_H_FW_UCls_Che': ("[Bow Adept/The Calamity] In enemy's phase, unit attacks first. Trigger % = Dex ÷ 2. After defeating a foe, grants Dex+5% until the end of the map. (Max +25%)",
                        '【宗师射手／绝祸神将】在敌方行动阶段中战斗时，\n根据（技巧÷2）%几率先攻。打倒敌人时，\n技巧+5%（上限为+25%）。（持续到地图结束）'),
 'MSID_H_FW_UCls_Cat': ('[Celestial Trooper] After combat, grants Spd+5% until the end of the map. (Max +25%) Grants Mov+1.',
                        '【圣天翼兵】战斗后，\n速度+5%（上限为+25%）。\n（持续到战斗地图结束）移动力+1。'),
 'MSID_H_FW_UCls_Car': ('[The Apsara] When equipped with a bow, grants Rng+1. After combat, grants Dex+5% until the end of the map. (Max +25%)',
                        '【神乐神将】装备弓时，射程+1。战斗后，\n技巧+5%（上限为+25%）。（持续到地图结束）'),
 'MSID_H_Acceleration': ('After defeating a foe, grants Spd+5% until the end of the map. (Max +25%)',
                         '打倒敌人时，\n速度+5%（上限为+25%）。\n（持续到战斗地图结束）'),
 'MSID_H_BadLuck': ('After defeating a foe, grants Lck+5% until the end of the map. (Max +25%)',
                    '打倒敌人时，\n幸运+5%（上限为+25%）。\n（持续到战斗地图结束）'),
 'MSID_H_RouteExtension': ('After defeating a foe, grants max HP+5% until the end of the map. (Max +25%)',
                           '打倒敌人时，\nHP上限+5%（上限为+25%）。\n（持续到战斗地图结束）'),
 'MSID_H_FW_P_Litany': ('After defeating a foe, grants Str+8%, Mag+8%, Def+8% until the end of the map. (Max +40%)',
                        '打倒敌人时，力量+8%，魔力+8%，\n防守+8%（上限为+40%）。\n（持续到战斗地图结束）'),
 'MSID_H_FW_P_Leash': ('After defeating a foe, grants Mov+1, Atk+8% until the end of the map. (Max Mov+5, Atk+40%)',
                       '打倒敌人时，移动力+1，攻击力+8%\n（上限为移动力+5，攻击力+40%）。\n（持续到战斗地图结束）'),
 'MSID_H_FW_P_Silver': ('After combat, grants Def+8%, Res+8% until the end of the map. (Max +40%) Trigger % = Def.',
                        '战斗后，根据防守%几率发动。\n防守+8%，魔防+8%（上限为+40%）。\n（持续到战斗地图结束）'),
 'MSID_H_FW_P_Adaptability': ('After combat, grants Hit+8%, Avo+8% until the end of the map. (Max +40%)',
                              '战斗后，\n命中+8%，回避+8%（上限为+40%）。\n（持续到战斗地图结束）'),
}
# hidden-display rows: same text as hidden_display_data.py (edited there too); hidden_display.py wraps EN at 55
H = {}; exec(open('/home/claude/p1rec/hidden_display_data.py').read())
for key in ('Mars', 'Nydine', 'Catania'):
    h = [x for x in H if x[1] == key][0]; assert '%' in h[4] and '%' in h[5], (key, 'hidden_display_data.py not edited yet')
    T['MSID_H_FW_Disp_' + key] = (h[4].replace('\n', ' '), h[5])
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, tx in T.items():
        assert l in M.labels, l
        v = '\n'.join(textwrap.wrap(tx[0], 55)) if n == 0 else tx[1]
        q = v.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= (55, 24)[n], (lang, l, [len(x) for x in q], v)
        if n: assert not any(c.isascii() and c.isalpha() for c in v.replace('HP', '')), v
        M.texts[M.labels[l]] = (v + '\0').encode()
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
X = SK(BK + 'GameData_Skill.bin'); Y = SK(G + 'Skill.bin'); assert set(X.rows) == set(Y.rows)
ch = sorted({k for k in X.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)})
assert ch == sorted(ROWS), set(ch) ^ set(ROWS)
print('rows changed', len(ch), '| texts', len(T))
