"""Gilchris (PID_ギルキルス, The Cavalier) and Lechner (PID_レヒネル, The Calamity) as recruits, part 1: Skill.bin, Job.bin
class markers, skill text. Also: Eishet / Yanjin get the two Burst-immunity markers as forced skills (always on)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
S = SK(G + 'Skill.bin'); SN = [f[0].split('\n')[0] for f in S.F]
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid, name=None, help_=None, keep_args=False):
    if sid not in S.rows: S.clone(src, sid)
    if name: S.sptr(sid, 0, name)
    else: clr(sid, 0)
    if help_: S.sptr(sid, 2, help_)
    else: clr(sid, 2)
    clr(sid, 1)
    if not keep_args: S.strs(sid, 3, [])
DEF, SPD = 1006, 1004
assert S.get('SID_守備の大防御', 25) == DEF and S.get('SID_[e]FW_ucls_ロン', 25) == SPD
# ================= Gilchris
SELF = 'SID_ギルキルス本人'; new('SID_アレキサンドラ本人', SELF)
# Royal Guard (personal): if an ally is adjacent, halves damage taken. Trigger % = Def.  (Silver Maiden's ally-count chain)
k = 'SID_FW_近衛'; new('SID_白銀の乙女', k, 'MSID_FW_RoyalGuard', 'MSID_H_FW_RoyalGuard')
S.num(k, 46, 1); S.num(k, 47, 1); S.strs(k, 120, ['SID_[e]FW_近衛[味方カウント]']); S.num(k, 12, 1)
k = 'SID_[e]FW_近衛[味方カウント]'; new('SID_[e]白銀の乙女[味方カウント]', k); S.num(k, 46, 1); S.num(k, 47, 1); S.strs(k, 120, ['SID_[e]FW_近衛[m]'])
k = 'SID_[e]FW_近衛[m]'; new('SID_[e]白銀の乙女[効果]', k); S.nested(k, 30, [[SELF]]); S.num(k, 61, 0); S.num(k, 62, 0); S.num(k, 49, 1)
k = 'SID_[e]FW_近衛[効果]'; new('SID_守備の大防御', k, 'MSID_FW_RoyalGuard', 'MSID_H_FW_RoyalGuard')
S.num(k, 8, 0); S.num(k, 15, 0); S.num(k, 140, 4); S.nested(k, 30, [['SID_[e]FW_近衛[m]']]); S.nested(k, 31, [['SID_個人スキル無効']])
# King's Order (command art): an adjacent ally acts again, once per map
k = 'SID_FW_王命'; new('SID_踊る', k, 'MSID_FW_KingsOrder', 'MSID_H_FW_KingsOrder')
S.num(k, 41, 1); S.strs(k, 119, ['SID_戦技[補]']); S.sptr(k, 144, 'MartialArts_StatusUP_00'); clr(k, 147); S.sptr(k, 148, '補助')
# Price in Flesh / +: if foe attacks first, follow-up regardless of AS. Trigger % = Def / 2, Def
for sid, plus in (('SID_FW_血の代償', False), ('SID_FW_血の代償＋', True)):
    new('SID_多重反撃術', sid, 'MSID_FW_PriceFleshP' if plus else 'MSID_FW_PriceFlesh', 'MSID_H_FW_PriceFleshP' if plus else 'MSID_H_FW_PriceFlesh')
    S.num(sid, 27, 1016 if plus else 1017); S.num(sid, 28, 5); S.num(sid, 29, DEF)
    S.nested(sid, 31, [] if plus else [['SID_FW_血の代償＋']])
# class ability [The Cavalier] Tyrant's Command: foes within 2 spaces Hit-15; after defeating a foe acts again (Def %)
JCAV = 'SID_[e]FW_job_ザ・キャバリアー'; new('SID_[e]FW_job_バトルモンク', JCAV)
k = 'SID_FW_ucls_ギルキルス[h]'; new('SID_FW_ucls_ジュラ[h]', k, 'MSID_FW_UCls_Gil', 'MSID_H_FW_UCls_Gil'); S.num(k, 79, 0); S.num(k, 61, -15)
k = 'SID_FW_ucls_ギルキルス'; new('SID_FW_ucls_ジュラ', k, 'MSID_FW_UCls_Gil', 'MSID_H_FW_UCls_Gil'); S.nested(k, 30, [[JCAV]]); S.strs(k, 120, ['SID_FW_ucls_ギルキルス[h]'])
# (was gambit +1, cloned from Tiara's; a mounted unit cannot use gambits) -> after defeating a foe, acts again,
# Trigger % = Def: Revitalize row like Lechner's, with Def in place of Spd/2. An existing row is overwritten in place.
def overwrite(src, dst):
    rs = S.t['rs']; a, b = S.o(src), S.o(dst)
    for sl in [x for x in S.K.ptr if b + 0x20 <= x < b + rs]: S.K.ptr.pop(sl)
    S.K.data[b + 0x20:b + rs] = S.K.data[a + 0x20:a + rs]
    for sl, v in list(S.K.ptr.items()):
        if a + 0x20 <= sl < a + rs:
            if b + sl - a not in S.K.slot_order: S.K.slot_order.append(b + sl - a)
            S.K.ptr[b + sl - a] = v
k = 'SID_[e]FW_ucls_ギルキルス'
if k not in S.rows: S.clone('SID_[e]超活性の効能[効果]', k)
else: overwrite('SID_[e]超活性の効能[効果]', k)
new('SID_[e]超活性の効能[効果]', k, 'MSID_FW_UCls_Gil', 'MSID_H_FW_UCls_Gil')
S.num(k, 23, 1016); S.num(k, 24, 5); S.num(k, 25, DEF); S.nested(k, 30, [[JCAV, 'SID_撃破済み']]); S.num(k, 140, 32772)
# ================= Lechner
# Off the Leash (personal): after defeating a foe, Mov+1 until the end of the map (max +3)
k = 'SID_FW_放犬[h]'; new('SID_[e]FW_ucls_ダンテ[h]', k, 'MSID_FW_OffLeash', 'MSID_H_FW_OffLeash'); S.num(k, 83, 0); S.num(k, 85, 1); S.num(k, 49, 3)
k = 'SID_FW_放犬'; new('SID_[e]FW_ucls_ダンテ', k, 'MSID_FW_OffLeash', 'MSID_H_FW_OffLeash')
S.num(k, 8, 10); S.num(k, 12, 1); S.num(k, 140, 15); S.nested(k, 30, [['SID_撃破済み']]); S.nested(k, 31, [['SID_個人スキル無効']]); S.strs(k, 120, ['SID_FW_放犬[h]'])
# Play with Prey / +: hit inflicts Mov-1 / -2; after combat unit can move 2 / 3 spaces
for sid, plus in (('SID_FW_弄び', False), ('SID_FW_弄び＋', True)):
    nm, hp = ('MSID_FW_PlayPreyP', 'MSID_H_FW_PlayPreyP') if plus else ('MSID_FW_PlayPrey', 'MSID_H_FW_PlayPrey')
    mv = 'SID_[e]FW_弄び[移動]' + ('＋' if plus else ''); ct = 'SID_[e]FW_弄び[再移動]' + ('＋' if plus else '')
    new('SID_[e]囲いの矢[効果]', mv, nm, 'MSID_H_R_Mov'); S.strs(mv, 3, ['-2' if plus else '-1']); S.num(mv, 85, -2 if plus else -1)
    new('SID_FW_ucls_ハルヴィン', ct); S.num(ct, 8, 0); S.num(ct, 140, 4)
    S.nested(ct, 30, [['SID_歩兵']]); S.nested(ct, 31, [['SID_再移動付与状態']] + ([] if plus else [['SID_FW_弄び＋']]))
    S.strs(ct, 120, ['SID_FW_ucls_ハルヴィン[h]' if plus else 'SID_[e]歩行再移動[効果]'])
    new('SID_FW_ucls_ヌッツォ', sid, nm, hp)
    S.num(sid, 8, 1); S.num(sid, 12, 1); S.num(sid, 15, 170); S.num(sid, 140, 15); S.nested(sid, 30, []); S.nested(sid, 31, [] if plus else [['SID_FW_弄び＋']])
    for j in (27, 28, 29): S.num(sid, j, 0)
    S.strs(sid, 120, [mv]); S.strs(sid, 119, [ct])
assert S.get('SID_[e]歩行再移動[効果]', 39) == ['0200'] and S.get('SID_FW_ucls_ハルヴィン[h]', 39) == ['0300']
# class ability [The Calamity] Mad Dog's Run: moves through foes' spaces; after defeating a foe acts again (Spd / 2 %)
JCAL = 'SID_[e]FW_job_ザ・カラミティ'; new('SID_[e]FW_job_バトルモンク', JCAL)
k = 'SID_FW_ucls_レヒネル'; new('SID_すり抜け', k, 'MSID_FW_UCls_Lec', 'MSID_H_FW_UCls_Lec')
S.num(k, 8, 11); S.num(k, 15, 0); S.num(k, 140, 32780); S.nested(k, 30, [[JCAL]])
k = 'SID_[e]FW_ucls_レヒネル'; new('SID_[e]超活性の効能[効果]', k, 'MSID_FW_UCls_Lec', 'MSID_H_FW_UCls_Lec')
S.num(k, 23, 1017); S.num(k, 24, 5); S.num(k, 25, SPD); S.nested(k, 30, [[JCAL, 'SID_撃破済み']]); S.num(k, 140, 32772)
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
for k in ('SID_FW_近衛', 'SID_[e]FW_近衛[味方カウント]', 'SID_[e]FW_近衛[m]', 'SID_[e]FW_近衛[効果]', 'SID_FW_王命', 'SID_FW_血の代償', 'SID_FW_血の代償＋', 'SID_FW_ucls_ギルキルス', 'SID_FW_ucls_ギルキルス[h]', 'SID_[e]FW_ucls_ギルキルス',
          'SID_FW_放犬', 'SID_FW_放犬[h]', 'SID_FW_弄び', 'SID_[e]FW_弄び[移動]', 'SID_[e]FW_弄び[再移動]', 'SID_FW_弄び＋', 'SID_[e]FW_弄び[移動]＋', 'SID_[e]FW_弄び[再移動]＋', 'SID_FW_ucls_レヒネル', 'SID_[e]FW_ucls_レヒネル'):
    print(k, [(SN[j], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, 1065353216) and j not in (22, 26, 45, 37, 40)])
# ---- Job.bin markers
J = SK(G + 'Job.bin')
for j, m in (('JID_ザ・キャバリアー', JCAV), ('JID_ザ・キャバリアー下馬', JCAV), ('JID_ザ・カラミティ', JCAL)):
    own = J.get(j, 14)
    if m not in own: J.strs(j, 14, own + [m])
J.save(G + 'Job.bin'); J = SK(G + 'Job.bin'); print([J.get(j, 14) for j in ('JID_ザ・キャバリアー', 'JID_ザ・キャバリアー下馬', 'JID_ザ・カラミティ')])
# ---- Eishet / Yanjin: Burst immunity as forced markers (the gods carry SID_汚染無効 this way)
P = SK(G + 'Person.bin')
for p in ('PID_イシエト', 'PID_ガンシン'):
    cur = P.get(p, 13); add = [x for x in ('SID_汚染無効', 'SID_バースト無効') if x not in cur]
    if add: P.strs(p, 13, cur + add)
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin'); print(P.get('PID_イシエト', 13), P.get('PID_ガンシン', 13))
# ---- text
TX = {
 'MSID_FW_RoyalGuard': ('Royal Guard', '近卫护驾'),
 'MSID_H_FW_RoyalGuard': ('If an ally is adjacent, unit takes half damage\nwhen attacked. Trigger % = Def.', '与我方相邻并受到攻击时，\n根据防守%几率发动。\n受到的伤害减半。'),
 'MSID_FW_KingsOrder': ("King's Order", '王命'),
 'MSID_H_FW_KingsOrder': ('Allows an adjacent ally to act again.\n(Once per map.)', '使相邻的我方再次行动。\n（1张战斗地图中仅能使用1次）'),
 'MSID_FW_PriceFlesh': ('Price in Flesh', '血肉之偿'), 'MSID_FW_PriceFleshP': ('Price in Flesh+', '血肉之偿＋'),
 'MSID_H_FW_PriceFlesh': ('If foe attacks first, unit makes a\nfollow-up regardless of AS during\ncombat. Trigger % = Def ÷ 2.', '若战斗时为后攻，\n根据（防守÷2）%几率发动。\n可无视攻速进行追击。'),
 'MSID_H_FW_PriceFleshP': ('If foe attacks first, unit makes a\nfollow-up regardless of AS during\ncombat. Trigger % = Def.', '若战斗时为后攻，\n根据防守%几率发动。\n可无视攻速进行追击。'),
 'MSID_FW_UCls_Gil': ("Tyrant's Command", '暴君号令'),
 'MSID_H_FW_UCls_Gil': ('[The Cavalier] Inflicts Hit-15 on foes within 2 spaces.\nAfter defeating a foe, allows unit to act again.\nTrigger % = Def.', '【烈骏神将】周围2格内的敌人命中-15。\n打倒敌人后，根据防守%几率发动。\n可再次行动。'),
 'MSID_FW_OffLeash': ('Off the Leash', '脱缰狂犬'),
 'MSID_H_FW_OffLeash': ('After defeating a foe, grants Mov+1 until\nthe end of the map. (Max +3)', '打倒敌人时，移动力+1（上限为+3）。\n（持续到战斗地图结束）'),
 'MSID_FW_PlayPrey': ('Play with Prey', '戏弄猎物'), 'MSID_FW_PlayPreyP': ('Play with Prey+', '戏弄猎物＋'),
 'MSID_H_FW_PlayPrey': ("If unit's attack hits, inflicts Mov-1 on foe.\n[Infantry] After combat, unit can move up\nto 2 spaces.", '攻击命中时，敌人移动力-1。\n【步兵】战斗后，\n可移动2格。'),
 'MSID_H_FW_PlayPreyP': ("If unit's attack hits, inflicts Mov-2 on foe.\n[Infantry] After combat, unit can move up\nto 3 spaces.", '攻击命中时，敌人移动力-2。\n【步兵】战斗后，\n可移动3格。'),
 'MSID_FW_UCls_Lec': ("Mad Dog's Run", '狂犬奔袭'),
 'MSID_H_FW_UCls_Lec': ("[The Calamity] Unit can move through foe's space.\nAfter defeating a foe, allows unit to act again.\nTrigger % = Spd ÷ 2.", '【绝祸神将】可穿越敌人所在方格进行移动。\n打倒敌人后，根据（速度÷2）%几率发动。\n可再次行动。'),
}
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    p = R + 'Msg/%s/Skill.msbt.zst' % lang; M, _ = msbtx.load(p)
    for l, t in TX.items():
        b = (t[li] + '\x00').encode(); like = 'MSID_H_FW_UCls_Gan' if l.startswith('MSID_H_') else 'MSID_FW_UCls_Gan'
        if l in M.labels: M.texts[M.labels[l]] = b
        else: M.add(l, b, like)
    open(p, 'wb').write(C.compress(M.encode()))
    print(lang, max(len(x) for t in TX.values() for x in t[li].split('\n')))
