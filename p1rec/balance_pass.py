"""Owner 2026-12-29: "Can you audit all units skills, abilities, and all class abilities and proficiency learned abilities, combat arts, and
magic ... propose balance adjustments", then the card "Approve all four (A, B, C, D)" on the listed proposal (154 changes, Balance proposal.xlsx).
149 of the 154 are changed here. 12 combat arts had a wrong current Atk in the proposal (their Atk is in a linked [威力] row); the owner then chose "Use the
corrected list" on a second card: nine changed (ARTS2 below), Khamsin, Pivot Strike and Dark Ray stay as they are. NOT here:
- Scholar's Rebuke / +: the flat Res cut stacks with every hit (重複数 30), a % one would not, so the approved value could be a cut.
Data: Skill.bin (rows and fields in E, argument tags in ARGS), Item.bin (9 spells), Skill.msbt of every language in the tree, Item.msbt of the
three the mod has. A % on a unit stat is the float field (flat field + 11), as in unit_pct_data.py. Trigger % = stat -> stat ÷ 2 is 引数１ 1016 -> 1017.
Quick-Draw Order says it grants Quick Draw, so its copy of the ability has the same Atk+5.
Usage: balance_pass.py [romfs folder] [--backup folder]. Default: the 131072 source tree; also run on the native 1.2 tree (native12/stage_balance.py).
ORDER: after unit_pct_data.py, stack_pct_data.py, channel.py and the scripts that build the personal, class and Prestige abilities.
Backups bak_balancepass/ (first run). In place, idempotent: every cell must hold the old or the new value."""
import sys, os, re, struct, shutil, textwrap, glob, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import msbtx
from sk import SK
from unit_pct_data import tag_pct, shown

av = sys.argv[1:] if __name__ == '__main__' else []
BK = '/home/claude/p1rec/bak_balancepass/'
if '--backup' in av: i = av.index('--backup'); BK = os.path.join(av[i + 1], ''); del av[i:i + 2]
R = os.path.join(av[0], '') if av else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'

ATK, MATK, PRT, RSL, HIT, AVO, CRIT = range(57, 64)
STR, MAG, DEX, SPD, LCK, DEF, RES = range(76, 83)
TRIG1, STAT1, TRIG2, STAT2 = 23, 25, 27, 29
E, ARGS, VAL, NAME, LABEL, LIST = {}, {}, {}, {}, {}, {}

def ed(k, *c):
    for j, old, new in c: E.setdefault(k, {})[j] = (old, new)
def atk(k, old, new, *c): ed(k, (ATK, old, new), (MATK, old, new), *c)
def shld(k, old, new): ed(k, (PRT, old, new), (RSL, old, new))
def pct(k, j, flat, m): ed(k, (j, flat, 0), (j + 11, 1.0, m))   # flat unit stat -> multiplier
def arg(k, old, new): ARGS[k] = (old, new)
def val(k, old, new): VAL[k] = (old, new)
def half(k, j=TRIG1): ed(k, (j, 1016, 1017))
eff = lambda k, t='効果': 'SID_[e]%s[%s]' % (k[4:], t)

# ---- A: half-damage triggers
for s in ('力', '技', '幸運', '守備', '魔防'): half('SID_%sの大防御' % s)
for k, st in (('SID_大盾', 'Def'), ('SID_聖盾', 'Res'), ('SID_猛盾', 'Str')): half(k); arg(k, [st], [st + ' ÷ 2'])
# ---- B
for k in ('SID_全力＋', 'SID_好機＋', 'SID_本気の一発', 'SID_本気の一発＋'): half(k)
arg('SID_本気の一発＋', ['Str', '1.5'], ['Str ÷ 2', '1.5'])
val('SID_FW_ucls_シモン', 200, 150)
ed('SID_[e]ルナΛ[効果]', (69, 0.0, 0.5))
ed('SID_[e]FW_集中[効果]', (88, 2.0, 1.5))
ed('SID_[e]FW_P_入れ知恵[効果]', (89, 1.5, 1.25))
ed('SID_[e]FW_P_炉心[効果]', (92, 2.0, 1.5), (93, 2.0, 1.5))
half('SID_[e]FW_Peppe'); half('SID_[e]FW_Peppe_self[e]', TRIG2)
# ---- C: proficiency, mastery, class
for w in ('剣', '槍', '斧', '弓', '格闘', '黒魔', '白魔'): atk('SID_%s術の深奥' % w, 5, 8); arg('SID_%s術の深奥' % w, ['+20', '+5'], ['+20', '+8'])
for k, a, b in (('SID_騎士の先陣', 3, 5), ('SID_騎士の先陣＋', 6, 10)): shld(k, a, b); arg(k, ['+%d' % a], ['+%d' % b])
for k, f, a, b in (('SID_攻撃陣形', atk, 2, 3), ('SID_攻撃陣形＋', atk, 3, 5), ('SID_防御陣形', shld, 2, 4), ('SID_防御陣形＋', shld, 3, 6)):
    f(eff(k), a, b)
    for q in (k, eff(k)): arg(q, ['+%d' % a], ['+%d' % b])
