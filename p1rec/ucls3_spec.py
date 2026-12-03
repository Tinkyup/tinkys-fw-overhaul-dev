# Two-part unique class abilities. Each ability = part A (visible class-type row) + part B (engine row), two different
# mechanics; no two units share a pair; no stat-bonus-only abilities; no EXP.
SE = {'Str': '力量', 'Mag': '魔力', 'Dex': '技巧', 'Spd': '速度', 'Lck': '幸运', 'Def': '防守', 'Res': '魔防', 'Cha': '魅力',
      'Atk': '攻击力', 'Shld': '防御力', 'Hit': '命中', 'Avo': '回避', 'Crit': '必杀', 'Ddg': '必避'}
def tr(stat, half=False): return ('(%s%s %%)' % (stat, ' ÷ 2' if half else ''), '（%s%s%%）' % (SE[stat], '÷2' if half else ''))
def P(key, base, mods, en, cn, icon): return dict(key=key, base=base, mods=mods, en=en, cn=cn, icon=icon)
TY = {'騎兵': ('cavalry', '骑兵'), '重装': ('armored', '重装'), '竜': ('dragons', '龙'), '飛行': ('flying', '飞行'), '獣': ('beasts', '兽'), '冥魔': ('undead', '冥魔')}
def eff(t): return P('eff_' + t, t + '有効', {}, 'Attacks are effective vs. %s.' % TY[t][0], '攻击变为对%s有效。' % TY[t][1], 'IconSkill_SID_秘伝の技')
def rng_bow(): return P('rng_bow', '狙い撃ち', dict(val=1, req=[['SID_弓']]), 'Bow Rng+1.', '弓的射程+1。', 'IconSkill_Bow')
def rng_heal(): return P('rng_heal', '遠隔治癒', dict(val=1), 'Healing magic Rng+1.', '回复魔法的射程+1。', 'IconSkill_SID_無事の祈り＋')
def muse(): return P('muse', '全魔術探求', dict(val=2), 'Black and white magic uses x2.', '黑魔法与白魔法的使用次数变为2倍。', 'IconSkill_Black')
def wmuse(): return P('wmuse', '白魔術の探求', dict(val=2), 'White magic uses x2.', '白魔法的使用次数变为2倍。', 'IconSkill_White')
def arts(n): return P('arts', '戦技装備＋２', dict(val=n), 'Can equip +%d combat arts.' % n, '可装备的战技数量+%d。' % n, 'IconSkill_SID_大技')
def heal_ac(n, stat=None):
    t = tr(stat) if stat else ('', '')
    return P('heal_ac', '女神の恩寵', dict(val=n, **({'trig': (stat, False)} if stat else {})), ('Restores %d HP after combat %s' % (n, t[0])).strip() + '.', '战斗后回复%dHP%s。' % (n, t[1]), 'IconSkill_SID_女神の恩寵')
def heal_dodge(n): return P('heal_dodge', '連貫円滑＋', dict(val=n), 'Restores %d HP on avoiding an attack.' % n, '回避攻击时回复%dHP。' % n, 'IconSkill_SID_集中')
def heal_hit(n): return P('heal_hit', '血肉の渇き', dict(val=n), "Restores %d HP when unit's attack hits." % n, '攻击命中时回复%dHP。' % n, 'IconSkill_SID_暴走')
def heal_kill(n): return P('heal_kill', '屍喰い', dict(val=n), 'Restores %d HP after defeating a foe.' % n, '打倒敌人时回复%dHP。' % n, 'IconSkill_SID_破戒の法')
def heal_plus(n): return P('heal_plus', '治癒の心得', dict(val=n), 'Healing magic restores +%d HP.' % n, '回复魔法的回复量+%d。' % n, 'IconSkill_SID_治癒の心得')
def regen(): return P('regen', '[e]生命力', dict(val=10), 'Restores a little HP at start of phase.', '自军行动阶段开始时回复少量HP。', 'IconSkill_SID_応急手当')
def bld(n): return P('bld', '体格', dict(val=n), 'Bld+%d.' % n, '体格+%d。' % n, 'IconSkill_SID_ピュトーンの流儀')
def absorb(frac, stat, half=False, magic=False):
    t = tr(stat, half); f = {'1/3': ('a third', '三分之一', 'SID_吸収[1/3]'), '1/2': ('half', '一半', 'SID_吸収')}[frac]
    return P('absorb', 'ヒールアーマー', dict(req=[['SID_魔法[全]']] if magic else [[]], trig=(stat, half), eff=[f[2]]),
             'Recovers %s of %sdamage dealt %s.' % (f[0], 'magic ' if magic else '', t[0]), '回复造成的%s伤害%s的HP%s。' % ('魔法' if magic else '', f[1], t[1]), 'IconSkill_SID_鉄血＋')
