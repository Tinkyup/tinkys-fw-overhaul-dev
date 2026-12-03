"""Shenlo (Awakened), Churness (Shadow Seeker), Chiara (Bow Adept) as recruits; Cleobulus -> Druid, Myson -> Dancer.
Part 1: Skill.bin rows, skill text (EN + CN), icons. Kits approved by the owner 2026-11-29."""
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
def overwrite(src, dst):
    rs = S.t['rs']; a, b = S.o(src), S.o(dst)
    for sl in [x for x in S.K.ptr if b + 0x20 <= x < b + rs]: S.K.ptr.pop(sl)
    S.K.data[b + 0x20:b + rs] = S.K.data[a + 0x20:a + rs]
    for sl, v in list(S.K.ptr.items()):
        if a + 0x20 <= sl < a + rs:
            if b + sl - a not in S.K.slot_order: S.K.slot_order.append(b + sl - a)
            S.K.ptr[b + sl - a] = v
def tier(base, plus):          # X＋ replaces X: same name, MID_Plus, rising learn priority
    S.sptr(plus, 0, S.get(base, 0)); S.sptr(plus, 1, 'MID_Plus'); S.num(base, 12, 1); S.num(plus, 12, 2); S.num(base, 15, 200); S.num(plus, 15, 210)
    S.nested(base, 31, [x for x in S.get(base, 31) if x != [plus]] + [[plus]])
STR, MAG, DEX, SPD, LCK, DEF = 1001, 1002, 1003, 1004, 1005, 1006
f_STR, f_MAG, f_DEX, f_RES, f_CHA, f_MOV = 76, 77, 78, 82, 83, 85
assert SN[76] == '力' and SN[77] == '魔力' and SN[78] == '技' and SN[82] == '魔防' and SN[61] == '命中' and SN[62] == '回避' and SN[63] == '必殺'
NOPERS = [['SID_個人スキル無効']]
# ============ Shenlo
# Iron Litany (personal): after defeating a foe, Str+2 / Mag+2 for the map (max +6)
k = 'SID_FW_鉄経[h]'; new('SID_FW_放犬[h]', k, 'MSID_FW_IronLitany', 'MSID_H_FW_IronLitany', 'IconSkill_SID_加速＋'); S.num(k, f_MOV, 0); S.num(k, f_STR, 2); S.num(k, f_MAG, 2); S.num(k, 49, 3)
k = 'SID_FW_鉄経'; new('SID_FW_放犬', k, 'MSID_FW_IronLitany', 'MSID_H_FW_IronLitany', 'IconSkill_SID_血の騒ぎ'); S.strs(k, 120, ['SID_FW_鉄経[h]'])
# Wrathful Visage / +: attacking first with fists, follow-up regardless of AS. Mag / 2, Mag
for sid, plus in (('SID_FW_忿怒相', False), ('SID_FW_忿怒相＋', True)):
    new('SID_FW_ucls_シロッコ', sid, 'MSID_FW_Wrathful', 'MSID_H_FW_WrathfulP' if plus else 'MSID_H_FW_Wrathful', 'IconSkill_SID_ピュトーンの流儀')
    S.num(sid, 8, 1); S.num(sid, 140, 15); S.num(sid, 20, 3); S.num(sid, 23, 1016 if plus else 1017); S.num(sid, 25, MAG)
    S.nested(sid, 30, [['SID_格闘']]); S.nested(sid, 31, [])
    S.strs(sid, 120, ['SID_強制追撃効果', 'SID_攻転効果'])          # when it triggers, unit's Str and Mag are swapped for that combat
