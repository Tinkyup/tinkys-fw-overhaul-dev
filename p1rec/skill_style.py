"""Class-ability help texts (MSID_H_FW_Cls_* / MSID_H_FW_UCls_*) rewritten in the game's own skill-help wording.
English and Chinese. Each old phrase maps to the game's phrase for the same effect (taken from the game's
Skill.msbt); the class restriction becomes a bracket prefix like the game's [Infantry] / 【步兵】; a trigger chance
becomes the game's 'Trigger % = X.' / '根据X%几率发动。' sentence. Numbers and effects are unchanged."""
import sys, re, zstandard, collections
sys.path.insert(0, '/home/claude')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
APPLY = 'apply' in sys.argv
# (pattern, long form, short form) - English
EN = [
 (r"After combat, (\w+)\+(\d+) for the map \(max \+(\d+)\)\.", r"After combat, grants \1+\2 until the end of the map. (Max +\3)", None),
 (r"After combat, (\w+)\+(\d+) until next phase\.", r"After combat, grants \1+\2 until unit's next phase.", None),
 (r"Allies within (\d+) spaces get (\w+)\+(\d+)\.", r"Grants \2+\3 to allies within \1 spaces.", None),
 (r"Foes within (\d+) spaces get (\w+)-(\d+)\.", r"Inflicts \2-\3 on foes within \1 spaces.", None),
 (r"Attacking first, foe cannot counter\.", "If unit attacks first, unit cannot be countered.", None),
 (r"Attacking first, follows up before the counter\.", "If unit attacks first, unit's follow-up occurs before foe's counter during combat.", "If unit attacks first, unit's follow-up occurs before foe's counter.", "Unit's follow-up occurs before foe's counter."),
 (r"Attacks always hit\.", "Guaranteed to hit.", None),
 (r"Attacks are effective vs\. (\w+)\.", r"Attacks are effective vs. \1.", None),
 (r"Attacks deal at least (\d+) damage\.", r"Deals at least \1 damage.", None),
 (r"Attacks first on enemy phase\.", "In enemy's phase, unit attacks first during combat.", "In enemy's phase, unit attacks first.", "In enemy's phase, unit attacks first."),
 (r"Black and white magic uses x(\d+)\.", r"Multiplies black and white magic uses by \1.", None),
 (r"White magic uses x(\d+)\.", r"Multiplies white magic uses by \1.", None),
 (r"(Bld|Mov)\+(\d+)\.", r"Grants \1+\2.", None),
 (r"Bow Rng\+(\d+)\.", r"When equipped with a bow, grants Rng+\1.", None),
 (r"Can counter at any range\.", "Unit can counter at any range during combat.", "Unit can counter at any range."),
 (r"Can equip \+(\d+) combat arts\.", r"Unit can equip +\1 combat arts.", None),
 (r"Criticals deal \+(\d+) damage\.", r"If unit makes a critical, deals +\1 damage.", None),
 (r"Damage x([\d.]+) when attacking with (an? \w+)\.", r"When equipped with \2, multiplies damage dealt by \1.", None),
 (r"Damage x([\d.]+) when attacking\.", r"Multiplies damage dealt by \1.", None),
 (r"Defeating a foe grants (\w+)\+(\d+) for the next combat\.", r"After defeating a foe, grants \1+\2 through unit's next combat.", None),
 (r"Defeating a foe grants (\w+)\+(\d+) for the map \(max \+(\d+)\)\.", r"After defeating a foe, grants \1+\2 until the end of the map. (Max +\3)", None),
 (r"Equipment Wt reduced to (\d+)%\.", r"Reduces Wt of unit's equipment to \1%.", None),
 (r"Foe cannot make a critical\.", "Unit cannot suffer a critical attack.", None),
 (r"Foe cannot make a follow-up\.", "Unit cannot suffer a follow-up during combat.", "Unit cannot suffer a follow-up."),
 (r"Foe's attacks always miss\.", "Unit avoids foe's attack.", None),
 (r"Gambit uses \+(\d+)\.", lambda m: "Grants +%s use%s to gambits." % (m.group(1), '' if m.group(1) == '1' else 's'), None),
 (r"Grants ((?:\w+ \+\d+(?:, )?)+)\.", lambda m: "Grants " + m.group(1).replace(' +', '+') + ".", None),
 (r"Guaranteed follow-up with magic\.", "When equipped with magic, unit makes a follow-up regardless of AS during combat.", "When equipped with magic, will make a follow-up regardless of AS."),
 (r"Halves foe's Hit\.", "Halves foe's Hit during combat.", "Halves foe's Hit."),
 (r"Healing magic Rng\+(\d+)\.", r"Grants Rng+\1 to healing magic.", None),
 (r"Healing magic restores \+(\d+) HP\.", r"When healing an ally with magic, restores +\1 HP.", None),
 (r"Healing magic uses are not spent\.", "When healing an ally with magic, reduces magic cost to 0.", None),
 (r"Hits inflict (\w+)\.", r"If unit's attack hits, inflicts \1 on foe.", None),
 (r"Magic hits inflict (\w+)\.", r"If unit's magical attack hits, inflicts \1 on foe.", None),
 (r"Ignores foe's terrain bonuses\.", "If foe is on favorable terrain, ignores those terrain effects.", None),
 (r"(Magic|Physical) damage taken reduced to (\d+)%\.", lambda m: "Reduces damage from %s attacks to %s%%." % ('magical' if m.group(1) == 'Magic' else 'physical', m.group(2)), None),
 (r"Recovers a third of damage dealt\.", "Unit recovers HP equal to a third of the damage they deal.", None),
 (r"Restores (\d+) HP after combat\.", r"After combat, restores \1 HP to unit.", None),
 (r"Restores (\d+) HP after defeating a foe\.", r"After defeating a foe, restores \1 HP to unit.", None),
 (r"Restores (\d+) HP on avoiding an attack\.", r"When unit avoids an attack, restores \1 HP to unit.", None),
 (r"Restores (\d+) HP when unit's attack hits\.", r"If unit's attack hits, restores \1 HP to unit.", None),
 (r"Restores a little HP at start of phase\.", "At start of unit's phase, restores a little HP to unit.", "At start of unit's phase, restores a little HP."),
 (r"Survives a lethal hit with 1 HP\.", "If damage would reduce unit's HP to 0, leaves unit with 1 HP.", "If damage would reduce HP to 0, leaves unit with 1 HP."),
 (r"Terrain movement cost -(\d+)\.", r"Applies -\1 to movement cost for terrain (cannot be reduced below 1).", r"Applies -\1 to movement cost for terrain."),
 (r"Weapon durability is not used\.", "Reduces weapon durability cost to 0.", None),
 (r"When attacking, gains (\d+) extra Blaze Gauge\.", r"When attacking, fills the Blaze Gauge by +\1.", None),
 (r"\[Infantry\] Can move (\d+) spaces after combat\.", r"[Infantry] After combat, unit can move up to \1 spaces.", None),
]
CN = [
 (r"战斗后(\w+?)\+(\d+)，直到地图结束（最多\+(\d+)）。", r"战斗后，\1+\2（上限为+\3）。（持续到战斗地图结束）", None),
 (r"战斗后(\w+?)\+(\d+)，直到下次自军阶段。", r"战斗后，\1+\2。（持续到自己的下一个行动阶段）", None),
 (r"周围(\d+)格内的同伴(\w+?)\+(\d+)。", r"周围\1格内的我方\2+\3。", None),
 (r"周围(\d+)格内的敌人(\w+?)-(\d+)。", r"周围\1格内的敌人\2-\3。", None),
 (r"先攻时不会受到反击。", "若战斗时为先攻，不会受到反击。", None),
 (r"先攻时可在敌人反击前追击。", "若战斗时为先攻，可在敌人反击前进行追击。", "若为先攻，可在敌人反击前进行追击。"),
 (r"攻击必定命中。", "必定命中。", None),
 (r"攻击变为对(\w+?)有效。", r"攻击变为“对\1有效”。", None),
 (r"攻击至少造成(\d+)点伤害。", r"至少给予\1伤害。", None),
 (r"敌方阶段中变为先攻。", "在敌方行动阶段中战斗时，自己变为先攻。", "在敌方行动阶段中，自己变为先攻。"),
 (r"黑魔法与白魔法的使用次数变为(\d+)倍。", r"黑魔法与白魔法的使用次数变为\1倍。", None),
 (r"白魔法的使用次数变为(\d+)倍。", r"白魔法的使用次数变为\1倍。", None),
 (r"(体格|移动力)\+(\d+)。", r"\1+\2。", None),
 (r"弓的射程\+(\d+)。", r"装备弓时，射程+\1。", None),
 (r"可无视射程进行反击。", "可无视射程进行反击。", None),
 (r"可装备的战技数量\+(\d+)。", r"可装备的战技数量+\1。", None),
 (r"必杀时伤害\+(\d+)。", r"使出必杀的一击时，给予的伤害+\1。", None),
 (r"以(弓|斧)攻击时伤害变为([\d.]+)倍。", r"装备\1时，给予的伤害变为\2倍。", None),
 (r"攻击时伤害变为([\d.]+)倍。", r"给予的伤害变为\1倍。", None),
 (r"打倒敌人后，下次战斗(\w+?)\+(\d+)。", r"打倒敌人后，\1+\2。（战斗1次后复原）", None),
 (r"打倒敌人时(\w+?)\+(\d+)，直到地图结束（最多\+(\d+)）。", r"打倒敌人时，\1+\2（上限为+\3）。（持续到战斗地图结束）", None),
 (r"装备的重量变为(\d+)%。", r"自己装备的武器与装备重量减少至\1%。", None),
 (r"敌人无法发动必杀。", "不会受到必杀的一击。", None),
 (r"敌人无法追击。", "不会受到追击。", None),
 (r"敌人的攻击必定落空。", "回避敌人的攻击。", None),
 (r"计略的使用次数\+(\d+)。", r"计策的使用次数+\1。", None),
 (r"以魔法战斗时必定追击。", "装备魔法战斗时，可无视攻速进行追击。", "装备魔法时，可无视攻速进行追击。"),
 (r"敌人的命中减半。", "战斗时，敌人的命中减半。", "敌人的命中减半。"),
 (r"回复魔法的射程\+(\d+)。", r"回复魔法的射程+\1。", None),
 (r"回复魔法的回复量\+(\d+)。", r"使用魔法回复我方时，回复量+\1。", None),
 (r"回复魔法的使用次数不会减少。", "使用魔法回复我方时，魔法的使用次数不会减少。", None),
 (r"攻击命中时使敌人陷入(\w+?)。", r"命中时，使敌人陷入\1状态。", None),
 (r"魔法攻击命中时使敌人陷入(\w+?)。", r"魔法攻击命中时，使敌人陷入\1状态。", r"魔法命中时，使敌人陷入\1状态。"),
 (r"无视敌人的地形效果。", "若敌人处于有利地形，无视该地形的影响。", None),
 (r"受到的(物理|魔法)伤害变为(\d+)%。", r"受到的\1攻击伤害减少至\2%。", None),
 (r"回复造成的伤害三分之一的HP。", "以所造成伤害的1/3回复自身HP。", None),
 (r"战斗后回复(\d+)HP。", r"战斗后，自己的HP回复\1。", None),
 (r"打倒敌人时回复(\d+)HP。", r"打倒敌人时，自己的HP回复\1。", None),
 (r"回避攻击时回复(\d+)HP。", r"自己回避攻击时，自己的HP回复\1。", None),
 (r"攻击命中时回复(\d+)HP。", r"命中时，自己的HP回复\1。", None),
 (r"自军行动阶段开始时回复少量HP。", "自己的行动阶段开始时，小幅回复自己的HP。", "每次行动阶段开始时小幅回复HP。"),
 (r"受到致命伤害时以1HP存活。", "受到会将HP归0的伤害时，残留1HP。", "受到会将HP归0的伤害时残留1HP。", "HP将归0时，残留1HP。"),
 (r"地形的移动消耗-(\d+)。", r"移动时，地形的移动消耗-\1。（不会小于1）", r"移动时，地形的移动消耗-\1。"),
 (r"武器的耐久不会减少。", "武器的耐久不会减少。", None),
 (r"攻击时圣焰条额外\+(\d+)。", r"攻击时，圣焰条额外+\1。", None),
 (r"【步兵】战斗后可再移动(\d+)格。", r"【步兵】战斗后，最多可再移动\1格。", None),
 (r"((?:(?:HP|\w+?)\+\d+、?)+)。", lambda m: m.group(1).replace('、', '，').replace('防御+', '防守+') + "。", None),
]
J, _ = msbtx.load('/home/claude/msg_in/usen/USen/Job.msbt.zst'); JC, _ = msbtx.load('/home/claude/msg_in/usen/CNzh/Job.msbt.zst')
E2C = {}
for l, i in J.labels.items():
    if not l.startswith('MJID_H_') and l in JC.labels: E2C.setdefault(J.texts[i].split(b'\0')[0].decode(), JC.texts[JC.labels[l]].split(b'\0')[0].decode())
