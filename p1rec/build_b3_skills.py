"""Baozi (The Cavalier), Dyan (Swordmaster), Orpheus (Wiseman) as recruits. Part 1: Skill.bin rows, skill text
(EN + CN), icons. Kits approved by the owner 2026-11-29. Run skill_tiers_fix.py afterwards."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); SN = [f[0].split('\n')[0] for f in S.F]
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid, name=None, help_=None, icon=None):
    if sid not in S.rows: S.clone(src, sid)
    if name: S.sptr(sid, 0, name)
    else: clr(sid, 0)
    if help_: S.sptr(sid, 2, help_)
    else: clr(sid, 2)
    clr(sid, 1); S.strs(sid, 3, [])
    if icon: S.sptr(sid, 154, icon)
    else: clr(sid, 154)
def tier(base, plus):
    S.sptr(plus, 0, S.get(base, 0)); S.sptr(plus, 1, 'MID_Plus'); S.num(base, 12, 1); S.num(plus, 12, 2); S.num(base, 15, 200); S.num(plus, 15, 210)
    S.nested(base, 31, [x for x in S.get(base, 31) if x != [plus]] + [[plus]])
def personal(k):
    S.num(k, 8, 10); S.num(k, 12, 0); S.num(k, 15, 0); S.num(k, 140, 12); S.nested(k, 30, []); S.nested(k, 31, NOPERS)
ONE = 1065353216
STR, MAG, DEX, SPD, LCK, DEF = 1001, 1002, 1003, 1004, 1005, 1006
assert SN[78] == '技' and SN[79] == '速さ' and SN[80] == '幸運' and SN[85] == '移動' and SN[59] == '物防' and SN[60] == '魔防' and SN[61] == '命中' and SN[62] == '回避' and SN[63] == '必殺' and SN[68] == '物防' and SN[69] == '魔防'
NOPERS = [['SID_個人スキル無効']]
JCV, JSW, JWM = 'SID_[e]FW_job_ザ・キャバリアー', 'SID_[e]FW_job_ソードマスター', 'SID_[e]FW_job_ワイズマン'
for j in (JCV, JSW, JWM): assert j in S.rows, j
for n in ('ヒョウシ', 'ダヤン'): new('SID_ギルキルス本人', f'SID_{n}本人')
# ============ Baozi
# Glib Tongue (personal): if unit initiates combat, foe cannot make a follow-up attack
k = 'SID_FW_巧舌'; new('SID_[e]FW_ucls_ロン', k, 'MSID_FW_GlibTongue', 'MSID_H_FW_GlibTongue', 'IconSkill_SID_熟練の反撃術'); personal(k)
for j in (23, 24, 25): S.num(k, j, 0)
S.num(k, 20, 3); S.strs(k, 120, ['SID_追撃禁止効果'])
# Cheap Shot / +: halves foe's Def for the attack. Lck / 2, Lck
for sid, plus in (('SID_FW_奇手', False), ('SID_FW_奇手＋', True)):
    new('SID_暗月', sid, 'MSID_FW_CheapShot', 'MSID_H_FW_CheapShotP' if plus else 'MSID_H_FW_CheapShot', 'IconSkill_SID_直撃')
    S.num(sid, 23, 1016 if plus else 1017); S.num(sid, 25, LCK); struct.pack_into('<f', S.K.data, S.o(sid) + S.F[69][3], 1.0); S.nested(sid, 31, [])
tier('SID_FW_奇手', 'SID_FW_奇手＋')
# class ability [The Cavalier] Lone Rider: no ally within 2 spaces -> Atk+5, Avo+15. Hidden: Mov+1
pre = 'SID_[e]FW_孤騎'
new('SID_[e]FW_兄妹[周囲]', pre + '[周囲]'); S.num(pre + '[周囲]', 47, 2); S.strs(pre + '[周囲]', 120, [pre + '[味方カウント]'])
new('SID_[e]FW_兄妹[味方カウント]', pre + '[味方カウント]'); S.num(pre + '[味方カウント]', 47, 2); S.strs(pre + '[味方カウント]', 120, [pre + '[m]'])
new('SID_[e]FW_兄妹[m]', pre + '[m]'); S.nested(pre + '[m]', 30, [['SID_ヒョウシ本人']]); S.num(pre + '[m]', 61, 0); S.num(pre + '[m]', 49, 1)
k = 'SID_FW_ucls_ヒョウシ'; new('SID_恐れ知らず', k, 'MSID_FW_UCls_Hyo', 'MSID_H_FW_UCls_Hyo', 'IconSkill_SID_騎士の先陣')
S.num(k, 8, 11); S.num(k, 12, 0); S.num(k, 15, 0); S.num(k, 140, 32780); S.num(k, 20, 0)
S.num(k, 57, 5); S.num(k, 58, 5); S.num(k, 61, 0); S.num(k, 62, 15); S.nested(k, 30, [[JCV]]); S.nested(k, 31, [[pre + '[m]']])
k = 'SID_[e]FW_ucls_ヒョウシ'; new('SID_[e]FW_ucls_カターニャ', k, 'MSID_FW_UCls_Hyo', 'MSID_H_FW_UCls_Hyo'); S.nested(k, 30, [[JCV]]); S.num(k, 85, 1)
# ============ Dyan
# Flawless Plan (personal): if unit initiates combat, Hit+20 and Crit+10
k = 'SID_FW_万全'; new('SID_恐れ知らず', k, 'MSID_FW_FlawlessPlan', 'MSID_H_FW_FlawlessPlan', 'IconSkill_SID_臨戦態勢'); personal(k)
S.num(k, 20, 3); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, 61, 20); S.num(k, 62, 0); S.num(k, 63, 10)
# Hamstring / +: sword hit inflicts Spd-4 / -6
for sid, plus in (('SID_FW_断筋', False), ('SID_FW_断筋＋', True)):
    db = 'SID_[e]FW_断筋[速さ]' + ('＋' if plus else '')
    new('SID_[e]FW_叱責[魔防]', db, 'MSID_FW_Hamstring', 'MSID_H_FW_HamstringP' if plus else 'MSID_H_FW_Hamstring', 'IconSkill_SID_速さの呪縛'); S.num(db, 82, 0); S.num(db, 79, -6 if plus else -4)
    new('SID_FW_叱責', sid, 'MSID_FW_Hamstring', 'MSID_H_FW_HamstringP' if plus else 'MSID_H_FW_Hamstring', 'IconSkill_SID_速さの呪縛')
    S.strs(sid, 120, [db]); S.nested(sid, 30, [['SID_剣']]); S.nested(sid, 31, [])
tier('SID_FW_断筋', 'SID_FW_断筋＋')
# class ability [Swordmaster] King's Retinue: ally within 2 spaces -> Crit+15. Hidden: Dex+3
pre = 'SID_[e]FW_王臣'
k = 'SID_FW_ucls_ダヤン'; new('SID_[e]FW_兄妹[周囲]', k, 'MSID_FW_UCls_Day', 'MSID_H_FW_UCls_Day', 'IconSkill_SID_攻撃陣形'); S.num(k, 8, 11); S.num(k, 140, 32780); S.num(k, 47, 2)
S.nested(k, 30, [[JSW]]); S.nested(k, 31, []); S.strs(k, 120, [pre + '[味方カウント]'])
new('SID_[e]FW_兄妹[味方カウント]', pre + '[味方カウント]'); S.num(pre + '[味方カウント]', 47, 2); S.nested(pre + '[味方カウント]', 31, []); S.strs(pre + '[味方カウント]', 120, [pre + '[m]'])
new('SID_[e]FW_兄妹[m]', pre + '[m]', 'MSID_FW_UCls_Day', 'MSID_H_FW_UCls_Day'); S.nested(pre + '[m]', 30, [['SID_ダヤン本人', JSW]]); S.nested(pre + '[m]', 31, []); S.num(pre + '[m]', 61, 0); S.num(pre + '[m]', 63, 15); S.num(pre + '[m]', 49, 1)
k = 'SID_[e]FW_ucls_ダヤン'; new('SID_[e]FW_ucls_カターニャ', k, 'MSID_FW_UCls_Day', 'MSID_H_FW_UCls_Day'); S.nested(k, 30, [[JSW]]); S.num(k, 85, 0); S.num(k, 78, 3)
# ============ Orpheus
# Long Vigil (personal): during enemy phase, Def+5 and Res+5
k = 'SID_FW_久候'; new('SID_恐れ知らず', k, 'MSID_FW_LongVigil', 'MSID_H_FW_LongVigil', 'IconSkill_SID_鋼玉の守護'); personal(k)
S.num(k, 20, 2); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, 61, 0); S.num(k, 62, 0); S.num(k, 59, 5); S.num(k, 60, 5)
# Solomon's Key / +: after healing an ally with magic, unit can act again. Lck / 2, Lck
for sid, plus in (('SID_FW_王鍵', False), ('SID_FW_王鍵＋', True)):
    new('SID_[e]FW_ucls_ギルキルス', sid, 'MSID_FW_SolomonKey', 'MSID_H_FW_SolomonKeyP' if plus else 'MSID_H_FW_SolomonKey', 'IconSkill_SID_超活性の効能')
    S.num(sid, 8, 1); S.num(sid, 140, 15); S.num(sid, 23, 1016 if plus else 1017); S.num(sid, 25, LCK); S.nested(sid, 30, [['SID_回復魔法']]); S.nested(sid, 31, [])
tier('SID_FW_王鍵', 'SID_FW_王鍵＋')
# class ability [Wiseman] Steward of Solomon: allies within 2 spaces Lck+5. Hidden: cannot be silenced
k = 'SID_FW_ucls_オルフェウス[h]'; new('SID_FW_ucls_カストール[h]', k, 'MSID_FW_UCls_Orp', 'MSID_H_FW_UCls_Orp', 'IconSkill_SID_悪運'); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, 80, 5)
k = 'SID_FW_ucls_オルフェウス'; new('SID_FW_ucls_カストール', k, 'MSID_FW_UCls_Orp', 'MSID_H_FW_UCls_Orp', 'IconSkill_SID_悪運'); S.nested(k, 30, [[JWM]]); S.strs(k, 120, ['SID_FW_ucls_オルフェウス[h]'])
k = 'SID_[e]FW_ucls_オルフェウス'; new('SID_[e]FW_ucls_カターニャ', k, 'MSID_FW_UCls_Orp', 'MSID_H_FW_UCls_Orp'); S.nested(k, 30, [[JWM]]); S.num(k, 85, 0); S.strs(k, 119, ['SID_魔封無効'])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
raw = open(G + 'Skill.bin', 'rb').read(); s_, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
NEW = [k for k in S.rows if k and any(x in k for x in ('巧舌', '奇手', '孤騎', 'ucls_ヒョウシ', '万全', '断筋', '王臣', 'ucls_ダヤン', '久候', '王鍵', 'ucls_オルフェウス', 'ヒョウシ本人', 'ダヤン本人'))]
for k in NEW: print(k, [(SN[j][:5], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, ONE) and j not in (22, 26, 45, 37, 40)])
TX = {
 'MSID_FW_GlibTongue': ('Glib Tongue', '巧舌如簧'),
 'MSID_H_FW_GlibTongue': ('If unit attacks first, foe cannot make\na follow-up during combat.', '若战斗时为先攻，\n敌人无法追击。'),
 'MSID_FW_CheapShot': ('Cheap Shot', '阴招'),
 'MSID_H_FW_CheapShot': ("Halves foe's Def when attacking.\nTrigger % = Lck ÷ 2.", '攻击时，\n根据（幸运÷2）%几率发动。\n敌人的防守减半。'),
 'MSID_H_FW_CheapShotP': ("Halves foe's Def when attacking.\nTrigger % = Lck.", '攻击时，\n根据幸运%几率发动。\n敌人的防守减半。'),
 'MSID_FW_UCls_Hyo': ('Lone Rider', '独行骑手'),
 'MSID_H_FW_UCls_Hyo': ('[The Cavalier] If no ally is within 2 spaces, grants\nAtk+5, Avo+15 to unit during combat. Grants Mov+1.', '【烈骏神将】周围2格内没有我方时，\n战斗中攻击+5，回避+15。移动+1。'),
 'MSID_FW_FlawlessPlan': ('Flawless Plan', '万全之策'),
 'MSID_H_FW_FlawlessPlan': ('If unit attacks first, grants Hit+20,\nCrit+10 to unit during combat.', '若战斗时为先攻，\n命中+20，必杀+10。'),
 'MSID_FW_Hamstring': ('Hamstring', '断筋'),
 'MSID_H_FW_Hamstring': ("[Sword] If unit's attack hits, inflicts Spd-4\non foe.", '【剑】攻击命中时，\n敌人速度-4。'),
 'MSID_H_FW_HamstringP': ("[Sword] If unit's attack hits, inflicts Spd-6\non foe.", '【剑】攻击命中时，\n敌人速度-6。'),
 'MSID_FW_UCls_Day': ("King's Retinue", '王之亲随'),
 'MSID_H_FW_UCls_Day': ('[Swordmaster] If an ally is within 2 spaces, grants\nCrit+15 to unit. Grants Dex+3.', '【刀剑将领】周围2格内有我方时，\n必杀+15。技巧+3。'),
 'MSID_FW_LongVigil': ('Long Vigil', '漫长守候'),
 'MSID_H_FW_LongVigil': ("In enemy's phase, grants Def+5, Res+5\nto unit during combat.", '在敌方行动阶段中战斗时，\n防守+5，魔防+5。'),
 'MSID_FW_SolomonKey': ("Solomon's Key", '索罗门之钥'),
 'MSID_H_FW_SolomonKey': ('After healing an ally with magic, allows unit\nto act again. Trigger % = Lck ÷ 2.', '使用魔法回复我方后，\n根据（幸运÷2）%几率发动。\n可再次行动。'),
 'MSID_H_FW_SolomonKeyP': ('After healing an ally with magic, allows unit\nto act again. Trigger % = Lck.', '使用魔法回复我方后，\n根据幸运%几率发动。\n可再次行动。'),
 'MSID_FW_UCls_Orp': ('Steward of Solomon', '索罗门的管理者'),
 'MSID_H_FW_UCls_Orp': ('[Wiseman] Grants Lck+5 to allies within 2 spaces.\nUnit cannot be silenced.', '【贤士】周围2格内的我方幸运+5。\n不会陷入魔封状态。'),
}
TAG = b'\x0e\x01\x00\x00\x00\x00\x00'; TIERED = ('MSID_FW_CheapShot', 'MSID_FW_Hamstring', 'MSID_FW_SolomonKey')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, t in TX.items():
        b = t[li].encode() + (TAG if l in TIERED else b'') + b'\x00'; like = 'MSID_H_FW_UCls_Gan' if l.startswith('MSID_H_') else 'MSID_FW_UCls_Gan'
        if l in M.labels: M.texts[M.labels[l]] = b
        else: M.add(l, b, like)
    open(p, 'wb').write(C.compress(M.encode()))
    print(lang, max(len(x) for t in TX.values() for x in t[li].split('\n')))