def survive(stat): t = tr(stat); return P('survive', '死にそびれ', dict(trig=(stat, False)), 'Survives a lethal hit with 1 HP %s.' % t[0], '受到致命伤害时以1HP存活%s。' % t[1], 'IconSkill_SID_悪運＋')
WP = {None: ('', '', None), 'axe': (' with an axe', '以斧', 'SID_斧'), 'bow': (' with a bow', '以弓', 'SID_弓'), 'spear': (' with a spear', '以枪', 'SID_槍'), 'sword': (' with a sword', '以剑', 'SID_剣'), 'gauntlets': (' with gauntlets', '以拳套', 'SID_格闘'), 'magic': (' with magic', '以魔法', 'SID_魔法[全]')}
def dmg(pct, stat, half=False, w=None):
    t = tr(stat, half); m = dict(val=pct, trig=(stat, half))
    if w: m['req'] = [[WP[w][2]]]
    x = ('%g' % (pct / 100))
    return P('dmg', '全力＋', m, 'Damage x%s when attacking%s %s.' % (x, WP[w][0], t[0]), '%s攻击时伤害变为%s倍%s。' % (WP[w][1], x, t[1]), 'IconSkill_SID_血の騒ぎ')
def taken(kind, pct):
    b = {'phys': ('大盾', 'Physical', '物理'), 'magic': ('聖盾', 'Magic', '魔法')}[kind]
    return P('taken_' + kind, b[0], dict(val=pct, trig='none'), '%s damage taken reduced to %d%%.' % (b[1], pct), '受到的%s伤害变为%d%%。' % (b[2], pct), 'IconSkill_SID_猛盾')
def mindmg(n): return P('mindmg', '斧スキル', dict(val=n), 'Attacks deal at least %d damage.' % n, '攻击至少造成%d点伤害。' % n, 'IconSkill_SID_抑えつけ＋')
def terrain(n, k): return P('terrain', {'inf': '歩行移動術＋', 'cav': '疾駆＋'}[k], dict(val=n), 'Terrain movement cost %d.' % n, '地形的移动消耗%d。' % n, 'IconSkill_SID_黄金騎走')
def weight(p): return P('weight', '怪力', dict(val=p), 'Equipment Wt reduced to %d%%.' % p, '装备的重量变为%d%%。' % p, 'IconSkill_SID_突撃体勢')
def canto(n): return P('canto', '歩行再移動', dict(canto=n), '[Infantry] Can move %d spaces after combat.' % n, '【步兵】战斗后可再移动%d格。' % n, 'IconSkill_SID_歩行再移動')
def gambit(n): return P('gambit', '計略の達人', dict(val=n, inv=[]), 'Gambit uses +%d.' % n, '计略的使用次数+%d。' % n, 'IconSkill_SID_前線計略術')
def critdmg(n): return P('critdmg', '技の冴え', dict(val=n), 'Criticals deal +%d damage.' % n, '必杀时伤害+%d。' % n, 'IconSkill_SID_直撃')
def follow(stat, half=False, w=None):
    t = tr(stat, half); m = dict(trig=(stat, half))
    if w: m['req'] = [[WP[w][2]]]
    return P('follow', '鎧葬流', m, 'Guaranteed follow-up%s %s.' % (WP[w][0], t[0]), '%s战斗时必定追击%s。' % (WP[w][1], t[1]), 'IconSkill_SID_鎧葬流')