for t in ('騎兵', '狙撃', '魔法', '飛行'):
    k = 'SID_対%s戦略＋' % t; ed(eff(k), (HIT, -10, -20), (AVO, -10, -20)); arg(k, ['3', '-10'], ['3', '-20']); arg(eff(k), ['-10'], ['-20'])
atk('SID_大反撃', 5, 8); arg('SID_大反撃', ['+5'], ['+8'])
for q in ('SID_[e]遮断[効果１]', 'SID_[e]遮断[効果２]'): val(q, -8, -12); arg(q, ['8'], ['12'])
arg('SID_遮断', ['8'], ['12'])
for s, j, r in (('技', DEX, 'Tec'), ('速さ', SPD, 'Spd'), ('魔防', RES, 'Res')):
    k = 'SID_%sの呪縛' % s; pct(eff(k), j, -5, 0.9); LABEL[eff(k)] = ('MSID_H_R_' + r, 'MSID_H_FW_RP_' + r)
    for q in (k, eff(k)): arg(q, ['-5'], ['-10'])
ed('SID_魔力掌握', (STAT2, 1001, 1002)); arg('SID_魔力掌握', ['Str'], ['Mag'])
shld('SID_[e]戦車の装甲[効果]', 5, 10); arg('SID_戦車の装甲', ['+5'], ['+10'])
for z, a, b in (('３', 3, 5), ('５', 5, 8), ('７', 7, 12)):
    k = 'SID_後攻守備＋' + z; ed(k, (PRT, a, b)); arg(k, ['+%d' % a], ['+%d' % b]); NAME[k] = ('MID_SkillPlus_%d' % a, 'MID_SkillPlus_5' if b == 5 else 'MID_FW_SkillPlus_%d' % b)
atk('SID_[e]FW_鬨の声[効果]', -5, -10)
# ---- C: personal abilities
for k, j, r in (('SID_加速', 90, 'Spd'), ('SID_悪運', 91, 'Lck')):
    ed(eff(k + '＋'), (j, 1.05, 1.07))
    for q, n, p in ((k, 1, 5), (k + '＋', 2, 7)):
        arg(q, ['+%d' % n, '+10'], ['+%d' % p, '+%d' % (5 * p)]); arg(eff(q), ['+%d' % n], ['+%d' % p]); LABEL[eff(q)] = ('MSID_H_R_' + r, 'MSID_H_FW_RP_' + r)
atk('SID_槍投げの達人', 2, 4); arg('SID_槍投げの達人', ['+10', '+2'], ['+10', '+4'])
atk('SID_槍投げの達人＋', 4, 7); arg('SID_槍投げの達人＋', ['+20', '+4'], ['+20', '+7'])
atk('SID_なんかいい感じ', 3, 4); arg('SID_なんかいい感じ', ['90', '+3'], ['90', '+4'])
atk('SID_なんかいい感じ＋', 5, 7); arg('SID_なんかいい感じ＋', ['90', '+5'], ['90', '+7'])
# Wind's Caprice: the child rows keep their names; [回避＋１] now gives 10, [回避＋５] 30 (base) / 40 (+). The + version picks one of three
W = 'SID_[e]風任せ[回避＋%s]'; WP = 'SID_[e]風任せ＋[回避＋%s]'
ed(W % '１', (AVO, 1, 10)); ed(W % '５', (AVO, 5, 30)); ed(WP % '５', (AVO, 5, 40))
LIST['SID_風任せ'] = ([W % x for x in ('１', '５', '２０')], [W % x for x in ('１', '２０', '５')])
LIST['SID_風任せ＋'] = ([WP % x for x in ('１', '５', '２０', '３０')], [WP % x for x in ('２０', '３０', '５')])
arg('SID_風任せ', ['+1', '+5', '+20'], ['+10', '+20', '+30']); arg('SID_風任せ＋', ['+1', '+5', '+20', '+30'], ['+20', '+30', '+40'])
LABEL['SID_風任せ＋'] = ('MSID_H_EntrustWind+', 'MSID_H_EntrustWind')
CAPRICE = {W % '１': (1, 10), W % '５': (5, 30), WP % '５': (5, 40)}
atk('SID_絶好調', 3, 5); arg('SID_絶好調', ['+3'], ['+5'])
atk('SID_絶好調＋', 3, 7, (AVO, 10, 15)); arg('SID_絶好調＋', ['+3', '+10'], ['+7', '+15'])
for k in ('SID_先手必勝', 'SID_[e]先手必勝の号令[効果]'): atk(k, 3, 5)
for k in ('SID_先手必勝', 'SID_[e]先手必勝の号令[効果]', 'SID_[e]先手必勝の号令[表示]'): arg(k, ['50', '+3'], ['50', '+5'])
for k, p, b in (('SID_俺は止まらねぇ', '50', 7), ('SID_俺は止まらねぇ＋', '75', 10)):
    atk(eff(k), 5, b)
    for q in (k, eff(k)): arg(q, [p, '+5'], [p, '+%d' % b])
