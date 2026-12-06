"""Shorter wording for 10 EN ability help texts that need 4 lines at the real letter width (owner approved 2026-12-06:
"Approve", proposal table in the session; see CHANGES "Ability help text re-wrapped by real letter width").
Meaning kept: redundant words dropped ("during combat" with follow-ups / attacking first, "unit's"), game phrases kept;
"Trigger % = X (each)" where both effects of one text already rolled the same % separately. Wrapped with help_wrap.py's
wrap_en (1101 font units, <= 55 chars, <= 3 lines; checked). In place, idempotent; backup
p1rec/bak_helpreword/USen_Skill.msbt.zst (first run); only these 10 labels may differ from it. Run after help_wrap.py."""
import os, shutil, zstandard
src = open('/home/claude/p1rec/help_wrap.py').read(); g = {}; exec(src[:src.index('report = {}')], g)
msbtx = g['msbtx']; F, lim, nch = g['CFG']['USen']
fn = g['M'] + 'USen/Skill.msbt.zst'; BK = '/home/claude/p1rec/bak_helpreword/'; os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'USen_Skill.msbt.zst'): shutil.copy(fn, BK + 'USen_Skill.msbt.zst')
P = {
'MSID_H_FW_UCls_Sar': "[Sentinel] When healing an ally with magic, reduces magic cost to 0. Trigger % = Res. Unit cannot suffer a follow-up. Trigger % = Def.",
'MSID_H_FW_UCls_Sci': "[High Savant] With magic equipped, makes a follow-up regardless of AS. Trigger % = Mag ÷ 2. Ignores the effects of foe's favorable terrain.",
'MSID_H_FW_UCls_Fot': "[The Apsara] Attacks first in enemy's phase. When attacking first, follow-up occurs before foe's counter. Trigger % = Spd ÷ 2 (each).",
'MSID_H_FW_UCls_Nuz': "[Shadow Seeker] If unit's attack hits, inflicts Silence on foe. Trigger % = Spd ÷ 2. Applies -2 to terrain movement cost (min. 1).",
'MSID_H_FW_UCls_Kou': "[Druid] Magical hits inflict Slow on foe. Trigger % = Mag ÷ 2. If damage would reduce HP to 0, leaves unit with 1 HP. Trigger % = Lck.",
'MSID_H_FW_UCls_Che': "[Bow Adept] In enemy's phase, unit attacks first. Trigger % = Dex ÷ 2. After defeating a foe, grants Dex+2 until the end of the map. (Max +10)",
'MSID_H_FW_UCls_Die': "[Shadow Seeker] Hits inflict Confusion on foe. Trigger % = Dex ÷ 2. Unit's follow-up occurs before foe's counter. Trigger % = Spd.",
'MSID_H_FW_UCls_Oly': "[Wiseman] Magical hits inflict Confusion on foe. Trigger % = Cha ÷ 2. If damage would reduce HP to 0, leaves unit with 1 HP. Trigger % = Cha.",
'MSID_H_FW_UCls_Naz': "[Battlemaster] Ignores the effects of foe's favorable terrain. Applies -2 to terrain movement cost (min. 1).",
'MSID_H_FW_UCls_Smi': "[The Avatar] Attacks first in enemy's phase. With magic equipped, makes a follow-up regardless of AS. Trigger % = Mag ÷ 2 (each).",
}
S, _ = msbtx.load(fn)
for l, t in P.items():
    ls = g['wrap_en'](F, lim, nch, [[('c', ch.encode()) for ch in t]]); assert not g['too_wide'](F, lim, nch, ls), l
    S.texts[S.labels[l]] = g['enc'](ls)
open(fn, 'wb').write(zstandard.ZstdCompressor(level=19).compress(S.encode()))
B, _ = msbtx.load(BK + 'USen_Skill.msbt.zst'); N, _ = msbtx.load(fn); assert B.labels == N.labels
for l, i in B.labels.items():
    if l not in P: assert B.texts[i] == N.texts[i], l
for l in P: print(l, N.texts[N.labels[l]].decode().rstrip('\0').split('\n'))