def conv(sent, rules, short):
    for rule in rules:
        pat, lg, sh = rule[:3]
        if short == 2 and len(rule) > 3: sh = rule[3]
        m = re.fullmatch(pat, sent)
        if m:
            rep = sh if (short and sh is not None) else lg
            return rep(m) if callable(rep) else m.expand(rep)
    return None
def wrap(text, lim, cn, keep=False):
    if cn:
        out = ['']                      # first try: break only between sentences, as the game does
        for sent in re.findall(r'[^。]*。(?:（[^）]*）)?|[^。]+$', text):
            if out[-1] and len(out[-1]) + len(sent) > lim: out.append(sent)
            else: out[-1] += sent
        if len(out) <= 3 and all(len(o) <= lim for o in out): return out
        out = []; s = text
        while len(s) > lim:
            cut = [i + 1 for i, c in enumerate(s[:lim]) if c in '，。）】' and i + 1 < len(s) and s[i + 1] not in '，。）%']
            k = max(cut) if cut else lim
            out.append(s[:k]); s = s[k:]
        out.append(s); return out
    words = re.sub(r'Trigger % = (\w+)( ÷ 2)?\.', lambda m: m.group(0).replace(' ', '\x01'), text).split(' ') if keep else text.split(' '); out = ['']
    for w in words:
        if out[-1] and len(out[-1]) + 1 + len(w) > lim: out.append(w)
        else: out[-1] = (out[-1] + ' ' + w).strip()
    return [o.replace('\x01', ' ') for o in out]
