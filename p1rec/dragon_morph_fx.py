"""Owner 2026-12-06: "dragons should have entrance clip" (choices: "Story for Mars, Lliana for Lyrah"; "Transform only";
roar: "Effect sound only"). ProcUnitMorph plays 発動エフェクト (field 141) at the fade-out and 命中エフェクト (144) at the
fade-in when transforming (dragon_morph_fx_code.py: nothing when changing back).
  SID_[e]FW_Mars_竜化:  命中 Field_Gim_SC12_17_MarsTransform_Done (the story's Mars transform effect; the game has no
                        separate start effect for it), 発動 empty.
  SID_[e]FW_Lyrah_竜化: 発動 Transform_Lliana_Start, 命中 Transform_Lliana_Hit.
Names from Effect/Data/data_effect.elf (update romfs). Skill.bin in place (backup bak_dragonfx/ before the first run),
idempotent; run again after any script that rebuilds Skill.bin from an older backup."""
import sys, os, shutil
sys.path[:0] = ['/home/claude', '/home/claude/work72']
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; BK = '/home/claude/p1rec/bak_dragonfx/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Skill.bin'): shutil.copy(G + 'Skill.bin', BK + 'Skill.bin')
SET = {('SID_[e]FW_Mars_竜化', 144): 'Field_Gim_SC12_17_MarsTransform_Done',
       ('SID_[e]FW_Lyrah_竜化', 141): 'Transform_Lliana_Start', ('SID_[e]FW_Lyrah_竜化', 144): 'Transform_Lliana_Hit'}
S = SK(G + 'Skill.bin'); assert (S.F[141][0], S.F[144][0]) == ('発動エフェクト', '命中エフェクト')
assert S.get('SID_[e]FW_Mars_竜化', 125) == 'JID_FW_マーズ竜' and S.get('SID_[e]FW_Lyrah_竜化', 125) == 'JID_FW_ライラー竜'
ch = 0
for (k, j), v in SET.items():
    assert S.get(k, j) in (None, v), (k, j, S.get(k, j))
    if S.get(k, j) != v: S.sptr(k, j, v); ch += 1
if ch: S.save(G + 'Skill.bin')
S = SK(G + 'Skill.bin'); B = SK(BK + 'Skill.bin'); assert list(S.rows) == list(B.rows)
for k in B.rows:
    for j in range(len(B.F)):
        if (k, j) in SET: assert S.get(k, j) == SET[(k, j)]; continue
        assert S.get(k, j) == B.get(k, j), (k, B.F[j][0])
print('changed now', ch, {k: S.get(*k) for k in SET})