ed('SID_騎乗突撃', (HIT, 10, 15)); arg('SID_騎乗突撃', ['+10'], ['+15'])
atk('SID_騎乗突撃＋', 3, 6, (HIT, 10, 20)); arg('SID_騎乗突撃＋', ['+10', '+3'], ['+20', '+6'])
atk('SID_風を味方に', 3, 5); arg('SID_風を味方に', ['5', '+3'], ['5', '+5'])
atk('SID_風を味方に＋', 3, 6)
ed('SID_[e]FW_Catania[e]', (72, 1.05, 1.0), (CRIT, 0, 5)); arg('SID_[e]FW_Catania[e]', ['+1'], ['+5']); arg('SID_[e]FW_Catania', ['+1', '+10'], ['+5', '+25'])
atk('SID_卑劣＋', 3, 6); arg('SID_卑劣＋', ['+20', '+3'], ['+20', '+6'])
for k, a, b, c in (('SID_ぶち抜き', 2, 3, '+5'), ('SID_ぶち抜き＋', 4, 6, '+10')):
    atk(eff(k), a, b)
    for q in (k, eff(k)): arg(q, ['+%d' % a, c], ['+%d' % b, c])
atk('SID_王の威光', 2, 3); arg('SID_王の威光', ['+2', '+5'], ['+3', '+5'])
atk('SID_王の威光＋', 4, 6); arg('SID_王の威光＋', ['+4', '+10'], ['+6', '+10'])
for k, a, b in (('SID_容赦無し', 5, 10), ('SID_容赦無し＋', 10, 20)): ed(k, (HIT, a, b), (CRIT, a, b)); arg(k, ['+%d' % a], ['+%d' % b])
ed('SID_夜光＋＋', (MATK, 3, 6))
ed('SID_[e]順応[効果]', (HIT, 2, 5), (49, 15, 6)); arg('SID_順応', ['+2', '+30'], ['+5', '+30']); arg('SID_[e]順応[効果]', ['+2'], ['+5'])
for k, j, a, b in (('SID_足止め', SPD, 2, 4), ('SID_足止め＋', SPD, 3, 6), ('SID_軍師の炯眼', AVO, 5, 10), ('SID_軍師の炯眼＋', AVO, 10, 20)):
    ed(eff(k), (j, -a, -b))
    for q in (k, eff(k)): arg(q, ['-%d' % a], ['-%d' % b])
for k, a, b in (('SID_活力結界', 3, 5), ('SID_活力結界＋', 5, 10)): shld(k, a, b); arg(k, ['+%d' % a], ['+%d' % b])
pct('SID_FW_ucls_ティアラ[h]', RES, -4, 0.9); pct('SID_FW_ucls_シンラ[h]', MAG, -4, 0.9); pct('SID_FW_ucls_ジュラ[h]', SPD, -3, 0.9)
for k, a in (('SID_FW_ucls_ファビオ', 8), ('SID_[e]FW_ucls_ミカエラ', 8), ('SID_[e]FW_ucls_イニオニ', 8), ('SID_FW_ucls_ロン', 8), ('SID_FW_ucls_ガンシン', 8), ('SID_FW_ucls_ゴライアス', 10)): val(k, a, 15)
for k, a, b in (('大技', 7, 12), ('安全策', 5, 10), ('先手必勝', 8, 12), ('鎧葬流', 5, 8), ('雲手', 5, 8), ('斧包丁', 5, 10)): atk('SID_FW_P_' + k, a, b)
atk('SID_[e]FW_P_車上の戦闘術[効果]', 5, 10)
# ---- C: combat arts
for k in ('大剛撃', 'テンペスト', 'パワースパイク', '大強弓', '精魂一撃', '大魔刃'): atk('SID_' + k, 12, 16); atk('SID_%s＋' % k, 15, 20)
for k in ('烈炎の一撃', '疾風の一撃', '必閃の一撃', '大一番槍', '螺旋射ち', '精霊拳'):
    for q in ('SID_' + k, 'SID_%s＋' % k):
        if q == 'SID_精霊拳＋': continue             # already +10
        arg(q, ['+5'], ['+10'])
        if q != 'SID_螺旋射ち＋': atk(eff(q), 5, 10)   # uses the base version's row
