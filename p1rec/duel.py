"""Owner 2026-12-10 (2.0.0 path commands, Fist path; replaces the planned Pressure Point): "make it into duel: mark an adjacent
foe; unit and marked foe can only attack each other until one is fallen. Unit gets hit, crit and avo+5 for each turn (enemy
turn counts as a turn)". Data half; code half duel_code.py (pairing, target lock, phase stacks, end of the duel).
Rows (Skill.bin):
  SID_FW_決闘              command: clone of SID_FW_鬨の声 (War Cry: top-level 種類 2 entry, foe targeting through 強制装備
                           IID_特技用妨害 + 同時習得 SID_必中攻撃, no 戦闘モーション) with single-target adjacent selection
                           (選択方法 1, 選択対象 1 foe, 効果対象 1, 内/外射程 1, no area). 無効スキル: any duelist marker
                           (one duel at a time). コマンド名 MID_BtlMenu_Skill_Duel, BMAPモーション Command (placeholder until the
                           owner picks a gesture), 発動サウンド as War Cry.
  SID_[e]FW_決闘[印]       given to the foe: hidden, no stats, 周期 09 寿命 1, 配置確率 0xFA = duel_code.py's grant trigger.
  SID_[e]FW_決闘[甲1..8]   pair k marker on the duelist, SID_[e]FW_決闘[乙1..8] on the foe: visible "Duel", no stats,
                           周期 01 寿命 0 (map-long, as Off the Leash / Simon's marker); duel_code.py removes them when the
                           partner is gone. Eight pairs = eight duels at once on a map.
  SID_[e]FW_決闘[強化]     the duelist's bonus: flat 命中 / 回避 / 必殺 +5, 重複数 32: duel_code.py adds it again at each phase
                           start of the duelist's or the foe's army (the game stacks a status added again up to 重複数, and
                           the flat combat stats are multiplied by the stack count: see stack_pct_code.py), map-long,
                           removed with the duel.
  Clone base for the statuses: SID_[e]冷狂の歌_３部[効果] (timing-2 timed song status), stats cleared.
Job.bin 所持スキル: JID_セスタス (Pugilist), JID_バトルモンク (War Monk), JID_ザ・ゴッドハンド (The Godhand), after the last named
ability. Text: Skill.msbt (names, helps), System_Bmap.msbt (menu label). Backups bak_duel/ (first run). In place and idempotent.
Runs skill_tiers_fix.py and check_class_abilities.py. Not tested in game."""
import sys, os, shutil, subprocess, zstandard, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_duel/'
os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, MK, BON = 'SID_FW_決闘', 'SID_[e]FW_決闘[印]', 'SID_[e]FW_決闘[強化]'
PA = ['SID_[e]FW_決闘[甲%d]' % k for k in range(1, 9)]; PB = ['SID_[e]FW_決闘[乙%d]' % k for k in range(1, 9)]
JOBS = ['JID_セスタス', 'JID_バトルモンク', 'JID_ザ・ゴッドハンド']
CMD = 'MID_BtlMenu_Skill_Duel'
T = {'MSID_FW_Duel': ('MSID_Guard', 'Duel', '决斗'),
     'MSID_H_FW_Duel': ('MSID_H_Guard', 'Mark an adjacent foe: it and this unit can only\nattack each other until one falls. Hit, Crit and\nAvo +5 per turn, enemy phases included.',
                        '标记相邻的敌人：双方只能互相攻击，\n直至一方倒下。每回合命中、必杀、\n回避+5（敌方回合也计算）。'),
     'MSID_H_R_FW_Duel': ('MSID_H_R_Def_Avo', 'Dueling: can only attack its duel partner.', '决斗中：只能攻击决斗对手。'),
     'MSID_FW_DuelBonus': ('MSID_Guard', 'Duel Focus', '决斗专注'),
     'MSID_H_R_FW_DuelBonus': ('MSID_H_R_Def_Avo', 'Hit, Crit and Avo +5 for each turn of the duel.', '决斗中每回合命中、必杀、回避+5。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Duel', '决斗')}
for _, en, cn in list(T.values()) + list(MENU.values()):
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn), cn
F1 = 1065353216
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[5], sf[9], sf[10], sf[31], sf[40], sf[46], sf[47], sf[49], sf[52], sf[53], sf[61], sf[62], sf[63], sf[119], sf[120], sf[124],
        sf[126], sf[127], sf[128], sf[129], sf[130], sf[140], sf[147], sf[148], sf[151]) == \
    ('コマンド名', '選択方法', '選択対象', '無効スキル', '効果対象', '内射程', '外射程', '重複数', '周期', '寿命', '命中', '回避', '必殺',
     '同時習得スキル', '付与効果スキル', '強制装備', '効果範囲', '表示範囲', '範囲近', '範囲遠', '配置確率', '表示', '戦闘モーション',
     'BMAPモーション', '発動サウンド')
assert all(S.F[j][1] == 's16' for j in (61, 62, 63)) and S.F[49][1] == 'u8' and S.F[130][1] == 'u8'
if A not in S.rows: S.clone('SID_FW_鬨の声', A)
for k in [MK, BON] + PA + PB:
    if k not in S.rows: S.clone('SID_[e]冷狂の歌_３部[効果]', k)
