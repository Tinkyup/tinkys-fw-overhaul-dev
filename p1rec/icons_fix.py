"""Icons for the added skills/arts that had none (an empty icon makes the game look for IconSkill_<SID>, which
does not exist for new SIDs)."""
import sys, json; sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude')
from sk import SK
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Skill.bin'
names = set(x.split('^')[0] for x in json.load(open('/tmp/iconskill.json')) + json.load(open('/tmp/icons_491.json')))
ICON = {'SID_FW_近衛': 'IconSkill_SID_防御陣形', 'SID_FW_王命': 'IconCombatArts_Special',
        'SID_FW_血の代償': 'IconSkill_SID_血の騒ぎ', 'SID_FW_血の代償＋': 'IconSkill_SID_血の騒ぎ',
        'SID_FW_ucls_レヒネル': 'IconSkill_SID_すり抜け', 'SID_FW_神射': 'IconCombatArts_Bow', 'SID_FW_陰陽転': 'IconCombatArts_Fist'}
S = SK(P)
for k, v in ICON.items():
    assert v in names, v
    S.sptr(k, 154, v)
S.save(P); S = SK(P)
V = SK('/home/claude/gd/x/GameData/Skill.bin')
miss = [k for k in S.rows if k not in V.rows and S.get(k, 0) and not k.startswith('SID_[') and not S.get(k, 154)]
print('still without icon:', miss)
print([(k, S.get(k, 154)) for k in ICON])
