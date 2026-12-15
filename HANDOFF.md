# Tinky's FW Overhaul — handoff for Claude Code

Mod for **Fire Emblem: Fortune's Weave** (Switch, title ID `04007EF01F8AE000`, game update folder `131072`).
Latest release: **2.0.0a** (2026-12-15, https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v2.0.0a, commit e79fea3,
zip `Tinkys FW Overhaul v2.0.0a.zip`, main IPS 4acf754f). Work branch: `claude/project-thread-fwub49`.
The full change log, with every change, its script, its backup and whether it was tested in game, is
`out143/04007EF01F8AE000/CHANGES.md` (about 14,400 lines). **Read it before saying something can't be done or redoing work.**
`CLAUDE.md` (repo root) has the PC / WSL / cloud-session setup; it wins where this file is older.

**Start here for current work: section 10 (state at 2.0.0a), 11 (how to test in Eden), 12 (open items).** Sections 7-9 are
history from 2026-12-02..12.

---

**Open to-do list for the owner's PC (2026-12-04): [design/todo_local.md](design/todo_local.md).**

## 1. Owner's standing rules (keep all of these)

- Be very careful not to give wrong information. **Don't infer**: state what was checked, and label anything not verified.
- Check the **game code**, not only the save, when tracing behaviour.
- Always write files in the correct format (schema field types, list entry sizes, msbt, etc.).
- Ask for approval before changing **abilities or learnsets**. A reply that isn't a clear "approve" means no change (or ask again).
- When loadouts are edited, update **all saves**.
- Don't touch cutscenes.
- Game text: keep the game's own wording style, and never put English in Chinese (CNzh) text.
- Help-text limits: 3 lines; 55 characters per line in EN, 24 in CN.
- Zip names: no underscores.
- The no-difficulty packs keep base AI, growths and skirmish enemies.
- Don't write "untested" in changelogs meant for players. CHANGES.md is the dev log and does mark untested items.
- When the owner says a version is released, log it in CHANGES.md.
- Untrusted downloads go in their own directory. Run Python on them with `-I`.
- Keep US and UK text the same: package.sh copies Msg/USen to EUen in the zips; a direct install must copy changed USen files to EUen.
- One commit per fix, with its CHANGES.md entry in the same commit.
- (Thread 12-13..12-15) Work on your own and decide yourself; build and playtest in Eden yourself, and don't call a fix done
  before testing it the way the guard fixes were tested. Install every release build in Eden and in ObeliskChamber.
  Keep combat changes generic (nothing unit- or map-specific), and study the game code before changing combat.

---

## 2. Layout (as it was in the cloud workspace)

Every script uses absolute paths under `/home/claude/`. Either recreate that layout (Linux/WSL) or search and replace the root.

| Path | What it is |
|---|---|
| `/home/claude/out143/04007EF01F8AE000/` | **Mod source tree** (= contents of the "with outfits" zip). `Mods/romfs` (data), `Mods/exefs` (code IPS), optional feature folders (e.g. `Supports x2`, `Hard Enemies +10 Levels`, `Timeskip looks in Part 1`…), `README.md`, `CHANGES.md` |
| `/home/claude/p1rec/` | ~400 build and patch scripts, `package.sh`, backups (`*.before_*.bin`, `bak_*/`) |
| `/home/claude/exefs/` | Code tools: `main.mem` (game code image), `adrp.npz`, `disasm.py`, `callers.py`, `sref.py`, `gapasm.py`, `ctx.py` (`fstart`) |
| `/home/claude/*.py`, `gd/`, `work72/` | Shared libraries: `isfile.py` (IsFile container), `isschema.py` (Schema), `gd/dump.py` (`cell`, `key`), `work72/sk.py`… |
| `/home/claude/iconjob/` | Class-icon (Icon_Job.arc / BNTX) tools |
| `/home/claude/excl/`, `/home/claude/nodiff/`, `/home/claude/onepack/`, `/home/claude/deliver195/` | Created by `package.sh`: no-outfits and no-difficulty reference trees, the single-pack tree, the output zip |
| `/mnt/user-data/uploads/131072/` | The owner's game dump (romfs + exefs). On the owner's PC: `C:\Switch\Fire Emblem Fortune's Weave\updates\131072` (2nd PC: `C:\Fortune's Weave\updates\131072`) |

**Dev kit zip** (sent with this file) contains `p1rec/` (save backups excluded), `exefs/` (tools, `main.mem`, `adrp.npz`), the
top-level `*.py`, `gd/*.py`, `work72/*.py` and `iconjob/*.py`. To recreate the tree:
1. Extract the dev kit to `/home/claude/`.
2. Extract `Tinkys FW Overhaul v1.6 with outfits.zip` into `/home/claude/out143/`.

Two more zips go into `/home/claude/` the same way:
- **dev kit addon:** `work33/`, `deploy/`, `ts_orig/` and `gd/x/GameData` (base-game data). The build needs these.
- **dev kit old scripts:** every other folder the scripts refer to, for example `repo/fefw-editor` (`fefw_core.py`, `fefw_save.py`, from github.com/Antiadvocate/fefw-editor), `in143`, `mods`, `msg_in`, `out_mod`, `vanilla`, `layin/Common.arc` and `layin/Gmap.arc`. Only older scripts use these.

