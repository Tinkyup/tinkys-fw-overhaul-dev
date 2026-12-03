"""Eishet (PID_イシエト) and Yanjin (PID_ガンシン) as recruits, part 1: Skill.bin, Item.bin, summon unit."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S = SK(G + 'Skill.bin'); SN = [f[0] for f in S.F]
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid, name=None, help_=None):
    if sid not in S.rows: S.clone(src, sid)
    if name: S.sptr(sid, 0, name)
    else: clr(sid, 0)
    if help_: S.sptr(sid, 2, help_)
    else: clr(sid, 2)
    clr(sid, 1); S.strs(sid, 3, [])
STR, MAG, SPD, LCK = 1001, 1002, 1004, 1005
assert S.get('SID_FW_ucls_タホウニア', 29) == STR and S.get('SID_FW_逆掌', 29) == MAG and S.get('SID_[e]FW_ucls_ロン', 25) == SPD
# ---- Eishet
# Devoted Tide (personal): on hit, recovers half the damage dealt. Trigger % = Lck
k = 'SID_FW_献潮'; new('SID_[e]秘伝・血牙[効果]', k, 'MSID_FW_DevTide', 'MSID_H_FW_DevTide')
S.num(k, 8, 10); S.num(k, 12, 1); S.num(k, 140, 15); S.num(k, 27, 1016); S.num(k, 28, 5); S.num(k, 29, LCK)
S.nested(k, 31, [['SID_個人スキル無効']]); S.sptr(k, 154, 'IconSkill_SID_救世の光')
# Undertow / +: hit inflicts Slow. Trigger % = Str / always
for sid, plus in (('SID_FW_引潮', False), ('SID_FW_引潮＋', True)):
    new('SID_FW_逆掌＋' if plus else 'SID_FW_逆掌', sid, 'MSID_FW_UndertowP' if plus else 'MSID_FW_Undertow', 'MSID_H_FW_UndertowP' if plus else 'MSID_H_FW_Undertow')
    S.nested(sid, 30, []); S.strs(sid, 120, ['SID_鈍化']); S.sptr(sid, 154, 'IconSkill_SID_速さの呪縛')
    if not plus: S.num(sid, 29, STR); S.nested(sid, 31, [['SID_FW_引潮＋']])
    else: S.nested(sid, 31, [])
# class ability [The Eternal] Unending Vigil: after combat restores a little HP + cannot suffer a follow-up (Trigger % = Lck)
JE = 'SID_[e]FW_job_ジ・エターナル'; JD = 'SID_[e]FW_job_ドルイド'; assert JE in S.rows and JD in S.rows
k = 'SID_FW_ucls_イシエト'; new('SID_冥光', k, 'MSID_FW_UCls_Ish', 'MSID_H_FW_UCls_Ish')
S.num(k, 8, 11); S.num(k, 12, 0); S.num(k, 140, 32780); S.nested(k, 30, [[JE]]); S.sptr(k, 154, 'IconSkill_SID_救世の光')
k = 'SID_[e]FW_ucls_イシエト'; new('SID_[e]FW_ucls_ロン', k, 'MSID_FW_UCls_Ish', 'MSID_H_FW_UCls_Ish')
S.num(k, 25, LCK); S.nested(k, 30, [[JE]])
# ---- Yanjin
# Furnace Heart (personal): if unit attacks first, Atk+4 / Hit+15
k = 'SID_FW_炉心'; new('SID_暴風', k, 'MSID_FW_Furnace', 'MSID_H_FW_Furnace')
S.num(k, 57, 4); S.num(k, 58, 4); S.num(k, 61, 15); S.num(k, 62, 0); S.nested(k, 31, [['SID_個人スキル無効']]); S.sptr(k, 154, 'IconSkill_SID_速さの呪縛')
# Ember Mark / +: magical hit inflicts Def/Res Shift. Trigger % = Mag / always
MAGREQ = [['SID_魔法[全]'], ['SID_魔法攻撃効果']]
for sid, plus in (('SID_FW_燼印', False), ('SID_FW_燼印＋', True)):
    new('SID_FW_逆掌＋' if plus else 'SID_FW_逆掌', sid, 'MSID_FW_EmberP' if plus else 'MSID_FW_Ember', 'MSID_H_FW_EmberP' if plus else 'MSID_H_FW_Ember')
    S.nested(sid, 30, MAGREQ); S.strs(sid, 120, ['SID_防転'])
    if not plus: S.num(sid, 29, MAG); S.nested(sid, 31, [['SID_FW_燼印＋']])
    else: S.nested(sid, 31, [])
# class ability [Druid] Silent Liturgy: deals at least 8 damage + magical hit inflicts Silence (Trigger % = Mag / 2)
k = 'SID_FW_ucls_ガンシン'; new('SID_FW_ucls_ロン', k, 'MSID_FW_UCls_Gan', 'MSID_H_FW_UCls_Gan'); S.nested(k, 30, [[JD]])
k = 'SID_[e]FW_ucls_ガンシン'; new('SID_FW_ucls_コウカ', k, 'MSID_FW_UCls_Gan', 'MSID_H_FW_UCls_Gan')
S.num(k, 8, 0); S.num(k, 140, 32772); S.strs(k, 120, ['SID_魔封']); assert S.get(k, 30) == [[JD, 'SID_魔法[全]'], [JD, 'SID_魔法攻撃効果']] and S.get(k, 27) == 1017
# ---- hidden pair ability: adjacent (range 1) markers
for who in ('Eishet', 'Yanjin'):
    mk, mke = f'SID_[e]FW_mk_{who}', f'SID_[e]FW_mk_{who}[e]'
    if mke not in S.rows: S.clone('SID_[e]FW_mk_Cai[e]', mke)
    if mk not in S.rows: S.clone('SID_[e]FW_mk_Cai', mk)
    S.strs(mk, 120, [mke]); S.num(mk, 46, 1); S.num(mk, 47, 1)
k = 'SID_[e]FW_Yanjin_with_Eishet'; new('SID_[e]FW_Cai_with_Peter', k)
S.nested(k, 30, [['SID_[e]FW_mk_Eishet[e]']]); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, 61, 0); S.num(k, 62, 50)
k = 'SID_[e]FW_Eishet_with_Yanjin'; new('SID_[e]FW_Cai_with_Peter', k)
S.nested(k, 30, [['SID_[e]FW_mk_Yanjin[e]']]); S.num(k, 57, 0); S.num(k, 58, 0); S.num(k, 61, 0); S.num(k, 59, 10); S.num(k, 60, 10)
# ---- new dark spells
# Drowned Legion: summons 3 mummies (copy of Sandstorm Battalion's use skill; underworld summon effect)
k = 'SID_[e]FW_溺者の軍勢'; new('SID_[e]砂嵐の大隊', k)
S.sptr(k, 133, 'PID_FW_召喚_マミー'); S.num(k, 134, 3); S.sptr(k, 144, 'Bmap_BrazeArts_Song_Summon')
if 'SID_FW_溺者の軍勢' not in S.rows: S.clone('SID_ルナΛ', 'SID_FW_溺者の軍勢')
S.sptr('SID_FW_溺者の軍勢', 124, 'IID_FW_溺者の軍勢')
# Abyssal Vigor: self buff Str+8 (copy of Magic Shield's effect)
k = 'SID_[e]FW_冥力[効果]'; new('SID_[e]マジックシールド[効果]', k, 'MSID_FW_AbyssVigor', 'MSID_H_R_Str')
S.strs(k, 3, ['+8']); S.num(k, 82, 0); S.num(k, 76, 8); S.sptr(k, 124, 'IID_FW_冥力'); S.sptr(k, 154, 'IconBlazeArts_HellPoint')
if 'SID_FW_冥力' not in S.rows: S.clone('SID_ルナΛ', 'SID_FW_冥力')
S.sptr('SID_FW_冥力', 124, 'IID_FW_冥力')
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
for k in ('SID_FW_献潮', 'SID_FW_引潮', 'SID_FW_引潮＋', 'SID_FW_ucls_イシエト', 'SID_[e]FW_ucls_イシエト', 'SID_FW_炉心', 'SID_FW_燼印', 'SID_FW_ucls_ガンシン', 'SID_[e]FW_ucls_ガンシン', 'SID_[e]FW_mk_Eishet', 'SID_[e]FW_Yanjin_with_Eishet', 'SID_[e]FW_Eishet_with_Yanjin', 'SID_[e]FW_溺者の軍勢', 'SID_[e]FW_冥力[効果]'):
    print(k, [(SN[j], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, 1065353216) and j not in (22, 26, 45)])
# ---------------- Item.bin
I = SK(G + 'Item.bin'); IN = [f[0] for f in I.F]; ix = IN.index
k = 'IID_FW_溺者の軍勢'
if k not in I.rows: I.clone('IID_砂嵐の大隊', k)
I.sptr(k, 0, 'MIID_FW_DrownedLegion'); I.sptr(k, 2, 'MIID_H_FW_DrownedLegion'); I.strs(k, ix('装備スキル'), ['SID_闇魔法', 'SID_補助魔法']); I.sptr(k, ix('使用スキル'), 'SID_[e]FW_溺者の軍勢')
k = 'IID_FW_冥力'
if k not in I.rows: I.clone('IID_マジックシールド', k)
I.sptr(k, 0, 'MIID_FW_AbyssVigor'); I.sptr(k, 2, 'MIID_H_FW_AbyssVigor'); I.strs(k, 3, ['+8']); I.num(k, 4, 5); I.num(k, ix('内射程'), 0); I.num(k, ix('外射程'), 0)
I.num(k, 29, 1); I.num(k, 30, 0); I.strs(k, ix('装備スキル'), ['SID_闇魔法', 'SID_補助魔法', 'SID_持ち替え対象']); I.strs(k, ix('付与スキル'), ['SID_[e]FW_冥力[効果]'])
I.save(G + 'Item.bin'); I = SK(G + 'Item.bin')
for k in ('IID_FW_溺者の軍勢', 'IID_FW_冥力'): print(k, [(IN[j], I.get(k, j)) for j in range(len(IN)) if I.get(k, j) not in (0, None, [], '', 0.0)])
# ---------------- Person.bin: summoned mummy
P = SK(G + 'Person.bin'); PN = [f[0] for f in P.F]
k = 'PID_FW_召喚_マミー'
if k not in P.rows: P.clone('PID_アナトリア召喚_タイタニス小型', k)
P.sptr(k, 0, 'MPID_Mummy'); P.sptr(k, 7, 'JID_マミー'); P.strs(k, 11, ['IID_マミー_物攻_青銅']); P.sptr(k, 140, 'Bmap_Summon_LedDragon_Destory')
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin')
print(k, [(PN[j], P.get(k, j)) for j in range(len(PN)) if P.get(k, j) not in (0, None, [], '') and j not in (8, 9) and not 98 <= j <= 108])