for k in ('離脱射撃', 'バックブロー'): ed('SID_' + k, (42, 10, 5)); ed('SID_%s＋' % k, (42, 8, 4))
for p in ('', '＋'):
    ed('SID_守護旋風' + p, (PRT, 7, 10)); arg('SID_守護旋風' + p, ['+7'], ['+10'])
    shld('SID_守護突槍' + p, 3, 5); arg('SID_守護突槍' + p, ['+3'], ['+5'])
    for k, a, b in (('SID_暗殺拳' + p, 20, 30), ('SID_秘剣' + p, 10, 15)): val(eff(k), a, b); arg(k, [str(a)], [str(b)])
    k = 'SID_レイジアップ' + p; ed(eff(k), (87, 1.03, 1.05)); arg(k, ['+3', '+15'], ['+5', '+25']); arg(eff(k), ['+3'], ['+5'])
for k, a, b in (('SID_精霊弓', 7, 10), ('SID_精霊弓＋', 10, 15)): ed(k, (RSL, a, b)); arg(k, ['+%d' % a], ['+%d' % b])
k = 'SID_ビートアップ'; ed(eff(k), (90, 1.04, 1.05)); arg(k, ['+4', '+20'], ['+5', '+25']); arg(eff(k), ['+4'], ['+5'])
ARTS2 = {'光輝の一撃': ((5, 8), (8, 11)), '血風鉄火': ((5, 8), (6, 11)), 'リバイバル': ((5, 8), (8, 11)), 'ミストリーパー': ((2, 5), (5, 8)), '陽炎': ((3, 5), (3, 5)),
         '波紋斬り': ((-3, 5), (-3, 5)), '騎士烈槍': ((0, 8), (3, 11))}   # Atk of the art and its + version: (before, now); the corrected list
for k, v in ARTS2.items():
    for p, (a, b) in zip(('', '＋'), v): atk('SID_[e]%s%s[威力]' % (k, p), a, b)
ed('SID_[e]剃刀鉄拳[威力]', (CRIT, 0, 10)); ed('SID_[e]剃刀鉄拳＋[威力]', (CRIT, 10, 20))
for p in ('', '＋'): ed('SID_騎士烈槍' + p, (42, 10, 7)); ed('SID_影眩みの矢' + p, (42, 7, 5))
# ---- D
for k in ('SID_FW_P_大魔結界', 'SID_[e]FW_P_大魔結界[効果]'): val(k, 70, 50)
for k in ('SID_風縫い[＋２]', 'SID_風縫い[＋３]'): arg(k, ['10'], ['Spd'])
val('SID_[e]守護騎士の教え[効果]', 90, 80)
for t in ('付与', '効果', '表示'): arg('SID_[e]守護騎士の教え[%s]' % t, ['90'], ['80'])
ed('SID_飛行移動術', (85, 1, 0)); ed('SID_飛行移動術＋', (85, 2, 0))
for k in ('SID_[e]FW_終祷[毒]', 'SID_[e]FW_月下の余韻[効果]', 'SID_[e]FW_月下の余韻[完了付与]'): NAME[k] = (None, 'MID_Plus')   # the + versions' own statuses
PLUS = {'MSID_FW_Augury': 'SID_FW_預兆＋', 'MSID_FW_Puppet': 'SID_FW_傀儡糸＋', 'MSID_FW_ReturnBlade': 'SID_FW_帰還の刃＋', 'MSID_FW_LastRites': 'SID_FW_終祷＋',
        'MSID_FW_MoonRefrain': 'SID_FW_月下の余韻曲＋', 'MSID_FW_BlowsWords': 'SID_FW_拳語＋'}   # name label: the row that has 引数 MID_Plus already
# spells: (威力, 命中, 耐久) before, now
ITEM = {'IID_ボルガノン': ((10, 85, 5), (14, 85, 5)), 'IID_シェイバー': ((7, 95, 8), (11, 95, 8)), 'IID_アイスブレード': ((12, 75, 6), (16, 75, 6)), 'IID_トロン': ((20, 55, 4), (20, 65, 4)),
        'IID_エクスカリバー': ((15, 100, 3), (20, 100, 3)), 'IID_アロー': ((13, 100, 3), (17, 100, 3)), 'IID_エンジェル': ((10, 75, 3), (13, 75, 3)), 'IID_リザイア': ((1, 80, 8), (4, 80, 8)),
        'IID_タナトス': ((36, 90, 8), (36, 90, 4))}
ITEM_F = (13, 36, 12)

# ---- text: label: [(before, now)] in English and Chinese. A blank in English also matches a line break; {n} is a value tag
T0, T1, T2 = (struct.pack('<BHHH', 0x0e, 1, n, 0).decode('latin1') for n in range(3))
STAT = {'Str': '力量', 'Dex': '技巧', 'Lck': '幸运', 'Def': '防守', 'Res': '魔防'}
EN, CN = {}, {}
def tx(l, en, cn): EN[l] = en if isinstance(en, list) else [en]; CN[l] = cn if isinstance(cn, list) else [cn]
def trig(l, st, en=True):
    EN[l] = [('Trigger % = ' + st + '.', 'Trigger % = ' + st + ' ÷ 2.')] if en else []
    CN[l] = [('%s%s%%几率' % ('根据' if en else '有', STAT[st]), '根据（%s÷2）%%几率' % STAT[st])]
