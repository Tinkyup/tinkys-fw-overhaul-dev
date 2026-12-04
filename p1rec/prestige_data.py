"""Prestige personal abilities (owner 2026-12-04: design/prestige_abilities.md, "approve all with my notes"; supersede).
Each entry: (prestige SID, base SID it supersedes, learnset LID, EN name, EN help, CN name, CN help, edits).
edits = list of ('num', field, value) / ('trig_off',) / ('strs', field, list) / ('nested', field, list) applied to a
clone of the base row by prestige_skills.py. Learned at LV (Lv 100, the owner's level; reachable with No Level Cap).
FAMILY (prestige -> base) is read by skill_family.py so the tier scripts keep each prestige row in its base's family.
CN 'Prestige' = 荣耀 (prefix)."""
LV = 100
NOTRIG = ('trig_off',)           # 22-25 -> 'no condition' (as the game's untriggered personals, e.g. SID_斧包丁)
NOTRIG2 = ('trig2_off',)         # 26-29 -> 'no condition' (second condition: e.g. Duke's Ambition's Lck roll)
NOPLUS = ('clr', 1)              # 引数 'MID_Plus(Plus)' (the name's +/++ tag) cleared
ATK = lambda v: [('num', 57, v), ('num', 58, v)]   # Atk = 物攻 + 魔攻 (as SID_FW_炉心)
E = [
 # -------- part 2 pilot
 ('SID_FW_P_闇討ち', 'SID_闇討ち', 'LID_レダ', 'Prestige Blindside', 'If unit attacks first, cannot be countered\nduring combat.',
  '荣耀·暗中袭击', '若战斗时为先攻，\n不会受到反击。', [NOTRIG]),
 ('SID_FW_P_斧包丁', 'SID_斧包丁', 'LID_ザーコネ', 'Prestige Hatchet', 'When equipped with an axe, grants Hit+20, Atk+5,\nCrit+10.',
  '荣耀·斧菜刀', '装备斧时，命中+20、\n攻击+5、必杀+10。', [('num', 61, 20)] + ATK(5) + [('num', 63, 10), ('strs', 3, [])]),
 ('SID_FW_P_暴れ斧', 'SID_暴れ斧', 'LID_マジーデ', 'Prestige Hellbent', 'When equipped with an axe, grants Str+7, Hit+20,\nCrit+10.',
  '荣耀·狂暴斧', '装备斧时，力量+7、\n命中+20、必杀+10。', [('num', 76, 7), ('num', 61, 20), ('num', 63, 10), ('strs', 3, [])]),
 # -------- part 2: own ability, numbers / trigger / condition
 ('SID_FW_P_鎧葬流', 'SID_鎧葬流', 'PID_ベルトラン', 'Prestige Requiem', 'Unit makes a follow-up regardless of AS\nduring combat and gets Atk+5.',
  '荣耀·铠葬流', '战斗时，可无视攻速\n进行追击，攻击力+5。', [NOTRIG, ('strs', 3, [])] + ATK(5)),
 ('SID_FW_P_心の余裕', 'SID_心の余裕', 'PID_ロレッタ', 'Prestige Steadfast', 'Grants Avo+30, Ddg+10 during combat.',
  '荣耀·游刃有余', '战斗时，回避+30、\n必避+10。', [NOTRIG, ('strs', 3, []), ('num', 62, 30), ('num', 64, 10)]),
 ('SID_FW_P_大技', 'SID_大技', 'PID_トビヤス', 'Prestige Arts', 'Grants Atk+7, Crit+10 when attacking with a\ncombat art.',
  '荣耀·大招', '使用战技攻击时，\n攻击力+7、必杀+10。', [('strs', 3, [])] + ATK(7) + [('num', 63, 10)]),
 ('SID_FW_P_安全策', 'SID_安全策', 'PID_リリアン', 'Prestige Safety', 'If foe cannot counter, grants Hit+20, Atk+5\nto unit during combat.',
  '荣耀·安全策略', '战斗时，若敌人无法反击，\n命中+20、攻击力+5。', [('strs', 3, []), ('num', 61, 20)] + ATK(5)),
 ('SID_FW_P_疾走攻撃', 'SID_疾走攻撃', 'PID_ライサンダー', 'Prestige Racing', 'If unit attacks first, grants Avo+30, AS+4\nduring combat.',
  '荣耀·疾行攻击', '若战斗时为先攻，\n回避+30、攻速+4。', [('strs', 3, []), ('num', 62, 30), ('num', 65, 4)]),
 ('SID_FW_P_はやぶさ', 'SID_はやぶさ', 'PID_ルルディヤー', 'Prestige Falcon', 'If unit attacks first, grants AS+6, Crit+15\nduring combat.',
  '荣耀·迅隼', '若战斗时为先攻，\n攻速+6、必杀+15。', [('strs', 3, []), ('num', 65, 6), ('num', 63, 15)]),
 ('SID_FW_P_負けず嫌い', 'SID_負けず嫌い', 'PID_オリンピア', 'Prestige Zeal', 'When equipped with magic, grants Crit+20,\nAtk+5.',
  '荣耀·争强好胜', '装备魔法时，必杀+20、\n攻击力+5。', [('strs', 3, []), ('num', 63, 20)] + ATK(5)),
 ('SID_FW_P_先手必勝', 'SID_先手必勝', 'PID_ナジャ', 'Prestige Draw', 'If unit attacks first, grants Atk+8 during\ncombat.',
  '荣耀·先发制人', '若战斗时为先攻，\n攻击力+8。', [NOTRIG, ('strs', 3, [])] + ATK(8)),
 ('SID_FW_P_朱き魔力', 'SID_朱き魔力', 'PID_コウカ', 'Prestige Zhu Ming', 'When equipped with magic, grants Hit+20,\nMag+5.',
  '荣耀·朱明', '装备魔法时，命中+20、\n魔力+5。', [('strs', 3, []), ('num', 61, 20), ('num', 77, 5)]),
 ('SID_FW_P_疾風', 'SID_疾風', 'PID_カターニャ', 'Prestige Squall', "If unit's AS > foe's AS, grants Hit+20,\nCrit+20 during combat.",
  '荣耀·疾风', '战斗时，若自己的攻速\n比敌人高，命中+20、\n必杀+20。', [('strs', 3, []), ('num', 25, 1), ('num', 61, 20), ('num', 63, 20)]),
 ('SID_FW_P_部族の秘技', 'SID_部族の秘技', 'PID_ヌッツォ', 'Prestige Wisdom', 'If unit is effective against foe, grants\nAtk+10, Hit+20 during combat.',
  '荣耀·部族的秘技', '战斗时，若自己的攻击对\n敌人有效或克制敌人，\n攻击力+10、命中+20。', [('strs', 3, []), ('num', 61, 20)] + ATK(10)),
 ('SID_FW_P_猪突猛進', 'SID_猪突猛進＋＋', 'PID_ネイサン', 'Prestige Rush', 'If unit attacks first, grants AS+10, Hit+40\nduring combat.',
  '荣耀·横冲直撞', '若战斗时为先攻，\n攻速+10、命中+40。', [NOPLUS, ('strs', 3, []), ('num', 65, 10), ('num', 61, 40), ('num', 62, 6)]),
 ('SID_FW_P_冷静沈着', 'SID_冷静沈着＋＋', 'PID_キリーク', 'Prestige Hands', 'If foe attacks first, grants AS+10, Avo+40\nto unit during combat.',
  '荣耀·沉着冷静', '若战斗时为后攻，\n攻速+10、回避+40。', [NOPLUS, ('strs', 3, []), ('num', 65, 10), ('num', 62, 46)]),
 ('SID_FW_P_暴虐', 'SID_暴虐', 'PID_キロイカ', 'Prestige Tyranny', 'If foe has a status effect or is damaged,\ngrants Atk+7, Crit+25 to unit during combat.',
  '荣耀·暴虐', '战斗时，若敌人为异常状态\n或已受伤，攻击力+7、\n必杀+25。', ATK(7) + [('num', 63, 25)]),
 ('SID_FW_P_覇気', 'SID_覇気', 'PID_グラディウス', 'Prestige Ambition', "Halves foe's Hit during combat.",
  '荣耀·霸气', '战斗时，敌人的命中减半。', [NOTRIG2, ('strs', 3, [])]),
 ('SID_FW_P_ピュトーンの流儀', 'SID_ピュトーンの流儀＋＋', 'PID_タホウニア', 'Prestige Python', 'When using a gauntlet combat art, unit makes\na follow-up regardless of AS and gets Atk+8.',
  '荣耀·琵冬的作风', '使用手甲的战技战斗时，\n可无视攻速进行追击，\n攻击力+8。', [NOPLUS, NOTRIG] + ATK(8)),
 ('SID_FW_P_巧舌', 'SID_FW_巧舌', 'PID_ヒョウシ', 'Prestige Tongue', 'Foe cannot make a follow-up during combat.',
  '荣耀·巧舌如簧', '战斗时，敌人无法追击。', [('num', 20, 0)]),
 ('SID_FW_P_戦神の眼', 'SID_戦神の眼＋＋', 'PID_マーズ', 'Prestige Eyes', 'Grants Avo+40 during combat. Grants Rng+1\nwhen equipped with a sword.',
  '荣耀·军神之眼', '战斗时，回避+40。\n装备剑时，射程+1。', [NOPLUS, NOTRIG, ('strs', 3, [])]),
]
FAMILY = {e[0]: e[1] for e in E}
