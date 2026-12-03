"""One class ability per designated class (designated = the class each unit has in the user's save, taken from
p1rec/Person.before_gearreset.bin 兵種). The ability is a class-type skill (種類 11) forced on the designated units
only, and requires a hidden marker skill carried by that class (and its dismounted form), so it only works there."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from sk import SK
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
ST = {'HP': 75, 'Str': 76, 'Mag': 77, 'Dex': 78, 'Spd': 79, 'Lck': 80, 'Def': 81, 'Res': 82, 'Cha': 83,
      'Hit': 61, 'Avo': 62, 'Crit': 63}
CN = {'HP': 'HP', 'Str': '力量', 'Mag': '魔力', 'Dex': '技巧', 'Spd': '速度', 'Lck': '幸运', 'Def': '防御', 'Res': '魔防',
      'Cha': '魅力', 'Hit': '命中', 'Avo': '回避', 'Crit': '必杀'}
# class: (key, EN name, CN name, class EN, class CN, effects, icon skill)
A = {
 'JID_バトルマスター': ('BattleMaster', "Warrior's Momentum", '战士之势', 'Battlemaster', '战斗大师', {'Str': 2, 'Crit': 10}),
 'JID_フォートレス': ('Fortress', 'Bulwark', '壁垒', 'Castle Knight', '城塞骑士', {'HP': 5, 'Def': 3}),
 'JID_ドルイド': ('Druid', 'Dark Insight', '幽暗洞察', 'Druid', '德鲁伊', {'Mag': 3, 'Hit': 10}),
 'JID_ホーリーランサー': ('Sentinel', 'Sacred Vigil', '神圣守望', 'Sentinel', '圣枪兵', {'Def': 2, 'Res': 3}),
 'JID_ボウナイト': ('BowKnight', 'Mounted Archery', '骑射', 'Bow Knight', '弓骑士', {'Spd': 2, 'Hit': 10}),
 'JID_ドラゴンマスター': ('BauLord', "Dragon's Descent", '龙之俯冲', 'Bau Lord', '龙骑统领', {'Str': 3, 'Def': 2}),
 'JID_シャドーシーカー': ('ShadowSeeker', 'Unseen Step', '无影步', 'Shadow Seeker', '暗影追寻者', {'Avo': 15, 'Crit': 10}),
 'JID_聖天翼兵': ('Celestial', 'Skyward Grace', '凌空之姿', 'Celestial Trooper', '圣天翼兵', {'Spd': 2, 'Res': 2, 'Avo': 10}),
 'JID_グレートナイト': ('GreatKnight', 'Iron Charge', '钢铁冲锋', 'Great Knight', '重装骑士', {'Str': 2, 'Def': 3}),
 'JID_踊り子': ('Dancer', 'Encore Step', '返场舞步', 'Dancer', '舞者', {'Cha': 3, 'Avo': 15}),
 'JID_オリハルディア': ('Orichaldia', 'Orichalcum Drive', '神铜疾驱', 'Orichaldia', '神铜骑士', {'Str': 2, 'Spd': 2}),
 'JID_カラドリオス': ('Caladrius', 'Healing Wings', '治愈之翼', 'Caladrius', '卡拉德里奥斯', {'Mag': 2, 'Res': 2, 'Avo': 10}),
 'JID_ソードマスター': ('Swordmaster', 'Edge Mastery', '剑锋极意', 'Swordmaster', '剑圣', {'Spd': 2, 'Crit': 15}),
 'JID_トリックスター': ('Trickster', 'Quick Fingers', '妙手空空', 'Trickster', '诡术师', {'Lck': 5, 'Hit': 10, 'Avo': 10}),
 'JID_ワイズマン': ('Wiseman', "Sage's Grace", '贤者之恩', 'Wiseman', '贤者', {'Mag': 2, 'Res': 3}),
 'JID_ザ・トライデント': ('Trident', "Trident's Aegis", '三叉之盾', 'The Trident', '三叉戟', {'Def': 3, 'Res': 3}),
 'JID_バトルモンク': ('WarMonk', 'Iron Body', '金刚之躯', 'War Monk', '战斗僧', {'Str': 2, 'Res': 2, 'Avo': 10}),
 'JID_ジ・アプサラス': ('Apsara', 'Celestial Rhythm', '天界韵律', 'The Apsara', '飞天', {'Spd': 2, 'Cha': 3, 'Avo': 15}),
 'JID_ジ・アヴァタール': ('Avatar', 'Divine Channel', '神力流转', 'The Avatar', '化身', {'Mag': 3, 'Res': 3}),
 'JID_ジ・エターナル': ('Eternal', 'Undying Might', '不灭之力', 'The Eternal', '永恒者', {'HP': 10, 'Str': 3}),
 'JID_マスターアーチ': ('BowAdept', 'Deadeye', '神射', 'Bow Adept', '弓术大师', {'Dex': 3, 'Hit': 15, 'Crit': 5}),
 'JID_ウァテス': ('Ovate', 'Curse Weaver', '织咒者', 'Ovate', '占卜祭司', {'Mag': 2, 'Hit': 10}),
 'JID_鍛冶師': ('Blacksmith', 'Forge-Hardened', '炉火淬炼', 'Blacksmith', '铁匠', {'Str': 2, 'Def': 3}),
 'JID_セーレ': ('Seere', 'Blessed Flight', '祝福之翔', 'Seere', '赛蕾', {'Res': 3, 'Avo': 10}),
 'JID_戦象兵': ('Elephant', 'Trampling March', '践踏行军', 'Elephant Rider', '战象兵', {'HP': 10, 'Def': 3}),
 'JID_ヴァルキュリウム': ('Valkyrium', 'Rune Blade', '符文之刃', 'Valkyrium', '瓦尔基里', {'Mag': 2, 'Spd': 2}),
 'JID_バイヴ・カハ': ('Badhbh', "Raven's Hex", '鸦之咒', 'Badhbh Cath', '战鸦', {'Mag': 2, 'Avo': 10}),
 'JID_ハイエピタフ': ('HighSavant', 'Arcane Saddle', '秘法骑术', 'High Savant', '高阶学者', {'Mag': 2, 'Dex': 2}),
 'JID_覚者': ('Awakened', 'Enlightened Flow', '觉悟之流', 'Awakened', '觉者', {'Mag': 2, 'Spd': 2, 'Res': 2}),
 'JID_ザ・ブレイド': ('Blade', "Blade God's Edge", '剑神之锋', 'The Blade', '剑神', {'Str': 3, 'Crit': 15}),
 'JID_戦車兵': ('Chariot', 'Wheel Fury', '战轮之怒', 'Charioteer', '战车兵', {'Str': 2, 'Def': 2, 'Hit': 10}),
 'JID_シドー': ('Shido', 'Ever Ready', '常备不懈', 'Shido', '士道', {'Spd': 2, 'Crit': 10}),
}
B = SK('/home/claude/p1rec/Person.before_gearreset.bin')
des = {k: B.get(k, 7) for k in B.rows if k and k.count('_') == 1 and B.get(k, 20)}
assert set(des.values()) <= set(A), set(des.values()) - set(A)

S = SK(G + 'GameData/Skill.bin'); J = SK(G + 'GameData/Job.bin'); P = SK(G + 'GameData/Person.bin')
JF = [f[0] for f in J.F]; jh = JF.index('所持スキル'); jd = JF.index('下馬先')
TEMPLATE = 'SID_軽身回避＋２０'; MARK = 'SID_戦象兵専用'
log = []
for jid, (key, en, cn, cen, ccn, eff) in A.items():
    mk = {'JID_戦象兵': 'SID_戦象兵専用', 'JID_戦車兵': 'SID_戦車兵専用'}.get(jid)
    if not mk:
        mk = 'SID_[e]FW_job_' + jid[4:]
        if mk not in S.rows: S.clone(MARK, mk)
        for j in [jid] + ([J.get(jid, jd)] if J.get(jid, jd) else []):
            cur = list(J.get(j, jh) or [])
            if mk not in cur: J.strs(j, jh, cur + [mk])
    sid = 'SID_FW_cls_' + jid[4:]
    if sid not in S.rows: S.clone(TEMPLATE, sid)
    S.sptr(sid, 0, 'MSID_FW_Cls_' + key); S.sptr(sid, 2, 'MSID_H_FW_Cls_' + key)
    S.K.ptr.pop(S.o(sid) + S.F[1][3], None); S.strs(sid, 3, [])
    S.num(sid, 8, 11); S.num(sid, 37, 3071)
    for j in list(range(57, 66)) + list(range(75, 86)): S.num(sid, j, 0)
    for st, v in eff.items(): S.num(sid, ST[st], v)
    S.nested(sid, 30, [[mk]])
    for pid, dj in des.items():
        if dj == jid:
            cur = list(P.get(pid, 13) or [])
            if sid not in cur: P.strs(pid, 13, cur + [sid]); log.append((pid, sid))
# icons: set afterwards per class (existing game icon names), see CHANGES
S.save(G + 'GameData/Skill.bin'); J.save(G + 'GameData/Job.bin'); P.save(G + 'GameData/Person.bin')

C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = G + f'Msg/{lang}/Skill.msbt.zst'; M, _ = msbtx.load(p)
    for jid, (key, en, cn, cen, ccn, eff) in A.items():
        if lang == 'USen':
            name = en; help_ = 'Grants ' + ', '.join('%s +%d' % (s, v) for s, v in eff.items()) + '.\nOnly works as a %s.' % cen
        else:
            name = cn; help_ = '、'.join('%s+%d' % (CN[s], v) for s, v in eff.items()) + '。\n仅在职业为%s时生效。' % ccn
        for lab, txt, like in (('MSID_FW_Cls_' + key, name, 'MSID_FWMOD_NimbleAvoid'), ('MSID_H_FW_Cls_' + key, help_, 'MSID_H_FWMOD_NimbleAvoid')):
            b = (txt + '\x00').encode()
            if lab in M.labels: M.texts[M.labels[lab]] = b
            else: M.add(lab, b, like)
    open(p, 'wb').write(C.compress(M.encode()))
print(len(log), 'units;', len(A), 'abilities')
