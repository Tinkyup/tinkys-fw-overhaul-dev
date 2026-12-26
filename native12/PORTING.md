# Tinky FW update port log

Start here with [HANDOFF §12](../HANDOFF.md#12-transition-checklist), the [build steps](README.md), the [first installation audit](AUDIT.md) and the [dev log](../out143/04007EF01F8AE000/CHANGES.md). The original audit is a dated boot snapshot. The counts below belong to the later 1.2.0 WIP.

## Carry this forward

Apply the [current outfit review rules](#outfit-review-rules) to every new battle look and every port. The older approval scores below are historical.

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
- [ ] Prove the merge lost nothing, with a check that does not share the merge's logic. Keep four copies (old game, new game, overhaul on the old game, stage) and run `python3 -B native12/audit_port.py` on their romfs folders. It compares every table value. Give a written reason for each `lost`, `missing`, `back`, `both changed` and `hidden by overlay` row.
- [ ] Compare messages by every attribute as well as the text: speaker, expression, motion, voice number, voice reference, condition and text style, in every language. Count the overhaul lines whose speaker differs from the overhaul's old file. The count must be zero. Also check lines the overhaul removed and labels the game had left blank. Text style numbers move between versions.
- [ ] Treat every fallback in a merge script (`next(iter(...))`, a default prototype, `else: keep native`) as a finding: log how often it ran and on which keys. Zero format problems does not mean the content is right.
- [ ] Play one added line of each kind on an added unit: level-up, skill-up, class change, recruit talk, gift, temple, training, world map, monthly chat, retreat. Check name, portrait and voice.
- [ ] Verify formats, US/UK parity, CN strings, label lookups and help limits. Compare model and material pairs, effects, runtime layer priority and missing/duplicate paths case-insensitively. Check both detailed and simplified views.
- [ ] Run the adapted equivalents of every test in [README](README.md). Record skipped tests and changed baselines. Freeze a package and compare every installed file, applied module and patched NSO byte. Save compiler proof before cleanup. Rebuild after IPS changes, run the compiler's current check and audit the finished executable.

### Play before signing off

- [ ] Fresh profile and backed-up existing native slot. Load, hub → world map → deployment → battle → reward → hub, save, restart and reload. Exercise high-level units, gains at the cap, empty and full inventories and repeated unit switches. Capture the exact input, save state, crash PC, caller, logs, build and manifest on failure.
- [ ] Recruit each test unit with the corresponding boon on and off, below and at the requirement. Test the script and quest routes separately, including an already joined unit and clear-data carryover. Compare nine personal growth inputs and class bonuses with the displayed totals and an actual level gain.
- [ ] Check personal, class, learned and equipped rows before and after Prestige, reclass, reload and closing the menu. Cycle all class slots, including empty slots. Test Lyrah's human and dragon effects separately.
- [ ] Exercise both arrows from every pip, wrap, change unit, preview, confirm, cancel, reopen and reload. Test Bertrand, Orchel, Aurora, Eshmel, Solel and Castor. Check color, hair, class and mounted poses, cloth and particles in preview and battle. Check event isolation.
- [ ] Check Growth Method and both sliders, owned and paid blessings, Protect in both animation modes, Dual Wield after Fortuna rewind and Eishet riding. Check the original difficulty profile separately. Mark each case passed, failed or pending with evidence.

## Native 1.2.0 release transition

**2026-12-21 · v2.0.6-native-1.2 · codex/native-1.2**. Use this checklist alongside the general checks above. [Current handoff, stage and rollback](../HANDOFF.md#12a-native-12-release-handoff). The dated entries below preserve earlier failures and abandoned designs. A check mark records evidence for this release only. Copy the checklist with empty boxes for the next game update.

### Baseline and packaging

- [x] Record title 04007EF01F8AE000, source DB93B0125F4850601D61C3EDDE012F8EB2ECFE77, target BDE67CF40E0FE77113188F3AA9D01DD545C6B536 and final gameplay commit 5ba47b62. The local v2.0.5 WIP input hashes to 87c8ec3b1233f5418fde6d55241aff91da043c023facd5988d18be98acba0860. Use the verified final stage for release reproduction.
- [x] Preserve the 131072 profile and the native stage separately. Capture previous manifests, savedata backups and compiler proof locally. Compare the packaged files to the installed manifest, including all 49 USen/EUen pairs and license. Limit release differences to the two player documents.
- [x] Run the installed audit. Count 35 IPS modules, 32,763 writes, 131,049 patched bytes and 1,730 unique RomFS paths. Check reserved sites and both compiled callbacks. Check branch targets, hook contexts and pages with check_pointers.py. Preserve its changed-context and landing report for manual review on every port.
- [ ] On the next game version, rebuild the overlay and recheck every changed landing, source and fallback. Compare the first boot with a full hub, map, battle and save cycle. Keep old saves isolated until cross-version behavior is established.

### Data, commands and wardrobe

- [x] Rerun the native growth, level, blessing cost, skill slot, Prestige, outfit, wardrobe and recruitment checks. Evidence includes 54 growth cases, 36 blessing prices, both status destructors, 90 Prestige pairs, 90 wardrobe entries and all 36 Part 1 scout rows. Keep the P2 and runtime order checks separate.
- [ ] Check all three growth methods and both sliders after reload. Cross the map level cap, compare the nine growth inputs, test all six free blessings on successive turns and maps and confirm paid prices. Retain native spell and support acquisitions.
- [ ] Verify Lyrah’s tiers, Avatar and dragon healing on a new save and backed-up native slots. Check Prestige and class rows through repeated unit swaps. Inspect the Overblaze gauge for Fortuna, Shenlo, Gilchris and Orpheus. check_blaze_icons.py still reports 78 typed, eight immune and four for review. Avoid assigning new types without a design decision.
- [ ] Exercise Part 1 eligibility boundaries and Part 3 Anna shop and god quests independently. Check Protect with both animation settings, Dual Wield in both orders and two spells after rewind, Backstab visibility, Answerer’s Cry and Eishet riding.
- [ ] Cycle both wardrobe arrows and all six modes, Bertrand’s periods, Orchel, Eshmel’s accessory, zero ownership, full inventory, Extra priority, cancel, clear and reload. Compare Theodora’s two braid variants against her cape. Check the native Salvation reward and avoid duplicate body tags.

### Models, weapon colors and movement

- [x] Compare the complete staged model and material payloads with the fitted exports. Validate all five detail levels, emission, texture references, weights, both effect joints, 18 pose samples each and short and long aura names. Mars has 35,323 triangles, Credna 29,432 and Kalla 44,241. Use the current export layout instead of assuming fixed armor indices at the end of each mesh.
- [x] Check 122 handle-mask bindings, the Silver Gauntlets regression, Silver Shield neutral accent, Ice Mirror center and eight petals and Star Spear’s four emitters and twelve color keys. Compare with the signature weapons and inspect the optional color override separately.
- [x] Preserve the CD_x07 FWALT quiver suppression, HR_x07 model, shadow and material. Check AssetTable field 4 only for the hair change and preserve the demo and theater exclusions. Run `python3 -B native12/kalla_braids.py --review` followed by the [braid check](#2026-12-21--kallas-battle-braid-tips). Verify both tips, the lifted left edge, ten inlays, both garment linings and the ankle seam. Recheck the fitted shoulder vines and garlands in motion.
- [ ] Compare Kalla’s original, class and battle views while turning and drawing the bow. Watch for the old quiver, pink side panel, shoulder gap, braid clipping, train contraction, leaf spacing and clasp duplication. Inspect Mars’s mantle through recovery, sword clearance, sheath visibility, sun rim and unlit sandal stripes. Inspect Credna’s hood, left shoulder, studs, torso glow, flexible rear diamonds and axe idle in The Eternal.
- [ ] Use two contrasting unit palettes and outdoor and indoor lighting. Verify the Silver Shield in mounted combat, Ice Mirror from both sides, Star Spear bloom and the three aura attachments. Apply the full outfit review rules below and retain unresolved motion contacts until observed in game.

### Release verification

- [x] Release ZIP SHA-256 `92c7a3a0035ed9d7871cd98e2c25941b178f4db4f6e98adae53a498af141c0d8`. Archive integrity and all 1,766 non-document files matched the audited WIP. Local proof is in `deliver195/native12/history/20261221T045724605988Z-BDE67CF4.zip`.
- [ ] For any future replacement, download the published asset, compare SHA-256 and tag target, and record the previous digest, backup path and install implications. Keep unrelated branch work and private studio inputs outside the release ZIP.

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

The installed review-oa86xy_j passed the native audit after recompilation. Keep history/20261219T104635835154Z-BDE67CF4.zip; before-update-3o9k60ov went to the Recycle Bin on 2026-12-26 (one backup at any time). In Dagsion inventory on save 006, Kalla is in squad 5, Mars in 6 and Credna in 8. Use Change Look with the second row empty and cycle the third row through personal, special and class. All three special outfits and their footwear appeared. The captures in deliver195/native12/ChangeLook show the fourth row switching to Past on special. Verify that appearance setting separately after confirmation and reload. No previews were applied during this check.

Compare the back and side silhouettes too. Aurora carries the gown motif through the class split, Jurah reshapes the fan and Smyrnos carries his gold ornamentation into a fitted bodice. Mars and Credna still read as personal garments with added armour from the sides and back. Recheck how the belt, cloak and trim connect.

The body cloth survey missed Kalla's hair. Run Blender in background mode with --python-exit-code 1 -P blendwork/check_kalla.py to intersect HR_007 with individual CD_419a additions on CD_x07. Inspect the listed clips. Only W4 IdleLoop was found for 418FA, 312FA, 318FA and 338FA in this sample. The installed shoulder (6499) and jewel (2742) both intersected in all 49 samples. A separate study moved the plate out and the jewel to the sash. Both cleared all 49. Fan 3 and arm parts 40 and 9975 still had contacts in 4, 1 and 2 samples respectively on both versions. Use -- deliver195/native12/ChangeLook/CD_x07.bfres.zst to check that local study. It remains outside the pack. Check the actual weapon motion, cloth dynamics and other classes before accepting any refit.

### 2026-12-19 — Layered skirts and trains

Check each added garment against the body, personal dress, train and other added parts in the rest pose before checking movement. Kalla's CD_x07 kept the CD_007 train (Keep) unchanged. Part 3 from CD_419a was narrowed to 82% width and about 67% depth near the waist. Its intersections with the train and skin were already present without animation. The shoulder study changed neither surface. Inspect rear and side views to distinguish visible crossings from buried seams. The braid report counts hair contacts only. Weight transfer determines how a piece moves and provides no separation at rest.

### 2026-12-19 — Native 1.2 battle outfit review

Review stage `review-_4kdcqgj` uses build BDE67CF40E0FE77113188F3AA9D01DD545C6B536 and v2.0.5 WIP input SHA-256 87c8ec3b1233f5418fde6d55241aff91da043c023facd5988d18be98acba0860. Keep review-oa86xy_j, before-refit.csv and atelier-before-refit. The old live screenshots in ChangeLook establish the original faults. Offline renders in Refit approximate head materials and lighting. They do not establish the game's outline, cloth simulation, effect color or particle placement.

This first review used lower thresholds. The [current rules](#outfit-review-rules) supersede them.

1. Concept requires 90/100 and at least 80% in each category. Score personal identity out of 30, divine class construction 30, integration 25 and all-angle visibility 15. Missing or floating required pieces fail regardless of total. Compare personal, class and special using Aurora, Jurah and Smyrnos as controls. Mars, Kalla and Credna initially scored 85, 74 and 91. Revised four-angle studies scored 93, 90 and 94 before final seating adjustments.
2. Construction requires no exposed gaps or crossings in eight angles and in idle, attack and recovery, no new degenerate or reversed faces, correct weight and tangent frames and a fastener surface within 3 mm. Record buried seams separately. Test the staged files after packing. Use native12/test_battle.py and Blender with --python-exit-code 1 on blendwork/test_divine.py and blendwork/check_kalla.py. The first Blender survey approximates cloth tips and type 2 capsules and reports contacts across layers. A successful exit verifies the comparison ran. It does not certify clearance. Recheck primary and fallback animations in game.
3. Style requires 9/10 on each outfit and a live comparison for final approval. Check the scale and readability of emblems, fabric shading, line weight, cut, clasp and cuff placement, shoes and signature weapon effects. The first studies scored 7, 6 and 8. The revised studies scored 9, 8.5 and 9 before gilding Kalla's crossed laces. The construction critic also caught the unchanged tangent frames on reshaped feet. The same rotation now runs on skin and cloth.

The earlier braid check passed even when the chest flower touched the moving bodice in all 49 poses. Interpolate local hip and spine weights on the personal mesh and lift the upper petals over the laces. Check the two ornaments against both skin and personal dress as well as hair. Preserve the trained skirt's own weights by sampling the fan and peplum on matching rings. The open fan omits 23 donor cap triangles. In Blender the nearest rest surfaces were 2.21 mm at the shoulder and 2.78 mm at the flower. The personal trim still enters the peplum at the waist. Inspect that seam at close range.

Final offline review of Refit/final0.png, final1.png and final2.png (eight views each) gave Mars 93, Kalla 91 and Credna 94 for concept and 9/10 each for style. The static construction review passed. Test the underside of Kalla's raised shoulder with the arm lowered, Mars's sun medallion brightness and Credna's upper-arm guards in motion. The local pose experiment approximates the head transform and separates some hair decorations. It cannot substitute for a live capture.

The staged assets passed the default 49-pose gate and `-- --extended` (224 samples across 418FA IdleLoop, IdleStart, IdleDLoop and IdleDStart). These sample sets overlap. The optional `-- --stress` check failed on generic 998FA and 999FA AttackS1, AttackS2 and AttackSC. Across 108 samples, two had braid to shoulder contacts, both in 999FA AttackSC, 20 had hair to fan, one hair to part 4862, 13 train to fan, four train to peplum, 25 body or dress to shoulder and four body or dress to flower. Counts overlap. The Blender survey uses 131072 animation data. The 418FA W4 directory has no corresponding attack clip. Verify the game's fallback selection before attributing these results to Kalla in combat. Live acceptance remains open. The dry run differed only in the three model files and CHANGES.md. No IPS change.

### 2026-12-19 — Centering Mars’s sun mantle

Check the back independently of the diagonal front wrap. The old cut shifted the hem 0.105 model units sideways at full taper and varied the height by −0.38 times the lateral coordinate. The texture also sheared the disk. Keep the center fold on the spine, taper both wings evenly and put the outside folds behind the arm blade. Check the disk on the packed asset from directly behind.

Run `blender -b -t 3 --python-exit-code 1 --python blendwork/check_mantles.py` in WSL. The survey uses approximate cloth and 131072 animation samples. It asserts the cape stays clear of the guard and reports the other pairs separately. The old cut hit the guard in 14 of 35 AttackC samples and 27 of 27 IdleLoop samples. The new cut had no cape to guard contacts across 164 samples of 420MA W1. The wrap met skin in 11 of 35 AttackC and one of 32 IdleDStart samples. Cape and chest layers meet skin even at rest. Inspect those attachment areas in motion before approval. Credna’s 414MA W3 survey cleared all four pairs in 154 samples. See Motion/mantles.log.

### 2026-12-19 — Kalla’s shoulder and live 1.2 playtest build

Use Jurah’s removal of the white collar as the comparison. Decide which personal pieces the class replaces before layering armor. Remove component 209 from the battle dress alone. Require whole faces and verify the five removed counts of 2504, 2316, 1952, 772 and 300 against the next update. Sample the exposed shoulder skin for weights. Keep the Apsaras leaf, crossed laces and chest flower. The fasteners are within 2.65 and 2.79 mm of their respective surfaces at rest. The 636 leaf triangles preserve the class UV mapping after atlas scaling. The dark reverse shows at three-quarter angles. Check its lighting with the bow arm lowered.

Motion/idle.log and extended.log show no targeted contacts in 49 and 224 overlapping idle samples. Motion/stress.log still fails the generic bow attack check. In 108 samples the braid to shoulder and body to shoulder counts fell from two and 25 to zero. Hair still meets the fan in 20 samples and part 4862 in one. The train meets the fan in 13 and the waist trim in four. The body or dress meets the flower in four. The rest dress to waist trim seam has 465 overlapping triangle pairs. The separate hair and body solver approximates cloth. A speculative shared head alignment gave different results. Confirm the actual 1.2 fallback clips and live movement before treating these figures as visible clipping or full clearance.

The three reviewers used eight offline angles per unit from Motion/final0–2.png. Concept scores for Mars, Kalla and Credna were 94, 92 and 94. Style was 9/10 each. Static construction passed. Mars and Kalla remain open for motion approval. The 10-second rotations approximate heads, materials and light. They do not show in-game particles. Test signature weapon effects separately from the verified material colors.

Stage `review-0_p714nd` used the preceding checked stage for unchanged files. Include optional RomFS entries and verify every ledger digest before packaging. Archive SHA-256 da8057c0f7065964017bd45d8527a74ab609476722fd7696c483403744db79c2. Native update from before-refit.csv backed up to before-update-ipy7wjd4 and changed only CHANGES.md and the three private battle models. The live audit matched 1765 files and 35 IPS modules. No recompilation. Restart confirmed version 1.2.0. The owner selected offline views after short keyboard inputs failed to progress past the title demo. Save 006 and the updated Change Look previews remain unchecked. Earlier ChangeLook screenshots predate this fit. The game was closed at the title screen.

## Outfit review rules

Effective 2026-12-19. Assign independent concept, construction and style reviewers. Give each the same packed model, its hash, the owner's references and the corresponding personal and class outfits. Compare the changes against Aurora, Jurah and Smyrnos. Score each outfit separately. The earlier Mars, Kalla and Credna scores fall below these thresholds. Reopen them before approval.

1. **Concept** requires at least 95/100 and 90% in each category. Keep the breakdown for personal identity (30), divine class construction (30), integration (25) and readability across angles (15). For integer scores the minima are 27, 27, 23 and 14. Specify which original pieces the class design replaces. Reject an unchanged class silhouette with personal parts simply stacked on it.
2. **Construction** requires intact topology, weights, tangent frames and seams across all five detail levels. Check for new reversed or degenerate faces, self-intersections and detached pieces. Check both sides of fittings and require anchors within 3 mm at rest. Inspect raised legs, lowered arms, shoulder bends, braid travel, train folds, idle transitions, attacks and recovery. Every unexplained contact blocks approval. Record the pair, clip, frame and a close-up. A hidden seam needs geometric evidence before exclusion.
3. **Style** requires at least 9.5/10 per outfit. Compare shapes, materials, line thickness, shading, ornament size, embroidery edges, fasteners, footwear and the glow and particles of the signature weapon. Review the game view and the close-up independently.

Require eight evenly spaced full views, eight waist close-ups, unobstructed hip profiles, shoulder and footwear details, and movement evidence. Record the file or frame for each finding. A single visible crossing, exposed lining sliver, clipped motif, stray feather, folded-back panel, detached piece or broken trim vetoes the revision regardless of score. Missing evidence stays open. Recheck all three reviews after a change. Report static and motion decisions separately. Offline poses approximate the solver. Verify game animation selection, collisions and effects in Change Look and battle before final approval.

### 2026-12-19 — Kalla waist regression

Withdraw the previous static approval. The owner spotted a level strip across the clasp and feathers through the embroidery. The old checker allowed dress contact with the peplum, omitted fan against peplum and missed a small rear lining shard. The stricter LOD 0 bind test rejects the installed stage with 465, 11 and 3 triangle pairs respectively. These counts measure intersections, not the number of visible defects.

Run `bash blendwork/study_kalla.sh` from the repo root in WSL. It applies `blendwork/kalla_waist.patch` to isolated copies under deliver195/native12, builds a private CD_x07, checks the packed geometry and runs all three Blender surveys. A nonzero exit is expected while motion fails. For a different model run `blender -b -t 3 --python-exit-code 1 --python blendwork/check_kalla.py -- MODEL` and repeat with `--extended` and `--stress` after MODEL. Validate the source component IDs and donor fan triangle order again on a new dump. The targeted rear seam test covers fan triangle 1739 against 3184–3186. It cannot certify the entire fan against itself.

The offline study removes complete sprigs and stems with the ruff. The five removed face counts are 5892, 4251, 3128, 1259 and 516. It seats the clasp in a curved rim, recesses the rear lining and tapers the petal embroidery. In deliver195/native12/Waist, compare before7 with curve7, curve0–7, clear2/6 and look0/4. The waist alone improved from 67/100 and 5/10 to 96/100 (29, 29, 24, 14) and 9.5/10. All 21 bind checks cleared. This is a **motion rejection**.

The high side curve hides the white train but worsens dress to peplum contact from 5 to 15 of 49 idle samples and 10 to 24 of 108 generic attack samples. Inspect the 318FA raised leg and 418FA rear petals. Fan to peplum contacts occur in 15/49 idle, 1/224 extended and 15/108 attack samples. The 418FA extended run also reports 11 dress to peplum and 102 skin to fan samples. Confirm which contacts are visible. Track the upper fan and rim weights relative to the moving train before changing the resting height again. No live test or deployment of the study.

### 2026-12-19 — Mars, Credna and Kalla offline refit

Run `bash blendwork/study_kalla.sh --all` on the native 1.2 baseline. It applies `kalla_waist.patch` then `battle_fit.patch` under deliver195/native12 and uses `native12/test_battle.py --models`. The three packed models rebuilt byte for byte in kalla-study-ruimD8ks. See Clasp/new.sha and Clasp/Three battle outfits.mp4 for the offline turntable. Fit and Edge are rejected intermediate builds. Preserve source 2f2ffbf6 and live baseline review-0_p714nd. Check the current personal and donor component IDs, mesh order, original face counts, final two 1,600-triangle panels, camera scale and the waist pattern before reusing on a different dump.

* Mars CD_x04 5186dd4f144d6243dea458e6d3928c274877f0dcc8df3ae9baaebb47efcc42f8. Ease the folded mantle around the sun, reshape the bracer, sweep the rear shoulder rim past the locks and tuck the sash under the shoulder. Compare arm04, arm02 and arm00 in Fit, Edge and Clasp. Moving the shoulder alone cleared 494 hair to upper armour intersections but missed 114 hair to sash intersections. Both tests now return zero at rest. Static concept 96 (29, 28, 24, 15), style 9.5. Inspect the exposed lower sash corner above the red belt in arm07 and the tiny colour lines at the silver plate seam. The remaining cape to shoulder count dropped from 107 to 22 triangle pairs at rest. Cape to skin still has 172 pairs. Both pairs register during all 164 motion samples. Check their visibility and the forearm during AttackC. The sash no longer touches the pendant in the sampled poses. Its contacts with the torso occur in 19 samples.
* Credna CD_x06 531fcd4069c2790d6bf0e2635645e7731ebb6f58357b63179a9626ade4dd9924. Fit the chest to the robe, inset the sleeves, bring each badge within 1.79 mm, tuck the hem beneath the hip plates and lap the left plum panel over the opening. Compare hip20 and hip21. The old seam exposed 120 rays per angle. All 930 sampled rays now hit cloth. Static concept 96 (29, 29, 24, 14), style 9.5. Inspect the last bead at the clasp in hip21 and hip27. All 16 rest pairs clear. In motion the sleeve and badge, chest and coat, and plates and coat touch in 154/154 samples. Determine which contacts show through.
* Kalla CD_x07 b09a861e9e30afb8fc7d4f62337e2eacf9a3b0527202d379f8828e3fb6f85f2d. Blend hip and train weights, lower the front quills and move the train blossoms closer to the white fabric. Static concept 96 (29, 29, 24, 14), style 9.5. All 21 rest pairs clear. Check the apparent attachment of the shoulder leaf at arm10 and the projecting edge and pinched petal in Fit/318FA1 and Fit/418FA4. Fan to peplum contacts fell to 0/49 idle, 0/224 extended and 1/108 generic attack samples. Skin to fan still registers 70/224 extended samples, hair to fan 26/108 attack samples and train to fan 12/108.

`blendwork/check_outfit_details.py` checks Mars's hair at rest and casts rays through Credna's former opening from the front and 45 degrees. Confirmed it rejects Fit and Edge. `blendwork/check_mantles.py` now checks 10 Mars pairs and 16 Credna pairs, records example faces and centroids and finishes both characters before failing. Review the generated *.check logs. Blender samples approximate cloth settling. Hidden contacts require proof before exclusion. Static scores cover offline renders with approximated lighting, heads and glow. Construction remains blocked for all three. No approval for game animation, collision, particles or deployment.

### 2026-12-19 — Seat the high shoulder and check the entire sash

Run `bash blendwork/study_kalla.sh --all` from the repo root. The Seat/fit.sha models matched kalla-study-KL260P2p. Start from e4b1a970 to recover the previous study. Preserve review-0_p714nd. Use the same camera for class, preferred and revised shoulders (Seat/Compare.html). Inspect waist folds in both obliques. An edge-only fix removed the gold barb yet left the middle of the sash outside the belt.

* Kalla's Apsaras petals follow Jnt_L_Arm1Twist. Keep the fitted support before the 1,792 waist triangles. Check 16 points on each mounting ring against a 3 mm limit. All 27 rest tests passed. Peak gaps were below 1.68 mm at the arm and 1.84 mm at the leaf. Hair intersects the leaf in 12/49 idle, 0/224 extended and 19/108 attack samples. The support touches hair once in attacks. Review 312FA, 998FA and 999FA, the train and fan. These are offline approximations.
* Mars's chest panel rolls under both folds across its width. The cape still contacts skin and shoulder at rest (172 and 22 triangle pairs) and in all 164 samples. Credna's hip plate anchors are within 0.18 mm of the lining and 0.75 mm of the outer plate on each side, zero bind contacts in the tested pairs. Review coat and chest in the 154 motion samples. Inspect each flagged layer for visibility.
* Concept scores for Mars, Kalla and Credna were 97, 97 and 96. Each scored 9.5/10 on static style. Construction cleared the stills only. Motion remains blocked for all three.

### 2026-12-19 — Mars's Blade palette and waist emission

Use 6dc42e6a for the previous offline fit. Rebuild via `bash blendwork/study_kalla.sh --all`. Seat/new.sha matched kalla-study-eNCmXkao. On CD_420a verify the UV islands of bracer pieces 4, 343, 123 and shoulder pieces 1200, 1277, 1561 before restoring their original BC and CM channels. Check the actual Mat_Dress shader and CD_x04_CM slot. Read the AID_マーズ palette from the main AssetTable. The unit row supplies A85643, 772B2B, 344C64. The FWALT body row has zeroes. The preview approximates the first two channels and the light response. Check the in-game result separately.

Inspect the base underneath emissive surfaces. The shared W1_020 glow passed the earlier emission tests even when a crimson override coloured all 554 lit waist texels red. Exclude those inlays from the override. Verify the whole glow map remains byte-identical. Run `python3 -B blendwork/check_mars_palette.py <study>/CD_x04.bfres.zst` after packing. It rejected Seat/beforelight.zst and passed the revised model. Recheck the hip UV footprint, class mask, 5 LODs and 12 mips against each new source. Review Kalla's hair and Mars's cape and sash separately. Mars's chest panel still registers torso contacts in 22/164 sample poses.

### 2026-12-19 — Comparing the original and battle outfits in motion

Reproduce with `bash blendwork/study_kalla.sh --all` on the 1.2 inputs. The rollback point is a8babd55 and the previous study is Seat/new.sha. Motion/new.sha matches kalla-study-RsbEr8ki. Keep the live review-0_p714nd tree separate. The offline comparisons in Motion/Compare.html use the original 004, 007 and 006 on the left and x04, x07 and x06 on the right. Keep cameras and lighting matched through eight angles. Face, color, glow and hair shading are approximations. A 360° spin shows the rest pose only.

* Before inspecting braids, reconstruct HR_007 against CD_x07. The hair skeleton skips the root translation and neck chain. Independent playback placed the head at the spine. Verify every stored inverse bind and match the head, clavicle and upper spine displacement before settling the simulated chains. Recheck the bone names and matrices at the next update. Counts with independent hair playback are not comparable.
* Refit tangent frames for all five levels of detail and normalize again before packing. Repeated ten-bit packing drifted beyond the unit vector tolerance on Kalla. Test the packed output with native12/test_battle.py. Keep the original tolerances.
* Mars needs the five gold stud islands 1024, 1657, 2355, 3015 and 3628 to follow the five tabs. Look behind the gold wristband, then check the full flame tip from the front. Moving the entire cuff compressed the blade. Verify both ends of the baldric and retain the cape centerline. Kalla needs a broad high leaf, a seated support on the upper arm and a clear braid. Check Credna's inner lining and outer hip plate separately, plus both sleeve badges.
* The rest checks passed. The 3 mm support limit was retained. Credna's badges measured 1.97 mm and hip anchors 1.76 and 0.75 mm. Review 164 Mars poses and 154 Credna poses. For Kalla run the 49 regular, 224 extended idle and 108 stress samples separately. The sets overlap.
* Motion still blocks deployment. Review Mars's robe and hip armor in the deep lunge (Motion/post4204.jpg), Credna's ornaments and hip bending (post6174.jpg), and Kalla's train and petals (post7156.jpg). These projections approximate hair. Use the Blender report for braid contact. Keep static reviews distinct from motion approval. No in-game test of this revision.
* In kalla-study-RsbEr8ki Kalla's leaf cleared her hair in both idle suites. The stress suite flagged hair against the leaf in 10/108 poses and against the support in 3/108. One extended idle pose still had skin against the fan. For Credna, check plates against coat in 16/154 poses. For Mars, check cape against shoulder in 27/164. These are per-pair counts and can overlap.

### 2026-12-19 — Apsaras right wing and idle clearance

* The owner replaced Kalla's left plate with the Apsaras right wing. Keep character motion fixed. Compare with fa0b3aa4 and the original meshes under deliver195/native12/Clearance/originals. The offline study uses blendwork/battle_fit.patch after kalla_waist.patch. Run bash blendwork/study_kalla.sh --all. Output kalla-study-9mobqnOU matched Clearance/new.sha for all three packed files.
* On CD_419a the right wing shares group 253 with the collar. Separate the twelve UV islands, retain 453 faces, bridge both cut boundaries with 13 faces, and verify winding, UV correspondence and the R_Arm1Twist binding in blendwork/check_kalla.py. Leave the gold rim clear of the peplum texture padding. Check both support rings against the existing 3 mm limit. The largest sampled gaps were 1.31 mm at the arm and 1.57 mm at the wing, rounded up. Neither the wing nor its support hit the hair. Review the thin root in Clearance/Kalla-Wing.png. The style reviewer flagged the narrow attachment before the mount was widened.
* Preserve Kalla's native train weights below the knee. Giving the hem the fan's weights exposed a strapped lower leg through the white train, even in poses that passed the panel checks. The construction reviewer confirmed coverage again in Clearance/post70.jpg and post775.jpg. Check these views independently on every port. The tests measure specific pairs and approximate cloth motion. They cannot certify the whole costume.
* On Mars, move the cape fold and shoulder on a common hinge and keep the blade clear when easing the cuff. On Credna, use the apron pivot for the clasp, chain and tabard. Check normals after any chest adjustment. A local crease cleared the sleeve but failed native12/test_battle.py. The symmetric adjustment passed.
* Body vertices, body indices at five detail levels, joint names and bind data matched the previous study. All 23 sampled animation files matched the reference clips. The offline build passed the material, palette, body and rest checks. The idle checks passed for Mars (129 samples), Credna (119), and Kalla (49 regular and 224 extended with overlap).
* Deployment remains blocked. Count distinct frames within each clip, since multiple pairs can fail together. In stress.check Kalla still has seven flagged samples out of 108. Inspect 998FA AttackS1 frame 12 and AttackSC frames 132, 144, 156, 168, 192 and 204. The remaining pairs involve the skirt, train, hip layers or skin. In mantles.check Mars still has 32 of 35 AttackC frames flagged, including cape against skin in 28 and against shoulder in six. Credna has 16 of 35 flagged, all with plate against coat and 12 also with badge against coat. Keep the original poses and thresholds. No runtime approval.

### 2026-12-19 — Kalla wing attachment

* A small support can pass the 3 mm ring test while appearing disconnected. Review Clearance/Kalla-Wing.png against Clearance/gold/wingview.png and wingback.png. Inspect the underside in the rear view and the join in the forward quarter view. Preserve her cords, braid path and actual Apsaras right wing.
* Run bash blendwork/study_kalla.sh --all. The 540-face gold and teal fitting wraps the right upper arm and extends a lip over the stem. Its six swatches occupy a free strip above the peplum in the second atlas half. Keep the fitting on R_Arm1Twist. Check the closed shell, five contact pairs and all five seating points in blendwork/check_kalla.py. The worst sampled lip and foot gaps were 2.48 and 2.81 mm respectively, rounded up.
* The three packed files in kalla-study-A2bMiKtk matched Clearance/gold. The wing, support and fitting passed all three suites. This remains offline. The attack vetoes from kalla-study-9mobqnOU still apply.

### 2026-12-19 — Kalla rear petals

* In 998FA AttackS1 frame 12, the rear petals crossed the strap on the right leg. Fade the thigh influence before the waist and exclude the last 9 × 113 peplum vertices. Confirm no belt, train or body weights change. Compare the 135 changed fan weights with Clearance/gold.
* Repeated the full study with the candidate patch in Clearance/fan.patch. All three packed files matched kalla-study-dGcTeOS8. AttackS1 cleared and the dress against fan count dropped from seven to four. Six AttackSC frames still fail, including 144 and 168 where some individual triangle counts increased. No idle or wing failure. Inspect the knee, rear train and belt before deployment.

### 2026-12-19 — Fit Credna's lining beneath the left rear hip plate on recovery

* Ease the coat lining toward Spine1 at the left rear anchor. AttackC frames 192 and 198 cleared. Fourteen of 35 attacks still flag plates against coat, twelve also flag badges. All 119 idle samples passed.
* Combined offline check in kalla-study-XkzcwVNd. All three packed assets matched Clearance/sleeve0. Maintain the attack veto.

### 2026-12-19 — Ease both Mars cape folds to clear the forearm guard in the backswing

* Use a symmetric curve with the centreline fixed. Attaching the lower cape directly to the arm increased cape against skin contacts. The new curve clears the guard at frames 48, 54, 60 and 66. The last still has a skin contact. All 129 idle samples passed, 29 of 35 attacks remain flagged. The peak cape against skin triangle count went from 806 to 811.
* Combined offline check in kalla-study-XkzcwVNd. All three packed assets matched Clearance/sleeve0. Maintain the attack veto.

### 2026-12-19 — Kalla's Apsara sleeve and cape, fastened to her necklace

* Preserve the joined CD_419a wing, folded cape and gold leaf chain. They share a shell in Dress group 253. Use the retained UV islands in blendwork/battle_fit.patch and close both cut rims. Fit the wing to the clavicle and spine. The arm carries the sleeve. Keep the right wrist flare and bracelet from PartsA separate from the long streamer. Refit the elbow before appending the sleeve so skirt weights never reach the cuff.
* Remove the old feather ruff, sprigs, right wraps and raised back appliqué only from CD_x07. Verify complete group cuts at every LOD and keep the necklace. Close the centre slit on both surfaces. The rolled gold and teal band has two bead connections and a lower catch on the sewn seam. Measure against the actual beads, back seam and cape separately at every sample. Checking the nearest point on the entire dress can hide an unseated shoulder.
* Recheck CD_007 gold from the packed base material. Median necklace RGB was 228,189,126. Preserve engraving and check the cuff separately after compression. A single colour adjustment for both parts left the cuff brown. Measure rose borders from the pleated rim on both faces, including the sloping bell. Check atlas space before adding any new islands.
* Rebuild with bash blendwork/study_kalla.sh --all. Compare with original and battle turns under identical lighting, including a direct side and rear quarter view. Study kalla-study-MfECmCAA cleared all four 3 mm fastening checks, 49 regular and 224 extended idle samples. Kalla still flagged 42/108 bow attacks, Mars 29/35 and Credna 14/35 AttackC. Keep these offline until attack checks clear. Do not edit animation, hair or body to pass them.

### 2026-12-19 — Compare the three divine outfits and refit the skirt

* See design/divine_battle_outfits.md for the six comparisons. Isolate both donor and original by connected component, verify UVs again on the packed model and compare against the character's original under the same light and lens. Count rear hems independently of the front slit. Keep the signature colours, skin, bones and character motion unchanged.
* Kalla needs the original downturned leaves projecting behind the crossed straps, with a visible gap to the winged cape. A flattened row along the gold rim lost this silhouette. Check both sides of the leaf root, the gap in profile and the studs separately. Keep the white lining shorter than the turquoise hem around the full turn.
* Rebuild the silk at every LOD. A welded mesh can still have invalid shading. In the first closed version the inner and outer rims shared UVs and opposed normals. Split the rim vertices, give them an explicit UV strip and preserve equal weight bytes across the seam. Check for collapsed UV triangles and test the lining against skin as well as petals and waist.
* First packed review in kalla-study-bLDsexzX. The concept review found missing diagonal embroidery. Close views found a tip under the opening, the red sash exposing a gold fleck and a purple line across the Eternal inlay. Trace a visible pixel to the actual surface and UV island before changing any material. That iteration passed the idle checks and failed attacks. Use bash blendwork/study_kalla.sh --all again after any revision.

For battle outfit fitting, compare the same decoded attacks before and after every change. Count both affected samples and intersecting layers. Mars and Credna each cleared specific guard contacts with no drop in total flagged frames because the cloth still crossed in those same samples. Keep the per-layer breakdown and check peak counts too. At Kalla’s 998FA AttackSC frame 192, the sleeve to fan count rose by one despite fewer sleeve to arm failures overall. Recheck the five levels for face flips and unchanged personal geometry before reviewing the turntables.

### 2026-12-19 — Compare each moving surface before accepting a fit

* Keep an unchanged copy of the packed candidates and the clip list. For each pose compare individual face pairs before counting frames. A smaller number of contacts hid a hard crease in Mars’s cape in 420MA AttackC 174, and on Kalla’s centre strap in 418FA IdleDLoop 120. A change that introduces a fold during idle must be rejected even if the attack summary improves.
* On the four edited surfaces weld the reference by bind position at 1e-5 m. Exclude faces sharing a welded vertex from the self-intersection comparison. Compare candidate and reference in the same pose. Check for new nonadjacent pairs by face ID. Hold area ratios to 0.75–1.33, normalized face normal dot products to at least 0.85 and adjacent normals previously above 0.75 to above 0.50. Check the actual packed four weights and indices. Trim distant tails of any displacement so neighbouring seams stay together.
* Protect the 18 cuff return faces from collapsed UVs. Verify the two banks, winding and gold swatch on all five packed detail levels. Check the seam and both beads independently of the cape catch. Keep the projecting leaves clear of the winged cape, back straps and visible waist trim.
* Run bash blendwork/study_kalla.sh --all. Retain the failed poses and inspect the largest intersections. Compare 420MA AttackC 156 for cape against skin, 414MA AttackC 162 for coat against plates, 998FA AttackSC 144 and 192 for the skirt, and 999FA AttackS1 36 for sleeve against braids. The 9leqY0L3 study is for offline review. Existing motion failures still block staging.

## Checking battle outfits in the native 1.2 game

* For a requested WIP test only, use native12/stage_battle_preview.py with the reviewed study directory, package.py, update.py with the stage's before-manifest.csv and --install, then audit_live.py. Verify the three packed hashes and the changed paths. Save a separate copy of the live saves first. WIP permission does not change the strict release criteria.
* Check Change Look in save 006 at Dagsion when available. For real battle motion without touching the player's save, run native12/preview_combat.py and launch the executable from inside its disposable directory. Let the title loop enter the automatic class battles. Keep the local JobIntro.bin and copied saves out of the pack. Confirm the live JobIntro.bin remains original to the mod. This checks the renderer, weapon effects and posed equipment but cannot confirm selector state or persistence.
* Check real skin against cloth at extension and recovery, even when a plate clears the coat. Credna's personal sleeve and skin were missing as a pair from the older mantle checks. An idle pass does not establish clearance during an attack.

### Checking a sleeve in the combat renderer

- Compare the original arm to the fitted sleeve at every LOD with `python3 -B native12/check_credna_sleeve.py <study>/CD_x06.bfres.zst`. Check each cuff boundary and intact fingers. Keep the mask within opaque cloth. Do not hide exposed skin to compensate for a moving guard.
- Recheck the real hammer windup, elbow bend, wrist opening and deep impact in the isolated combat profile. Compare against the sleeve-contact, bend-final, wrist-final and fold captures in battle-preview-wgytdqdv/observations. A clean elbow does not clear the hip and back of the coat. Inspect coat against hip plates and guards separately, including 414MA AttackC and the most compressed frames.
- Keep the WIP install decision separate from strict motion approval. Record the worst frame and triangle count as well as affected frame totals. Verify the live JobIntro against the pre-test file and check Change Look separately when controllable.

### Credna’s white coat and plate fit

- Map a visible spot to its faces before altering the armor. The white coat and the bell sleeves share component 2. The purple spot in the back view at 414MA AttackC 156 and 168 came from the inner robe, component 278. Check that the back stays white through the gold chevron. Compare the torso and sleeve independently against both hip plates.
- Use `bash blendwork/study_kalla.sh --all`. Inspect the bind and idle arrays, individual attack rows and flexion at 18, 72, 144, 156, 168 and 198. Reconfirm face grouping on any new model topology. Preserve the existing arm mask and compare the two edges of each plate with its backing. Keep the attachment within 3 mm at rest. Add hand influence gradually so it cannot abruptly replace an elbow influence in a four-joint vertex. Check the lining at recovery, especially coat triangle 2522.
- The additional hand and plate checks change the number of flagged poses. Do not add overlapping rows or equate triangle counts with visible clipping. Compare the old and new model with identical test pairs. Run a separate leg and underlayer review, including the trailing cape. The standard idle checks exclude hidden thigh contacts.
- For a playtest, verify the lab executable path, working directory, save path and mods directory before reading the combat loop. Retain a single capture at a time. Verify the relaunch after the last mesh change. Keep the test cast out of the install and compare all live save hashes with the stage backup.

### Kalla’s short battle skirt and arrow case

- Compare CD_x07 against the long skirt at 101cf83b. Check the diagonal opening with the bow equipped, the white lining from behind and the alternating pink and gold petal faces at waist height. The silk should finish above the outer hem. Keep the single Apsara filigree line.
- Reconfirm that the reserved locator is a free leaf with no skin weights. Rebuild the name dictionary. Keep Loc_C_Quiver animated beneath Loc_FanMount. Test the actual W4_017_Qv triangles in the pose matrix against the band, petals, inner skirt, sleeve, body and cape. Inspect 998FA AttackSC 72 for the hand. Reject a mount with a visible air gap.
- Contact tests miss collapsed faces. Divide each triangle’s posed area by its rest area and inspect the extremes separately for the band and the fan. Recheck 418FA IdleStart 18 and 318FA IdleLoop 60 and 72. Watch the side seam in 312FA and the hand in 338FA. The band should stay with the hip above the scallops and the short hem should no longer follow the shins.

### Credna’s forward plates and light

- Compare the badges straight on in both 414a and CD_x06. Check vertical compression on both sides, the center opening, and the distance to the backing. Separate hand and sleeve strikes from torso overlap. Check the shoulder lines and the front gems at matching exposure against W3_020. Decode the packed EM after ASTC compression and inspect the active pixels. Inspect the rear hanging point in profile against CD_006 before attributing it to a plate change.

- Recheck the entire upper rim on each side. The previous check of only the nearest point missed a visible open channel behind the armor. Retain both bind anchors within 3 mm. Inspect the belt lip from above and the two blue diamonds in the hammer stance. Match the source coordinates in blendwork/credna_waist.tsv after fitting 414a. Remap its indices on any topology change. Use the same fitted coordinates and weights on every split at the rim and regenerate the double-sided attachment faces last.
- Require no split seam, no triangle under 25 percent rest area on the idle plates or fasteners, and no crossing of the free rear stripe with the white mantle or the chain with the stripe. Test IdleDLoop 6 and 90. Check the full width of the rear chevron and the hanging clasp. The Mc and Mt cloth chains can settle differently despite matching rest positions. Rerender from the current vertex count after adding geometry.

### Mars’s left guard

- Confirm that anatomical left is screen right in the front view. Check signed normals, tangent handedness, all five face lists, colored mask islands and the bracer blade’s twist. Reverse the corner mapping for the mantle seam check. Pair Rr/Rl and Mr/Mh on this rig. Verify the sun stays centered and the lower mantle responds to the cloth joints.
- Recheck guard face area at 420MA IdleStart 36 and 42 and AttackC 204. A clean skin test alone missed an elbow return folded to under one percent of its resting area. Inspect the cape and waist separately in deep swings. Keep strict attack contacts visible in the report even when staging an idle-cleared playtest.

### 2026-12-21 • Pointer audit of the 1.2 pack

Read-only. [Full report](POINTER-AUDIT-2026-12-21.md). All existing checks passed, but tracing every address against stock 1.2 found six values that were not moved: three reads of the unit pool in the clear data code (0x1575284, 0x180adac, 0x1838b54), the army match request list (0xf7e818), the accessory material name in the aura hook (0x31822c) and the Enemy Level slider's menu field (0x1933bb8). Fixes are proposed there and not applied. `check_pointers.py` missed them because it compares sites and pages, not the second consumer of a page or the replayed instruction. Nothing was played.

### 2026-12-20 • Integrate the five-piece battle outfits from 87faea63

Use the reworked sources under blendwork/battle12. The earlier studio trials and the older collision scripts target different topology. Preserve the original full coat and all 23 channels on Mars. Retain the personal skeleton and merge the Blade skirt chains. Kalla and Credna use the class skeleton and two material slots. On Credna use Hr_02 for the lower effect. The old Cr_02 belongs to the personal robe.

1. Run `blender -b -t 6 --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/export_game.py -- deliver195/native12/battle12` under WSL. Verify that the source checks include the final hood and each scene still has five battle pieces.
2. Run `OPENBLAS_NUM_THREADS=1 python3 -B native12/battle_fit12.py --atlas --stage` on the validated predecessor battle-preview-uo4anpi2. Rebase the stage and check the active build before a future port. Only Mars has a separate coat quadrant. Routing all fifth pieces there miscolors the personal details of both other units. Check UVs independently after packing every distance.
3. Package via native12/package.py and dry run native12/update.py against the new stage’s before-manifest.csv before using --install. Verify all model, material and effect references, then repeat check_recruits.py and audit_live.py. Keep the DB93 profile separate.
4. In save 006 check Kalla’s ribbon against the quiver and raised ruffle, Mars’s heel and inner wrap, and Credna’s hammer against the lower robe plus hair against the hood in recovery. Offline pose sampling checks finite deformation. It cannot certify live hair or cloth contact.

Installed battle12-preview-shktmiel. Restore affected files from before-update-3qc5mu66 in that stage if necessary. The live audit matched 1,765 files and 35 modules. Evidence is in history/20261220T173610411603Z-BDE67CF4.zip. The wardrobe emulator passed all 90 roster entries. The local stage’s verify_live_fx.py exercised the installed color selector with both string layouts and checked the texture masks and weapon RGB values. Mars uses Spine1 and Mr_12 for ember, Kalla uses Spine1 and Sr_11 for jade, and Credna uses Spine1 and Hr_02 for blue. Particle visibility during play still needs an in-game check.

## 2026-12-20 • Native BDE67CF4 • Battle wardrobe follow-up

From battle12-preview-shktmiel to battle12-preview-orc5gyfa. The input and output are separate WIP stages. Preserve the saved before-manifest, before-romfs ledger and old stage for rollback. The game build and IPS are unchanged. See CHANGES.md for the scripts and the [Blender project](../blendwork/battle12/README.md) for authoring.

- In a side and rear view, compare fitted pieces with the original at the same pose. Check the height of both sides of Mars’s belt and every rivet. His personal sheath lives in PartsA, with a separate shadow and Sr/Sw chains under the shared SkirtC0. Preserve their inverse binds after importing a different skirt. Confirm the loop meets the waist, the coat clears the sword and the sandals glow on both feet.
- For Kalla, check the restored 419a middle flounce from front and back. The presence of Loc_C_Quiver alone cannot predict visibility. Check the equipped bow’s accessory binding, the outfit’s null override and competing rows. Diff all rows after encoding. Only CD_x07 field 13 should differ from the previous stage.
- For Credna, inspect the underside of the left pauldron before changing any texture. Test the physical studs against the class BC blocks. Measure the projected rear diamonds on the flexible shell and its lining through a complete clip. Camera angle still changes apparent size.
- Measure emission on used UVs after ASTC. Compare the three reference dresses at intensity 5.5, their lit-pixel p90 of 188–194, the fitted class inlays and actual weapon RGB. Check preset and custom tints in both string layouts. Separately verify scene lighting outdoors, glow in shadow and live particles at the two bound joints. A matching gain does not guarantee matching bloom.
- Offline contact checks still find the moving coat or hilt in Mars’s transition and attacks and some Kalla layers during extended attacks. The normal standing samples for the new tier and free sheath cleared their local tests. No animation edits. Retest Change Look and combat after launch.

Installed and verified 1,765 files, 35 IPS modules and both compiled menu callbacks. Native package SHA256 1b956d881492823dbeed6a1b270f9d50fd8e00dc9f8fea539afe8c58c75defba. Roll back the changed files from before-update-cmtudn27 in the new stage. Audit archive history/20261220T182849510021Z-BDE67CF4.zip. The wardrobe test passed for 90 entries and the installed effects check confirmed all three pairs of joints and weapon RGB. The legacy DB93 profile stayed separate.

## 2026-12-20 • Native BDE67CF4 • Star Spear

Use native12/star_spear.py after weapon accents. Resolve the actual item AID, W2_013 material and Loc_TrailRoot binding. Read emission RGB from CD_010x Mat_Dress and the animated ramps from both Model_Legend_GodAquamarine_Radial effects. Check the four targeted emitter records in shared MagicWP, their peak values, unrelated sets, handle color and intensity. Retest the spear in shade and in battle.

Installed star-spear-a_7k9tvf, 1,766 files verified including the new override, 35 IPS modules unchanged. Audit history/20261220T183907310085Z-BDE67CF4.zip. Prior stage battle12-preview-orc5gyfa. To undo in isolation, restore the old material and log from before-update-y417r_gm and remove this new MagicWP override after checking for later edits.

## 2026-12-20 • Native BDE67CF4 • Kalla’s leaf garlands

The Apsaras layer and its metalwork are separate. Check both side views for the paired gold vines and staggered jade pendants. Compare the upper return of the flounce with the lining under the ruffle. Preserve the six faces closing the previous notch. Check the actual battle atlas at the gold, jade and mint UV islands including metallic response and zero emission. On a new game update recheck the class chain’s vertex-color source at 419a shape 1 index 11858 before reusing it.

Rebuild with the [Blender notes](../blendwork/battle12/README.md), then run native12/battle_fit12.py --kalla --stage on the native profile. Keep the prior stage and check the manifest diff. The 220-sample Blender review covered the new trim and seam, including IdleDStart frame 36 and AttackSC frames 192 and 204. Check real cloth movement separately. The prior 33,328 triangles, UVs and atlas are intact at full detail. The first WIP was superseded before installation.

From star-spear-a_7k9tvf to battle12-preview-yuy4m1wu. Rollback of this change alone uses before-update-9m3fi8me in that stage. Only CD_x07.bfres.zst and CHANGES.md changed. Installed 1,766 files, 35 IPS modules verified. Checked Star Spear aquamarine, Kalla’s table, quiver override and material. DB93 profile remains separate. Archive SHA256 3be84ec9e979ad25e38ce1ae343242b7fbcea505e897f6eb8f574428c597e119. Audit history/20261220T185640624944Z-BDE67CF4.zip.

## 2026-12-20 • Native BDE67CF4 • Apsaras fan layout for Kalla

Compare the 419a class model and the battle skirt at the same camera angle on both sides. The class pendants form two different fans. On Kalla’s right, ten upper leaves sit across the bands between eleven lower leaves. Her left hip has eleven drops. Inspect both curved bands, the end stays, the upper pins, the lower row and the folded edge of the skirt. Preserve the original dress atlas, particle bindings, armature and motion. Check the attachment spacing under the ruffle and the wider interval near her hand.

Use blendwork/battle12/kalla_vines.py, export_game.py --kalla, then check_vines.py against the full body. The quick waist-height filter missed the heel swinging up to the rear clasp in AttackSC frames 138–168. Recheck the hand at 192–204. The final trim and seam passed the 220 captured and approximated poses offline. The live game still needs visual review. See the [Blender instructions](../blendwork/battle12/README.md).

Installed battle12-preview-z_ajs6dv over battle12-preview-yuy4m1wu with native12/update.py. Only CD_x07.bfres.zst and CHANGES.md changed. The stage holds the previous manifest and before-update-2w2i01ik for rollback. Verified 1,766 files and 35 IPS modules. Archive SHA256 5ebd9b87e6db1e108e44a826c3e83bf40c11069d28228e59ea251cbe6b77f292. Audit history/20261220T192243021134Z-BDE67CF4.zip.

## 2026-12-20 • Native BDE67CF4 • Kalla’s upper vine and personal greens

Inspect the right side under the gold-edged ruffle. The continuous upper vine joins all ten stems. Keep its five attachments, the two lower curved vines, the staggered eleven lower leaves and the eleven on the left. For this revision CD_007 shape 1 vertices 9651 and 9045 supply the vine and leaf flags respectively. Keep the green stems and folded sage leaves on the personal half of the CD_x07 atlas. All 9,048 exported vine and leaf vertices sampled green with zero emission at full detail. The original gold waist and hem remain separate.

Use the [Blender instructions](../blendwork/battle12/README.md). Confirm the CD_007 override on part 6 and group 22 Jnt_C_SkirtF0 when porting. Check the hand at IdleDStart frames 30 and 36, the heel at AttackSC 138–168 and the hand at 192–204. The new garlands, 32 stem connections and seam passed all 220 offline pose samples with approximated cloth. Check live cloth in game separately.

Installed battle12-preview-ee0h5eoj over battle12-preview-z_ajs6dv with native12/update.py. Only CD_x07.bfres.zst and CHANGES.md changed. The stage holds the previous manifest and before-update-5b4hnkk_ for rollback. Verified 1,766 files and 35 IPS modules. Archive SHA256 afead64efc01f85dc1627b61ab85c087d957fe6db38c59887c89eb323483d0f0. Audit history/20261220T195354877354Z-BDE67CF4.zip.

## 2026-12-20 • Native BDE67CF4 • Kalla’s Apsaras hip fittings and spacing

The owner’s in-game views exposed wide gaps between leaves and a dark band in place of the class ornament. The previous 99.6% glow check measured only surviving geometry. It missed both deleted settings despite their intact mask. When porting, recover both closed shells from CD_419a dress vertices 7570 and 7923. Verify all 1,044 original triangles, five glowing inset regions per side and Kalla’s bow color. Keep the four additional fasteners under the plates. Restrict warm gold to the two pleated strips. A broad UV selection also gilded two feather tips.

Follow the [Blender instructions](../blendwork/battle12/README.md). The left hand clears the shaped stem during IdleDStart 36. Recheck the right panel mount in AttackS1 12 and 66 and the leaf curve at AttackSC 204. Measure spacing along each fan at the widest blade section. All 220 offline poses with approximated cloth passed for the fitted ornaments, connections and flounce seam. The rebuild reproduced the vertices, triangles, UVs, weights and albedo. Inspect the live cloth and lighting in game separately.

Stage battle12-preview-utnciyw0 follows battle12-preview-ee0h5eoj. Only CD_x07.bfres.zst and CHANGES.md changed. Archive SHA256 ecc9e59a6540bc757c511354ea784ca80ec4bcf0a17ffe3b3960bdf689d4479f. The dry run verified the expected two changes. The launcher was open at the first install attempt. Record the backup and audit history when deployed.

## 2026-12-20 • Native BDE67CF4 • Kalla hip size and flounce

A full glow mask hid a size regression. The first fit reduced the total lit area to 61.2% of Apsaras. Compare each of the five inlays on each side using 3D triangle areas on the same CD_419a faces. The current bind pose reaches 99.6% overall with each inset within 5%. The ends of the frame wrap behind the ties. Keep the retuned front mounts at 0.949 and 0.942 m and check the hand in AttackSC 162 and the rear backing in AttackSC 72 and AttackS2 72. Keep the character animation unchanged.

The pale flounce is the outer island behind the leaves, source vertices 20774 through 21160. Preserve the dark stripe and gold edge. The material bake records fw_mint_flounce to avoid tinting twice. Compare decoded base-color blocks and require the emission and normal maps to remain intact. All 220 sampled poses passed with approximated cloth. See the [rebuild steps](../blendwork/battle12/README.md).

Stage battle12-preview-c17fqtao supersedes the uninstalled battle12-preview-utnciyw0. Use the new stage’s before-manifest.csv for the update from battle12-preview-ee0h5eoj. The superseded ledgers are in mintfit/unstaged. Archive SHA256 c292d2f13bb4f5f18e7150efa547883f9e5aebf56b23d859716a23e0b709c9de. Only CD_x07.bfres.zst and CHANGES.md differ. The dry run verified the two changes. Installed with native12/update.py after the launcher exited. The rollback folder is battle12-preview-c17fqtao/before-update-2tu_ibna. All 1,766 installed files and 35 IPS modules passed the live audit. Kalla matched the packed model and the material and table stayed unchanged. The legacy profile still uses DB93B012. See history/20261220T210135568546Z-BDE67CF4.zip for audit evidence. In-game motion and lighting still need visual review.

## 2026-12-20 • Native BDE67CF4 • Mars’s hidden sheath

The installed mesh was correct, but the gameplay outfit still selected CD_x04(-A). Both CD_x04_PartsA__Mat_Dress and ShadowModel_PartsA__Mat_Dress use the A visibility bit. The 1.2 renderer checks the letter after Parts at 0x113A494 and applies bit 0 to A at 0x113A4B0. Check the final selected model string as well as geometry and skinning. Keep the FWALT row for AID_マーズ on plain CD_x04, matching the unsuppressed CD_004 pattern. Preserve the demo and theater exclusions. The holster is a separate mesh, so a successful Blender render alone misses this error.

Fresh builds use native12/battle.py. The fitted model pipeline in native12/battle_fit12.py also corrects the archived table. The --check --mars-sheath --stage migration accepts only the single model field change on the main table. The selector checks passed for 65 person lists, 6 variants and 90 roster entries. The dry run changed only AssetTable.bin and CHANGES.md. Rollback stage battle12-preview-c17fqtao. New stage battle12-preview-pqvp649f, archive SHA256 a66d0771fa2bbae95d69e5992481ab2ce875f02cfd89ce1c30e9363e45815b38. Staged only at the owner’s request. In-game visibility pending a future install and restart.

## 2026-12-20 • Native BDE67CF4 • Kalla’s class train and Mars’s sheath

Use the [Blender rebuild and motion checks](../blendwork/battle12/README.md) for the 41,748-triangle Kalla outfit. Reapply the silhouette pass after the hip and vine passes on older inputs. The mint layer now follows the plain class weave. The short ruffle uses the broad gold class edge. Check that the extra luminous stripe and the two waist-tie diamonds are absent in both the color and emission maps. Preserve the bottom train’s art and all 2,558 CD_419a positions. A previous fit shortened the lowest point by about 51 mm. The exported lower pattern and glow pixels matched the pre-fit textures. Decoded class emission coverage reached 99.65% and the 90th percentile was 193. Check the faint edge of the first hip inset after compression.

Use CD_007’s necklace and leaf fans on the CD_419a rig. The rig contains some cloak joints absent from the actual skinning palette. Check that each weighted joint exists in both. Keep the fan roots on the clasp and distribute tip motion across the arm and spine. Testing only the upper body missed three skirt contacts in AttackSC 138, 144 and 198. Both Blender checks passed on the exported mesh in 220 sampled poses using approximated cloth. Check hair, runtime physics, glow and sheath visibility in game after restart.

Combined stage battle12-preview-shx0tc1a includes the staged Mars correction from battle12-preview-pqvp649f and supersedes it. The installed baseline was battle12-preview-c17fqtao. Use --kalla --mars-sheath --check --stage only when both changes are pending. Require exactly CD_x07.bfres.zst and the single AssetTable field in that model delta. Preserve before-manifest.csv from the actual installed baseline. Archived previous working ledgers in trainfit/unstaged. Package SHA256 57b2cfd2deacfa411fac2b0ab8c2575b074734220bcec0b4564c60b8e3117232. Installed through native12/update.py. Rollback folder battle12-preview-shx0tc1a/before-update-c363fyqe. Live table and all three model hashes matched. The audit verified 1,766 files and all 35 IPS modules. No executable changes or new Set up step. The legacy DB93B012 profile stayed separate. Audit evidence in history/20261220T213932378060Z-BDE67CF4.zip.

## 2026-12-20 • Native BDE67CF4 • Kalla’s upper back

Run [the Blender fitting and export checks](../blendwork/battle12/README.md) with the previous silhouette as input. The fitted back uses the existing personal mesh and rig. Keep its independent texture region aligned on BC, MU and NM. All original exported UVs matched. Vertex changes on existing geometry were confined to the shoulder fan and 41 vertices of the rear bodice. Added 2,037 vertices and 2,635 triangles. Verify hair clearance and cloth simulation in game on restart. The offline 220-pose check uses approximated cloth.

Stage battle12-preview-qxkz54zm from battle12-preview-shx0tc1a with native12/battle_fit12.py --kalla --check --stage. Package SHA256 d2b3d3f8b1339c74df6db7b373052e8777d7c46c5b1cc679fc7d32ddba1bf1aa. Installed through native12/update.py. Only CHANGES.md and CD_x07.bfres.zst changed. The live model matched SHA256 ce049acc1c2963a89b720655068626028a7f1db17c8ab4fa647330fba873d1d9. Rollback in battle12-preview-qxkz54zm/before-update-jyr4umyi. Verified 1,766 files, all 35 IPS modules and the existing Mars and Star Spear updates. No new Set up. The legacy profile remains separate. Audit history/20261220T220515757285Z-BDE67CF4.zip.

### 2026-12-20 • Three battle models, two shields and Credna’s idle

The native 1.2 preview battle12-preview-qaq0bov_ layers nine game files and the developer log onto battle12-preview-qxkz54zm. Use native12/finish12.py for this transition after the [Blender export and pose checks](../blendwork/battle12/README.md). The previous stage stays intact. The combined builder checks all three models and keeps the original ledger actions for both shields. Credna’s four idle slots only apply to the Eternal axe condition. His hammer uses that weapon family.

Kalla retains the 2,558 class train positions with 17 leaves and three rose motifs. Both ends of each shoulder band stayed attached in 220 Blender poses with estimated cloth. The validated model has 42,763 triangles. Mars’s outer rim has zero emission, and the straps follow the Blade class. Credna’s packed torso channels all passed the minimum intensity check. The Ice Mirror now uses the same emission values as the CD_002x dress on one center and eight surrounding gems. The Silver Shield uses Mat_Wep and neutral paint under its red mask. Validate unit palette changes and dynamic cloth in game.

Archive SHA256 12f25416976817c2a1081431650aee0623c7a8298ab719769f4dd9fa665f1658. Installed with native12/update.py after verifying the ten-file delta. Backup in battle12-preview-qaq0bov_/before-update-a39yl15e. Verified all 1,766 files, the unchanged 35 IPS modules and the separate DB93B012 profile. No new Set up. Audit evidence in history/20261220T230003569733Z-BDE67CF4.zip.

### 2026-12-20 • Kalla’s personal arm wraps, leaf spacing and waist clasp

Stage battle12-preview-r7v8wubb follows battle12-preview-qaq0bov_. Use the [Blender rebuild steps](../blendwork/battle12/README.md) with the files in leafrestore. CD_007 supplies both green spirals and the six fitted shoulder cords. The 32 leaves and single rose clasp accompany the plain class train. The Blender fit passed 220 motion samples with estimated cloth. The five distance meshes and 18 native pose samples passed. Check the bow draw again in game.

Archive SHA256 d4315b8101e624bd5183cc7e6eb5c3c886c50068d0db58d4c8a42c5ab5d354b3. Installed through native12/update.py. The model SHA256 is 748175d0b3e2a5337abfa5c50574202acfc4863839474bd57cb6de782ef79a41. Only CHANGES.md and CD_x07.bfres.zst changed. Backup in battle12-preview-r7v8wubb/before-update-hj1j_wu3. Verified all 1,766 files and 35 IPS modules. The DB93B012 profile remains separate. No new Set up. Audit history/20261220T234218840877Z-BDE67CF4.zip.

### 2026-12-20 • Kalla’s close shoulder leaves and green vine supports

Stage battle12-preview-vzeh7ytv follows battle12-preview-r7v8wubb. Use the [Blender rebuild steps](../blendwork/battle12/README.md) with the files in petalseat. The six purple cords are removed. The leaf fans attach to the upper-back ornament and the original green arm spirals continue up to their undersides. The right side now wraps from the same upper tip as the left. The fit passed 220 motion samples with estimated cloth. The 44,639-triangle model passed five distance levels and 18 native pose samples. Hair and live motion still need an in-game check.

Archive SHA256 5ae9f417fdc6a1af0155ebb807d6c9308afd79057a9a5d26006a1747e65f5be4. Installed through native12/update.py. The model SHA256 is 149ca8d409a7cf16bedce22a185d47bdcdc1bc1971327bb184cc7d84e83cfe0e. Only CHANGES.md and CD_x07.bfres.zst changed. Backup in battle12-preview-vzeh7ytv/before-update-godol1o1. Verified all 1,766 files and 35 IPS modules. The DB93B012 profile remains separate. No new Set up. Audit history/20261221T001122777056Z-BDE67CF4.zip.

### 2026-12-21 • Kalla’s studio battle colors

Stage battle12-preview-5iyrpow0 follows battle12-preview-vzeh7ytv. Rebuild with [kalla_palette.py](../blendwork/battle12/README.md#kallas-studio-colors) from 6bf45888 and the backup under deliver195/native12/kallacolor/before. The fitted mesh and all its material settings are unchanged. Compared all eight angles, the waist, the back and both sandals. Checked the arm vines, necklace, garlands and back fittings in 220 offline poses with approximated cloth. All five mesh detail levels and 18 native pose samples passed. The only changed payload inside CD_x07 is the base-color texture. Check the palette under game lighting in Change Look and battle.

Installed through native12/update.py. Archive SHA256 4b8b2ea8b4993290ab6402e00c4cc75a73543c56b249ad71f04df3da433b1a83. The live Kalla model matched SHA256 53132e4d9a42a4ac32475a0da715d94f464b37b6d5835b66151ef31715e6dcda. Only CHANGES.md and CD_x07.bfres.zst changed. Backup in battle12-preview-5iyrpow0/before-update-fv9jm826. Verified 1,766 files and all 35 IPS modules. The DB93B012 profile remains separate. No new Set up. Audit history/20261221T031327654772Z-BDE67CF4.zip.

### 2026-12-21 • Kalla’s bare waist, shoulder and leg

Stage battle12-preview-ip0bqvt1 follows battle12-preview-5iyrpow0. Rebuild with [kalla_summer.py](../blendwork/battle12/README.md#kallas-bare-shoulder-and-leg) from e69343e1 using deliver195/native12/kalla-bare/before. Both layers of the right waist fabric are removed. The skin follows the opposite flank beneath the gold outline. Checked the attached leaves, vines and garlands, 220 poses with estimated cloth, five detail levels, 18 native pose samples and all ten hip inlays. Compare under game lighting in Change Look and battle.

Installed through native12/update.py. Archive SHA256 26ac3117d451c5344489e23a2d013b06ff1f428c27b57980a27fb410178ce962. The live Kalla model matched SHA256 67f6e39613321eee563da78ea26f58ea305f5b035dcd3fd9149fd04db7c7ca2f. Only CHANGES.md and CD_x07.bfres.zst changed. Backup in battle12-preview-ip0bqvt1/before-update-rxxypl1d. Verified 1,766 files and the unchanged 35 IPS modules. The DB93B012 profile remains separate. No new Set up. Audit history/20261221T042358244956Z-BDE67CF4.zip.

### 2026-12-21 • Kalla’s battle braid tips

Stage kalla-braid-pbqb_tw5 follows battle12-preview-ip0bqvt1. The main AssetTable assigns HR_x07 only on Kalla’s gameplay FWALT row. Preserve this binding and the hair and material files in future builds. The ends follow the chest, tapering into normal hair movement above. Rebuild from the project root with the battle12 inputs available.

```sh
python3 -B native12/kalla_braids.py --review
B=deliver195/native12/battle12
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/check_braid_tips.py -- deliver195/native12/kalla-braid/HR0.npz "$B/CD_x07" "$B/credna-review/kmotion2.npz"
python3 -B native12/kalla_braids.py
```

Checked 632 braid tip triangles across 220 poses with no chest intersections. Live motion remains to be checked in game. Installed with native12/update.py and verified all 1,768 files. Backup before-update-vbj0tldw in the stage (moved to the Recycle Bin on 2026-12-26: one backup at any time). Remove both new HR_x07 files on rollback and restore the backed-up table and log. No IPS changes. Audit history/20261221T044704237855Z-BDE67CF4.zip. Package SHA256 fa1cbcf85b06de70105e49afd00ea6b01b758fd2ad207e9424ea333c12145103.

### Native 1.2 WIP after v2.0.6 • Mars and Credna cloth

- [x] Run native12/clearance.py over kalla-braid-pbqb_tw5, then native12/test_battle.py and native12/test_clearance.py. Preserve the final cloth pass after future battle exports. Stage clearance-2lfnt49z contains all four baseline models in before-cloth. The new CD_004 override activates the post-fit checks for x04 and x06. CD_414a is the shared class model.
- [x] With OPENBLAS_NUM_THREADS=1 the Blender overlap check found zero contacts in 144 poses per Mars model across three estimated grip placements and 422 poses per Credna model, including all 210 frames of 414MA AttackC. This is a settled-cloth approximation.
- [x] Native package f749a56ffc3bd4cd723baddcdbdb4ee9ec21ae68409e55e832b9794fc4179bcf installed with update.py. All 1,769 files verified. Audit history/20261221T052201600172Z-BDE67CF4.zip. No IPS changes. The 2.0.6 packer uses the saved before-manifest.csv and reproduced the published ZIP byte for byte.
- [ ] Confirm the hilt from the sword side and both ankles during live movement. For rollback remove only the added CD_004.bfres.zst override, restore the five prior files from before-update-qxtliplw/mods and restore the before- copies of latest.txt, manifest.csv and romfs.csv.

### 2026-12-21 • Kalla’s hip plates at the class position

Stage battle12-preview-6m_omepl follows clearance-2lfnt49z. Rebuild with [kalla_plates.py](../blendwork/battle12/README.md#kallas-hip-plates-at-the-class-position). Compare any future plate fit with CD_419a from the front, not only by inlay area. The area and mask checks passed while the plates sat 25 degrees too far back. Compare lit area at 0, 35 and -35 degrees. The class plates cross their own skirt in all 220 samples, so check_vines.py now sets limits on skirt contact instead of forbidding it.

Package SHA256 d596107af994dbbf5fd9d9132708d62a99ace5eb2b140632b59e292fea83ca70, 1,769 files. The dry run against the stage’s before-manifest.csv changes CHANGES.md and CD_x07.bfres.zst only. No IPS changes, so no Set up. Not installed at the time of writing because the game was running. In-game check pending. Roll back with deliver195/native12/kalla-plates/before.

### 2026-12-21 • Credna’s train on the hips

Stage credna-train-0gx4n65x follows battle12-preview-6m_omepl. Rebuild with clearance.py --restage. Do not weight the train to the shins above the knee. The boot test alone passed while the train hung off the hips, so test_clearance.py now also compares the hip layers with the original robe. It allows brief boot contact in the hammer attack only.

Update an install of clearance-2lfnt49z with battle12-preview-6m_omepl/before-manifest.csv. Together with Kalla’s plates the update changes CHANGES.md, CD_414a, CD_x06 and CD_x07. No IPS changes, so no Set up. In-game check pending. Roll back with deliver195/native12/credna-train/before.

### 2026-12-21 • Kalla’s waist without the middle skirt

Stage battle12-preview-ym2m2y8l follows credna-train-0gx4n65x. Rebuild with [kalla_waist.py](../blendwork/battle12/README.md#kallas-waist-without-the-middle-skirt). CD_x07 now has seven Blender parts. The garlands are part 5 and the hip plates part 6. The hidden lining of the train still crosses the hips, so check_waist.py tests for hip skin outside the cloth instead of any contact.

The update changes CHANGES.md and CD_x07 only. No IPS changes, so no Set up. In-game check pending, mainly the train top and garlands in the bow attacks. Roll back with deliver195/native12/kalla-skirt/before.

### 2026-12-21 • Pointer fixes and gods’ experience

- The six mismatches from the [pointer audit](POINTER-AUDIT-2026-12-21.md) are fixed in adapt.py, one commit each. test_pointers.py follows every page to all of its loads, compares replayed instructions with the 1.2 site and checks the selected row field of the sliders. It reported exactly those six before the fixes. Run it after relocate.py.
- 1.2 excludes gods from EXP in 25 compiled copies of one test. gods.py turns them off and test_gods_exp.py compares the result with 131072. When a new update arrives, search for `ldrb wR,[xN,#0x34]` followed by a comparison with 3.
- Stage codefix-n_ty7i2h follows battle12-preview-ym2m2y8l. Set up is required.

### 2026-12-21 • Kalla’s skirt colors, slit trim and leaf lengths

Stage battle12-preview-jxys23af follows codefix-n_ty7i2h. Rebuild with [kalla_design.py](../blendwork/battle12/README.md#kallas-skirt-colors-slit-trim-and-leaf-lengths). It finds the petals and the front opening from the exported mesh, so run it again if either moves.

The update changes the docs and CD_x07 only. No IPS changes, so no Set up. In-game check pending. Roll back with deliver195/native12/kalla-design/before.

### 2026-12-21 • Second string of leaves on Kalla’s skirt

Stage battle12-preview-a8en2sq8 follows battle12-preview-jxys23af. Rebuild with [kalla_tier.py](../blendwork/battle12/README.md#kallas-second-string-of-leaves). The leaf garlands are still part 5. Faces from 5,856 on are the second string.

The update changes CHANGES.md and CD_x07 only. No IPS changes, so no Set up. In-game check pending. Roll back with deliver195/native12/kalla-tier/before.

### 2026-12-21 • Gold hem trim and skirt fade on Kalla

Stage battle12-preview-yb2x95lv follows battle12-preview-a8en2sq8. Rebuild with [kalla_hemtrim.py](../blendwork/battle12/README.md#kallas-gold-hem-trim-and-skirt-fade). The leaf garlands are still part 5. Faces from 11,232 on are the hem cord.

The update changes CHANGES.md and CD_x07 only. No IPS changes, so no Set up. In-game check pending. Roll back with deliver195/native12/kalla-hem/before.

### 2026-12-21 • Kalla’s open back

Stage battle12-preview-hf4fmkir follows battle12-preview-yb2x95lv. Rebuild with [kalla_openback.py](../blendwork/battle12/README.md#kallas-open-back). Part 4 loses the jade plate and the four back laces. check_back.py and check_summer.py read kalla_openback.json.

The update changes CHANGES.md and CD_x07 only. No IPS changes, so no Set up. In-game check pending. Roll back with deliver195/native12/kalla-open/before.

### 2026-12-21 • Random title demo battles

Stage jobintro-d29y8h1g follows battle12-preview-hf4fmkir. It was made by stage_jobintro.py, and stage.py now runs jobintro_table.expand after shield_finish. relocate.py calls jobintro.build after battle.particles, adding 113 words: a call at 0xa24558 and a branch at 0xa25314. Neither site is in ObeliskChamber's main.sites. Run test_jobintro.py with the other native tests. preview_jobintro.py [fresh] builds a disposable profile with its own Set up, for checking the title in game without touching the live profile.

The update changes CHANGES.md, the IPS and JobIntro.bin, so run setup_live.py after installing. Roll back with deliver195/native12/jobintro/base (the previous IPS and ledgers) and the stage's before-jobintro folder.

## 2026-12-23: speakers of added dialogue lines

Missed check: the message merge compared texts only, so 2,091 lines per language had another unit's name, portrait and voice, or none (owner screenshot: Kalla's level-up quote as Loretta). `attributes()` in resources.py now carries speaker, expression, motion, voice and text style; `stage_speakers.py` repairs an existing stage. On the next port, compare the decoded attributes of every overhaul line with the source archive, not just the texts. Not tested in game.

## 2026-12-23: audit of everything else the port could have missed

`audit_all.py` (files, layout members, messages, scripts, code) and `audit_port.py` (every table value) compared the 131072 game, the 1.2 game, the overhaul archive and the installed stage. Results: [port-audit-2026-12-23](port-audit-2026-12-23/summary.txt).

- Lost and fixed in resources.py, tables12.py and `stage_portfix.py`: twelve chat lines per language that the overhaul removes came back as blank pages (Cle and Mys lines in LG_3_M03 to M06). The flying Breidablik rows of AssetTable_P0.bin. The text style of ten skill names, and one small message attribute in Roster, ScoutInfo and Skill.
- AssetTable_P0.bin rows load after the main table's (131072 loader 0x68A3E0) and a later matching row wins (0x7ECE40, 0x7F1AC0). A row that must beat a P0 row can't live in the main table. Ship P0 for this one case.
- In keyed tables a row of a _P0/_P1/_P2 file replaces the main table's row with the same key (0x68AC1C, 0x68AD54). An edit to the main row then does nothing. audit_port.py lists these as "hidden by overlay". Charger's `SID_[e]突撃体勢[効果]` (overhaul +15, game P0 +10, already so on 131072) is fixed by charger.py after the owner's approval. Left: the expression of four FacilityScene reactions (the game's own 1.2 rows are used).
- Checked and meant that way: the seven spell and seven support rows (native P2 supplies them), the 223 preview rows, the retired preview aliases and layouts, Anna's condition in Hub_000 (the mod's weekday sellers stand at the Summit after joining), and the native Anna join check.
- The loader was read in the 131072 code, not traced again in 1.2.

## 2026-12-24: level 99 test of the level-up quotes

levelup_quote.py finds the one `cmp wN,#0x62` + `b.hi` after the 0x177ace8 cap site in the level-up screen and sends it through CAP. It stops if there isn't exactly one. A level test that compares with 98 (`#0x62`) is easy to miss: search for both `#0x62` and `#0x63` when looking for level cap sites. Not tested in game.
