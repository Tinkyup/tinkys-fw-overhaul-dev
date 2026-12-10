"""Owner 2026-12-10 (2.0.0 path commands): "Blacksmith gets a unique command "Repair" - use on adjacent unit, restore 10 to an
adjacent unit's equipped weapon's durability (does not work on magic) / try to find an animation that resembles repairing /
use tinkering sound effect for it"; "go for it".
Rows (Skill.bin):
  SID_FW_修理            command: clone of SID_FW_リポストの構え (top-level 種類 2 entry, no 必要スキル) with the adjacent-ally
                         targeting of the game's SID_攻勢指揮 (選択方法 1, 選択対象 2, 効果対象 2, 内/外射程 1, 強制装備 IID_無し,
                         同時習得 SID_戦技[補], no 戦闘モーション). コマンド名 MID_BtlMenu_Skill_Repair, 発動サウンド
                         SE_EVT_Weapon_Forge (the forge sound), BMAPモーション = MOTION below (map gesture; see CHANGES.md).
  SID_[e]FW_修理[効果]   marker given to the target: no stats, hidden (表示 4), 周期 09 寿命 1, 配置確率 0xF9 = the trigger of
                         warcry_taunt_code.py's grant hook, which does the repair (10 uses back on the equipped weapon, not
                         tomes / staves; see that script for the trace).
Job.bin 所持スキル: JID_鍛冶師 only, after its last named ability. Text: Skill.msbt (name, help, status help),
System_Bmap.msbt (menu label). AnimSet.bin: rows AB_342MA_W3 / AB_342FA_W3 (Blacksmith, axe) column Dance = '&' (their
own AB_342xA_W3_Dance clip; Orhel's own rows AB_021FA_W3 / W0 name AB_342FA_W3_Dance; new rows AB_342MA_W0 /
AB_342FA_W0 with only Dance, for the hammer look of repair_hammer_code.py: the forge-scene hammering made one-shot by animtool/repair_forge.py on the owner's PC; BMAP
motion resolves by AnimSet column name, as Command does for War Cry). Backups bak_repair/ (first run). In place and idempotent. Runs skill_tiers_fix.py and
check_class_abilities.py. Not tested in game."""
import sys, os, shutil, subprocess, zstandard, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_repair/'
os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Skill.bin', 'GameData/Job.bin', 'GameData/AnimSet.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst',
         'Msg/USen/System_Bmap.msbt.zst', 'Msg/CNzh/System_Bmap.msbt.zst')
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A, M = 'SID_FW_修理', 'SID_[e]FW_修理[効果]'
JOBS = ['JID_鍛冶師']
MOTION = 'Dance'   # owner picked "Copy ForgeIronLoop in": clips AB_342MA/FA_W3_Dance (animtool/repair_forge.py), AnimSet below
CMD = 'MID_BtlMenu_Skill_Repair'
T = {'MSID_FW_Repair': ('MSID_Guard', 'Repair', '修理'),
     'MSID_H_FW_Repair': ('MSID_H_Guard', "Restores 10 durability to an adjacent ally's\nequipped weapon. Does not work on magic.",
                          '使相邻的我方单位装备的武器耐久回复10。\n（对魔法无效）'),
     'MSID_H_R_FW_Repair': ('MSID_H_R_Def_Avo', 'Weapon repaired.', '武器已修理。')}
MENU = {CMD: ('MID_BtlMenu_Skill_Calmdown', 'Repair', '修理')}
for _, en, cn in list(T.values()) + list(MENU.values()):
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn), cn
F1 = 1065353216
# ---- Skill.bin
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert (sf[5], sf[9], sf[10], sf[40], sf[46], sf[47], sf[49], sf[52], sf[53], sf[92], sf[93], sf[119], sf[120], sf[124], sf[130],
        sf[140], sf[144], sf[147], sf[148], sf[151]) == \
    ('コマンド名', '選択方法', '選択対象', '効果対象', '内射程', '外射程', '重複数', '周期', '寿命', '守備', '魔防', '同時習得スキル',
     '付与効果スキル', '強制装備', '配置確率', '表示', '命中エフェクト', '戦闘モーション', 'BMAPモーション', '発動サウンド')
if A not in S.rows: S.clone('SID_FW_リポストの構え', A)
if M not in S.rows: S.clone('SID_[e]冷狂の歌_３部[効果]', M)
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
st(A, 0, 'MSID_FW_Repair'); st(A, 2, 'MSID_H_FW_Repair'); st(A, 5, CMD)
for j in (9, 10, 40, 46, 47, 124, 119, 147, 144):   # SID_攻勢指揮's adjacent-ally targeting
    v = S.get('SID_攻勢指揮', j)
    if j in (9, 10, 40, 46, 47): nm(A, j, v)
    elif j == 119: ls(A, j, v)
    elif j == 147: assert not v and not S.get(A, j)
    else: st(A, j, v)
