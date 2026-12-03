"""Solel (PID_ソレル) and Lyrah (PID_ライラー) as NG+ recruits, part 1: Skill.bin (owner 2026-12-02, approved plan).
Each row is a clone of the game skill named below, retargeted. Idempotent (rows are re-set every run).
Solel: Augury / + (Lv 20 / 35; halves foe's Hit, Trigger % = Lck/2 / Lck; from Profit Margin's hidden row),
  Imperial Decree [The Trident] (attacks first in enemy phase, Trigger % = Lck/2, from Radiance; Res+3 to allies within
  2 spaces, from Radiance's aura), hidden Herald of the Games (Hit+10 / Avo+10 to allies within 2 spaces, from
  Additional Intel without its trigger).
Lyrah: Puppet Strings / + (Lv 20 / 35; magical hit inflicts Confusion, Trigger % = Mag/2 / Mag; from Ember Mark),
  Beckoner's Embrace [The Avatar] (after defeating a foe, recovers HP equal to max HP, Trigger % = Mag/2, from Monkly
  Havoc; magical hit inflicts Def/Res Shift, Trigger % = Mag/2, from Ember Mark), hidden Raksha's Veil (half damage when
  attacked, Trigger % = Lck, from Luck Fend; Mag+4 / Res+4, from Mag+2)."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S = SK(G + 'Skill.bin'); SN = [f[0] for f in S.F]
def clr(k, j):
    a = S.o(k) + S.F[j][3]; S.K.ptr.pop(a, None); struct.pack_into('<Q', S.K.data, a, 0)
def new(src, sid, name=None, help_=None, arg=None):
    if sid not in S.rows: S.clone(src, sid)
    for j, v in ((0, name), (2, help_), (1, arg)):
        if v: S.sptr(sid, j, v)
        else: clr(sid, j)
    S.strs(sid, 3, [])
MAG, LCK, CHA = 1002, 1005, 1008
JT, JA = 'SID_[e]FW_job_ザ・トライデント', 'SID_[e]FW_job_ジ・アヴァタール'
for k in (JT, JA, 'SID_[e]FW_ucls_アンナ', 'SID_FW_ucls_イシュマール', 'SID_[e]FW_ucls_イシュマール', 'SID_[e]FW_ucls_イシュマール[h]',
          'SID_補足説明', 'SID_[e]補足説明[効果]', 'SID_FW_燼印', 'SID_FW_燼印＋', 'SID_破戒僧', 'SID_幸運の大防御', 'SID_魔力＋２', 'SID_混乱効果'):
    assert k in S.rows, k
assert S.get('SID_[e]FW_ucls_アンナ', 70) == 1056964608 and S.get('SID_[e]FW_ucls_アンナ', 29) == LCK      # Hit x0.5, Trigger = Lck
assert S.get('SID_FW_ucls_イシュマール', 120) == ['SID_先制反撃効果'] and S.get('SID_[e]FW_ucls_イシュマール[h]', 82) == 3
assert S.get('SID_[e]補足説明[効果]', 61) == 10 and S.get('SID_幸運の大防御', 38) == 25 and S.get('SID_破戒僧', 38) == 10
# ---------------- Solel
for sid, plus in (('SID_FW_預兆', False), ('SID_FW_預兆＋', True)):
    new('SID_[e]FW_ucls_アンナ', sid, 'MSID_FW_Augury', 'MSID_H_FW_AuguryP' if plus else 'MSID_H_FW_Augury', 'MID_Plus' if plus else None)
    S.num(sid, 8, 1); S.num(sid, 12, 2 if plus else 1); S.num(sid, 15, 210 if plus else 200); S.num(sid, 140, 15)
    S.nested(sid, 30, []); S.nested(sid, 31, [] if plus else [['SID_FW_預兆＋']])
    S.num(sid, 27, 1016 if plus else 1017); S.num(sid, 28, 5); S.num(sid, 29, LCK)
k = 'SID_FW_ucls_ソレル'; new('SID_FW_ucls_イシュマール', k, 'MSID_FW_UCls_Sol', 'MSID_H_FW_UCls_Sol')
S.nested(k, 30, [[JT]]); S.num(k, 23, 1017); S.num(k, 24, 5); S.num(k, 25, LCK)
h = 'SID_[e]FW_ucls_ソレル[h]'; new('SID_[e]FW_ucls_イシュマール[h]', h, 'MSID_FW_UCls_Sol', 'MSID_H_FW_UCls_Sol')
k = 'SID_[e]FW_ucls_ソレル'; new('SID_[e]FW_ucls_イシュマール', k, 'MSID_FW_UCls_Sol', 'MSID_H_FW_UCls_Sol')
S.nested(k, 30, [[JT]]); S.strs(k, 120, [h])
e = 'SID_[e]FW_Solel_herald[効果]'; new('SID_[e]補足説明[効果]', e, 'MSID_FW_SolHerald', 'MSID_H_FW_SolHerald')
for j in (23, 24, 25): S.num(e, j, 0)
S.num(e, 61, 10); S.num(e, 62, 10)
k = 'SID_[e]FW_Solel_herald'; new('SID_補足説明', k, 'MSID_FW_SolHerald', 'MSID_H_FW_SolHerald')
S.num(k, 8, 0); S.num(k, 12, 0); S.num(k, 15, 0); S.num(k, 140, 4); S.strs(k, 120, [e])
# ---------------- Lyrah
MAGREQ = [['SID_魔法[全]'], ['SID_魔法攻撃効果']]
for sid, plus in (('SID_FW_傀儡糸', False), ('SID_FW_傀儡糸＋', True)):
    new('SID_FW_燼印＋' if plus else 'SID_FW_燼印', sid, 'MSID_FW_Puppet', 'MSID_H_FW_PuppetP' if plus else 'MSID_H_FW_Puppet', 'MID_Plus' if plus else None)
    S.nested(sid, 30, MAGREQ); S.nested(sid, 31, [] if plus else [['SID_FW_傀儡糸＋']]); S.strs(sid, 120, ['SID_混乱効果'])
    S.num(sid, 27, 1016 if plus else 1017); S.num(sid, 28, 5); S.num(sid, 29, CHA)
    S.sptr(sid, 154, 'OnMap_IconBadStatus_Confusion')
k = 'SID_FW_ucls_ライラー'; new('SID_破戒僧', k, 'MSID_FW_UCls_Lyr', 'MSID_H_FW_UCls_Lyr')
S.num(k, 8, 11); S.nested(k, 30, [[JA, 'SID_撃破済み']]); S.nested(k, 31, []); S.num(k, 23, 1017); S.num(k, 24, 5); S.num(k, 25, CHA)
S.num(k, 140, 32780)
k = 'SID_[e]FW_ucls_ライラー'; new('SID_FW_燼印', k, 'MSID_FW_UCls_Lyr', 'MSID_H_FW_UCls_Lyr')
S.num(k, 8, 0); S.num(k, 12, 0); S.num(k, 15, 0); S.num(k, 27, 1017); S.num(k, 28, 5); S.num(k, 29, CHA)
S.nested(k, 30, [[JA, 'SID_魔法[全]'], [JA, 'SID_魔法攻撃効果']]); S.nested(k, 31, []); S.num(k, 140, 32772)
s4 = 'SID_[e]FW_Lyrah_veil[s]'; new('SID_魔力＋２', s4)
S.num(s4, 8, 0); S.num(s4, 77, 4); S.num(s4, 82, 4); S.num(s4, 140, 4); clr(s4, 154)
k = 'SID_[e]FW_Lyrah_veil'; new('SID_幸運の大防御', k, 'MSID_FW_LyrVeil', 'MSID_H_FW_LyrVeil')
S.num(k, 8, 0); S.num(k, 15, 0); S.num(k, 140, 4); S.strs(k, 119, [s4]); S.num(k, 25, CHA)   # owner 2026-12-02: Lyrah's triggers on Cha
S.save(G + 'Skill.bin'); S = SK(G + 'Skill.bin')
NEW = ['SID_FW_預兆', 'SID_FW_預兆＋', 'SID_FW_ucls_ソレル', 'SID_[e]FW_ucls_ソレル', 'SID_[e]FW_ucls_ソレル[h]', 'SID_[e]FW_Solel_herald',
       'SID_[e]FW_Solel_herald[効果]', 'SID_FW_傀儡糸', 'SID_FW_傀儡糸＋', 'SID_FW_ucls_ライラー', 'SID_[e]FW_ucls_ライラー',
       'SID_[e]FW_Lyrah_veil', 'SID_[e]FW_Lyrah_veil[s]']
for k in NEW:
    print(k, [(SN[j], S.get(k, j)) for j in range(len(SN)) if S.get(k, j) not in (0, None, [], '', 0.0, 1065353216) and j not in (22, 26, 45)])
print('rows', len(S.rows))