def st(k, j, v):
    if S.get(k, j) != v: S.sptr(k, j, v)
def ls(k, j, v):
    if (S.get(k, j) or []) != v: S.strs(k, j, v)
def nm(k, j, v):
    if S.get(k, j) != v: S.num(k, j, v)
def flt(k, j, v):
    assert S.F[j][1] == 'float'
    if S.get(k, j) != v: struct.pack_into('<I', S.K.data, S.o(k) + S.F[j][3], v)
def cyc(k, j, b):   # u8[] field (schema entry size 1), one value
    assert S.F[j][1] == 'u8[]'
    if S.get(k, j) == ['%02x' % b]: return
    a = S.o(k) + S.F[j][3]; arr = S.K.append(bytes([b]) + bytes(7))
    struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
# ---- command
st(A, 0, 'MSID_FW_Duel'); st(A, 2, 'MSID_H_FW_Duel'); st(A, 5, CMD)
nm(A, 9, 1); nm(A, 10, 1); nm(A, 40, 1); nm(A, 46, 1); nm(A, 47, 1)
for j in (126, 127):
    if S.get(A, j): S.K.ptr.pop(S.o(A) + S.F[j][3], None)
nm(A, 128, 0); nm(A, 129, 0)
assert S.get(A, 124) == 'IID_特技用妨害' and S.get(A, 119) == ['SID_必中攻撃'] and not S.get(A, 147)
ls(A, 120, [MK]); st(A, 148, 'Command')
# ---- statuses: no stat changes, then per row
for k in [MK, BON] + PA + PB:
    for j in range(54, 120):
        if S.F[j][1] == 'float': flt(k, j, F1)
        elif S.F[j][1] in ('s8', 's16') and S.get(k, j): nm(k, j, 0)
    ls(k, 3, []); nm(k, 49, 1)
st(MK, 0, 'MSID_FW_Duel'); st(MK, 2, 'MSID_H_R_FW_Duel'); cyc(MK, 52, 9); nm(MK, 53, 1); nm(MK, 140, 4); nm(MK, 130, 0xFA)
for k in PA + PB:
    st(k, 0, 'MSID_FW_Duel'); st(k, 2, 'MSID_H_R_FW_Duel'); cyc(k, 52, 1); nm(k, 53, 0); nm(k, 140, 44); nm(k, 130, 0)
st(BON, 0, 'MSID_FW_DuelBonus'); st(BON, 2, 'MSID_H_R_FW_DuelBonus'); cyc(BON, 52, 1); nm(BON, 53, 0); nm(BON, 140, 44); nm(BON, 130, 0)
for j in (61, 62, 63): nm(BON, j, 5)
nm(BON, 49, 32)
if S.get(A, 31) != [[p] for p in PA]: S.nested(A, 31, [[p] for p in PA])   # 無効スキル: any duelist marker (one duel at a time)
S.save(G + 'Skill.bin')
# ---- Job.bin
S = SK(G + 'Skill.bin'); J = SK(G + 'Job.bin'); assert J.F[14][0] == '所持スキル'
named = lambda s: s in S.rows and S.get(s, 0) and not s.startswith('SID_[e]')
for j in JOBS:
    own = list(J.get(j, 14) or [])
    if A in own: continue
    nmd = [i for i, s in enumerate(own) if named(s)]; own.insert(nmd[-1] + 1 if nmd else len(own), A); J.strs(j, 14, own)
J.save(G + 'Job.bin')
# ---- text
C = zstandard.ZstdCompressor(level=19)
for fn, rows in (('Skill', T), ('System_Bmap', MENU)):
    for n, lang in enumerate(('USen', 'CNzh')):
        p = R + 'Msg/%s/%s.msbt.zst' % (lang, fn); MB, _ = msbtx.load(p)
        for l, v in rows.items():
            x = v[1 + n].encode() + b'\0'
            if l in MB.labels: MB.texts[MB.labels[l]] = x
            else: MB.add(l, x, v[0])
        open(p, 'wb').write(C.compress(MB.encode()))
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-420:])
# ---- checks against the backups
B, N = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= {A, MK, BON} | set(PA) | set(PB), diff
print('Skill rows new / changed vs backup:', len(diff))
print('command:', {N.F[i][0] + str(i): N.get(A, i) for i in (5, 9, 10, 31, 40, 46, 47, 119, 120, 124, 126, 128, 129, 147, 148, 151)})
print('bonus stats:', {N.F[j][0] + str(j): N.get(BON, j) for j in range(54, 120) if N.F[j][1] in ('s8', 's16') and N.get(BON, j)}, '重複数', N.get(BON, 49))
for k in [MK] + PA[:1] + PB[:1]:
    assert not [j for j in range(54, 120) if N.F[j][1] in ('s8', 's16') and N.get(k, j)], k
    print(k, N.get(k, 52), N.get(k, 53), N.get(k, 140), N.get(k, 130))
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if [NJ.get(k, i) for i in range(len(NJ.F))] != [BJ.get(k, i) for i in range(len(BJ.F))]]
assert set(jd) <= set(JOBS), jd
print('Job rows changed:', jd)