def build_en(t):
    t = t.replace('\n', ' '); m = re.search(r" ?Only works as (?:an? )?(.+?)\.$", t); cls = m.group(1); t = t[:m.start()]
    t = t.replace('vs. ', 'vs.~')
    parts = [x.strip().replace('vs.~', 'vs. ') for x in re.split(r'(?<=[.])\s+', t) if x.strip()]
    for short in (0, 1, 2):
        out = []
        for p in parts:
            tr = re.search(r" \((\w+)( ÷ 2)? %\)\.$", p); core = p if not tr else p[:tr.start()] + '.'
            c = conv(core, EN, short); assert c is not None, ('EN no rule', p)
            out.append(c + (' Trigger %% = %s%s.' % (tr.group(1), tr.group(2) or '') if tr else ''))
        for keep in (True, False):
            lines = wrap('[%s] ' % cls + ' '.join(out), 55, False, keep)
            if len(lines) <= 3: return '\n'.join(lines), cls
    return None, cls
def build_cn(t, cls_en):
    t = t.replace('\n', ''); m = re.search(r"仅在职业为(.+?)时生效。$", t); t = t[:m.start()]
    cls = E2C.get(cls_en, m.group(1))
    parts = [x for x in re.split(r'(?<=。)', t) if x.strip()]
    for short in (0, 1, 2):
        out = []
        for p in parts:
            p = p.strip()
            if p == '。': continue
            tr = re.search(r"（([^（）÷]+?)(÷2)?%）。$", p); core = p if not tr else p[:tr.start()] + '。'
            c = conv(core, CN, short); assert c is not None, ('CN no rule', p)
            if tr:
                trig = '根据%s%%几率发动。' % (('（%s÷2）' % tr.group(1)) if tr.group(2) else tr.group(1))
                mm = re.match(r'(.+?，)(.+)', c)
                c = (mm.group(1) + trig + mm.group(2)) if (mm and not c.startswith('受到') and len(mm.group(1)) <= 14) else trig + c
            out.append(c)
        lines = wrap('【%s】' % cls + ''.join(out), 24, True)
        if len(lines) <= 3: return '\n'.join(lines), cls
    return None, cls