def desperation(stat): t = tr(stat); return P('desperation', '先の先', dict(trig=(stat, False)), 'Attacking first, follows up before the counter %s.' % t[0], '先攻时可在敌人反击前追击%s。' % t[1], 'IconSkill_SID_獣の衝動')
def vantage(stat): t = tr(stat); return P('vantage', '後の先', dict(trig=(stat, False)), 'Attacks first on enemy phase %s.' % t[0], '敌方阶段中变为先攻%s。' % t[1], 'IconSkill_SID_臨戦態勢')
def nocounter(stat): t = tr(stat); return P('nocounter', '闇討ち', dict(trig=(stat, False)), 'Attacking first, foe cannot counter %s.' % t[0], '先攻时不会受到反击%s。' % t[1], 'IconSkill_SID_狩人の待ち伏せ')
def nofollow(stat): t = tr(stat); return P('nofollow', '追撃封じ', dict(trig=(stat, False)), 'Foe cannot make a follow-up %s.' % t[0], '敌人无法追击%s。' % t[1], 'IconSkill_SID_熟練の反撃術')
def nocrit(): return P('nocrit', '相手必殺無効', {}, 'Foe cannot make a critical.', '敌人无法发动必杀。', 'IconSkill_SID_鋼玉の守護')
def surehit(stat, half=False): t = tr(stat, half); return P('surehit', '必中攻撃[非表示]', dict(trig=(stat, half)), 'Attacks always hit %s.' % t[0], '攻击必定命中%s。' % t[1], 'IconSkill_SID_安全策')
def suredodge(stat, half=False): t = tr(stat, half); return P('suredodge', '絶対回避[非表示]', dict(trig=(stat, half)), "Foe's attacks always miss %s." % t[0], '敌人的攻击必定落空%s。' % t[1], 'IconSkill_Miracle')
def noterrain(): return P('noterrain', '地形無効攻撃', {}, "Ignores foe's terrain bonuses.", '无视敌人的地形效果。', 'IconSkill_SID_猪突猛進')
def anyrange(stat): t = tr(stat); return P('anyrange', '反撃射撃', dict(req=[[]], czero=23, trig=(stat, False)), 'Can counter at any range %s.' % t[0], '可无视射程进行反击%s。' % t[1], 'IconSkill_SID_戦神の眼')
def nodur(stat): t = tr(stat); return P('nodur', '業師', dict(req=[[]], trig=(stat, False)), 'Weapon durability is not used %s.' % t[0], '武器的耐久不会减少%s。' % t[1], 'IconSkill_SID_業師')
def nomp(stat): t = tr(stat); return P('nomp', '淑光', dict(trig=(stat, False)), 'Healing magic uses are not spent %s.' % t[0], '回复魔法的使用次数不会减少%s。' % t[1], 'IconSkill_White')
STS = {'Slow': ('SID_鈍化', '钝化', 'OnMap_IconBadStatus_Debuff'), 'Silence': ('SID_魔封', '魔封', 'OnMap_IconBadStatus_NotMagic'), 'Confusion': ('SID_混乱効果', '混乱', 'OnMap_IconBadStatus_Confusion')}
def status(name, stat, half=False, magic=False):
    t = tr(stat, half); s = STS[name]; m = dict(trig=(stat, half), eff=[s[0]])
    if magic: m['req'] = [['SID_魔法[全]'], ['SID_魔法攻撃効果']]
    return P('status_' + name, '[e]FW_Anna', m, '%s inflict %s %s.' % ('Magic hits' if magic else 'Hits', name, t[0]), '%s命中时使敌人陷入%s%s。' % ('魔法攻击' if magic else '攻击', s[1], t[1]), s[2])