for l, st in (('Blocking', 'Str'), ('TacticalGuard', 'Dex'), ('LuckyGuard', 'Lck'), ('SuperGuard', 'Def'), ('MagicArmor', 'Res'), ('FWMOD_057', 'Str'), ('FWMOD_054', 'Lck'), ('FWMOD_039', 'Str')): trig('MSID_H_' + l, st)
for l, st in (('LargeShield', 'Def'), ('HolyShield', 'Res'), ('FerociousShield', 'Str'), ('SeriousAttack', 'Str')): trig('MSID_H_' + l, st, False)
tx('MSID_H_FW_UCls_Sim', ('dealt x2.', 'dealt x1.5.'), ('伤害变为2倍', '伤害变为1.5倍'))
for c in ('ET', 'BM'): tx('MSID_H_FW_UCls_Sim_' + c, ('dealt by 2.', 'dealt by 1.5.'), ('伤害变为2倍', '伤害变为1.5倍'))
tx('MSID_H_Luna', ("Ignores foe's Res during", "Ignores half of foe's Res during"), ('无视敌人的魔防', '无视敌人一半的魔防'))
tx('MSID_H_FW_Channel', ('Mag by 2 for', 'Mag by 1.5 for'), ('魔力变为2倍', '魔力变为1.5倍'))
tx('MSID_H_R_FW_Channel', ('Mag by 2 through', 'Mag by 1.5 through'), ('魔力变为2倍', '魔力变为1.5倍'))
tx('MSID_H_FW_P_Advice', ('Multiplies Dex of allies within 3 spaces by 1.5.', 'Grants Dex+25% to allies within 3 spaces.'), ('技巧变为1.5倍', '技巧+25%'))
tx('MSID_H_FW_P_Furnace', ('Def/Res by 2 until', 'Def/Res by 1.5 until'), ('魔防变为2倍', '魔防变为1.5倍'))
tx('MSID_H_FW_Disp_Peppe', ("Peppe's Cha.", "Peppe's Cha ÷ 2."), ('根据（佩佩的魅力）%几率', '根据（佩佩的魅力÷2）%几率'))
CN['MSID_H_MagicControl'] = [('有力量%几率', '有魔力%几率')]
tx('MSID_H_FW_WarCry', ('Atk-5 and', 'Atk-10 and'), ('攻击-5', '攻击-10')); tx('MSID_H_R_FW_WarCry', ('Atk-5 and', 'Atk-10 and'), ('攻击-5', '攻击-10'))
tx('MSID_H_Acceleration', [('Spd+5% until', 'Spd%s%% until' % T0), ('(Max +25%)', '(Max %s%%)' % T1)], [('速度+5%（', '速度%s%%（' % T0), ('为+25%）', '为%s%%）' % T1)])
tx('MSID_H_BadLuck', [('Lck+5% until', 'Lck%s%% until' % T0), ('(Max +25%)', '(Max %s%%)' % T1)], [('幸运+5%（', '幸运%s%%（' % T0), ('为+25%）', '为%s%%）' % T1)])
tx('MSID_H_WindAlly+', ('grants Atk+3, and', 'grants Atk+6, and'), ('攻击力+3', '攻击力+6'))
tx('MSID_H_FW_Disp_Catania', [('Crit+5% until', 'Crit+5 until'), ('(Max +25%)', '(Max +25)')], [('必杀+5%（', '必杀+5（'), ('为+25%）', '为+25）')])
tx('MSID_H_FWMOD_051', ('Atk+3 to magic', 'Atk+6 to magic'), ('攻击力+3', '攻击力+6'))
for l in ('Tia', 'Tia_AV', 'Tia_DR'): tx('MSID_H_FW_UCls_' + l, ('Res-4 on', 'Res-10% on'), ('魔防-4。', '魔防-10%。'))
for l in ('Shi', 'Shi_AV', 'Shi_AW'): tx('MSID_H_FW_UCls_' + l, ('Mag-4 on', 'Mag-10% on'), ('魔力-4。', '魔力-10%。'))
tx('MSID_H_FW_UCls_Jun', ('Spd-3 on', 'Spd-10% on'), ('速度-3。', '速度-10%。'))
for l in ('Fab', 'Fab_DR', 'Fab_AV', 'Mic', 'Mic_ET', 'Mic_BM', 'Ini', 'Ini_CA', 'Ini_BA', 'Lon', 'Lon_GH', 'Lon_WM'): tx('MSID_H_FW_UCls_' + l, ('at least 8 damage', 'at least 15 damage'), ('至少给予8伤害', '至少给予15伤害'))
for l in ('Gan', 'Gan_DR', 'Gan_AV'): tx('MSID_H_FW_UCls_' + l, ('at least 8 damage', 'at least 15 damage'), ('至少给予8点伤害', '至少给予15点伤害'))
for l in ('Gol', 'Gol_ET', 'Gol_CK'): tx('MSID_H_FW_UCls_' + l, ('at least 10 damage', 'at least 15 damage'), ('至少给予10伤害', '至少给予15伤害'))
for l, a, b, c in (('Arts', 7, 12, '攻击力'), ('Safety', 5, 10, '攻击力'), ('Draw', 8, 12, '攻击力'), ('Requiem', 5, 8, '攻击力'), ('YunShou', 5, 8, '攻击力'), ('Hatchet', 5, 10, '攻击'), ('Wheels', 5, 10, '攻击力')):
    tx('MSID_H_FW_P_' + l, ('Atk+%d' % a, 'Atk+%d' % b), ('%s+%d' % (c, a), '%s+%d' % (c, b)))