tier('SID_FW_忿怒相', 'SID_FW_忿怒相＋')
# class ability [Awakened] Pilgrim's Fist: foes within 2 spaces Mag-4; restores 10 HP after defeating a foe
JAW = 'SID_[e]FW_job_覚者'
k = 'SID_FW_ucls_シンラ[h]'; new('SID_FW_ucls_ギルキルス[h]', k, 'MSID_FW_UCls_Shi', 'MSID_H_FW_UCls_Shi'); S.num(k, 61, 0); S.num(k, f_MAG, -4)
k = 'SID_FW_ucls_シンラ'; new('SID_FW_ucls_ギルキルス', k, 'MSID_FW_UCls_Shi', 'MSID_H_FW_UCls_Shi', 'IconSkill_SID_抑えつけ＋'); S.nested(k, 30, [[JAW]]); S.strs(k, 120, ['SID_FW_ucls_シンラ[h]'])
k = 'SID_[e]FW_ucls_シンラ'; new('SID_[e]FW_ucls_グラディウス', k, 'MSID_FW_UCls_Shi', 'MSID_H_FW_UCls_Shi'); S.nested(k, 30, [[JAW, 'SID_撃破済み']])
# ============ Churness / Chiara: Siblings in Step extended (game's rows keep the +20 next to the sibling)
for who, stat, base, pre in (('チルネシュ', 61, 'SID_兄妹の連携', 'SID_[e]FW_兄妹'), ('チェイエン', 62, 'SID_妹兄の連携', 'SID_[e]FW_妹兄')):
    me = f'SID_{who}本人'; new('SID_ギルキルス本人', me)
    new('SID_FW_近衛', pre + '[周囲]'); S.num(pre + '[周囲]', 8, 0); S.num(pre + '[周囲]', 12, 0); S.num(pre + '[周囲]', 140, 4); S.strs(pre + '[周囲]', 120, [pre + '[味方カウント]']); clr(pre + '[周囲]', 154)
    new('SID_[e]FW_近衛[味方カウント]', pre + '[味方カウント]'); S.strs(pre + '[味方カウント]', 120, [pre + '[m]'])
    new('SID_[e]FW_近衛[m]', pre + '[m]', S.get(base, 0), 'MSID_H_FW_' + ('BrotherCoop' if stat == 61 else 'SisterCoop')); S.nested(pre + '[m]', 30, [[me]]); S.num(pre + '[m]', stat, 10); S.num(pre + '[m]', 49, 1)
    S.sptr(base, 2, 'MSID_H_FW_' + ('BrotherCoop' if stat == 61 else 'SisterCoop')); S.strs(base, 3, []); S.sptr(base, 154, 'IconSkill_SID_白銀の乙女'); S.num(base, 12, 1)
# Killing Angle / +: if foe attacks first, Crit+15 / +30 during combat
for sid, plus in (('SID_FW_殺角', False), ('SID_FW_殺角＋', True)):
    new('SID_恐れ知らず', sid, 'MSID_FW_KillAngle', 'MSID_H_FW_KillAngleP' if plus else 'MSID_H_FW_KillAngle', 'IconSkill_SID_直撃')
    S.num(sid, 20, 4)
    for j in (57, 58, 61, 62): S.num(sid, j, 0)
    S.num(sid, 63, 30 if plus else 15)
tier('SID_FW_殺角', 'SID_FW_殺角＋')
# class ability [Shadow Seeker] Warden's Volley: effective vs. cavalry; allies within 2 spaces Avo+10
JSS = 'SID_[e]FW_job_シャドーシーカー'
k = 'SID_FW_ucls_チルネシュ'; new('SID_FW_ucls_ネイサン', k, 'MSID_FW_UCls_Cir', 'MSID_H_FW_UCls_Cir', 'IconSkill_SID_秘伝の技'); S.nested(k, 30, [[JSS]])
k = 'SID_[e]FW_ucls_チルネシュ[h]'; new('SID_[e]FW_ucls_アナトリア[h]', k, 'MSID_FW_UCls_Cir', 'MSID_H_FW_UCls_Cir')
k = 'SID_[e]FW_ucls_チルネシュ'; new('SID_[e]FW_ucls_アナトリア', k, 'MSID_FW_UCls_Cir', 'MSID_H_FW_UCls_Cir'); S.nested(k, 30, [[JSS]]); S.strs(k, 120, ['SID_[e]FW_ucls_チルネシュ[h]'])
# ============ Chiara
# Hare's Leap / +: [Infantry] after combat can move 2 / 3 spaces
for sid, plus in (('SID_FW_兎跳', False), ('SID_FW_兎跳＋', True)):
    ct = 'SID_[e]FW_兎跳[再移動]' + ('＋' if plus else '')
    new('SID_[e]FW_弄び[再移動]' + ('＋' if plus else ''), ct); S.nested(ct, 31, [['SID_再移動付与状態']] + ([] if plus else [['SID_FW_兎跳＋']]))
    new('SID_FW_弄び', sid, 'MSID_FW_HareLeap', 'MSID_H_FW_HareLeapP' if plus else 'MSID_H_FW_HareLeap', 'IconSkill_SID_歩行再移動')
    S.strs(sid, 120, []); S.strs(sid, 119, [ct]); S.nested(sid, 31, [])
