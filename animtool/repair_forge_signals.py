"""Repair: hammer-stroke sound and sparks in the forge clips (owner 2026-12-11: "the animation for repair loads but there are
not sound effects and visual effects"; 2026-12-10: "I want the forging sound effect to play while repairing").

What was read (2026-12-12, sound tables of the update romfs on the owner's PC, main.mem):
- A clip's Signal_Sound label goes through 0x10B4B50 -> 0x10B4440 (fills <LD/MB> etc.; a label without '<' is passed
  unchanged) -> 0xFF4E0 -> 0x1190B0, which looks the label up by (crc32(label), crc32(reversed label)) in the
  Sound/Data/Voice/data_sound_*.elf tables (all of them loaded once at start, 0xF3A40).
- Both forge clips' stroke labels (SE_EVT_Lou_Set_C_Hammer_Hit_Shuffle for the woman, SE_ACT_<LD/MB>_Emote_Forge_Iron for
  the man) point at the same three waves, SE_EVT_Lou_Set_C_Hammer_Hit_00..02 in Sound.bfsar (an archive with 18 groups).
  NOT verified: that those waves are not loaded on a battle map; it is the candidate cause of the silence.
- The game's own forging sound SE_EVT_Weapon_Forge is three layers of SE_EVT_Weapon_Forge_Add (volumes 0.5 / 0.2 / 0.3,
  delays 0 / 300 / 600), and SE_EVT_Weapon_Forge_Add is one of SE_ACT_Hit_Hammer2_00..02 in SE_Common.bfsar, the archive
  the battle hit and dance sounds come from (no groups).
- Battle clips can carry Signal_Particle (e.g. AB_380MA_W1_AttackC: Particle name from Effect/Data/data_effect,
  TargetNode, PoseType 2, Pos3, Rot3, Scale1, OnHit). The forge scene has no spark effect of its own in data_effect;
  Btl_Guard_NormalA (emitter set Guard_NormalA in CombatGuardCMN.ptcl, the weapon-block effect) is a combat effect.

Change, in both AB_342MA_W3_Dance and AB_342FA_W3_Dance (event JSON only; curves and user data untouched):
- each hammer-stroke Signal_Sound label -> SE_EVT_Weapon_Forge_Add (one hammer clang of the forging sound per stroke);
- a Signal_Particle Btl_Guard_NormalA on Loc_R_Weapon at each stroke frame.
Backup p1rec/bak_forgesig/ (first run); every run starts from the backup, so it is idempotent; prints the diff.
usage: python3 repair_forge_signals.py"""
import os, re, shutil, struct, sys, zstandard
sys.path.insert(0, '/home/claude/animtool')
from bfres import ext_files
ROOT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Animation/AB/'
BK = '/home/claude/p1rec/bak_forgesig/'; os.makedirs(BK, exist_ok=True)
OLD = {'M': 'SE_ACT_<LD\\/MB>_Emote_Forge_Iron', 'F': 'SE_EVT_Lou_Set_C_Hammer_Hit_Shuffle'}
NEW = 'SE_EVT_Weapon_Forge_Add'
SPARK = ('"Signal_Particle":{"Frame":%s,"Particle":"Btl_Guard_NormalA","TargetNode":"Loc_R_Weapon","PoseType":2,'
         '"Pos3":[0,0,0],"Rot3":[0,0,0],"Scale1":1,"OnHit":false},')
unz = lambda p: zstandard.ZstdDecompressor().decompress(open(p, 'rb').read(), max_output_size=1 << 28)
for s in 'MF':
    name = 'AB_342%sA_W3_Dance.bfres.zst' % s; R = ROOT + '342%sA/W3/' % s + name
    if not os.path.exists(BK + name): shutil.copy(R, BK + name)
    b0 = unz(BK + name); d = bytearray(b0)
    slot, off, sz = next(x for x in ext_files(d) if b'm_duration' in d[x[1]:x[1] + x[2]])
    t = bytes(d[off:off + sz]).decode(); room = sz
    while off + room < len(d) and d[off + room] == 0: room += 1
    pat = re.compile(r'"Signal_Sound":\{"Frame":([\d.]+),"Label":"%s",' % re.escape(OLD[s]))
    frames = pat.findall(t); assert len(frames) == 3 and 'Signal_Particle' not in t, (s, frames)
    t2 = pat.sub(lambda m: SPARK % m.group(1) + '"Signal_Sound":{"Frame":%s,"Label":"%s",' % (m.group(1), NEW), t)
    b2 = t2.encode(); assert len(b2) < room, (len(b2), room)      # keep at least one 0 after the text
    d[off:off + room] = b2 + b'\0' * (room - len(b2)); struct.pack_into('<I', d, slot + 8, len(b2))
    old = unz(R)
    if old != bytes(d): open(R, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
    diff = [i for i in range(len(b0)) if b0[i] != d[i]]
    outside = [i for i in diff if not (off <= i < off + room or slot + 8 <= i < slot + 12)]
    assert len(d) == len(b0) and not outside, outside[:5]
    print(name, 'strokes at', frames, 'json', sz, '->', len(b2), 'room', room, 'bytes changed', len(diff),
          'outside the json and its size field', len(outside), 'file rewritten', old != bytes(d))
