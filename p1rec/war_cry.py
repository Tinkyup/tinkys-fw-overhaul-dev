"""Owner 2026-12-10 (2.0.0 path commands, Axe path): War Cry, a top-level battle command for Brigand, Warrior,
Blacksmith, Battlemaster and The Eternal ("foes within 3 get atk -5 and spd -25%. foes will prioritize attacking unit";
gesture "A" (Command); "it shouldn't have a in combat animation"; "no need to modify in combat idle like riposte";
"Approve" with the card "Build stats now, taunt after"). Taunt (AI targets the user) is not in this script: not traced yet.
Rows (Skill.bin):
  SID_FW_鬨の声           command: clone of SID_FW_リポストの構え (top-level 種類 2 entry, no 必要スキル) with the foe-area
                          targeting of the game's SID_狂騒の歌_３部 (選択方法 4, 選択対象 1, 効果対象 1, 強制装備
                          IID_特技用妨害, 同時習得 SID_必中攻撃) and range RID_範囲２ (1-2, as SID_熱狂の歌; owner 2026-12-10 "revise this to 2 spaces"; was RID_範囲３ 1-3).
                          コマンド名 MID_BtlMenu_Skill_WarCry, BMAPモーション Command (owner's pick "A"), no 戦闘モーション,
                          命中エフェクト Bmap_StatusDown (each foe hit), 演出ボイス BlazeArts1, 発動サウンド SE_ACT_Gambit_ZOC_Appear.
  SID_[e]FW_鬨の声[効果]  clone of SID_[e]冷狂の歌_３部[効果] (the game's timed song status): 物攻 -10, 魔攻 -10 (-5 until balance_pass.py, 2026-12-29), ×速さ 0.75
                          (守備 / 魔防 multipliers back to 1.0), 周期 ['09'] 寿命 1, 重複数 1.
  周期 traced in main.mem: 0x7006C0 builds skill +0x428 |= 1 << byte for each 周期 byte; 0x6E0DC0 (phase start) ticks
  statuses through 0x857680 with event 0x208 for the player army's own phase, 8 for another army's own phase, and 0x200
  for every non-player unit at the player phase start. So '09' (bit 9) on a foe runs out at the start of the next player
  phase, i.e. it lasts through the foe's own phase ('03' = bit 3 would run out at the foe's phase start).
Job.bin 所持スキル: SID_FW_鬨の声 after the class's last named ability. Text: Skill.msbt (name, help, status help),
System_Bmap.msbt (menu label). Backups bak_warcry/ (first run). In place and idempotent (run again after scripts that
rebuild Skill.bin / Job.bin from older backups). Runs skill_tiers_fix.py and check_class_abilities.py. Not tested in game."""
import sys, os, shutil, subprocess, zstandard, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_warcry/'
os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, E1 = 'SID_FW_鬨の声', 'SID_[e]FW_鬨の声[効果]'
TM, UM = 'SID_[e]FW_鬨の声[挑発]', 'SID_[e]FW_鬨の声[済]'   # taunt marker (user) / used-this-turn marker (user's army)
JOBS = ['JID_ブリガンド', 'JID_ウォーリアー', 'JID_バトルマスター', 'JID_ジ・エターナル']
NOT = ['JID_鍛冶師']   # owner 2026-12-10: "exclude blacksmith" (it had War Cry in the first build)
CMD = 'MID_BtlMenu_Skill_WarCry'
T = {'MSID_FW_WarCry': ('MSID_Guard', 'War Cry', '战吼'),
     'MSID_H_FW_WarCry': ('MSID_H_Guard', "Inflicts Atk-10 and Spd-25% on foes within\n2 spaces until unit's next phase.",
                          '使2格内的敌人攻击-10，速度-25%。\n（持续到自己的下一个行动阶段）'),
     'MSID_H_R_FW_WarCry': ('MSID_H_R_Def_Avo', 'Atk-10 and Spd-25%.', '攻击-10，速度-25%。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'War Cry', '战吼')}
for _, en, cn in list(T.values()) + list(MENU.values()):
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn), cn
F1, F075 = 1065353216, struct.unpack('<I', struct.pack('<f', 0.75))[0]
# ---- Skill.bin
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[5], sf[9], sf[10], sf[40], sf[52], sf[53], sf[57], sf[58], sf[90], sf[92], sf[93], sf[119], sf[120], sf[124],
        sf[126], sf[127], sf[128], sf[129], sf[144], sf[147], sf[148], sf[150], sf[151]) == \
    ('コマンド名', '選択方法', '選択対象', '効果対象', '周期', '寿命', '物攻', '魔攻', '速さ', '守備', '魔防', '同時習得スキル',
     '付与効果スキル', '強制装備', '効果範囲', '表示範囲', '範囲近', '範囲遠', '命中エフェクト', '戦闘モーション', 'BMAPモーション',
     '演出ボイス', '発動サウンド')
if A not in S.rows: S.clone('SID_FW_リポストの構え', A)
if E1 not in S.rows: S.clone('SID_[e]冷狂の歌_３部[効果]', E1)
for m in (TM, UM):
    if m not in S.rows: S.clone('SID_[e]冷狂の歌_３部[効果]', m)
def st(k, j, v):
    if S.get(k, j) != v: S.sptr(k, j, v)
def ls(k, j, v):
    if (S.get(k, j) or []) != v: S.strs(k, j, v)