tier('SID_FW_兎跳', 'SID_FW_兎跳＋')
# class ability [Bow Adept] Huntress's Tally: attacks first on enemy phase (Dex %); defeating a foe Dex+2 for the map (max +10)
JMA = 'SID_[e]FW_job_マスターアーチ'
k = 'SID_FW_ucls_チェイエン'; new('SID_FW_ucls_セオドラ', k, 'MSID_FW_UCls_Che', 'MSID_H_FW_UCls_Che', 'IconSkill_SID_臨戦態勢'); S.nested(k, 30, [[JMA]]); S.num(k, 25, DEX)
k = 'SID_[e]FW_ucls_チェイエン[h]'; new('SID_[e]FW_ucls_ダンテ[h]', k, 'MSID_FW_UCls_Che', 'MSID_H_FW_UCls_Che'); S.num(k, f_CHA, 0); S.num(k, f_DEX, 2); S.num(k, 49, 5)
k = 'SID_[e]FW_ucls_チェイエン'; new('SID_[e]FW_ucls_ダンテ', k, 'MSID_FW_UCls_Che', 'MSID_H_FW_UCls_Che'); S.nested(k, 30, [[JMA, 'SID_撃破済み']]); S.strs(k, 120, ['SID_[e]FW_ucls_チェイエン[h]'])
# ============ Cleobulus
# Chief Scholar (personal): allies within 2 spaces Mag+3
k = 'SID_FW_学頭[h]'; new('SID_FW_ucls_カストール[h]', k, 'MSID_FW_ChiefScholar', 'MSID_H_FW_ChiefScholar', 'IconSkill_SID_魔力増幅'); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, f_MAG, 3)
k = 'SID_FW_学頭'; new('SID_FW_ucls_カストール', k, 'MSID_FW_ChiefScholar', 'MSID_H_FW_ChiefScholar', 'IconSkill_SID_魔力増幅'); S.num(k, 8, 10); S.num(k, 12, 1); S.num(k, 140, 12); S.nested(k, 30, []); S.nested(k, 31, NOPERS); S.strs(k, 120, ['SID_FW_学頭[h]'])
# Scholar's Rebuke / +: magic hit inflicts Res-4 / -6
for sid, plus in (('SID_FW_叱責', False), ('SID_FW_叱責＋', True)):
    db = 'SID_[e]FW_叱責[魔防]' + ('＋' if plus else '')
    new('SID_[e]FW_弄び[移動]', db, 'MSID_FW_Rebuke', 'MSID_H_FW_RebukeP' if plus else 'MSID_H_FW_Rebuke', 'IconSkill_SID_技の呪縛'); S.num(db, f_MOV, 0); S.num(db, f_RES, -6 if plus else -4)
    new('SID_FW_弄び', sid, 'MSID_FW_Rebuke', 'MSID_H_FW_RebukeP' if plus else 'MSID_H_FW_Rebuke', 'IconSkill_SID_技の呪縛')
    S.strs(sid, 119, []); S.strs(sid, 120, [db]); S.nested(sid, 30, [['SID_魔法[全]'], ['SID_魔法攻撃効果']]); S.nested(sid, 31, [])
tier('SID_FW_叱責', 'SID_FW_叱責＋')
# Stern Lecture moves from Ovate to Druid
JDR, JDA, JOV = 'SID_[e]FW_job_ドルイド', 'SID_[e]FW_job_踊り子', 'SID_[e]FW_job_ウァテス'
for k in ('SID_FW_ucls_クレオブロス', 'SID_[e]FW_ucls_クレオブロス'):
    S.nested(k, 30, [[JDR if x == JOV else x for x in g] for g in S.get(k, 30)])
# ============ Myson
# Sophist's Gaze (personal): foes within 2 spaces Hit-10
k = 'SID_FW_詭弁[h]'; new('SID_FW_ucls_ギルキルス[h]', k, 'MSID_FW_Sophist', 'MSID_H_FW_Sophist'); S.num(k, 61, -10)
k = 'SID_FW_詭弁'; new('SID_FW_ucls_ギルキルス', k, 'MSID_FW_Sophist', 'MSID_H_FW_Sophist', 'IconSkill_SID_陽動'); S.num(k, 8, 10); S.num(k, 12, 1); S.num(k, 140, 12); S.nested(k, 30, []); S.nested(k, 31, NOPERS); S.strs(k, 120, ['SID_FW_詭弁[h]'])
# Riddler's Step / +: takes half damage when attacked. Lck / 2, Lck
for sid, plus in (('SID_FW_謎歩', False), ('SID_FW_謎歩＋', True)):
    new('SID_幸運の大防御', sid, 'MSID_FW_RiddleStep', 'MSID_H_FW_RiddleStepP' if plus else 'MSID_H_FW_RiddleStep', 'IconSkill_SID_悪運'); S.num(sid, 23, 1016 if plus else 1017); S.num(sid, 25, LCK)