def killstack(stat, n, cap): return P('killstack', '加速＋', dict(helper={stat: n}, stack=cap // n), 'Defeating a foe grants %s+%d for the map (max +%d).' % (stat, n, cap), '打倒敌人时%s+%d，直到地图结束（最多+%d）。' % (SE[stat], n, cap), 'IconSkill_SID_加速')
def acstack(stat, n, cap): return P('acstack', '順応', dict(helper={stat: n}, stack=cap // n), 'After combat, %s+%d for the map (max +%d).' % (stat, n, cap), '战斗后%s+%d，直到地图结束（最多+%d）。' % (SE[stat], n, cap), 'IconSkill_SID_加速＋')
def acbuff(stat, n): return P('acbuff', '集中', dict(helper={stat: n}), 'After combat, %s+%d until next phase.' % (stat, n), '战斗后%s+%d，直到下次自军阶段。' % (SE[stat], n), 'IconSkill_SID_引き締め')
def killbuff(stat, n): return P('killbuff', '影晦まし', dict(helper={stat: n}), 'Defeating a foe grants %s+%d for the next combat.' % (stat, n), '打倒敌人后，下次战斗%s+%d。' % (SE[stat], n), 'IconSkill_SID_影晦まし')
def allyaura(stat, n): return P('allyaura', '攻撃陣形＋', dict(aura={stat: n}, outer=2), 'Allies within 2 spaces get %s+%d.' % (stat, n), '周围2格内的同伴%s+%d。' % (SE[stat], n), 'IconSkill_SID_攻撃陣形＋')
def foeaura(stat, n): return P('foeaura', '技の呪縛', dict(aura={stat: n}, outer=2), 'Foes within 2 spaces get %s%d.' % (stat, n), '周围2格内的敌人%s%d。' % (SE[stat], n), 'IconSkill_SID_陽動＋')
def mov(n): return P('mov', '軽身回避＋２０', dict(st={'Mov': n}), 'Mov+%d.' % n, '移动力+%d。' % n, 'IconSkill_SID_駆け抜け')
def halfhit(stat): t = tr(stat); return P('halfhit', '覇気', dict(trig=(stat, False)), "Halves foe's Hit %s." % t[0], '敌人的命中减半%s。' % t[1], 'IconSkill_SID_冒険王の英運＋')
def hp(n): return P('hp', '軽身回避＋２０', dict(st={'HP': n}), 'Max HP+%d.' % n, '最大HP+%d。' % n, 'IconSkill_SID_銀の精神')
def blaze(stat): t = tr(stat); return P('blaze', '天門', dict(trig=(stat, False)), 'When attacking, gains 1 extra Blaze Gauge %s.' % t[0], '攻击时圣焰条额外+1%s。' % t[1], 'IconSkill_FlowQigong')
H = True
# Final pairs approved one by one by the user (2026-11-26). name -> (EN name, CN name, part A, part B)
U3N = {
 'Bertrand': ("Headsman's Finish", '断头终结', critdmg(15), eff('重装')),
 'Maxim': ("Duelist's Read", '决斗者的洞察', killbuff('Avo', 30), nocounter('Spd')),
 'Mikaela': ('Red Harvest', '赤色收割', absorb('1/3', 'Str'), mindmg(8)),
 'Simon': ("Gambler's Edge", '赌徒的锋芒', dmg(200, 'Lck', H), nodur('Lck')),
 'Mu': ("Beast Tamer's Grit", '驯兽之毅', eff('獣'), anyrange('Spd')),
 'Nezha': ('Blazing Pursuit', '烈火追猎', noterrain(), terrain(-2, 'inf')),
 'Halvin': ("Tumbler's Exit", '翻腾脱身', canto(3), killbuff('Crit', 20)),
 'Noctula': ("Crowd's Roar", '满场喝彩', status('Confusion', 'Spd', H), suredodge('Spd', H)),
 'Majide': ("Berserker's Feast", '狂战士之宴', bld(6), heal_hit(6)),
 'Castor': ("Veteran's Banner", '老将之旗', allyaura('Atk', 3), survive('Def')),
 'Goliath': ('Colossus Smash', '巨像粉碎', mindmg(10), nocrit()),
 'Buccar': ('Shield Captain', '盾卫队长', acbuff('Shld', 5), allyaura('Ddg', 15)),
 'Dadao': ('Immovable Blade', '不动之刃', allyaura('Shld', 3), surehit('Str', H)),
 'Jasmine': ('Palma Bulwark', '帕尔玛坚壁', heal_ac(15, 'Def'), eff('騎兵')),
 'Centurio': ('Legion Shield', '军团之盾', taken('magic', 70), gambit(1)),
 'Tialla': ('Field Tactician', '临阵军师', foeaura('Res', -4), gambit(1)),
 'Dante': ('Endless Script', '无尽剧本', halfhit('Cha'), killstack('Cha', 2, 10)),
 'Fabio': ("Anatomist's Cut", '解剖之刃', mindmg(8), critdmg(10)),
 'Hong Hua': ('Crimson Requiem', '朱红葬曲', status('Slow', 'Mag', H, True), survive('Lck')),
 'Ultand': ("Shepherd's Mercy", '牧者之慈', rng_heal(), regen()),
 'Esmeralda': ("Sea-Tyrant's Might", '海王之力', heal_kill(12), eff('飛行')),
 'Ninae': ('Spirit Breath', '灵之吐息', eff('冥魔'), heal_plus(10)),
 'Sha Lan': ("Elder Sister's Ward", '长姐的庇护', nomp('Res'), nofollow('Def')),
 'Peter': ('Piercing Shot', '穿甲射击', eff('重装'), nodur('Dex')),
 'Lilian': ('Unseen Arrow', '无影之矢', nocounter('Dex'), status('Slow', 'Dex', H)),
 'Kiroc': ("Raider's Advance", '掠夺者的进击', noterrain(), taken('phys', 80)),
 'Gaitz': ('Cliffside Fang', '崖上之牙', eff('竜'), killbuff('Atk', 5)),
 'Zarcone': ("Vulture's Dive", '秃鹫俯冲', dmg(150, 'Str', H, 'axe'), eff('飛行')),
 'Nathan': ("Red Bau's Dive", '赤龙俯冲', eff('騎兵'), nofollow('Def')),
 'Diego': ('Shadow Feint', '暗影佯攻', status('Confusion', 'Dex', H), desperation('Spd')),
 'Peppe': ("King's Road", '王者之路', terrain(-2, 'inf'), suredodge('Lck', H)),
 'Nuzzuo': ('Desert Ghost', '沙漠幽影', status('Silence', 'Spd', H), terrain(-2, 'inf')),
 'Loretta': ('Sky Drill', '天空操练', arts(2), regen()),
 'Catania': ('Gathering Gale', '聚风', acstack('Spd', 1, 5), mov(1)),
 'Alexandra': ("Bucephalus's Charge", '布塞弗勒斯的冲锋', nocounter('Spd'), heal_ac(10)),
 'Tobias': ('Arts Master', '战技大师', arts(2), nodur('Str')),
 'Lysander': ('Unstoppable', '势不可挡', surehit('Spd', H), nocrit()),
 'Klapka': ('Field Marshal', '陆军元帅', gambit(2), allyaura('Hit', 10)),
 'Ursula': ('Quartermaster', '军需官', nodur('Lck'), weight(50)),
 'Leda': ("Crowd's Darling", '万众宠儿', killstack('Cha', 2, 10), status('Confusion', 'Cha', H)),
 'Maria (Mahna)': ('Diva', '歌姬', arts(2), suredodge('Cha', H)),
 'Ludia': ('Golden Flurry', '黄金连击', dmg(130, 'Spd'), terrain(-2, 'cav')),
 'Io': ("Fool's Luck", '愚者之运', suredodge('Lck', H), surehit('Lck', H)),
 'Creek': ('Sure-Footed Steed', '稳健神驹', terrain(-2, 'cav'), nocrit()),
 'Cai': ('Flame Warden', '圣焰守望', eff('冥魔'), taken('magic', 70)),
 'Nydine': ('Twin Tomes', '双典', surehit('Mag'), wmuse()),
 'Dietrich': ('Lone Wolf', '孤狼', anyrange('Dex'), suredodge('Spd', H)),
 'Guzran': ('On a Roll', '势如破竹', critdmg(15), killbuff('Atk', 6)),
 'Talimun': ('Trick up the Sleeve', '袖中妙计', status('Silence', 'Lck', H), nodur('Lck')),
 'Anna': ('Profit Margin', '利润空间', killstack('Lck', 2, 10), halfhit('Lck')),
 'Olympia': ('Upstage', '抢尽风头', status('Confusion', 'Cha', H, True), survive('Cha')),
 'Sofia': ('Careful Nurse', '细心看护', nomp('Res'), nocrit()),
 'Eshmel': ('Radiance', '光辉', vantage('Cha'), allyaura('Res', 3)),
 'Aurora': ('Star Shield', '星之盾', taken('phys', 80), regen()),
 'Troy': ('Forest Hermit', '林中隐士', terrain(-2, 'inf'), heal_plus(8)),
 'Yang Jie': ('Drunken Fist', '醉拳', nomp('Lck'), suredodge('Lck', H)),
 'Long': ('Iron Palm', '铁掌', mindmg(8), nofollow('Spd')),
 'Fortuna': ('Time Slip', '时之隙', vantage('Spd'), desperation('Spd')),
 'Kalla': ("Huntress's Arrowhead", '猎神箭镞', rng_bow(), acstack('Dex', 1, 5)),
 'Jurah': ('Glacier', '冰川', foeaura('Spd', -3), nofollow('Res')),
 'Smyrnos': ('Archmage', '大魔导', vantage('Mag'), follow('Mag', H, 'magic')),
 'Credna': ('Forge Hammer', '锻造之锤', eff('重装'), weight(50)),
 'Tahonia': ('Coiled Strike', '盘蛇一击', anyrange('Str'), critdmg(12)),
 'Inyoni': ('Heavy Draw', '强弓满引', dmg(150, 'Str', H, 'bow'), mindmg(8)),
 'Aswan': ("Queen's Command", '女王号令', gambit(1), nocounter('Dex')),
 'Cleobulus': ('Stern Lecture', '严厉训诫', status('Silence', 'Mag', H, True), nocrit()),
 'Myson': ("Sage's Riddle", '贤者之谜', status('Confusion', 'Mag', H, True), halfhit('Mag')),
 'Orchel': ('Divinium Plating', '神铁装甲', taken('phys', 80), taken('magic', 80)),
 'Seteth': ("Bishop's Blessing", '主教的祝福', heal_plus(12), rng_heal()),
 'Theodora': ("Elephant's Weight", '巨象之重', vantage('Def'), bld(5)),
 'Bonaventure': ('Supply Line', '补给线', muse(), regen()),
 'Fianna': ("Raven's Shadow", '鸦之影', halfhit('Mag'), heal_dodge(8)),
 'Sirocco': ('Whirlwind', '旋风', follow('Mag', H, 'magic'), noterrain()),
 'Anatolia': ('Meridian Flame', '经脉圣焰', blaze('Mag'), allyaura('Avo', 10)),
 'Mars': ("War God's Tempo", '战神节奏', anyrange('Dex'), taken('phys', 80)),
 'Benditz': ('Rolling Fortress', '移动堡垒', nocrit(), anyrange('Dex')),
 'Gladius': ("Gladiator's Finish", '角斗士的终结', critdmg(12), heal_kill(10)),
}
U3 = {k: (v[2], v[3]) for k, v in U3N.items()}
import collections
assert len(U3) == 77
pairs = collections.Counter(frozenset((a['key'], b['key'])) for a, b in U3.values())
dups = [p for p, n in pairs.items() if n > 1]
if __name__ == '__main__':
    print('duplicate pairs:', dups)
    c = collections.Counter(k['key'] for ab in U3.values() for k in ab); print(sorted(c.items(), key=lambda x: -x[1]))