def nm(k, j, v):
    if S.get(k, j) != v: S.num(k, j, v)
def flt(k, j, v):   # float field: stored as the f32 bit pattern (SK.get returns it as an int)
    assert S.F[j][1] == 'float'
    if S.get(k, j) != v: struct.pack_into('<I', S.K.data, S.o(k) + S.F[j][3], v)
def cyc(k, j, b):   # u8[] field (schema entry size 1), one value
    assert S.F[j][1] == 'u8[]'
    if S.get(k, j) == ['%02x' % b]: return
    a = S.o(k) + S.F[j][3]; arr = S.K.append(bytes([b]) + bytes(7))
    struct.pack_into('<HH', S.K.data, a, 1, 1); S.K.set_ptr(a + 8, ('d', arr))
st(A, 0, 'MSID_FW_WarCry'); st(A, 2, 'MSID_H_FW_WarCry'); st(A, 5, CMD)
nm(A, 9, 4); nm(A, 10, 1); nm(A, 40, 1); st(A, 124, 'IID_特技用妨害'); ls(A, 119, ['SID_必中攻撃'])
st(A, 126, 'RID_範囲２'); st(A, 127, 'RID_範囲２'); nm(A, 128, 1); nm(A, 129, 2)   # owner 2026-12-10: "revise this to 2 spaces" (was RID_範囲３, 1-3)
ls(A, 120, [E1]); st(A, 144, 'Bmap_StatusDown'); st(A, 148, '計略'); st(A, 150, 'BlazeArts1')
st(A, 151, 'SE_ACT_Gambit_ZOC_Appear'); assert not S.get(A, 147)
st(E1, 0, 'MSID_FW_WarCry'); st(E1, 2, 'MSID_H_R_FW_WarCry'); ls(E1, 3, [])
nm(E1, 57, -10); nm(E1, 58, -10); flt(E1, 90, F075); flt(E1, 92, F1); flt(E1, 93, F1); nm(E1, 49, 1); nm(E1, 53, 1)
cyc(E1, 52, 9); st(E1, 154, 'IconCombatArts_Special'); nm(E1, 130, 0xF8)   # 0xF8: warcry_taunt_code.py hook on 0x6CC220
# markers (warcry_taunt_code.py gives them out): no stats, hidden (表示 4), 周期 09 寿命 1 (gone at the next player phase start)
for m in (TM, UM):
    st(m, 0, 'MSID_FW_WarCry'); st(m, 2, 'MSID_H_R_FW_WarCry'); ls(m, 3, []); flt(m, 92, F1); flt(m, 93, F1)
    nm(m, 49, 1); nm(m, 53, 1); cyc(m, 52, 9); nm(m, 140, 4); nm(m, 130, 0)
# one War Cry per army per turn (owner: "only one war cry can be used per turn"): the used marker switches the command off,
# as SID_戦技不能武器 does for combat arts (無効スキル)
if S.get(A, 31) != [[UM]]: S.nested(A, 31, [[UM]])
S.save(G + 'Skill.bin')

# ---- Job.bin
J = SK(G + 'Job.bin'); assert J.F[14][0] == '所持スキル'
named = lambda s: s in S.rows and S.get(s, 0) and not s.startswith('SID_[e]')
for j in JOBS:
    own = list(J.get(j, 14) or [])
    if A in own: continue
    nmd = [i for i, s in enumerate(own) if named(s)]; own.insert(nmd[-1] + 1 if nmd else len(own), A); J.strs(j, 14, own)
for j in NOT:
    own = list(J.get(j, 14) or [])
    if A in own: own.remove(A); J.strs(j, 14, own)
J.save(G + 'Job.bin')
# ---- text
C = zstandard.ZstdCompressor(level=19)
for fn, rows in (('Skill', T), ('System_Bmap', MENU)):
    for n, lang in enumerate(('USen', 'CNzh')):
        p = R + 'Msg/%s/%s.msbt.zst' % (lang, fn); M, _ = msbtx.load(p)
        for l, v in rows.items():
            x = v[1 + n].encode() + b'\0'
            if l in M.labels: M.texts[M.labels[l]] = x
            else: M.add(l, x, v[0])
        open(p, 'wb').write(C.compress(M.encode()))
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
    print(r.stdout.strip()[-420:])
# ---- checks against the backups: only the planned rows changed
B, N = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
# rows added after the backup by later scripts (repair.py, duel.py, shield_ally.py, ...) are theirs: only rows that the backup
# has are compared, plus this script's own new rows
diff = [k for k in N.rows if (k in B.rows and row(N, k) != row(B, k)) or (k not in B.rows and k in (A, E1, TM, UM))]
assert set(diff) <= {A, E1, TM, UM}, diff
print('Skill rows new / changed vs backup:', diff)
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if [NJ.get(k, i) for i in range(len(NJ.F))] != [BJ.get(k, i) for i in range(len(BJ.F))]]
# later command scripts change only 所持スキル (14) / 戦技スキル (19) of their own classes
other = [k for k in jd if k not in JOBS and any(NJ.get(k, i) != BJ.get(k, i) for i in range(len(NJ.F)) if i not in (14, 19))]
assert not other, other
assert all(NJ.get(k, i) == BJ.get(k, i) for k in JOBS for i in range(len(NJ.F)) if i not in (14, 19)), 'War Cry classes: other fields'
print('Job rows changed:', jd)