RED = ('Unit takes half damage when attacked with a magical attack.', 'Reduces damage to 70% when attacked with a magical attack.')
RED_CN = ('受到的伤害减半', '受到的伤害减少至70%')
for l in ('MSID_H_GreatMagicBarrier', 'MSID_H_FWMOD_068', 'MSID_H_FWMOD_069'): tx(l, RED, RED_CN)
for l in ('MSID_H_IgnoranceCrown', 'MSID_H_IgnoranceCrown_CN027'): EN[l] = [('Hit' + T1, 'Hit' + T2)]
CN['MSID_H_WindBlowing'] = [('有%s%%几率' % T0, '有速度%几率')]
ITEM_EN = {'MIID_H_Luna': [("Ignores foe's Res.", "Ignores half of foe's Res.")]}; ITEM_CN = {'MIID_H_Luna': [('无视敌人的魔防', '无视敌人一半的魔防')]}
# the other languages of the game (the labels the mod added do not exist there)
OTHER = {
 'MSID_H_Luna': {'JPja': ('戦闘時、敵の魔防を無視する', '戦闘時、敵の魔防を半分無視する'), 'EUde': ('Ignoriert Res. des Gegners im Kampf.', 'Ignoriert im Kampf die Hälfte der Res.\ndes Gegners.'),
                 'es': ('En combate, ignora la Res del enemigo.', 'En combate, ignora la mitad\nde la Res del enemigo.'), 'fr': ('Ignore la Rés ennemie pour le combat.', 'Ignore la moitié de la Rés ennemie\npour le combat.'),
                 'EUit': ('Ignora la Res del nemico durante lo scontro.', 'Ignora metà della Res del nemico\ndurante lo scontro.'), 'KRko': ('전투 시 적의 마방을 무시한다', '전투 시 적의 마방을 절반 무시한다'),
                 'TWzh': ('戰鬥時，無視敵人的魔防。', '戰鬥時，無視敵人一半的魔防。')},
 'MSID_H_GreatMagicBarrier': {'JPja': ('魔法攻撃された時、\n受けるダメージを半減する', '魔法攻撃された時、\n受けるダメージを70％に抑える'),
                 'EUde': ('Wird die Einheit mit einer magischen\nAttacke angegriffen, halbiert sich der\nSchaden, den sie erleidet.', 'Reduziert bei einer magischen Attacke\nden erlittenen Schaden auf 70 %.'),
                 'es': ('Reduce a la mitad el daño sufrido\npor ataques mágicos.', 'Reduce al 70 % el daño sufrido\npor ataques mágicos.'),
                 'fr': ("L'unité subit la moitié des dégâts infligés\npar les attaques magiques.", "L'unité subit 70 % des dégâts infligés\npar les attaques magiques."),
                 'EUit': ("Se il nemico usa un attacco magico,\nl'unità subisce la metà dei danni.", "Se il nemico usa un attacco magico,\nl'unità subisce il 70% dei danni."),
                 'KRko': ('마법 공격을 받을 때\n받는 대미지가 반감된다', '마법 공격을 받을 때\n받는 대미지가 70%로 줄어든다'), 'TWzh': ('受到魔法攻擊時，\n受到的傷害減半。', '受到魔法攻擊時，\n受到的傷害減少至70％。')},
 'MSID_H_IgnoranceCrown': {'EUde': ('Trf. ' + T1, 'Trf. ' + T2), 'EUit': ('Clp ' + T1, 'Clp ' + T2)}}
PCT_ALL = {'MSID_H_TechniqueCurse': (0,), 'MSID_H_SpeedCurse': (0,), 'MSID_H_MagicCurse': (0,)}   # % after the value tag, every language
PCT_OTHER = {'MSID_H_Acceleration': (0, 1), 'MSID_H_BadLuck': (0, 1)}                            # typed out above in English and Chinese
OWN = ('USen', 'EUen', 'CNzh')
F32 = lambda v: struct.unpack('<f', struct.pack('<f', v))[0]
BITS = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]