assert (S.get(A, 9), S.get(A, 10), S.get(A, 40), S.get(A, 46), S.get(A, 47)) == (1, 2, 2, 1, 1)
ls(A, 120, [M]); st(A, 148, MOTION); st(A, 151, 'SE_EVT_Weapon_Forge')
st(M, 0, 'MSID_FW_Repair'); st(M, 2, 'MSID_H_R_FW_Repair'); ls(M, 3, [])
for j in range(54, 120):   # no stat changes on the marker: the song status's s8 stat fields to 0, float multipliers to 1.0
    if S.F[j][1] == 'float': flt(M, j, F1)
    elif S.F[j][1] in ('s8', 's16') and S.get(M, j): nm(M, j, 0)
nm(M, 49, 1); nm(M, 53, 1); cyc(M, 52, 9); nm(M, 140, 4); nm(M, 130, 0xF9)   # 0xF9: warcry_taunt_code.py hook on 0x6CC220
S.save(G + 'Skill.bin')

# ---- AnimSet.bin: the Blacksmith's own axe rows play their Dance clip (the anvil hammering; the class never dances)
AS = SK(G + 'AnimSet.bin'); af = [f[0] for f in AS.F]; jd_ = af.index('Dance')
for r in ('AB_342MA_W3', 'AB_342FA_W3'):
    assert os.path.exists(R + 'Animation/AB/%s/W3/%s_Dance.bfres.zst' % (r[3:8], r)), r
    if AS.get(r, jd_) != '&': AS.sptr(r, jd_, '&')
for r, c in (('AB_021FA_W3', 'AB_342FA_W3_Dance'), ('AB_021FA_W0', 'AB_342FA_W3_Dance')):   # Orhel's own sets
    if AS.get(r, jd_) != c: AS.sptr(r, jd_, c)
# repair_hammer_code.py shows the forge hammer (an item of 種類 14, no weapon type) during the gesture: in case that selects
# the unarmed (W0) rows, new rows AB_342MA_W0 / AB_342FA_W0 hold only Dance (the rest falls through to the generic rows)
for r, nm_, c in (('AB_342MA_W0', '鍛冶師男素手', 'AB_342MA_W3_Dance'), ('AB_342FA_W0', '鍛冶師女素手', 'AB_342FA_W3_Dance')):
    if r not in AS.rows:
        AS.clone(r.replace('_W0', '_W3'), r)
        for j in range(1, len(AS.F)):
            if AS.F[j][1] == 'string' and AS.get(r, j): AS.K.ptr.pop(AS.o(r) + AS.F[j][3], None)
    if AS.get(r, 0) != nm_: AS.sptr(r, 0, nm_)
    if AS.get(r, jd_) != c: AS.sptr(r, jd_, c)
    assert [j for j in range(1, len(AS.F)) if AS.get(r, j)] == [jd_], r
AS.save(G + 'AnimSet.bin')
# ---- Job.bin
J = SK(G + 'Job.bin'); assert J.F[14][0] == '所持スキル'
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
# ---- checks against the backups: only the planned rows changed
B, N = SK(BK + 'GameData_Skill.bin'), SK(G + 'Skill.bin')
row = lambda X, k: [X.get(k, i) for i in range(len(X.F))]
diff = [k for k in N.rows if k not in B.rows or row(N, k) != row(B, k)]
assert set(diff) <= {A, M}, diff
print('Skill rows new / changed vs backup:', diff)
print('marker stats:', {N.F[j][0]: N.get(M, j) for j in range(54, 120) if N.F[j][1] in ('s8', 's16') and N.get(M, j)})
BJ, NJ = SK(BK + 'GameData_Job.bin'), SK(G + 'Job.bin')
jd = [k for k in NJ.rows if [NJ.get(k, i) for i in range(len(NJ.F))] != [BJ.get(k, i) for i in range(len(BJ.F))]]
assert set(jd) <= set(JOBS), jd
BA, NA = SK(BK + 'GameData_AnimSet.bin'), SK(G + 'AnimSet.bin')
ad = [k for k in NA.rows if k not in BA.rows or [NA.get(k, i) for i in range(len(NA.F))] != [BA.get(k, i) for i in range(len(BA.F))]]
assert set(ad) <= {'AB_342MA_W3', 'AB_342FA_W3', 'AB_021FA_W3', 'AB_021FA_W0', 'AB_342MA_W0', 'AB_342FA_W0'} and len(NA.rows) == len(BA.rows) + 2, ad
print('AnimSet rows changed:', ad)
print('Job rows changed:', jd, NJ.get('JID_鍛冶師', 14))