M, _ = msbtx.load(G + 'USen/Skill.msbt.zst'); MC, _ = msbtx.load(G + 'CNzh/Skill.msbt.zst')
labs = [l for l in M.labels if re.match(r'MSID_H_FW_U?Cls_', l)]
res = {}; bad = []
for l in labs:
    e = M.texts[M.labels[l]][:-1].decode(); c = MC.texts[MC.labels[l]][:-1].decode()
    if 'Only works as' not in e: continue      # already converted
    ne, cls = build_en(e); nc, ccls = build_cn(c, cls)
    res[l] = (ne, nc)
    if ne is None or nc is None: bad.append((l, ne is None, nc is None))
print('entries', len(res), 'do not fit in 3 lines:', len(bad))
for l, a, b in bad: print('  ', l, 'EN' if a else '', 'CN' if b else '')
missing = sorted({re.search(r'Only works as (?:an? )?(.+?)\.', M.texts[M.labels[l]].decode().replace('\n', ' ')).group(1) for l in res} - set(E2C))
print('class names not in the game Job text:', missing)
if 'show' in sys.argv:
    for l in list(res)[:400]:
        print(l[10:]); print('   ', (res[l][0] or 'NONE').replace('\n', ' / ')); print('   ', (res[l][1] or 'NONE').replace('\n', ' / '))
if APPLY:
    assert not bad
    C = zstandard.ZstdCompressor(level=19)
    for l, (ne, nc) in res.items():
        M.texts[M.labels[l]] = (ne + '\x00').encode(); MC.texts[MC.labels[l]] = (nc + '\x00').encode()
    open(G + 'USen/Skill.msbt.zst', 'wb').write(C.compress(M.encode())); open(G + 'CNzh/Skill.msbt.zst', 'wb').write(C.compress(MC.encode()))
    print('written', len(res))
