# Tinky FW update port log

Start here with [HANDOFF §12](../HANDOFF.md#12-transition-checklist), the [build steps](README.md), the [first installation audit](AUDIT.md) and the [dev log](../out143/04007EF01F8AE000/CHANGES.md). The original audit is a dated boot snapshot. The counts below belong to the later 1.2.0 WIP.

## Carry this forward

For each port, copy the checklist below into a new dated entry, keeping old results. For every regression, correction or player retest, add a line in the same commit as CHANGES.md. Record the trigger, the check that missed it, the fix, the test that now catches it and what still needs a player. Preserve contradictory results. A player report reopens a case even if a mock passed.

```text
Date / update / title / main build ID / mod revision / input archive digest
Profile + save kind / previous manifest / backup or rollback path
Symptom and exact path to reproduce / expected result / observed result
Source, layers and call sites / failed assumption / fix commit
Evidence by scope (data, emulation, installed bytes, played) / open checks
```

Successful final runs of `audit_live.py` save a dated ZIP in `deliver195/native12/history/`. Keep it local. It contains the live manifest, compiler evidence, summary and available working ledgers. Ancillary CSVs may predate the build. Compare their revisions before relying on them. Failed tests, screenshots, decisions, rollback locations and play results need a written entry here. Keep save contents and compiler output out of Git.

## Checklist for the next update

### Freeze the baseline

- [ ] Identify game version, both main IDs, mod version and revision separately. Hash the actual input WIP. Check the running profile, paths, overlay order and save account. Preserve the previous ZIP, manifest, stage, compiler proof, executable, ExeFS and saves before replacing anything. New stages change `latest.txt` and packaging overwrites `manifest.csv`.
- [ ] Start a separate target workspace and profile. Verify the dump against its build ID. Keep 131072 and the last working native build as comparison inputs. Re-derive addresses, capacities, schema types, list strides and class layouts for the new main. All offsets below are historical.
- [ ] Diff pristine old, pristine new and customized old data, then inspect the effective result after all overlays. Log which side owns every file, archive member, script function, table row and conflicted field. Check new native equivalents before carrying a backport. Preserve native additions and remove duplicate grants, backported UI and double-applied discounts. Keep the main AssetTable as the only edited AssetTable.

### Data and executable

- [ ] Check primary, P0/P1/P2 and runtime registry order separately. Compare by stable labels. Track local row, global registry ID, packed skill handle and current pointer separately. Check duplicate keys, aliases and adjacent upgrade tiers. Check categories, reserved slots, widths, sentinels and all consumers of widened IDs.
- [ ] Walk each hook in disassembly from the caller through return, including inlined copies, error paths and destructors. Identify live registers and flags, stack slots, object ownership, offsets, strides and bounds. Test with invalid values in former scratch registers and canaries in adjacent fields.
- [ ] Inspect changed contexts and landings in `hook-context.csv`, `branch-check.csv` and `page-check.csv`. Verify branches, relays, ADRP and low offsets, literals, tables, indirect callbacks, spare code regions and compiler-reserved sites. A mapped destination can still read the wrong object. Review the final composed IPS after all writers.
- [ ] Verify formats, US/UK parity, CN strings, label lookups and help limits. Compare model and material pairs, effects, runtime layer priority and missing/duplicate paths case-insensitively. Check both detailed and simplified views.
- [ ] Run the adapted equivalents of every test in [README](README.md). Record skipped tests and changed baselines. Freeze a package and compare every installed file, applied module and patched NSO byte. Save compiler proof before cleanup. Rebuild after IPS changes, run the compiler's current check and audit the finished executable.

### Play before signing off

- [ ] Fresh profile and backed-up existing native slot. Load, hub → world map → deployment → battle → reward → hub, save, restart and reload. Exercise high-level units, gains at the cap, empty and full inventories and repeated unit switches. Capture the exact input, save state, crash PC, caller, logs, build and manifest on failure.
- [ ] Recruit each test unit with the corresponding boon on and off, below and at the requirement. Test the script and quest routes separately, including an already joined unit and clear-data carryover. Compare nine personal growth inputs and class bonuses with the displayed totals and an actual level gain.
- [ ] Check personal, class, learned and equipped rows before and after Prestige, reclass, reload and closing the menu. Cycle all class slots, including empty slots. Test Lyrah's human and dragon effects separately.
- [ ] Exercise both arrows from every pip, wrap, change unit, preview, confirm, cancel, reopen and reload. Test Bertrand, Orchel, Aurora, Eshmel, Solel and Castor. Check color, hair, class and mounted poses, cloth and particles in preview and battle. Check event isolation.
- [ ] Check Growth Method and both sliders, owned and paid blessings, Protect in both animation modes, Dual Wield after Fortuna rewind and Eishet riding. Check the original difficulty profile separately. Mark each case passed, failed or pending with evidence.

## 2026-12-19 · 131072 to native 1.2.0

Title `04007EF01F8AE000`, 2.0.5 WIP, branch `codex/native-1.2`. Old main `DB93B0125F4850601D61C3EDDE012F8EB2ECFE77` → native `BDE67CF40E0FE77113188F3AA9D01DD545C6B536`. Use the native overlay above 131072. The active ObeliskChamber profile is `mods`. Preserve `mods-131072` and the old `user/load` tree. Save compatibility across game versions remains unproven.

| What the first checks missed | What to repeat |
| --- | --- |
| A 50-second isolated boot passed before the world-map crash. Both level clamps still used x19, now scratch. | At 1.2 sites 0x6d7634 and 0x6d7650 the Unit is in x28. `test_level.py` poisons x19, follows level writes and unchanged paths, checks 255 EXP rows and all nine inputs for three gods on two layers. |
| An empty second personal row looked like a missing skill. A proposed display workaround left the underlying corruption. | Crash 0x16567e0 via 0x165dbe8. Job02 reused personal storage at +0x530. Move four class references to +0x550 and cover both cleanup paths. `test_status_slots.py` checks all four reads and both destructors. Retire the targeted row workaround. |
| Prestige and base appeared together on Aurora and Smyrnos while Jurah looked right. Names alone hid a tier-order error. | `registry.py` follows original occupants and keeps the second Aurora base adjacent. `test_tiers.py` exercises 90 pairs and overlay orders. Look for 引路明星 and a single upgraded personal. Preserve identity grants while excluding the forced-body marker on the three gods. |
| Lyrah's upgrade line was already equippable in the older mod. Reclassifying data left stale equipped copies. | `lyrah.py` puts all Puppet Strings tiers first, shows Beckoner’s Embrace on Avatar and keeps healing dragon-only. `lyrah_saves.py` migrated eight slots with reversible checks, preserving learned lists. Backup `lyrah-save-backup-yitfu1j9`. Inspect all saves before any new loadout migration. Never run a historical migration as a routine test. |
| A widening pass alone missed moved masks and custom code. | `check_recruits.py` checks the installed image, including 4,663 sites, eight moved Undying Stock masks, 132 additional masks and Gentler Burst. High IDs exceed 4095. Check the 32768 bound, table order and actual reads. |
| The scout table alone could not explain every join. | All 36 Part 1 rows across routes 1–9 match the mod. Anna requires Renown 10, Aurora one Solel’s Permission, Jurah and Smyrnos Renown 12 after audiences. Verify date, boon and placement checks. P2 Reliance adds support bonuses. Part 3 retains independent 1.2 Anna shop and god quest joins in Hub_000_P2 and Hub_000_Part3. Verify conditions and repeated joins in play. |
| Aurora's screen showed class-adjusted growths. | Compare main and P2 against the archived mod before adding Job. Aurora HP 45 + 15 = 60. `check_recruits.py` checks all four profiles and her nine totals. |
| All cosmetics greyed out despite a mock pass. Mock IDs equaled registry IDs. | P2 local +16 values 0–7 differ from registry 1859–1866. Scan by category, match pointers, start with an empty vector and test actual insertion, zero ownership, full bags and rollback. Eshmel alone has 垂耳头饰. |
| Direct setter tests passed while Bertrand skipped a pip. Personal bodies hid special dresses. | `test_wardrobe.py` now drives both shared arrows with and without a remap. Bertrand maps past/war/present to 3/5/4. Orchel retains a separate alternate. Dress preview takes priority over all six saved modes without erasing them. Clear it and verify the previous body returns. |
| Migration can silently replace assets or double up features. | Preserve native Change Appearance, expand the Salvation roster to 90, keep native shop/quest branches, and run the six-owner price rule once. Check the three detailed battle auras and their attachment bones alongside the main AssetTable. |

### Latest evidence

- Gameplay source through `d98bc9ad` including `49e0d99a`. Stage `review-abqu0qz7`, backup `before-update-pgrp2yy_` under that stage. The installed ZIP contained 1,679 files, 1,641 unique RomFS paths, 35 runtime modules, 32,628 records and 130,509 patched bytes. The final audit avoided 186 reserved sites and found both growth callbacks. Treat counts as comparison points.
- The player reported Bertrand's skip and the personal-mode preview conflict before these two fixes. **Pending in game** after them are both arrow directions, actual battle rendering, cancel/reload, Part 3 joins, high-level world-map transitions, and the remaining play checklist above. Emulation, archive checks and a current compiler result cover different risks.

### 2026-12-19 — Weapon and shield audit

The Silver Gauntlets grip receives color but the blue detail lies outside its mask. A port check that compares only the material files misses fixed accents already present in the source. Run [the UV and binding census](../design/weapon-accent-audit.md) and compare contrasting units. Art review is still open.

### 2026-12-19 — Theodora's cape

Check both the ordinary and interference hair override for every period. Static Blender passes on CD_022y across 26 poses per hair detected overlaps in 20 and 17 samples respectively before adjustment, zero afterward. Weighted tips are approximated. Check live idle, guard, mount, spinning attacks, transitions and original cutscenes. Stage backups must use a non-table extension and the BFRES dictionary builder must resolve to capework/resdic.py.

### 2026-12-19 — Empty Overblaze icon for added units

After installation run `python3 -B native12/check_blaze_icons.py` with the WSL environment from README. The installed selector at 0x190d7e4 checks Machine, Heaven and Underworld handles. 0x190d8ac selects from 0x21870a0. Slot zero is an empty string. The gauge renderer also has an empty fallback at 0x192d7e8. Check all playable Person forced skills, simultaneous grants and intended immunity, even if old bytes match. The previous mod also omitted types on Fortuna, Shenlo, Gilchris and Orpheus. Native 1.2 had 78 typed, 8 immune without a type and 4 for review. Confirm the affected UI pane and current save in game. Adding SID_冥府値 also grants SID_掌握バースト and requires a separate gameplay decision.

Theodora installation at review-08h2apbt, backup before-update-wwsekxo3, audit 20261219T095830408113Z-BDE67CF4.zip. 1,683 files and 1,645 unique RomFS paths. Runtime modules and patched bytes unchanged. Legacy user/load still matches the archived 131072 profile for AssetTable.

## 2026-12-19 — Divine battle outfits

- Compare personal, class and battle bodies together before accepting a design. A recolored class body missed the original ornaments and drape. Use blendwork/render_battle.py and test_divine.py with WSL Blender. Record body contacts against the unmodified personal rig. Weighted tips and type 2 colliders have approximations in the offline solver. Check attack cloth, hair and mounts in game.
- Native stage.py runs battle.expand after braids. Keep before-battle.bin.bak. Check the main AssetTable only, both +8 keys and labels on sheet 1, and the later CD_z07 override. The new models use CD_x04, CD_x07 and CD_x06, personal cloth and qualified class parts. Preserve all five mesh levels, BNTX dictionaries, texture hash pairs and the MATB blend tail.
- Keep both chooser enumerators in sync. Split the allocator at Start if adding PIDs exceeds the conditional branch window. Recheck the Model_Legend_RadialB branch and appearance body offset after relocation. test_battle.py checks short and heap strings, unchanged originals, signature RGB, mesh bounds and lit UVs. Rebuild the executable after changing either IPS.

### Battle footwear

Check feet, toe bends, instep straps, shoe soles and sound as a separate pass. A personal rig retains bare feet until the shoes are fitted. Match the class footstep tags on FWALT only. Use the existing foot, toe, knee and calf palette indices. Check the smallest LOD as well as the inspection model.

### Weapon and shield paint

Run native12/accents.py in stage.py after battle.expand. Compare mip 0 coverage from audit_accents.py with test_accents.py and painted.csv. Recheck 8×8 ASTC tiles, all mip levels, EM resolution independently of BC, existing CM slots without ChangeColor parameters and vice versa. Keep archive-only and newly generated paths distinct in layers.py and verify.py. Silver Gauntlets W5_004 had 2,614 fixed blue candidates before, none after. Test actual units in contrasting palettes. Gold metal and warm leather are deliberately outside the paint heuristic.

### 2026-12-19 — Battle outfit review in Change Look

The installed review-oa86xy_j passed the native audit after recompilation. Keep before-update-3o9k60ov and history/20261219T104635835154Z-BDE67CF4.zip. In Dagsion inventory on save 006, Kalla is in squad 5, Mars in 6 and Credna in 8. Use Change Look with the second row empty and cycle the third row through personal, special and class. All three special outfits and their footwear appeared. The captures in deliver195/native12/ChangeLook show the fourth row switching to Past on special. Verify that appearance setting separately after confirmation and reload. No previews were applied during this check.

Compare the back and side silhouettes too. Aurora carries the gown motif through the class split, Jurah reshapes the fan and Smyrnos carries his gold ornamentation into a fitted bodice. Mars and Credna still read as personal garments with added armour from the sides and back. Recheck how the belt, cloak and trim connect.

The body cloth survey missed Kalla's hair. Run Blender in background mode with --python-exit-code 1 -P blendwork/check_kalla.py to intersect HR_007 with individual CD_419a additions on CD_x07. Inspect the listed clips. Only W4 IdleLoop was found for 418FA, 312FA, 318FA and 338FA in this sample. The installed shoulder (6499) and jewel (2742) both intersected in all 49 samples. A separate study moved the plate out and the jewel to the sash. Both cleared all 49. Fan 3 and arm parts 40 and 9975 still had contacts in 4, 1 and 2 samples respectively on both versions. Use -- deliver195/native12/ChangeLook/CD_x07.bfres.zst to check that local study. It remains outside the pack. Check the actual weapon motion, cloth dynamics and other classes before accepting any refit.

### 2026-12-19 — Layered skirts and trains

Check each added garment against the body, personal dress, train and other added parts in the rest pose before checking movement. Kalla's CD_x07 kept the CD_007 train (Keep) unchanged. Part 3 from CD_419a was narrowed to 82% width and about 67% depth near the waist. Its intersections with the train and skin were already present without animation. The shoulder study changed neither surface. Inspect rear and side views to distinguish visible crossings from buried seams. The braid report counts hair contacts only. Weight transfer determines how a piece moves and provides no separation at rest.