Still not included: the save backups (`savebak_*`) and the `send*/` delivery folders.

---

## 3. Build and package

```bash
cd /home/claude/p1rec
(bash package.sh release > /tmp/pkg.log 2>&1; echo "exit $?" >> /tmp/pkg.log)
grep -c "problems \[\] 0" /tmp/pkg.log   # must print 4
tail -1 /tmp/pkg.log                       # must print "exit 0"
```

`package.sh` runs these steps (single pack since 2026-12-03; the 4-zip version is `package.before_onepack.sh`):
1. `check_class_abilities.py` and `format_check.py` on the source (`out143`, the with-outfits tree).
2. `make_exclude.py` (no-outfits tree, `/home/claude/excl/`) and `make_nodiff.py` (no-difficulty tree, `/home/claude/nodiff/w/`):
   built only as inputs / references, not shipped.
3. `/home/claude/onepack/` = copy of the source without the `Timeskip looks in Part 1` / `Hard Enemies +10 Levels` folders, plus
   `pack_switch_dispos_data.py` (GameData/DispoN from the no-difficulty tree) and `pack_switch_outfit_data.py` (merged
   AssetTable.bin / Person.bin from the two outfit trees, checked row by row), then the two checks again.
4. Zips it: `Tinkys FW Overhaul v<version>.zip` into `/home/claude/deliver195/` (older zips there are removed by the script).

The in-game switches are the boons Original Outfits (kind 65) / Original Difficulty (kind 66): `switch_boons.py`, reader
`fwsw.py`, hooks `pack_switch_*_code.py`; design notes in `design/pack_switch_design.md`.

The version comes from `out143/04007EF01F8AE000/README.md` (`Version: 2.0.0a`; a trailing ` test` is allowed, see package.sh line 43).
`package.sh` does **not** run any code script: it packages the IPS in out143 as it is. Run the code scripts first (section 10).
The log has no `exit` line of its own; the snippet above appends one.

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

---

## 10. State at 2.0.0a (2026-12-15)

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
- Pick: weapon, then tome; recorded in DWP (0x22B3FD0, 2 x 16 bytes). DWF (0x22B3D10): bit 0 = Dual Wield fight, bit 1 = the
  fight's weapon is itself a tome (at range the game equips the tome). DFH sets DWF; DFR finds the weapon as the game's 0x79EE28 does.
- DWC (hook at ActionAttack 0x107ECE4): per side-0 strike, even count = weapon strike, odd = tome strike. Picks the clip
  (Attack1/2/C for the weapon, AttackM2 for the tome; left alone when DWF bit 1 is set) and, on the weapon strike, saves
  {look, spell} in DWX (0x22B3FF0) and clears look+0x2D60 so no spell effect plays; the tome strike puts it back.
- DWM (0x107E0BC, the strike-prep call to 0x10AF320): same clear / put-back before the actor caches spell and attack mode.
- `dw_spell_code.py` + `dw_spell_data.py`: the look key FWDW_<tome AID> gives the fight the tome's spell visuals (AssetTable rows).
- Logging builds: `python3 duel_code.py --dwlog` prints FWD (DFH), FWC / FWc (DWC before / after: side, clip hash, DWF, SD) to
  Eden's log via svc 0x27. **Never ship a log build.** Clip hashes: Attack1 0x3AF772C9, AttackM1 0x23F6E9EC, AttackM2 0x23F6E9ED.

**Installed on the owner's PC (2026-12-15):** Eden `user/load/04007EF01F8AE000/Mods` and ObeliskChamber-0.2.0 `mods/Mods` both match
the 2.0.0a zip. ObeliskChamber compiles code only when the owner presses **Set up**; its last Set up seen was 12-12.

**Releases:** the cloud session cannot create GitHub releases (HTTP 403). 2.0.0-test and 2.0.0a were published by a Remote Control
session on the owner's PC (gh in WSL). Player changelogs: `release/changelog_<version>.md`, compared with the previous release.

## 11. Testing in Eden on the owner's PC (method used 12-13..12-15)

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

## 12. Open items (not done or not tested)

- Dual Wield: no bow or gauntlet user tested (none in the test save); the DWP pick record is in memory only, so after a save and
  reload the tome falls back to the first usable one; the white streak / blue sparks on Kai's lance hit were not compared with a
  plain lance attack.
- Rev Up / Dual Wield map shout: code path only, never heard (left out of the player changelog).
- Protect for Sentinel: data matches Fortress, but no Sentinel was in a test save.
- Guard fight: a foe coming from the side the guard starts on, and fast-forward during the fight, not tested (12-15 entry).
- Eden lacks three optional add-on folders of the zip (Better Gifts, Divine Glow Follows Colors, Faster Renown); left as the owner had it.
- One old file in both Eden and Obelisk mods is not in the release: `AB_990FA_W3_IdleLoop.bfres.zst`.
- The other "NOT tested" lines in the 12-12..12-15 CHANGES entries.
