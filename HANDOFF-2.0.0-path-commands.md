> Historical snapshot. Start with the [current transition checklist](HANDOFF.md#12-transition-checklist) before following these notes.

# Handoff: 2.0.0 class path commands (2026-12-11)

Written for the next session that picks up the 2.0.0 path-command work. Read the repo's `CLAUDE.md`, `HANDOFF.md` and
`out143/04007EF01F8AE000/CHANGES.md` first. Every claim below is labelled with how it was checked.

## Repo state

- Repo `Tinkyup/tinkys-fw-overhaul-dev`, branch **`claude/project-thread-88djz8`**, head **`4f3f088`** (pushed, working tree clean).
- Last commits:
  - `4f3f088` Riposte close-up idle: log the investigation (not fixed, nothing applied)
  - `36eee98` Repair: forge clip user data names its own male clip, not Command
  - `8281b01` **TEMPORARY** Repair route test: a different gesture per check
  - `ebb253d` TEMPORARY Repair diagnostic 2: BMAP motion WinPStart
  - `5d10d8b` Shield Ally: revert TG, the shielder-is-attacked redirect
- Repo IPS (`Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77...ips`) md5 **9e1eae1f90cca4f1869299005aaa2400**. This is the
  TEMPORARY Repair route-test build: `repair_gesture_code.py` was built with `REPAIR_ROUTE_TEST=1`. It must be rebuilt without that
  variable before any release (see "Repair" below and the CHANGES.md entry "TEMPORARY Repair route test").
- Last build (`package.sh release`): rc 0, 4 x `problems [] 0`, ObeliskChamber sites 0 problems.

## The six path commands: status

All of them are "untested in game" in CHANGES.md unless noted. CHANGES.md has one section per change, with the owner's quote.

| Command | Path | Main scripts | Status |
|---|---|---|---|
| Riposte | Sword | `riposte_stance.py`, `stance_idle_code.py`, `riposte_combat_idle_code.py`, `idle_refresh_code.py` | Works on the map and in combat (owner). **Open: the right-stick-up close-up still shows the regular idle.** See below. |
| Dance | Dancer | `dance_command.py`, `path_commands_arts.py` | Top-level command. No open complaint in this thread. |
| War Cry | Axe | `war_cry.py`, `warcry_ailment.py`, `warcry_taunt_code.py`, `cmd_mapmotion*` | Debuff is a status ailment (no more "Miss"). **Open: the War Cry gesture; the spear Ruffian ignores the taunt.** |
| Repair | Smith | `repair.py`, `repair_gesture.py`, `repair_gesture_code.py`, `animtool/repair_forge_userdata.py` | **Waiting on the owner's test** of `36eee98` (forge clip user data fix). Route-test build still in the IPS. |
| Duel | Fist | `duel.py`, `duel_code.py` | No open complaint in this thread. |
| Shield Ally | Armor | `shield_ally.py`, `shield_target*.py`, `shield_scene_code.py` | TG (shielder is attacked) was reverted in `5d10d8b`. **Open: Shield Ally gesture, pose and facing.** |

## Open items, in priority order

1. **Owner's test of Repair** (`36eee98`). The female forge clip `AB_342FA_W3_Dance` named the male *Command* clip in its user data;
   the fix renames it to `AB_342MA_W3_Dance`. That this caused the raised hand is inferred, not verified.
   - If the forge hammer now shows: rebuild `p1rec/repair_gesture_code.py` **without** `REPAIR_ROUTE_TEST`, rerun the in-place code
     scripts in the order CHANGES.md gives, rebuild, log it.
   - If it is still the raised hand: the route test tells which check is reached. Staff case with [action+0x28] = Repair gives
     WinPStart, [seq+0xF8] gives Charge, [[0x220D168]+0x38] gives BreakStart, none gives DamageB. The raised hand again means the
     staff case is never reached.
2. **Riposte close-up (right stick up) idle.** Not fixed, nothing applied. Details in CHANGES.md, last section.
   - Verified in main.mem: `0xFCE280` (game::map::ProcMapSeqZoomViewer close-up toggle) saves the unit's idle-after
     (`[[[[viewer+0xF0]+8]+0xE8]+0x48]+0x70`) to viewer+0x118 and sets it to 0. Its caller `0xFCC500` starts IdleStart on that
     controller at `0xFCC7C0` via `0x1097FC0(ctrl, hash, -1, -1, 1)`.
   - Tested on the owner's PC, all regular idle: forcing GuardLoop at 0xFCE3DC, playing GuardLoop there, swapping the start motion at
     0xFCC7C0, and even forcing the idle chooser `0x81F560` to GuardLoop for every unit.
   - Conclusion: the close-up's visible model is **not** driven by that controller or by the map idle chooser.
   - Next step: trace which character or model the close-up builds for the unit, starting at `0xFCC500` and ViewerZoomIn `0xFCBB80`.
     Mazu has two AssetTable rows: マーズ (AE_999M, AE_004M) and マーズ-剣 (AB_998MA_W1, AB_420MA_W1, AB_700MA_W1). Which one
     the close-up uses is unknown. AB_998MA_W1 does have a GuardLoop clip.
   - `p1rec/zoom_guard_code.py` is kept for the record. **Do not run it as it is.**
3. War Cry gesture, and the spear Ruffian ignoring the taunt.
4. Shield Ally gesture, pose and facing.

## Code-patch facts used this round (verified in main.mem)

- Motion hashes (h*31): IdleLoop 0x0723D4B8, GuardLoop 0x6C4E9EC9, GuardStart 0x1DE9F0DD, DamageB 0xB8DB7A93, WinPStart 0x46D61CAE.
- `0x1097FC0(ctrl, hash, s0, s1, s2)` plays a motion on a controller (defaults at 0x1B7EC94 = -1, -1, 1, 0).
- `0x81F560(unit)` = map idle chooser (stance_idle_code's stub returns GuardLoop for the stance status). `0x81FFB0(unit)` refreshes it.
- `0x10AB560` checks a hash against the runtime motion table at 0x21A7828.
- Code gap 0x800000–0x8ff000 is **full** (IndexError in fwsw.assemble). New stubs use `make_gaps2(...)(0xf00000, 0xfff000)`.

## Testing on the owner's PC (ObeliskChamber, through computer use)

- Install: `C:\Switch\Fire Emblem Fortune's Weave\ObeliskChamber-0.2.0`. IPS there:
  `mods\Mods\exefs\DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips`.
- Exefs IPS changes only apply after **Set up** in the launcher (~230 s): Setup, "Use these game files", scroll, "Continue setup",
  then "Go to Play" and Play. setup.log ends with "ObeliskChamber.exe is ready". Romfs changes need no Set up.
- Mouse clicks inside the game fail (mouse capture); use keys. Return = A, Escape = B, Tab = Plus, 1/2/3/4 = d-pad, E = next unit,
  Up arrow held ~1.3 s = right stick up (close-up). Hold keys 0.15–0.3 s.
- Launch: hold Tab 2 s to skip the class previews (owner's tip), Return at the title, Continue [Slot 007], Return, wait ~25 s.
- Mazu (Riposte) is in the sortie only after Restart battle: Tab, 系统, 重新开始战斗, Yes, then 战斗开始. Quit via 系统 without saving.
- **Leftovers on the owner's PC to clean:** `reptrace.sites`, and the `[diag]` / `[log] level = debug` lines in ObeliskChamber.ini.
  The owner's PC has IPS 9e1eae1f with Set up done; the game is not running.

## Cloud build notes

- `bash cloud_setup.sh`, then `cd /home/claude/p1rec && bash package.sh release`. Check rc 0, 4 x `problems [] 0`.
- Commit as `git -c user.name=Tinkiana -c user.email=34144805+Tinkyup@users.noreply.github.com commit`. One commit per fix, CHANGES.md
  in the same commit. Push only to the session's branch.