tier('SID_FW_謎歩', 'SID_FW_謎歩＋')
# Sage's Riddle for Dancer: visible row = allies within 2 spaces Res+3 (was Confusion on magic hit); hidden row = halve foe's Hit (Mag %)
k = 'SID_FW_ucls_ミュソン[h]'; new('SID_FW_ucls_カストール[h]', k, 'MSID_FW_UCls_Mys', 'MSID_H_FW_UCls_Mys'); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, f_RES, 3)
k = 'SID_FW_ucls_ミュソン'; overwrite('SID_FW_ucls_カストール', k); S.sptr(k, 0, 'MSID_FW_UCls_Mys'); S.sptr(k, 2, 'MSID_H_FW_UCls_Mys'); S.nested(k, 30, [[JDA]]); S.strs(k, 120, ['SID_FW_ucls_ミュソン[h]'])
k = 'SID_[e]FW_ucls_ミュソン'; S.nested(k, 30, [[JDA]])
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
raw = open(G + 'Skill.bin', 'rb').read(); s_, ds, n1, n2 = struct.unpack_from('<IIII', raw, 0); sl = struct.unpack_from('<%dQ' % n1, raw, 0x20 + ds); assert len(sl) == len(set(sl))
NEW = [k for k in S.rows if k and any(x in k for x in ('鉄経', '忿怒相', 'ucls_シンラ', '兄妹', '妹兄', '殺角', 'ucls_チルネシュ', '兎跳', 'ucls_チェイエン', '学頭', '叱責', 'ucls_クレオブロス', '詭弁', '謎歩', 'ucls_ミュソン', '本人'))]
for k in NEW: print(k, [(SN[j][:5], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, 1065353216) and j not in (22, 26, 45, 37, 40)])
# ---- text
TX = {
 'MSID_FW_IronLitany': ('Iron Litany', '铁之祷文'),
 'MSID_H_FW_IronLitany': ('After defeating a foe, grants Str+2, Mag+2\nuntil the end of the map. (Max +6)', '打倒敌人时，力量+2，魔力+2（上限为+6）。\n（持续到战斗地图结束）'),
 'MSID_FW_Wrathful': ('Wrathful Visage', '忿怒相'),
 'MSID_H_FW_Wrathful': ("[Gauntlets] If unit attacks first, swaps unit's Str and\nMag and unit makes a follow-up regardless of AS during\ncombat. Trigger % = Mag ÷ 2.", '【格斗】若战斗时为先攻，\n根据（魔力÷2）%几率发动。力量与魔力互换，\n可无视攻速进行追击。'),
 'MSID_H_FW_WrathfulP': ("[Gauntlets] If unit attacks first, swaps unit's Str and\nMag and unit makes a follow-up regardless of AS during\ncombat. Trigger % = Mag.", '【格斗】若战斗时为先攻，\n根据魔力%几率发动。力量与魔力互换，\n可无视攻速进行追击。'),
 'MSID_FW_UCls_Shi': ("Pilgrim's Fist", '巡礼之拳'),
 'MSID_H_FW_UCls_Shi': ('[Awakened] Inflicts Mag-4 on foes within 2 spaces.\nAfter defeating a foe, restores 10 HP to unit.', '【觉者】周围2格内的敌人魔力-4。\n打倒敌人时，自己的HP回复10。'),
 'MSID_H_FW_BrotherCoop': ('Grants Hit+20 to unit when adjacent to\nChiara. Grants Hit+10 to unit when\nadjacent to an ally.', '与齐厄伊妍邻接时，自己的命中+20。\n与我方邻接时，自己的命中+10。'),
 'MSID_H_FW_SisterCoop': ('Grants Avo+20 to unit when adjacent to\nChurness. Grants Avo+10 to unit when\nadjacent to an ally.', '与齐尔涅修邻接时，自己的回避+20。\n与我方邻接时，自己的回避+10。'),
 'MSID_FW_KillAngle': ('Killing Angle', '绝杀角度'),
 'MSID_H_FW_KillAngle': ('If foe attacks first, grants Crit+15 to unit\nduring combat.', '若战斗时为后攻，\n必杀+15。'),
 'MSID_H_FW_KillAngleP': ('If foe attacks first, grants Crit+30 to unit\nduring combat.', '若战斗时为后攻，\n必杀+30。'),
 'MSID_FW_UCls_Cir': ("Warden's Volley", '守望齐射'),
 'MSID_H_FW_UCls_Cir': ('[Shadow Seeker] Attacks are effective vs. cavalry.\nGrants Avo+10 to allies within 2 spaces.', '【探影者】攻击变为“对骑兵有效”。\n周围2格内的我方回避+10。'),
 'MSID_FW_HareLeap': ("Hare's Leap", '脱兔之跃'),
 'MSID_H_FW_HareLeap': ('[Infantry] After combat, unit can move up\nto 2 spaces.', '【步兵】战斗后，\n可移动2格。'),
 'MSID_H_FW_HareLeapP': ('[Infantry] After combat, unit can move up\nto 3 spaces.', '【步兵】战斗后，\n可移动3格。'),
 'MSID_FW_UCls_Che': ("Huntress's Tally", '猎手的战果'),
 'MSID_H_FW_UCls_Che': ("[Bow Adept] In enemy's phase, unit attacks first\nduring combat. Trigger % = Dex. After defeating a foe,\ngrants Dex+2 until the end of the map. (Max +10)", '【宗师射手】在敌方行动阶段中战斗时，\n根据技巧%几率发动。自己变为先攻。打倒敌人时，\n技巧+2（上限为+10）。（持续到战斗地图结束）'),
 'MSID_FW_ChiefScholar': ('Chief Scholar', '首席学者'),
 'MSID_H_FW_ChiefScholar': ('Grants Mag+3 to allies within 2 spaces.', '周围2格内的我方魔力+3。'),
 'MSID_FW_Rebuke': ("Scholar's Rebuke", '学者的斥责'),
 'MSID_H_FW_Rebuke': ("If unit's magical attack hits, inflicts Res-4\non foe.", '魔法攻击命中时，\n敌人魔防-4。'),
 'MSID_H_FW_RebukeP': ("If unit's magical attack hits, inflicts Res-6\non foe.", '魔法攻击命中时，\n敌人魔防-6。'),
 'MSID_H_FW_UCls_Cle': ("[Druid] If unit's magical attack hits, inflicts Silence\non foe. Trigger % = Mag ÷ 2. Unit cannot suffer a\ncritical attack.", '【德鲁伊】魔法攻击命中时，\n根据（魔力÷2）%几率发动。使敌人陷入魔封状态。\n不会受到必杀的一击。'),
 'MSID_FW_Sophist': ("Sophist's Gaze", '诡辩者的凝视'),
 'MSID_H_FW_Sophist': ('Inflicts Hit-10 on foes within 2 spaces.', '周围2格内的敌人命中-10。'),
 'MSID_FW_RiddleStep': ("Riddler's Step", '谜语者的步伐'),
 'MSID_H_FW_RiddleStep': ('Unit takes half damage when attacked.\nTrigger % = Lck ÷ 2.', '受到攻击时，\n根据（幸运÷2）%几率发动。\n受到的伤害减半。'),
 'MSID_H_FW_RiddleStepP': ('Unit takes half damage when attacked.\nTrigger % = Lck.', '受到攻击时，\n根据幸运%几率发动。\n受到的伤害减半。'),
 'MSID_H_FW_UCls_Mys': ("[Dancer] Halves foe's Hit during combat.\nTrigger % = Mag. Grants Res+3 to allies within 2\nspaces.", '【舞者】战斗时，根据魔力%几率发动。\n敌人的命中减半。周围2格内的我方魔防+3。'),
}
TAG = b'\x0e\x01\x00\x00\x00\x00\x00'; TIERED = ('MSID_FW_Wrathful', 'MSID_FW_KillAngle', 'MSID_FW_HareLeap', 'MSID_FW_Rebuke', 'MSID_FW_RiddleStep')
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, t in TX.items():
        b = t[li].encode() + (TAG if l in TIERED else b'') + b'\x00'; like = 'MSID_H_FW_UCls_Gan' if l.startswith('MSID_H_') else 'MSID_FW_UCls_Gan'
        if l in M.labels: M.texts[M.labels[l]] = b
        else: M.add(l, b, like)
    open(p, 'wb').write(C.compress(M.encode()))
    print(lang, max(len(x) for t in TX.values() for x in t[li].split('\n')))
