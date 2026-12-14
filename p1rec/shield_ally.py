"""Owner 2026-12-10 (2.0.0 path commands, Armour path): Shield Ally, chose "Build Shield Ally as planned" ("Pick an adjacent ally:
until the next player phase, attacks on that ally hit this unit instead, at half damage") and "the battle scene should show the
guarding unit intercepting and taking the hit like the dungeon guard sequence". Data half; code half in duel_code.py (pairing,
guard side in the battle, half damage to the shielder after the combat).
Rows (Skill.bin):
  SID_FW_盾の守り          command: clone of SID_FW_修理 (Repair: top-level 種類 2, adjacent-ally targeting of SID_攻勢指揮)
                           with BMAPモーション Command and War Cry's sound (placeholders); 無効スキル any 盾k (one at a time).
  SID_[e]FW_盾の守り[印]   given to the ally: hidden, no stats, 周期 03 寿命 1, 配置確率 0xFB = duel_code.py's grant trigger.
  SID_[e]FW_盾の守り[盾1..8] on the shielder ("Shield Ally"), SID_[e]FW_盾の守り[護1..8] on the ally ("Shielded"): visible, no
                           stats, 周期 03 寿命 1 (gone at the next player phase start: event 0x208 has bit 3, see war_cry.py).
Job.bin 所持スキル: Armored Knight JID_重装歩兵, Dreadnought JID_ヘヴィアーマー, Castle Knight JID_フォートレス, Cataphract
JID_カタフラクト (+下馬), Great Knight JID_グレートナイト (+下馬). Text: Skill.msbt, System_Bmap.msbt (US / CN; UK = US at
packaging). Backups bak_shield/ (first run). In place and idempotent. Runs skill_tiers_fix.py and check_class_abilities.py.
Not tested in game."""
import sys, os, shutil, subprocess, zstandard, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_shield/'
os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, MK = 'SID_FW_盾の守り', 'SID_[e]FW_盾の守り[印]'
PA = ['SID_[e]FW_盾の守り[盾%d]' % k for k in range(1, 9)]; PB = ['SID_[e]FW_盾の守り[護%d]' % k for k in range(1, 9)]
JOBS = ['JID_重装歩兵', 'JID_ヘヴィアーマー', 'JID_フォートレス', 'JID_カタフラクト', 'JID_カタフラクト下馬', 'JID_グレートナイト', 'JID_グレートナイト下馬']
CMD = 'MID_BtlMenu_Skill_ShieldAlly'
T = {'MSID_FW_ShieldAlly': ('MSID_Guard', 'Protect', '守护'),
     'MSID_H_FW_ShieldAlly': ('MSID_H_Guard', 'Pick an adjacent ally: until your next phase, this\nunit steps in and takes the hits aimed at it,\nat half damage.',
                              '选择相邻的我方单位：直至我方下回合，\n本单位代其承受攻击，伤害减半。'),
     'MSID_H_R_FW_ShieldAlly': ('MSID_H_R_Def_Avo', 'Guarding an ally: takes half the damage aimed at it.', '守护友军：承受其所受攻击的一半伤害。'),
     'MSID_FW_Shielded': ('MSID_Guard', 'Shielded', '受守护'),
     'MSID_H_R_FW_Shielded': ('MSID_H_R_Def_Avo', 'Hits on this unit are taken by its guard.', '攻击由守护者代为承受。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Protect', '守护')}   # 'Protect': owner 2026-12-14 (protect_text.py)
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
if A not in S.rows: S.clone('SID_FW_修理', A)
for k in [MK] + PA + PB:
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
st(A, 0, 'MSID_FW_ShieldAlly'); st(A, 2, 'MSID_H_FW_ShieldAlly'); st(A, 5, CMD)
assert (S.get(A, 9), S.get(A, 10), S.get(A, 40), S.get(A, 46), S.get(A, 47)) == (1, 2, 2, 1, 1) and S.get(A, 124) == 'IID_無し'
ls(A, 120, [MK]); st(A, 148, '計略'); st(A, 151, 'SE_ACT_Gambit_ZOC_Appear')
# ---- statuses: no stat changes
for k in [MK] + PA + PB:
    for j in range(54, 120):
        if S.F[j][1] == 'float': flt(k, j, F1)
        elif S.F[j][1] in ('s8', 's16') and S.get(k, j): nm(k, j, 0)
    ls(k, 3, []); nm(k, 49, 1); cyc(k, 52, 3); nm(k, 53, 1)
st(MK, 0, 'MSID_FW_Shielded'); st(MK, 2, 'MSID_H_R_FW_Shielded'); nm(MK, 140, 4); nm(MK, 130, 0xFB)
for k in PA:
    st(k, 0, 'MSID_FW_ShieldAlly'); st(k, 2, 'MSID_H_R_FW_ShieldAlly'); nm(k, 140, 44); nm(k, 130, 0)
for k in PB:
    st(k, 0, 'MSID_FW_Shielded'); st(k, 2, 'MSID_H_R_FW_Shielded'); nm(k, 140, 44); nm(k, 130, 0)
if S.get(A, 31) != [[p] for p in PA]: S.nested(A, 31, [[p] for p in PA])   # 無効スキル: already shielding someone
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
assert set(diff) <= {A, MK} | set(PA) | set(PB), diff
print('Skill rows new / changed vs backup:', len(diff))
print('command:', {N.F[i][0] + str(i): N.get(A, i) for i in (5, 9, 10, 31, 40, 46, 47, 119, 120, 124, 147, 148, 151)})
for k in [MK] + PA[:1] + PB[:1]:
    assert not [j for j in range(54, 120) if N.F[j][1] in ('s8', 's16') and N.get(k, j)], k
    print(k, N.get(k, 52), N.get(k, 53), N.get(k, 140), N.get(k, 130))
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if [NJ.get(k, i) for i in range(len(NJ.F))] != [BJ.get(k, i) for i in range(len(BJ.F))]]
from pathcmd3_common import CLS1213, CLS1214   # cmd_classes_1213.py adds Guardian / Sentinel (and other commands) later
assert set(jd) <= set(JOBS) | {j for C in (CLS1213, CLS1214) for c, (col, l) in C.items() for j in l}, jd
print('Job rows changed:', jd)
