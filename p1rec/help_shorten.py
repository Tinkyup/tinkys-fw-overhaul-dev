"""Shorter wording for the mod's help texts that still need a 4th line after help_wrap.py (2026-12-22).
Approved by the owner 2026-12-22 (card, 23:01Z). Without --apply it only writes the before / after list (FW_LIST=<file.md>).
Phrase rules, applied in order until the text fits (EN 961 units, CN 768 / 817, 3 lines); effects, numbers and trigger
formulas are meant to stay as they are (read through by hand, not machine-checked).
Arguments as help_wrap.py. Run after help_wrap.py."""
import sys, os, re, shutil
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'help_wrap.py')).read()
apply = '--apply' in sys.argv; sys.argv = [a for a in sys.argv if a != '--apply']
g = {'__name__': '__main__', '__file__': os.path.abspath(__file__)}
exec(src[:src.index('report = {}')], g)
msbtx, CFG, M, BK = g['msbtx'], g['CFG'], g['M'], g['BK']
EN = [
 (r'Applies -2 to (?:terrain movement cost|movement cost for terrain) \((?:min\. 1|cannot be reduced below 1)\)', 'Terrain movement cost -2 (min. 1)'),
 (r'When healing an ally with magic, reduces magic cost to 0', 'Healing an ally with magic costs no uses'),
 (r"If unit's (magical )?attack hits, inflicts (.+?)( on foe)?\.", lambda m: ('Magical hits' if m[1] else 'Hits') + ' inflict ' + m[2] + '.'),
 (r"(Magical h|H)its inflict (\S+) on foe", r'\1its inflict \2'),
 (r"If damage would reduce (?:unit's )?HP to 0, leaves unit with 1 HP", 'Survives fatal damage with 1 HP'),
 (r'Unit cannot suffer a critical attack', 'Unit cannot suffer a critical'),
 (r"Unit avoids foe's attack", 'Avoids attack'),
 (r"In enemy's phase, unit attacks first(?: during combat)?", "Attacks first in enemy's phase"),
 (r'until the end of the map\. \(Max ([^)]+)\)', r'until the map ends (max \1).'),
 (r'After defeating a foe, allows unit to act again', 'After defeating a foe, unit can act again'),
 (r'If unit attacks first, unit cannot be countered', 'If attacking first, cannot be countered'),
 (r"\(doesn't stack with class's own\)", '(not added to class bonus)'), (r"\. Uses are multiplied by 2\. \(Doesn't stack with class's own\)", ' with x2 uses (not added to class bonus)'),
 (r"At start of unit's phase, restores a little HP to unit", "Restores a little HP at start of unit's phase"),
 (r'If foe is on favorable terrain, ignores those terrain effects', "Ignores foe's favorable terrain"),
 (r"Ignores the effects of foe's favorable terrain", "Ignores foe's favorable terrain"),
 (r"When equipped with (an? \w+), multiplies damage dealt by", r'With \1, multiplies damage dealt by'),
 (r'Reduces weapon durability cost to 0', 'Weapon durability cost is 0'),
 (r'makes a follow-up regardless of AS', 'follows up regardless of AS'), (r'Unit makes a follow-up regardless of AS', 'Follows up regardless of AS'),
 (r"When attacking first, follow-up occurs before foe's counter", "Follow-up then comes before foe's counter"),
 (r"Unit's follow-up occurs before foe's counter", "Follow-up comes before foe's counter"),
 (r'Unit can counter at any range during combat', 'Can counter at any range'), (r'If unit makes a critical, deals', 'Criticals deal'),
 (r'After combat, unit can move up to 3 spaces', 'Can move up to 3 spaces after combat'), (r"through unit's next combat", 'through next combat'),
 (r'If unit attacks first, grants (\S+) during combat', r'If attacking first, grants \1'), (r'After defeating a foe,', 'On defeating a foe,'),
 (r"Halves foe's Hit during combat", "Halves foe's Hit"), (r'When attacking, fills the Blaze Gauge by \+1', 'Attacking fills the Blaze Gauge by +1'),
]
# whole texts the phrase rules can't shorten enough (EN)
EN_TEXT = {
 'MSID_H_FW_UCls_Lyr_AV': "[The Avatar] Magical hits inflict Def/Res Shift. Dragon form: defeating a foe restores all HP. Trigger % = Cha ÷ 2.",
 'MSID_H_FW_UCls_Lyr': "[The Avatar/Druid] Magical hits inflict Def/Res Shift. Dragon form: defeating a foe restores all HP. Trigger % = Cha ÷ 2.",
 'MSID_H_FW_UCls_Lyr_DR': "[Druid] Magical hits inflict Def/Res Shift. Dragon form: defeating a foe restores all HP. Trigger % = Cha ÷ 2.",
 'MSID_H_FW_Duel': "Mark an adjacent foe: both can only attack each other until one falls. Hit, Crit and Avo +5 per turn (enemy phases too).",
 'MSID_H_FW_UCls_Sci': "[High Savant/The Avatar] With magic, follows up at any AS. Trigger % = Mag ÷ 2. Ignores foe's favorable terrain.",
 'MSID_H_FW_UCls_Anh': "[Awakened/The Avatar/The Godhand] Attacks fill the Blaze Gauge by +1 (Mag %). Grants Avo+10 to allies within 2 spaces.",
 'MSID_H_FW_P_Light': "Healing magic restores +10 HP, costs 0, and unit can use assist magic again (once per turn). Trigger % = Lck for each.",
 'MSID_H_FW_UCls_Ned_CL': "[Caladrius] Always hits. Trigger % = Mag. Can use black and white magic. Uses x2 (not added to class bonus).",
 'MSID_H_FW_UCls_Ned_CV': "[The Cavalier] Always hits. Trigger % = Mag. Can use black and white magic. Uses x2 (not added to class bonus).",
 'MSID_H_FW_UCls_Ned': "[Caladrius/The Cavalier] Always hits. Trigger % = Mag. Can use black and white magic. Uses x2 (not added to class bonus).",
 'MSID_H_FW_UCls_Bon': "[Valkyrium/The Avatar] Black and white magic uses x2 (not added to class bonus). Restores a little HP at start of unit's phase.",
 'MSID_H_FW_UCls_Max': "[Battlemaster/The Eternal] Defeating a foe grants Avo+30 for next combat. If attacking first, no counter. Trigger % = Spd.",
 'MSID_H_FW_DualWield': "Choose a weapon and an attack spell, or two attack spells, in order. The unit uses both on its next attack.",
 'MSID_H_FW_Backstab': "Foes can't target unit. Next attack always crits and halves foe's Spd on hit. If foe falls, unit takes its equipped weapon.",
 'MSID_H_R_FW_Backstab': "Foes can't target unit. Next attack always crits and halves foe's Spd on hit. If foe falls, unit takes its equipped weapon.",
 'MSID_H_FW_BulwarkStance': "[Infantry] Until next phase, takes 20% damage when attacked and half the damage taken for allies through Prestige Duty.",
 'MSID_H_FW_UCls_Che_CA': "[The Calamity] Attacks first in enemy's phase. Trigger % = Dex ÷ 2. Each foe defeated: Dex+2 for the map (max +10).",
 'MSID_H_FW_UCls_Che_BA': "[Bow Adept] Attacks first in enemy's phase. Trigger % = Dex ÷ 2. Each foe defeated: Dex+2 for the map (max +10).",
 'MSID_H_FW_UCls_Che': "[Bow Adept/The Calamity] Attacks first in enemy's phase. Trigger % = Dex ÷ 2. Each foe defeated: Dex+5% (max +25%).",
 'MSID_H_FW_Aim': "Next attack gets Hit+10 and one random effect: effective (25%), Immobilize (50%) or halved Spd (25%). Lost if unit is hit.",
 'MSID_H_FW_RevUp': "Readies a charge: Spd x1.25 and Mov+1 until unit attacks. That attack gets Atk+1 per space moved in that turn.",
 'MSID_H_FW_UCls_Die': "[Shadow Seeker/The Calamity] Hits inflict Confusion. Trigger % = Dex ÷ 2. Follows up before counter. Trigger % = Spd.",
 'MSID_H_FW_UCls_Sim': "[Battlemaster/The Eternal] Damage dealt x2. Trigger % = Lck ÷ 2. Weapon durability cost is 0. Trigger % = Lck.",
 'MSID_H_FW_QiGong': "With gauntlets, the first strike is physical and the follow-up magical. Follows up regardless of AS. Trigger % = Mag.",
 'MSID_H_FW_Energize': "Gives up to 5 uses of unit's equipped magic to an adjacent ally's equipped magic (up to its max).",
 'MSID_H_FW_P_Chance': "If neither can follow up, grants Atk+10, Crit+15 during combat. Foe cannot make a follow-up. Trigger % = Lck ÷ 2.",
 'MSID_H_FW_P_Wit': "Rng+1 to black magic and to combat arts usable on allies. Allies within 2 spaces get Rng+1 to combat arts usable on allies.",
 'MSID_H_FW_UCls_Ism': "[The Cavalier/Sentinel/The Trident] Attacks first in enemy's phase (Cha ÷ 2 %). Grants Res+8% to allies within 2 spaces.",
 'MSID_H_FW_UCls_Hal': "[Battlemaster/The Eternal] [Infantry] Can move up to 3 spaces after combat. Defeating a foe grants Crit+20 through next combat.",
 'MSID_H_FW_UCls_Ini': "[Bow Adept/The Calamity] With a bow, damage dealt x1.5. Trigger % = Str ÷ 2. Deals at least 8 damage.",
 'MSID_H_FW_P_Duty': "Takes 80% damage when attacked. Takes half of the damage dealt to allies within 2 spaces (leaves unit at least 1 HP).",
 'MSID_H_FW_UCls_Lec': "[The Calamity/Shadow Seeker] Can move through foe's space. On defeating a foe, can act again. Trigger % = Spd ÷ 2.",
 'MSID_H_FW_UCls_Led': "[Dancer/The Apsara] Per foe defeated, Cha+5% for the map (max +25%). Hits inflict Confusion. Trigger % = Cha ÷ 2.",
}
CN = [
 (r'(根据[^。，]{2,8}%几率)发动。((?:魔法)?命中时)，', r'\2，\1'), (r'%几率发动。(?=敌人的命中减半)', '%几率使'), (r'%几率发动。(?=.)', '%几率'), (r'%几率发动。(?=.)', '%几率'), (r'陷入(..)状态', r'陷入\1'), (r'魔法的使用次数不会减少', '不消耗魔法次数'), (r'武器的耐久不会减少', '不消耗武器耐久'),
 (r'（持续到(?:战斗)?地图结束，上限为([^）]+)）', r'（上限\1，持续到地图结束）'), (r'（上限为([^）]+)）。（持续到(?:战斗)?地图结束）', r'（上限\1，持续到地图结束）。'),
 (r'移动时，地形的移动消耗-2。（不会小于1）', '地形移动消耗-2（最低1）。'), (r'不与兵种自身的倍率叠加', '不与兵种倍率叠加'),
 (r'使用次数变为2倍', '次数2倍'), (r'自己的行动阶段开始时，小幅回复自己的HP', '自己行动阶段开始时小幅回复HP'), (r'若战斗时为先攻', '先攻时'), (r'在敌方行动阶段中战斗时', '敌方行动阶段中'), (r'（持续到自己的下一个行动阶段）', '（持续到下次行动阶段）'), (r'若敌人处于有利地形，无视该地形的影响', '无视敌人有利地形的影响'),
]
CN_TEXT = {
 'MSID_H_FW_P_Blink': '使用“替换”或“把戏”后，自己与该同伴防守+12%，回避+30（持续到各自下次行动阶段），自己可移动2格。',
 'MSID_H_FW_UCls_Die': '【探影者／绝祸神将】命中时，根据（技巧÷2）%几率使敌人陷入混乱。先攻时，根据速度%几率在反击前追击。',
 'MSID_H_FW_UCls_Yan': '【武僧／破拳神将】用魔法回复我方时，根据幸运%几率不消耗次数。根据（幸运÷2）%几率回避敌人的攻击。',
 'MSID_H_FW_UCls_Fot': '【神乐神将】敌方行动阶段中，根据（速度÷2）%几率先攻。先攻时，根据（速度÷2）%几率在敌人反击前追击。',
 'MSID_H_FW_UCls_Ann': '【欺诈师／绝祸神将】打倒敌人时，幸运+5%（上限+25%，至地图结束）。根据幸运%几率使敌人的命中减半。',
 'MSID_H_FW_UCls_Che_CA': '【绝祸神将】敌方行动阶段中，根据（技巧÷2）%几率先攻。打倒敌人时，技巧+2（上限+10，至地图结束）。',
 'MSID_H_FW_UCls_Che_BA': '【宗师射手】敌方行动阶段中，根据（技巧÷2）%几率先攻。打倒敌人时，技巧+2（上限+10，至地图结束）。',
 'MSID_H_FW_UCls_Che': '【宗师射手／绝祸神将】敌方行动阶段中，根据（技巧÷2）%几率先攻。打倒敌人时，技巧+5%（上限+25%）。',
 'MSID_H_FW_UCls_Led': '【舞者／神乐神将】打倒敌人时，魅力+5%（上限+25%）。命中时，根据（魅力÷2）%几率使敌人陷入混乱。',
 'MSID_H_FW_UCls_Led_AP': '【神乐神将】打倒敌人时，魅力+2（上限+10，至地图结束）。命中时，根据（魅力÷2）%几率使敌人陷入混乱。',
 'MSID_H_FW_UCls_Dan': '【德鲁伊／圣转神将】根据魅力%几率使敌人的命中减半。打倒敌人时，魅力+5%（上限+25%，至地图结束）。',
 'MSID_H_FW_UCls_Ism': '【烈骏神将／圣枪师／岚枪神将】敌方行动阶段中，根据（魅力÷2）%几率先攻。2格内的我方魔防+8%。',
}
def shorten(lang, l, tk0, F, lim, nch):
    ls = g['lines_of'](tk0); tags = [t for t in tk0 if t[0] == 't']; flat = []
    for k, x in enumerate(ls):
        flat += x
        if lang == 'USen' and k < len(ls) - 1 and not g['plain'](x).endswith('-'): flat.append(('c', b' '))
    s = ''.join('\x01' if t[0] == 't' else t[1].decode() for t in flat)
    whole = (EN_TEXT if lang == 'USen' else CN_TEXT).get(l)
    if whole and '\x01' in whole and '\x01' not in s: whole = None
    for a, b in ([(None, whole)] if whole else []) + (EN if lang == 'USen' else CN):
        s = b if a is None else re.sub(a, b, s)
        if lang == 'CNzh' and a is not None and b != CN[-1][1]: continue   # Chinese: all phrase rules together
        it = iter(tags); tk = [next(it) if c == '\x01' else ('c', c.encode()) for c in s]
        for w, new in g['tries'](lang, F, lim, nch, [tk]):
            if not g['too_wide'](F, w, nch, new): return new, s
    return None, s