def change(s, pairs, lang, l):
    """each (before, now) once; text that already holds 'now' is left alone"""
    ws = '[ \n]' if lang != 'CNzh' else '\n?'
    def rx(t): return re.compile(ws.join(map(re.escape, t.split(' '))) if lang != 'CNzh' else ws.join(map(re.escape, t)))
    for old, new in pairs:
        if rx(new).search(s): continue
        s, n = rx(old).subn(lambda m: new, s); assert n == 1, (lang, l, old, n, s)
        if lang == 'CNzh' and max(len(x) for x in plain(s).split('\n')) > 24 or lang != 'CNzh' and max(len(x) for x in plain(s).split('\n')) > 55: s = wrap(s, lang)
    return s
def plain(s): return re.sub('\x0e\x01\x00.\x00\x00\x00', '+00', s, flags=re.S)
def wrap(s, lang):
    s = s.rstrip('\0')
    if lang != 'CNzh':
        assert '\x0e' not in s or len(plain(s)) < 200
        marks = re.findall('\x0e\x01\x00.\x00\x00\x00', s, flags=re.S); t = '\n'.join(textwrap.wrap(re.sub('\x0e\x01\x00.\x00\x00\x00', '\x01\x02\x03', s, flags=re.S).replace('\n', ' '), 55))
        for m in marks: t = t.replace('\x01\x02\x03', m, 1)
        return t + '\0'
    assert '\x0e' not in s, s
    t = s.replace('\n', ''); out = []   # Chinese: fill lines, never start one with punctuation, never split a number
    while len(t) > 24:
        n = 24
        while t[n] in '，。、）%÷·' or (t[n - 1] in '0123456789.+-（÷' and t[n] in '0123456789.%'): n -= 1
        out.append(t[:n]); t = t[n:]
    return '\n'.join(out + [t]) + '\0'
def fit(v, lang, l):
    mx = 24 if lang == 'CNzh' else 55; q = v.rstrip('\0').split('\n')
    assert len(q) <= 3 and max(map(len, q)) <= mx, (lang, l, [len(x) for x in q], v)

def cell(S, k, j):
    v = S.get(k, j); return F32(struct.unpack('<f', struct.pack('<I', v))[0]) if S.F[j][1] == 'float' and isinstance(v, int) else v
def put(S, k, j, v):
    if S.F[j][1] == 'float': struct.pack_into('<f', S.K.data, S.o(k) + S.F[j][3], v)
    else: S.num(k, j, v)
s16 = lambda v: struct.pack('<h', v).hex()

def skills():
    p = R + 'GameData/Skill.bin'; S = SK(p)
    assert [S.F[j][0] for j in (23, 25, 27, 29, 42, 49, 57, 58, 59, 60, 61, 62, 63, 69, 72, 76, 77, 78, 79, 82, 85, 87, 93, 120)] == \
        ['引数１', '引数２', '引数１', '引数２', '耐久消費', '重複数', '物攻', '魔攻', '物防', '魔防', '命中', '回避', '必殺', '魔防', '必殺', '力', '魔力', '技', '速さ', '魔防', '移動', '力', '魔防', '付与効果スキル']
    for k, d in E.items():
        for j, (old, new) in d.items():
            fl = S.F[j][1] == 'float'; now = cell(S, k, j); o, n = (F32(old), F32(new)) if fl else (old, new)
            assert now in (o, n), (k, S.F[j][0], j, now, old, new)
            if now != n: put(S, k, j, new)
    for k, (old, new) in VAL.items():
        now = [bytes.fromhex(x).hex() for x in S.get(k, 39)]; assert now in ([s16(old)], [s16(new)]), (k, now)
        if now != [s16(new)]: S.val(k, new)
    for j, D in ((3, ARGS), (120, LIST)):
        for k, (old, new) in D.items():
            now = S.get(k, j); assert now in (old, new), (k, j, now)
            if now != new: S.strs(k, j, new)
    for j, D in ((1, NAME), (2, LABEL)):
        for k, (old, new) in D.items():
            now = S.get(k, j); assert now in (old, new), (k, j, now)
            if now != new: S.sptr(k, j, new)
    for l, k in PLUS.items(): assert (S.get(k, 0), S.get(k, 1)) == (l, 'MID_Plus'), k
    assert S.get('SID_[e]FW_Catania[e]', 49) == 5 and S.get('SID_FW_ucls_シモン', 38) == 25
    S.save(p); return S

def items():
    p = R + 'GameData/Item.bin'; I = SK(p); assert [I.F[j][0] for j in ITEM_F] == ['威力', '命中', '耐久']
    for k, (old, new) in ITEM.items():
        now = tuple(I.get(k, j) for j in ITEM_F); assert now in (old, new), (k, now)
        for j, v in zip(ITEM_F, new): I.num(k, j, v)
    I.save(p)

