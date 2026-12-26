# Tinky’s FW Overhaul — native 1.2 handoff

**Start with [§12](#12-transition-checklist) and [§12a](#12a-native-12-release-handoff).** The native release is v2.0.6 for game 1.2.0. Use the [native migration checklist](native12/PORTING.md#checklist-for-the-next-update).

## Historical 131072 environment

Mod for **Fire Emblem: Fortune's Weave** (Switch, title ID `04007EF01F8AE000`, game update folder `131072`).
Release baseline [2.0.0c](https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v2.0.0c) was tagged at `b76a4c50`. The replacement ZIP uses `881f4822` including gameplay through `01a90c02`. SHA-256 `2e1cfb6406eb26dfd70c55fe3ff6ec4fc7d1ae889e0c7424bfe007a49f192e48`. Original ZIP in `deliver195/rollback-2.0.0c-b76a4c50/original.zip`. Work continues on `claude/project-thread-fwub49`. See §13 for release history, §14 for the Eden test procedure and §15 for earlier open items.

The following 131072 snapshot covers v2.0.0c as of 2026-12-16.

**Standing deployment request from the owner** — After every validated mod update on this PC, install the finished package to both live folders. From the repo root in WSL run `python3 p1rec/install_live.py "deliver195/<built zip>" --install`. Omit `--install` for comparison only. The script checks the ZIP against onepack, copies only changed or missing package files and verifies SHA-256. Keep unrelated files and emulator settings intact.

- `C:\Switch\Fire Emblem Fortune's Weave\ObeliskChamber-0.2.0\mods`
- `C:\Switch\Fire Emblem Fortune's Weave\user\load\04007EF01F8AE000`

**Set up is part of every code install** — "Always set up obelisk for me if any code patch changes" (owner, 2026-12-20). For the 1.2 profile run `python3 -B native12/setup_live.py` after `update.py --install` changes an IPS file, with the game closed. The launcher may stay open: "YOU DONT NEED TO CLOSE THE LAUNCHER TO INSTALL" (owner, 2026-12-23); then add `--allow-launcher`, which ignores only ObeliskChamber-launcher.exe. It uses the launcher's own build command, keeps the compiler evidence and runs both live checks.

Report deployment failures and the Set up result. Supersedes older install snapshots in this document.
Check the [pack README](out143/04007EF01F8AE000/README.md) for the current version and the
[dev log](out143/04007EF01F8AE000/CHANGES.md) for the latest script order, backups and test results.
Read the log before redoing work or ruling something out. Older dated sections and design proposals record earlier builds.

---

**Historical to-do list for the owner's PC (2026-12-04): [design/todo_local.md](design/todo_local.md).**

## 1. Owner's standing rules (keep all of these)

- Be very careful not to give wrong information. **Don't infer**: state what was checked, and label anything not verified.
- Check the **game code**, not only the save, when tracing behaviour.
- Always write files in the correct format (schema field types, list entry sizes, msbt, etc.).
- Direct owner requests count as approval, including changes to **abilities or learnsets**. Ask before making additional ability or learnset changes outside the request.
- When loadouts are edited, update **all saves**.
- Don't touch cutscenes.
- Game text: keep the game's own wording style, and never put English in Chinese (CNzh) text.
- Help-text limits: 3 lines; 55 characters per line in EN, 24 in CN.
- Zip names: no underscores.
- The Original Difficulty reference tree retains base AI, growths and skirmish enemies.
- Don't write "untested" in changelogs meant for players. CHANGES.md is the dev log and does mark untested items.
- When the owner says a version is released, log it in CHANGES.md.
- Untrusted downloads go in their own directory. Run Python on them with `-I`.

- Keep US and UK text the same: package.sh copies Msg/USen to EUen in the zips; a direct install must copy changed USen files to EUen.
- One commit per fix, with its CHANGES.md entry in the same commit.
- (Thread 12-13..12-15) Work on your own and decide yourself; build and playtest in Eden yourself, and don't call a fix done
  before testing it the way the guard fixes were tested. Install every release build in Eden and in ObeliskChamber.
  Keep combat changes generic (nothing unit- or map-specific), and study the game code before changing combat.
- "Always set up obelisk for me if any code patch changes" (owner, 2026-12-20). See the standing deployment request above.

---

## 2. Workspace layout

Use WSL Ubuntu. Verify that `readlink -f /home/claude` resolves to this checkout before running scripts with absolute paths.

| Path | What it is |
|---|---|
| `/home/claude/out143/04007EF01F8AE000/` | **Mod source tree** containing the main Mods folder, documented options, Licenses, README.md and CHANGES.md. |
| `/home/claude/p1rec/` | ~400 build and patch scripts, `package.sh`, backups (`*.before_*.bin`, `bak_*/`) |
| `/home/claude/exefs/` | Code tools: `main.mem` (game code image), `adrp.npz`, `disasm.py`, `callers.py`, `sref.py`, `gapasm.py`, `ctx.py` (`fstart`) |
| `/home/claude/*.py`, `gd/`, `work72/` | Shared libraries: `isfile.py` (IsFile container), `isschema.py` (Schema), `gd/dump.py` (`cell`, `key`), `work72/sk.py`… |
| `/home/claude/iconjob/` | Class-icon (Icon_Job.arc / BNTX) tools |
| `/home/claude/excl/`, `/home/claude/nodiff/`, `/home/claude/onepack/`, `/home/claude/deliver195/` | Created by `package.sh`: no-outfits and no-difficulty reference trees, the single-pack tree, the output zip |
| `/mnt/user-data/uploads/131072/` | The owner's game dump (romfs + exefs). On the owner's PC: `C:\Switch\Fire Emblem Fortune's Weave\updates\131072` (2nd PC: `C:\Fortune's Weave\updates\131072`) |

Use the checked-out source tree. A packaged zip already contains merged data and cannot replace it.
Keep `work33/`, `deploy/`, `ts_orig/` and `gd/x/GameData/` available. Treat the game dumps as read-only.

## 3. Build and package

Packaging uses the existing IPS in out143. Run any required code generators first, following the dev log.
From WSL, build the WIP and record the actual exit status.

```bash
cd /home/claude/p1rec
log=../deliver195/wip-build.log
mkdir -p ../deliver195
rc=0
bash package.sh >"$log" 2>&1 || rc=$?
echo "exit $rc" >>"$log"
grep -c 'problems \[\] 0' "$log"
tail -1 "$log"
```

Require four clean format checks and a final `exit 0`. Check the source and staged folder checks, combat hooks,
Obelisk sites, and zip integrity in the log. The WIP output is `deliver195/Tinkys FW Overhaul v<version> wip.zip`.
Use `bash package.sh release` for the release filename. A failed build leaves the previous zip in place.

1. `pack_folders.py` checks the source against `pack_folders.txt`. Package checks include class abilities, skill loops, skill limits, schema formats, Obelisk sites and combat hooks.
2. `make_exclude.py` builds the outfit reference under `excl/`. `make_nodiff.py` builds the Original Difficulty reference under `nodiff/w/`.
3. In `onepack/`, `msg_euen.py` copies USen to EUen. `pack_switch_dispos_data.py` builds DispoN. `pack_switch_outfit_data.py` merges AssetTable and Person, then `outfit_alt_data.py` applies alternate looks.
4. The staged folder set and data are checked again. The script tests the temporary zip before replacing the requested output.

---

## 4. How patches are written

### Data (romfs/GameData `*.bin`, HubDispos, AssetTable, msbt)
- Read and write with `IsFile` + `Schema` (`isfile.py`, `isschema.py`), and `cell(K, rowaddr, field)` / `key(K, rowaddr)` from `gd/dump.py`. Pointers live in `K.ptr`. Use `K.append`, `K.set_ptr(addr, ('s', str) | ('d', addr))` and `K.encode()`.
- List fields are `(u16 count, u16 entry size, pointer)`.
  - Use the **schema's** entry size. A past bug wrote 8-byte entries where the schema needs 16; see "Person skill lists written in the wrong layout" in CHANGES.md.
- Hub rows: use the helpers at the top of `p1rec/build_hub2.py`: `exec` the part before `def append_row`, then `get_scripts` / `set_scripts`.
- Each data script makes a backup before its first run (`X.before_<tag>.bin` or `bak_<tag>/`) and is idempotent.
  - Some always rebuild from their backup.
  - Others edit the current file in place.
- After writing, every script compares the result with the backup and checks that only the intended rows changed.
- Variables (Variable.bin): added ones must have free game numbers inside their section. See `var_id_fix.py` and `var_ms_fix.py`: a lookup that can't find a variable counts it as set.
- Text: `.msbt.zst` in USen and CNzh. Speaker field 3 = Person key without `PID_`.

### Code (exefs)
- Main IPS: `Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips` (IPS32).
  - Record offset = **game address + 0x100**.
- Each code script keeps its own record list in `bak_<tag>/written.json`. It drops those records on re-run, then writes them again. Hook originals are saved in `hook_orig.json`.
  - **Order matters:** some scripts rebuild the IPS from an older backup (`roam_switch_code.py`, `cd_equip_code.py`, `eshmel_look_code.py`…). After those, re-run the in-place ones (`classchange_preview_code.py`, `exam_cancel_code.py`, `class_perm_part_code.py`, `orpheus_roam_code.py`, `eishet_anim_gate_code.py`…). CHANGES.md notes the order per script.
- `gapasm.py`: `Gaps(lo, hi).assemble(items)` places code in padding gaps, 6 instructions per gap plus a chain branch.
  - Labels: `('L', name)`, `{name}`, `@0xaddr`.
  - Limits:
    - `b.cond` reaches only about 1 MB, so use a local label followed by `b @far`.
    - `stp` pre-index stops at -512, so use `sub sp` / `add sp`.
    - `tbz`/`tbnz` can't take labels, so use `and` + `cbz`/`cbnz`.
- Tools: `python3 disasm.py 0xSTART 0xEND`, `python3 callers.py 0xFUNC`, `python3 sref.py 0xADDR|string`.
- **ObeliskChamber** (the PC runtime the owner plays on; rules from its docs/MODDING.md):
  - Set up leaves out a mod's code patches whole if one record touches a hook site (inline, midhook or entryhook) of its `main.sites` or of another mod's `.sites`. `p1rec/oc_sites_check.py` checks every main IPS against all of them; `package.sh` runs it on the source tree and the shipped pack.
  - New code must be reached by a `B`/`BL` from code the runtime already knows. Code reached only through a vtable word or pointer is never translated, and calling it traps.
  - Code patches take effect after Set up; data files are read at each start. When two mod folders hold the same data file, the folder whose name sorts first (by bytes) wins, as on Eden.

---

## 5. Game-code reference (verified addresses)

**Tables and hashing**
- Globals: Job `[0x2209A00]`, Skill `[0x22099F0]`, Item `[0x22099F8]`, Person `[0x2209A08]`.
- Hash map layout: +0x58 buckets, +0x60 count, +0x70 size; node = next, hash, key, data at +0x18.
- String hash: FNV-1 64 at `0x7AC700`. Skill handle lookup: `0x849560`.

**Variables**
- Map `[[0x220AB10]+0x30]`; `0x65CD00(map, &hash)` returns the entry, with the value at +0x20.
- Part number: `[[0x220AB10]+0x3C]`.
- Registry `0x9B0840(idx)` → table `0x2234ED0`.
- The end section of Variable.bin isn't saved, and rewind doesn't restore it.

**Units**
- Person +0x188, class +0x190, morph class +0x198, HP s16 +0x1EC, index byte +0x828, skill list +0x6F0, kind bits +0x720.
- Stats: `0x6DEC50(unit, &zero, statId)`.
- Army byte: `[unit+0x1B8]+0x10` (0 Player, 2 yellow/neutral, 3 green ally, else enemy).
- Army list head: `[x24+0x7BE0+force*0x18]`.

**Morph**
- `0x6E18C0` swaps the class.
- `0x76ED40(proc, unit, skill, on)`: with proc 0 it is the direct path; with a parent proc it builds ProcUnitMorph (animation), using skill +0x250 (変身先).
- `0x6C6840` un-morphs a unit when it leaves the map.

**Script natives**
- Transfer `0x119E1B0`, Delete `0x11A4B90`.
- Turn `[[0x220A338]+0x1A]`, phase +0x18.
- Phase start / end hooks: `0x729240` / `0x7296DC`.

**Class ranks**
- `0x96C600` = highest shown rank, from 兵種_表示_下級..神将 (registry 0x19–0x1D). The class-change and exam tabs use it (`0x16E8914`, tab test `0x16EA8B0`).
- `0x96C4D0` = highest allowed rank, from 兵種_許可_* (0x1E–0x22). Its Part 3 check is now removed.

**Menus**
- ClassChangeJobMenu vtable `0x20C98A0`; slot +0x330 = `0x16EA6E0` (tutorial lock).
- Abilities menu: section table `0x22995B0`, labels `0x15EC580` / update `0x15EC860`.
- Skills-of-kind walk: `0x6D9940`.
- Battle unit window: `0x1702D5C`.

**Free roam (Dagsion)**
- Random placement `0xFB15C0`; per-character check `0xFB3D60`, called at `0xFB6950`.
- That call is hooked: Orpheus/NG+ pre-stub (`orpheus_roam_code.py`), then the roam gate (`roam_switch_code.py`: recruit switch + Grand Festival flag, for 29 recruit units).

**Rival copies**
- `rival_code.py` (merge of clear-data records into enemy copies). Excluded: `PID_BD12_07_マーズ`.

---

## 6. Systems added (overview; details in CHANGES.md)

- **NG+ switch:** `FW_周回` is set at each hub load when the Elite Enemies boon, the Clear Data Carry-Over boon and a route-clear roster are all present (`orpheus_roam_code.py`). It drives:
  - rival copies;
  - Elite enemies;
  - Solel and Lyrah as NG+ recruits;
  - the master and divine class switches;
  - the NG+ Master License shop row.
- **Recruits added:** Maria, Gilchris, Lechner, Baozi, Dyan, Orpheus (data form until recruited), Solel, Lyrah (`PID_FW_ライラー`, separate from the story Raksha), and others. Each has its own learnsets, personal skills, hidden skills, supports and voice lines.
- **Personal / hidden skills:** 81 personal rows (51 units) and 97 hidden rows. Chinese list in the Claude Doc "Tinky's FW Overhaul 新增个人技能与隐藏技能一览".
- **Mars dragon form:** below 1/3 HP after a battle, lasts 3 turns, once per map, uses his own stats (`beckon_code.py` MD part, `mars_dragon_data.py`, `mars_dragon_skill.py`, dragon icon via `iconjob/add_mars_icon.py`).
- **Beckoning (Lyrah):** turns an enemy into a green ally for 3 turns, then it is removed (`beckon_code.py` BK part).
- **UI:**
  - three personal-ability rows (`pslots.py`, `mkplayout.py`);
  - the Abilities menu and battle unit window match the unit info view (`ability_views_code.py`);
  - section labels scroll with the list (`abil_labels_code.py`);
  - class-change preview of master and divine classes in Parts 1–2 (`classchange_preview_code.py`).
- **Tutorial soft-lock fixes:** chapter 4 art tutorial (`tutorial_cancel_code.py`) and chapter 5 exam (`exam_cancel_code.py`).

---

## 7. Latest session changes (2026-12-02, all **untested in game**)

1. **Master / Divine tabs in NG+ Part 1:**
   - The NG+ stub now also sets 兵種_表示_最上 / 神将 = 1 (`orpheus_roam_code.py`).
   - `class_perm_part_code.py` nops the Part 3 checks at `0x96C580` / `0x96C5C0`.
2. **Master Licenses before chapter 10 in NG+:** `master_cert_ng.py` adds a row to 帝都ダグシオン_手形屋 (copy of row 3, 5 in stock, 5 per chapter, condition `['1部','FW_周回','9章以前']`). Intermediate (ch. 6) and Advanced (ch. 10) Licenses are unchanged.
3. **Orpheus roams:**
   - The pre-stub no longer blocks him; it writes `FW_オルフェウス電子` and runs the roam gate.
   - His fixed row オルフェウス_FW is switched off (`orpheus_hubrow_off.py`).
   - His data form while roaming now relies only on the AssetTable keyword rows.
4. Earlier the same day:
   - Esmeralda's text revised.
   - Lyrah's speaker name / portrait fixed.
   - Lyrah's learnset changed: dark magic only, plus Thanatos (taken from Solel).
   - Beckoning colour (green) and its 3-turn removal fixed.
   - Mars dragon: animation, rewind and icon fixed.
   - Dietrich ch. 5 Mars duel excluded from rival copies.
   - Abilities menu / unit window rows match the unit info view.
   - Exam tutorial can be left.
   - Section labels scroll with the list.

## 8. Waiting on the owner's in-game test

- Mars:
  - Does the transform play its animation? (If skill +0x250 doesn't resolve, the code falls back to a swap with no animation.)
  - Does the icon show?
  - Does he transform again after a rewind?
- Beckoning: is the target removed after 3 turns?
- Does the battle unit window have room for a personal row plus 2 display rows?
- Do the Abilities menu labels follow while scrolling?
- After leaving the exam tutorial without taking an exam, what does the hub script do?
- Does Lyrah's speaker name / portrait show correctly?
- Do the Master / Divine tabs and the NG+ Master License appear?
- Does Orpheus roam in data form?

## 9. Pray / Channel / Aim (owner, 2026-12-11 23:35 local): built and tested in Eden on 2026-12-12

Built from the owner's three requests (quoted in CHANGES.md, entries "Pray ...", "Channel ..." and "Aim ... and the code of the
three commands"). Scripts, in order: `p1rec/pray.py`, `channel.py`, `aim.py` (shared helpers `pathcmd3_common.py`), then the code
scripts `warcry_taunt_code.py`, `repair_hammer_code.py`, `channel_uses_code.py`, and `skill_limit_code.py` last with `--check`.

- Classes (approved by the owner on a card): Pray = Priest, Bishop, Wiseman, Avatar; Channel = Shaman, Vates, Druid, Avatar;
  Aim = Archer, Sniper, Master Arch, Calamity. Commands live in Job.bin 戦技スキル only.
- Facts worth keeping for the next command: a fight's weapon uses are spent in the simulation (0x7A06A0 on the battle side), not
  through 0x6EA500; a timing 2 status needs 有効行動 4095 to work on a bow holder; a command with 必要スキル on a weapon must not
  have 強制装備 IID_無し; 周期 03 ends at the unit's next phase start, 06 after its next combat, 09 at the next player phase start.
- Open: see the "NOT tested" lines of the three entries (sounds, the bow-draw gesture, the approved classes themselves,
  enemies, Channel on a tome). Testing used test-only Job.bin files kept in the project files, never in the repo.

## 10. Single-pack ownership

| Task | Edit or inspect | Preserve |
|---|---|---|
| Outfit data and spell visuals | `out143/04007EF01F8AE000/Mods/romfs/GameData/AssetTable.bin` through the relevant patch script | `ts_orig/` is the original comparison input for `make_exclude.py`. The archived editable copy is obsolete. |
| Per-unit Outfit button | `p1rec/outfit_cycle_code.py`, `outfit_alt_data.py`, `pack_switch_outfit_code.py` | Default looks follow the current part with character-specific exceptions. Values 3 and 4 select earlier and later looks. Value 5 selects the available alternate. Leave cutscenes alone. |
| Original Difficulty | `switch_boons.py`, `fwsw.py`, `pack_switch_dispos_code.py` | Kind 66 remains active. Enemy Level Bonus is separate. The former kind 65 Original Outfits reader returns OFF for old saves. |
| Merged options | `merge_required_folders.py` reads `bak_reqmerge/*.ips` for Class Abilities Follow Class, Keep Own Mount and Dining Invite Anyone | Use `perch_voice_base.py` for Perch Voices and `cleardata_carry.py` for the carry-over boon. Keep their manifests and backups. |
| Legacy compatibility | `exefs/build_varpatches.py` provides shared helpers used by gap allocation | Keep `bak_ssrmax_removed/*.ips` reserved. The ordinary Screen Space Reflections option still ships. |

The 32 outfit-related scripts now target one editable table. Commit `5092a5b` records the migration.
Some historical scripts restore entire earlier tables. Inspect the script and the latest relevant CHANGES entry before running it.
Keep `p1rec/retired/`, `*.before_*`, camera archives and backups outside the build order.
The four-zip workflow, separate Timeskip and Hard +10 folders, and the global Original Outfits boon are historical.
The original proposal in `design/pack_switch_design.md` predates the per-unit button.

### AssetTable script inventory

These are the 32 development scripts changed in `5092a5b`. The list is a reference, not an execution order.
Each script kept its main-table path. Some also edit other files, so check backups and prerequisites before running any of them.

| Area | Scripts in `p1rec/` |
|---|---|
| Colours and materials (7) | [`cavalier_rider_colour.py`](p1rec/cavalier_rider_colour.py), [`colour_swap13.py`](p1rec/colour_swap13.py), [`colour_swap14.py`](p1rec/colour_swap14.py), [`eshmel_colors.py`](p1rec/eshmel_colors.py), [`eshmel_eye.py`](p1rec/eshmel_eye.py), [`eshmel_swap.py`](p1rec/eshmel_swap.py), [`weapon_colour_guard.py`](p1rec/weapon_colour_guard.py) |
| Combat visuals, animations and previews (7) | [`credna_hammer.py`](p1rec/credna_hammer.py), [`dw_spell_data.py`](p1rec/dw_spell_data.py), [`eishet_anim_gate_code.py`](p1rec/eishet_anim_gate_code.py), [`gilchris_idle.py`](p1rec/gilchris_idle.py), [`halvin_idle.py`](p1rec/halvin_idle.py), [`halvin_preview_axe.py`](p1rec/halvin_preview_axe.py), [`ludia_idle.py`](p1rec/ludia_idle.py) |
| Outfits, classes and mounts (6) | [`class_pairs.py`](p1rec/class_pairs.py), [`clothfix_rows.py`](p1rec/clothfix_rows.py), [`majide_capeless.py`](p1rec/majide_capeless.py), [`mount_gate_fix.py`](p1rec/mount_gate_fix.py), [`mount_variant_rows.py`](p1rec/mount_variant_rows.py), [`tahonia_battlemaster.py`](p1rec/tahonia_battlemaster.py) |
| Character records and forms (5) | [`lyrah_dragon_data.py`](p1rec/lyrah_dragon_data.py), [`lyrah_newpid.py`](p1rec/lyrah_newpid.py), [`maria_uw_look.py`](p1rec/maria_uw_look.py), [`mars_dragon_data.py`](p1rec/mars_dragon_data.py), [`sl_separate.py`](p1rec/sl_separate.py) |
| Orpheus (7) | [`orpheus_army_key.py`](p1rec/orpheus_army_key.py), [`orpheus_dataform_flag.py`](p1rec/orpheus_dataform_flag.py), [`orpheus_dataform_join.py`](p1rec/orpheus_dataform_join.py), [`orpheus_hub_join.py`](p1rec/orpheus_hub_join.py), [`orpheus_keyword.py`](p1rec/orpheus_keyword.py), [`orpheus_portrait.py`](p1rec/orpheus_portrait.py), [`orpheus_unjoined.py`](p1rec/orpheus_unjoined.py) |

## 11. Combat handoff

- Protect facing during counters belongs at the end of the character update (HoldFacing at 0x1086B50). Both native turn paths can change direction after the mover has already pinned the guard. Reuse FFOES to face the opposing main character while holding the spot. Keep the approach, ally movement and unmarked scenes independent.

- All-class commands use Person.bin 強制戦技 (17). Run `joingear_1214.py` → `credna_repair.py` → `personal_commands.py` if rebuilding these rows. The last step grants Ultand Pray, Bertrand and Gladius Duel, and Maxim Backstab. These four grants do not inherit Repair’s mounted restriction. Verify the packaged Person.bin, including after an outfit rebuild.

- Protect in v2.0.0c. Hold the blocking spot through the ally's counterattack. In `shield_scene_code.py`, HQ releases the ally, HM maintains the guard position and HS2 selects GuardLoop for the placed guard. HoldMover now blocks native movement after pinning and replaces Run and BackStep until the scene ends. Complete the post-guard action independently of the loop so the next attack can proceed. Check both guard slots, melee and ranged counters, follow-up hits and fast-forward in game.

- Dual Wield uses unit status and the chosen spell. Keep the shared `dw_magic.py` rule in the picker, stored selection, attack, forecast, animation, uses and look hook. Item kinds 5 and 6 with purpose 1 match the native attack list at 0x15A7670. Healing and support spells stay out.
- The Thoron crash involved the optional string pointer of a look key. Keep the zero pointer paired with the hash in `dw_spell_code.py`. The old patch reproduced an invalid read at 0x7ECA70 under ARM64 emulation. See commits `0a88635` and `b284e5c`.
- For Dual Wield code changes the relative order is `duel_code.py`, `dw_spell_code.py`, then `skill_limit_code.py` last and `skill_limit_code.py --check`. Check the full dev log first when rebuilding other patches. `dw_spell_data.py` updates visuals. After AnimSet rebuilds use `dw_critical.py` to fill the missing AttackMC slots. DWC must use critical clips for criticals. AttackM2 on a crit previously stalled combat. `pathcmd5.py --text-only` updates help without editing abilities.
- Answerer's Cry is a world-map command. Leave shared fade 0x820500 and its world-map callers native. Backstab SHW belongs only at the map-unit refresh call 0x6C9898. The reported 0x136506C call passes an embedded fade component that has no unit skill set. Test with a hidden enemy in range, then check Backstab movement, attack reveal and rewind separately.
- The old camera hook at 0x10B51DC must remain absent. `bak_camlog/retired.json` and `bak_guardcam/retired.json` are historical. Duel and Protect reuse addresses from those manifests. Deleting records by the old lists would damage live code.
- Pending in-game checks include weapon → Thoron and weapon → Nosferatu through confirmation and combat, one use per cast, matching forecast, map voices for Dual Wield and Rev Up, and Protect with the ally on the right and melee attacks from above or the right. Keep emulator fixtures, static checks and actual gameplay results separate.

## 12. Transition checklist

For the current branch follow [§12a](#12a-native-12-release-handoff) and the [release migration record](native12/PORTING.md#native-120-release-transition). Keep both game versions isolated.

For native 1.2.0 and later ports, read the [living port log](native12/PORTING.md) before the steps below. Record new misses, fixes and retests there alongside CHANGES.md. Use the [native build and audit](native12/README.md) for 1.2. The package and deployment procedure below covers 131072.

1. Verify the checkout, branch, `git status`, and `/home/claude` target. Read the owner's rules, the latest [dev log](out143/04007EF01F8AE000/CHANGES.md) entries and the [current README](out143/04007EF01F8AE000/README.md). Sections 7–9 and the December 11 path-command handoff are dated snapshots.
2. Follow [§10](#10-single-pack-ownership) for source ownership and [§11](#11-combat-handoff) for combat. Never use a generated tree, old release zip or archived script as the current source. Direct owner requests authorize the specified changes. Ask before adding other ability or learnset changes.
3. Compare the top-level folders with `p1rec/pack_folders.txt` using `python3 p1rec/pack_folders.py out143/04007EF01F8AE000` from the project root. The cleanup baseline has 38 folders including Mods and Licenses. Investigate any mismatch. For an intentional folder change update the manifest and player README together. Avoid regenerating the manifest from an unreviewed installation.
4. Build as in [§3](#3-build-and-package). For maintenance changes compare decompressed files against the previous good zip. Expect the dev log to change. Verify all IPS files, game data, assets and messages separately from documentation.
5. Packaging and deployment are separate. Compare the actual installed main IPS with the WIP before diagnosing a report. At the December 16 audit Obelisk still had the pre-fix IPS (MD5 `971863bbd27054239d0361e488cecc7a`). The Dual Wield WIP (`f952958c1089c2cea1dff7619b4a3c86`) was installed by the 01:55 Answerer’s Cry crash. The subsequent world-map fix built at 02:09 has MD5 `8c362c38232a62ddaa0ba0e45dc87ef1`. Recheck after each update. After an authorized install with IPS changes, rerun ObeliskChamber **Set up**. Keep USen and EUen synchronized on direct installs.
6. Record changes, backup locations, build checks and remaining in-game tests in CHANGES.md in the same commit as each fix. Update this checklist when the workflow changes.

## 12a. Native 1.2 release handoff

**2026-12-21 · [v2.0.6 for game 1.2.0](https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v2.0.6-native-1.2)** · `codex/native-1.2` · title `04007EF01F8AE000` · main `BDE67CF40E0FE77113188F3AA9D01DD545C6B536`. This section takes precedence over earlier deployment notes on this branch. [Player notes](release/changelog_2.0.6-native-1.2.md) · [Migration checklist](native12/PORTING.md#checklist-for-the-next-update) · [Blender sources](blendwork/battle12/README.md).

### Restore the right build

- The last gameplay commit is `5ba47b62`. The verified stage under `deliver195/native12/` is `kalla-braid-pbqb_tw5`. Its WIP SHA-256 is `fa1cbcf85b06de70105e49afd00ea6b01b758fd2ad207e9424ea333c12145103`. Preserve the ZIP and matching manifest. The preceding stage is `battle12-preview-ip0bqvt1`. The braid update backed up the previous table and log in `before-update-vbj0tldw` (moved to the Recycle Bin on 2026-12-26: one backup at any time). For rollback also remove the two newly added HR_x07 files from that profile and restore its prior manifest and ledgers.
- Release file `release206/Tinkys.FW.Overhaul.v2.0.6.Native.1.2.zip` has SHA-256 `92c7a3a0035ed9d7871cd98e2c25941b178f4db4f6e98adae53a498af141c0d8`. Run `python3 -B native12/release206.py` from the root with the matching local WIP and manifest. This checks the source digest, replaces only README.md and CHANGES.md with player documentation, tests ZIP integrity and rechecks every payload. The release contains no saves, source scenes or compiler proofs. For a new revision start a new stage and update the release inputs.
- The old 131072 build starts with DB93B012. Keep its saves, `mods-131072` and `user/load` separate. The active native profile is ObeliskChamber’s `mods`. Use [native build steps](native12/README.md), WSL Ubuntu and the 1.2 overlay above 131072. The older build scripts in §3 and §12 steps 3–5 are for 131072. A fresh checkout also needs local dumps, decoded segments, stage inputs and Blender exports. Avoid rerunning the initial migration over the live stage.
- **ObeliskChamber 0.5.1** (owner's update, 2026-12-23 18:39–18:46Z; was 0.5.0): it bundles the Trinity Core plugin 0.4.0 into the mods folder (`.trinity-bundled`, `TrinityCore/` .nxp-settings.ini, LICENSE, README.md, exefs/Trinity.dll, plugin.json). Those six paths are Obelisk's own: `audit_live.py` lists them separately (OBELISK_OWN) and still requires every other file to match the manifest. Never package or remove them. Its main.sites has 224 reserved sites (186 in 0.5.0); `native12/obelisk051/sitescan.py` checks every IPS byte against them.
- Before updating, preserve the previous ZIP, manifest, ledgers, profile, saves, ExeFS and executable. Close the game (the launcher may stay open, owner 2026-12-23). Run `native12/package.py`, then `native12/update.py` with the previous manifest for a dry run. Review the file list before adding `--install`. The updater expects a development manifest and cannot remove retired paths. A player ZIP has different documentation hashes. Use a clean profile for it. After changed IPS files run `native12/setup_live.py` (`--allow-launcher` if the launcher is open). It runs ObeliskChamber **Set up**, saves the compiler evidence and runs `check_recruits.py` and `audit_live.py`. Keep proof and saves local.

### Changes carried into the pack

| Area | Current result and maintenance entry points |
| --- | --- |
| Native gameplay | Native menu and P2 overlay merges, relocated IPS, expanded skill IDs, independent class and personal status slots, Prestige grouping, Lyrah’s personal tiers, level clamps, reward roster, growth selection and blessing pricing. Preserve the native support and spell rows. See `registry.py`, `skills.py`, `growth.py`, `lyrah.py` and the December 19 port notes. Never rerun the historical save edit as an install step. |
| Combat and wardrobe | Protect scene visibility and return positions, Dual Wield after rewind, period choices, cosmetics independent of inventory, Bertrand’s pip order, Orchel’s alternate and extra-costume priority. Check both the native appearance menu and combat. Theodora has two gameplay hair variants for cape clearance. |
| Mars, CD_x04 | Keep the fitted mantle and guard, waist and tabs, PartsA holster and sheath with shadow, complete glowing sun with metal rim and class sandal finish. Check the actual equipped prop and its visibility flags. |
| Credna, CD_x06 | Hood D (2026-12-22, `blendwork/battle12/hoodD/`: the original hood's shape, banner tucked under its lower back edge, charm set as three rigid clusters; `prepare.check_hood` knows it by `fw_hood`=D), seated left pauldron, class rivets, flexible double-sided robe with balanced diamonds, white and gold chest with even blue channels. Preserve Hr_02 and the Eternal axe-only Blacksmith idle in `credna_idle.py`. |
| Kalla, CD_x07 | Full class train, layered flounce, paired vine bands, 32 leaves, jade hip plates, single waist heart, pale back ornament, crossed back straps, original necklace, close leaf shoulders supported by arm vines. Superseded designs include the wing cape and three front wires. Preserve the hidden quiver, teal and pale pink finish, exposed shoulder, leg and flank, gold frame, and HR_x07 fitted tips. See `kalla_summer.py` and `native12/kalla_braids.py`. |
| Equipment | Handle-color regions, Silver Shield unit accent, Ice Mirror center and eight Jurah-colored petals, Aurora’s Star Spear emission and particles. Keep the three outfit glows paired with their signature weapons. See `shield_finish.py`, `star_spear.py` and `battle_fit12.py`. |

### Evidence and next play session

The audit at `history/20261221T045724605988Z-BDE67CF4.zip` covers 1,768 files, 1,730 RomFS paths, 35 IPS modules, 32,763 records, 131,049 bytes, 186 reserved sites avoided and both compiled growth callbacks. Test logs are in `deliver195/native12/release206`. The retired panel validator failed on the new UV layout. The current `test_battle.py` checks actual staged bodies and materials against the fitted exports, five detail levels, two aura string layouts and 18 poses per wearer. Reserve `--legacy-panels` for the older studies. Kalla’s 632 braid-tip triangles had zero chest contacts in 220 sampled poses. These checks do not certify live cloth simulation.

Continue with the [release migration record](native12/PORTING.md#native-120-release-transition). Prioritize Part 3 recruitment, high-level world map and save reload, combat after rewind, gauge types, both outfit arrows and the final battle models in motion. Keep the historical failures below for diagnosis.

## 13. Release snapshot at 2.0.0a (2026-12-15)

> This section describes the December 15 release. For the current release, use sections 10–12. The WIP stores the spell choice per roster character. Verify persistence in game after reloading.

**Class commands ("path commands", new in 2.0.0).** One command per class path, in Job.bin 戦技スキル (never 所持スキル: a command
there never reaches the unit menu, see the 12-15 Protect entry). Player-facing table: README "Class commands".
Riposte, War Cry, Duel, Protect (guard), Aim, Channel, Pray, Repair, Dance, Backstab, Soar, Rev Up, Bau Cry, Dual Wield, Energize.
Shared data helpers: `p1rec/pathcmd3_common.py`. Each command's data script, code script and ORDER are in its CHANGES entry.

**Code scripts touched most recently, and their order** (from the CHANGES entries; each keeps `bak_<tag>/written.json`):
`shield_scene_code.py` (guard scene) ... `repair_hammer_code.py`, `duel_code.py`, `dw_spell_code.py` (reads
`bak_duel/dpi.json`), then `skill_limit_code.py` **last**, then `skill_limit_code.py --check` (must print "skill limit: ok").
In this session I restored a saved copy of the shipped IPS and `bak_duel` / `bak_dwspell` written.json before every rebuild; that copy
was in the cloud /tmp and is gone. Re-running in place relies on each script dropping its own records first (section 4); I did not
re-verify that path this session.

**Dual Wield (Caladrius, High Savant), how it works now** (`p1rec/duel_code.py`, comments there quote the owner and main.mem):
- Pick a weapon and attack spell in either order or two distinct attack spells. Both menus show inventory and offensive magic. DWROW and DWDRAW return the same eligibility as DWA. The first item equips normally, with the ID and slot cached at 0x22B3D2C and 0x22B3D2E. DWT commits both after confirmation. PID_D bits 0..11 are the follow-up ID, 12..16 the opening slot, 17..31 the opening ID. DPI returns 30 on missing or exhausted follow-ups. DWLOCK at 1652048 restricts native Attack rows during the status to the opening item. A legacy active effect lacks this ID and must expire or be renewed.
- DWD and PREVIEW use 0x7A4280 before and after substituting the second item. DWU spends the follow-up from the fight log. DWF 1 = weapon then spell, 3 = two spells, 7 = spell then weapon. DWM and DWC use DWEFFECT during preparation and playback. For two spells, DWNAME uses the source AssetTable's FWDW_ rows to compile primary spell names. Rebuild duel_code.py then dw_spell_code.py after changing these rows. DWX saves the scene spell. For a weapon follow-up DWL adds its weapon keys and the equipped spell key.
- Backstab fades out on activation. BFRAME at 0x1086AFC uses the combat model's alpha for a single 16-update fade from Approach or Attack. BFIN finishes visibility at the result event for EXP. AEH only clears state. Keep Answerer's Cry separate. Visually verify both combat changes in game.
- Logging builds: `python3 duel_code.py --dwlog` prints FWD (DFH), FWC / FWc (DWC before / after: side, clip hash, DWF, SD) to
  Eden's log via svc 0x27. **Never ship a log build.** Clip hashes: Attack1 0x3AF772C9, AttackM1 0x23F6E9EC, AttackM2 0x23F6E9ED.

**Installed on the owner's PC (2026-12-15):** Eden `user/load/04007EF01F8AE000/Mods` and ObeliskChamber-0.2.0 `mods/Mods` both match
the 2.0.0a zip. ObeliskChamber compiles code only when the owner presses **Set up**; its last Set up seen was 12-12.

**Releases:** the cloud session cannot create GitHub releases (HTTP 403). 2.0.0-test and 2.0.0a were published by a Remote Control
session on the owner's PC (gh in WSL). Player changelogs: `release/changelog_<version>.md`, compared with the previous release.

## 14. Testing in Eden on the owner's PC (method used 12-13..12-15)

- Folder access: `C:\Switch\Fire Emblem Fortune's Weave` (device_bash: `$HOME/mnt/Fire Emblem Fortune's Weave/`). Mods:
  `user/load/04007EF01F8AE000/Mods/`. Saves: `user/nand/user/save/0000000000000000/84CCFEA08DBBB8A1A3EB59FE2AD28FAB/04007EF01F8AE000/000`.
  Log: `user/log/eden_log.txt` (log builds' FW lines; grep from a line mark taken before the action).
- To install a file from the cloud: write it under /mnt/project-files, `device_commit_files` with force, then check its md5 on the device.
- **Back up the owner's save and config first and restore them after**: last backup `user/eden_backup_save_1215c` (Auto 92bc44ea,
  Global 7a033d1a, qt-config.ini 8bdb0ab5 = the owner's). Test save: `user/eden_backup_save_1214s/Auto` (e5b3704b); nothing was ever
  saved over it. The owner's key config doesn't map keys for computer use; a test config was used (`qt-config.test_1215d.ini` in
  `eden_backup_save_1215b`). Only copy files while Eden is closed.
- Computer use (Eden window maximised): File (22,32) > Exit (30,248) > Yes (714,432). Launch: open "Eden Emulator", Play (727,377),
  wait ~35 s, then j (A) presses through title / load. Keys by hold_key 0.15 s: j = A, k = B, e = next unit; arrows hold 0.12 s.
- Dual Wield test on save e5b3704b: turn 1, e x7 = Kai (凯伊), j j j (Dual Wield) j (Sorel's lance), Down x3 = 托隆 (Thoron), j j,
  then k, j, Up (结束行动阶段), j, wait ~45 s. Turn 2: e x9 = Kai, j; melee target Down Down Left = 勇士 (HP 221); ranged target
  Down x3 Left x2 = 宗师射手 (HP 138). j = forecast, j = attack. Take screenshots back to back (about 0.3 s apart) to see each strike.
- I cannot hear Eden: sound / voice changes have only been checked through log lines or code reading.

## 15. Open items from December 15

- Dual Wield: no bow or gauntlet user tested (none in the test save); test the new saved spell choice after a reload; the white streak / blue sparks on Kai's lance hit were not compared with a
  plain lance attack.
- Rev Up / Dual Wield map shout: code path only, never heard (left out of the player changelog).
- Protect for Sentinel: data matches Fortress, but no Sentinel was in a test save.
- Guard fight: a foe coming from the side the guard starts on, and fast-forward during the fight, not tested (12-15 entry).
- Eden lacks three optional add-on folders of the zip (Better Gifts, Divine Glow Follows Colors, Faster Renown); left as the owner had it.
- One old file in both Eden and Obelisk mods is not in the release: `AB_990FA_W3_IdleLoop.bfres.zst`.
- The other "NOT tested" lines in the 12-12..12-15 CHANGES entries.
