# Simple Animations command audit

Local 2.0.2 WIP, compared with 968682ff. This covers the 15 unit-menu
commands in the pack README, including the separate Dance entry. The
checks use the packaged Skill.bin, the main IPS and native main.mem.
The camera states were simulated offline. The game setting itself and
rendered frames still need a live check.

## Why Protect could leave an empty map

The movement hook at 0x1089540 can place a guard without a full combat
camera. Its placement code used to mark all four armies and hide every
nonparticipant model and its attachments. It set the native hide flag
itself. That explains why the tile markers survived while models vanished.
Restoration relied on a camera exit that the short path can bypass.

In shield_scene_code.py, HIDEW now requires the native hide bit on the
board at +0x4B8, camera mode 3 and scene flags matching the full exit
(mask 0x21C0, value 0x40). The engine owns the bit. The opener calls
0x110CF60 at 0x110D9D8 and sets mode 3 at 0x110D9F4. The exit checks
are at 0x10F53EC through 0x10F5490. Guard placement still runs independently.

A scan of aligned main IPS instructions found two direct byte stores
at model offset +0x120, both in Protect (0xAAC8B4 and 0xAAEE98). No
other command directly called 0x110CF60 or 0x110CE70. This scan cannot
exclude indirect engine behavior. All 895 changed byte positions belong
to the old or new Protect patch records.

## Command checks

Field 148 is the map motion key. A command hook can override it.
The final column gives a live test with Simple Animations on.

| Command | Map key | Code or data reviewed | Live check |
|---|---|---|---|
| Protect | 計略 | Guard placement and camera exit | Block, counter and skip with bystanders on both teams. Check mounts and riders throughout. |
| Riposte Stance | 守備 | Idle and close-up stance hooks | Take a hit and check stance ends next phase. |
| War Cry | 計略 | Area effects and taunt | Check affected and unaffected foes remain visible. |
| Duel | 計略 | Menu, adjacent targets and pair state | Mark a foe and finish the duel. |
| Aim | Charge | Bow draw and stance | Fire once, then try losing Aim by taking a hit. |
| Channel | BmapArtsM | Charge animation and tome consumption | Cast after charging and check idle resumes. |
| Pray | 補助 | Area heal and dodge effect | Heal several allies and verify control returns. |
| Repair | Dance | Hammer and gesture overrides | Check hammer removal and return to map input. |
| Energize | 位置替え | Ally target and tome transfer | Check both actors and remaining uses. |
| Dance | Dance | Direct menu entry into native action | Refresh an ally and take another action. |
| Backstab | BmapArtsS | Acting unit fade and reveal | Attack, skip and check the attacker at EXP and on the map. |
| Soar | Charge | Acting unit ascent and phase return | Check only the flier disappears and returns next phase. |
| Rev Up | Bark | Movement state and next attack | Move, attack and verify movement bonus ends. |
| Bau Cry | BmapArtsM | Cone targets and status application | Check foes inside and outside the cone. |
| Dual Wield | BmapArtsM | Selection lock, item swap and spell visuals | Try mixed attacks, two spells, Dance and rewind. |

## Offline checks and limits

Run `python3 p1rec/test_simple_animations.py` with Unicorn 2. The test
executes the main IPS in a synthetic scene. It checks both guard slots
across seven states, including partial camera transitions. It checks
model and child visibility, bit 27, placement, the full exit's call to
native restoration and mode reset. Native motion and restore functions
are stubbed. The original patch hid the bystander in map mode.

Local fixtures also passed 96 melee and 768 ranged positions, guard
stats and movement, Duel menu and dispatch, Backstab reveal and loot,
and Dual Wield selection and rewind. Older Duel and guard stat fixtures
used obsolete entry points and failed on both builds. Their current
replacements passed on both. Placement checks use the current vertical
gap and motion checks distinguish native stop from GuardLoop.

Repeat Protect with Simple Animations off as a control. Bystanders should
stay hidden during the full camera sequence and return when it closes.
Check a second combat immediately afterwards in both modes.