def save(p, M): open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
def text(p, S):
    lang = os.path.basename(os.path.dirname(p)); M, _ = msbtx.load(p); T = M.texts; own = lang in OWN
    if os.path.basename(p).startswith('Item'):
        for l, q in (ITEM_CN if lang == 'CNzh' else ITEM_EN).items(): i = M.labels[l]; T[i] = change(T[i].decode(), q, lang, l).encode(); fit(T[i].decode(), lang, l)
        save(p, M); return
    if own:
        for l, q in (CN if lang == 'CNzh' else EN).items():
            i = M.labels[l]; T[i] = change(T[i].decode(), q, lang, l).encode()
        for l in PLUS:   # name + the tag that shows 引数, as in Full Strength
            i = M.labels[l]; t = b'\x0e\x01\x00\x00\x00\x00\x00\x00'; assert T[M.labels['MSID_FullPower']].endswith(t)
            if not T[i].endswith(t): assert b'\x0e' not in T[i]; T[i] = T[i][:-1] + t
    else:
        for l, d in OTHER.items():
            v = d.get(lang) or d.get(lang[2:])
            if v:
                i = M.labels[l]; s = T[i].decode()
                if v[1] not in s: assert s.count(v[0]) == 1, (lang, l, s); s = s.replace(*v)
                T[i] = s.encode()
    for l, idx in {**PCT_ALL, **({} if own else PCT_OTHER)}.items(): i = M.labels[l]; T[i], n = tag_pct(T[i], idx); assert n == len(idx), (lang, l, n)
    for n in (8, 12):
        l = 'MID_FW_SkillPlus_%d' % n
        if l not in M.labels: M.add(l, ('+%d\0' % n).encode(), 'MID_SkillPlus_7')
    for k, (a, b) in CAPRICE.items():
        i = M.labels[S.get(k, 0)]; s = T[i].decode()
        if not re.search(r'\+%d(?!\d)' % b, s): s, n = re.subn(r'\+%d(?!\d)' % a, '+%d' % b, s); assert n == 1, (lang, k, s)
        T[i] = s.encode()
    if own:   # as displayed: 3 lines, 55 / 24 characters
        for k in {*E, *ARGS, *VAL, *LABEL, *LIST}:
            l = S.get(k, 2)
            if l: fit(shown(T[M.labels[l]], S.get(k, 3) or []), lang, l)
        for l in (CN if lang == 'CNzh' else EN): fit(shown(T[M.labels[l]], ['Lck ÷ 2', '+25', '+30']), lang, l)
        if lang == 'CNzh':   # no English left in Chinese text through a value tag
            for k, (_, new) in ARGS.items():
                l = S.get(k, 2)
                if l: assert not re.search('[A-Za-z]', re.sub('HP', '', shown(T[M.labels[l]], new))), (k, shown(T[M.labels[l]], new))
    save(p, M)

def main():
    fs = ['GameData/Skill.bin', 'GameData/Item.bin'] + sorted(os.path.relpath(x, R) for n in ('Skill', 'Item') for x in glob.glob(R + 'Msg/*/%s.msbt.zst' % n)); os.makedirs(BK, exist_ok=True)
    for f in fs:
        b = BK + f.replace('/', '_')
        if not os.path.exists(b): shutil.copy(R + f, b)
    S = skills(); items()
    for f in fs[2:]: text(R + f, S)
    # only the listed rows and fields may differ from the backup
    X, Y = SK(BK + 'GameData_Skill.bin'), SK(R + 'GameData/Skill.bin'); assert list(X.rows) == list(Y.rows); ch = 0
    want = {k: set(d) for k, d in E.items()}
    for j, D in ((39, VAL), (3, ARGS), (120, LIST), (1, NAME), (2, LABEL)):
        for k in D: want.setdefault(k, set()).add(j)
    for k in X.rows:
        d = {j for j in range(len(X.F)) if X.get(k, j) != Y.get(k, j)}; ch += bool(d); assert d <= want.get(k, set()), (k, [X.F[j][0] for j in d - want.get(k, set())])
    X, Y = SK(BK + 'GameData_Item.bin'), SK(R + 'GameData/Item.bin'); assert list(X.rows) == list(Y.rows)
    ci = {k for k in X.rows if any(X.get(k, j) != Y.get(k, j) for j in range(len(X.F)))}
    assert ci <= set(ITEM) and all(X.get(k, j) == Y.get(k, j) for k in ci for j in range(len(X.F)) if j not in ITEM_F)
    print('skill rows', len(want), 'changed', ch, '| spells', len(ci), '| English labels', len(EN) + len(PLUS), '| text files', len(fs) - 2)

if __name__ == '__main__': main()