if __name__ == '__main__':
    md = ['# Shorter ability descriptions (proposal)', '']; total = 0
    for lang, (F, lim, nch) in CFG.items():
        fn = M + lang + '/Skill.msbt.zst'; S, _ = msbtx.load(fn); left = []; done = {}
        for l, i in S.labels.items():
            if not l.startswith('MSID_H_') or '_FW' not in l: continue   # the mod's own labels only
            tk = g['tokens'](S.texts[i]); ls = g['lines_of'](tk)
            if not g['plain'](tk) or not g['too_wide'](F, 961 if lang == 'USen' else g['CN_WIDE'], nch, ls): continue
            new, s = shorten(lang, l, tk, F, lim, nch)
            if new: done[l] = (ls, new)
            else: left.append((l, s))
        print(lang, 'fits', len(done), 'left', len(left))
        for l, s in left: print('  ', l, '|', s)
        md += ['## ' + ('English' if lang == 'USen' else 'Chinese') + ' (%d)' % len(done), '']
        for l, (a, b) in sorted(done.items()):
            j = ' ' if lang == 'USen' else ''
            md += ['- **Now:** ' + j.join(g['shown'](x) for x in a), '  **New:** ' + j.join(g['shown'](x) for x in b), '']
            if apply: S.texts[S.labels[l]] = g['enc'](b)
        if apply:
            bk = BK + lang + '_Skill.before_shorten.msbt.zst'
            if not os.path.exists(bk): shutil.copy(fn, bk)
            data = g['C'].compress(S.encode()); open(fn, 'wb').write(data)
            if lang == 'USen' and os.path.exists(M + 'EUen'): open(M + 'EUen/Skill.msbt.zst', 'wb').write(data)
    if os.environ.get('FW_LIST'): open(os.environ['FW_LIST'], 'w').write('\n'.join(md))
