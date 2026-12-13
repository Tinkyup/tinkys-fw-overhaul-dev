"""Owner 2026-12-12: "also queue pray command - the effect should be a healing effect covering all allies within range with
proper visual and sound effect". Read as a replacement of Pray's effect (the Ddg / Rsl x2 buff of pray.py goes).
Pray becomes an area heal around the user, built like the game's own area heals (read in the vanilla Skill.bin):
  - SID_冷狂の歌＋＋ is a command with the same timing as Pray (タイミング 17) that heals: 選択方法 4 (area around the user),
    選択対象 2 / 効果対象 2 (allies), 効果 10 (HP heal, 値 = amount), 効果範囲 RID_範囲２, 範囲近 1, 範囲遠 2.
  - SID_共鳴白魔法A (the range-2 Splash heal stratagem): 強制装備 IID_計略回復, 発動エフェクト Bmap_Stratagem_Rod_Heal_L_2 (the heal
    circle of radius 2), 命中エフェクト Stratagem_ResonanceWhiteA_Bmap_Hit (the heal flash on each ally).
SID_FW_祈り: 選択方法 1 -> 4, 選択対象 3 -> 2, 効果対象 3 -> 2, 効果 0 -> 10, 値 [] -> [30], 効果範囲 / 表示範囲 RID_範囲２, 範囲近 1,
範囲遠 2, 強制装備 IID_無し -> IID_計略回復, 有効行動 2595 -> 4095 (as War Cry, the mod's other area command), 付与効果スキル
[[印]] -> [] (no more marker, so warcry_taunt_code.py's 0xFD dispatch and the [効果] buff are no longer reached), 発動エフェクト
Bmap_Skill_Heal_GoddessGrace_Hit -> Bmap_Stratagem_Rod_Heal_L_2, 命中エフェクト -> Stratagem_ResonanceWhiteA_Bmap_Hit.
Kept: the gesture 補助 and the sound SE_ACT_LD_Summon_BrazeArts_Song_P_Trigger. My choices: 30 HP (the base Splash Recover and
Holy Strike rows heal 30), the user is not healed (範囲近 1, as Pray before).
Text (USen and CNzh): help "Restores 30 HP to allies within 2 spaces." / "周围2格内的我方HP回复30。".
Backup bak_prayheal/ (first run). In place, idempotent; the Skill.bin diff against the backup may only touch SID_FW_祈り.
ORDER: after pray.py (a rerun of pray.py puts the old buff back; run this again after it)."""
import sys, os, shutil, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec', '/home/claude/work33'): sys.path.insert(0, p)
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_prayheal/'
FILES = ('GameData/Skill.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst')
os.makedirs(BK, exist_ok=True)
for f in FILES:
    if not os.path.exists(BK + f.replace('/', '_')): shutil.copy(R + f, BK + f.replace('/', '_'))
A = 'SID_FW_祈り'; HEAL = 30
S = SK(G + 'Skill.bin'); sf = [f[0] for f in S.F]
assert [sf[j] for j in (9, 10, 37, 38, 39, 40, 120, 124, 126, 127, 128, 129, 141, 144)] == ['選択方法', '選択対象', '有効行動', '効果',
    '値', '効果対象', '付与効果スキル', '強制装備', '効果範囲', '表示範囲', '範囲近', '範囲遠', '発動エフェクト', '命中エフェクト']
V = SK('/home/claude/gd/x/GameData/Skill.bin')   # the vanilla values copied here exist in the game's own table
assert V.get('SID_冷狂の歌＋＋', 38) == 10 and V.get('SID_冷狂の歌＋＋', 19) == 17 and V.get('SID_冷狂の歌＋＋', 9) == 4
assert V.get('SID_共鳴白魔法A', 141) == 'Bmap_Stratagem_Rod_Heal_L_2' and V.get('SID_共鳴白魔法A', 144) == 'Stratagem_ResonanceWhiteA_Bmap_Hit'
assert V.get('SID_共鳴白魔法A', 124) == 'IID_計略回復' and V.get('SID_冷狂の歌＋＋', 126) == 'RID_範囲２'
def num(j, v):
    if S.get(A, j) != v: S.num(A, j, v)
def st(j, v):
    if S.get(A, j) != v: S.sptr(A, j, v)
num(9, 4); num(10, 2); num(40, 2); num(38, 10); num(37, 4095); num(128, 1); num(129, 2)
if S.get(A, 39) != ['%02x00' % HEAL]: S.val(A, HEAL)
if S.get(A, 120): S.strs(A, 120, [])
st(124, 'IID_計略回復'); st(126, 'RID_範囲２'); st(127, 'RID_範囲２')
st(141, 'Bmap_Stratagem_Rod_Heal_L_2'); st(144, 'Stratagem_ResonanceWhiteA_Bmap_Hit')
S.save(G + 'Skill.bin')
T = {'MSID_H_FW_Pray': ('Restores 30 HP to allies within 2 spaces.', '周围2格内的我方HP回复30。')}
for _, (en, cn) in T.items():
    for t, n in ((en, 55), (cn, 24)): assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= n, t
    assert not any(c.isascii() and c.isalpha() for c in cn.replace('HP', '')), cn
C = zstandard.ZstdCompressor(level=19)
for n, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p); ch = False
    for l, v in T.items():
        x = v[n].encode() + b'\0'; assert l in M.labels, l
        if M.texts[M.labels[l]] != x: M.texts[M.labels[l]] = x; ch = True
    if ch: open(p, 'wb').write(C.compress(M.encode()))
B = SK(BK + 'GameData_Skill.bin'); S = SK(G + 'Skill.bin')
diff = sorted({r for r in S.rows for i in range(len(S.F)) if S.get(r, i) != B.get(r, i)} | (set(S.rows) ^ set(B.rows)))
assert set(diff) <= {A, 'SID_FW_決闘', 'SID_FW_集中'}, diff[:5]   # 決闘: duel_voice.py second step (141 / 151); 集中: channel_motion.py map gesture (2026-12-13); both run after this
print('pray heal:', {sf[j]: S.get(A, j) for j in (9, 10, 38, 39, 40, 120, 124, 126, 141, 144)}, 'rows changed', diff)
