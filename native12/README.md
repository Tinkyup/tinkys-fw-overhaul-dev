# Native 1.2 development and release builds

[v2.0.6 release](https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v2.0.6-native-1.2) · [Player install guide](../release/changelog_2.0.6-native-1.2.md) · [Stage and rollback](../HANDOFF.md#12a-native-12-release-handoff) · [Migration checklist](PORTING.md#native-120-release-transition)

To reproduce the release from its verified local stage and matching manifest, run `python3 -B native12/release206.py`. The output goes to `deliver195/native12/release206`. Keep that stage intact. The original migration recipe below creates a new working build and requires the later model, hair and equipment steps in the port log.

For ObeliskChamber 1.2 with main build BDE67CF40E0FE77113188F3AA9D01DD545C6B536 only. Keep the 131072 pack and saves separate. This WIP requires recompilation after installing the patches. Start with a separate 1.2 save. Save conversion is outside the scope of this build.

Read the [living port log](PORTING.md) when starting a port. Add a dated entry for every missed check, fix and player retest.

## Reproduce in WSL

Use the corresponding 131072 WIP archive as input. Run from the project root with assertions enabled. The 131072 package.sh and install_live.py do not build or install the native version.

```sh
set -e
export LD_LIBRARY_PATH="$PWD/deliver195/arm-test/root/usr/lib/x86_64-linux-gnu"
for step in sites stage layers growth verify align skills relocate
do
    python3 -B native12/$step.py
done
python3 -IB p1rec/test_growth_method.py shared12
python3 -IB native12/test_cost.py
python3 -B native12/test_outfits.py
python3 -B native12/test_battle.py
python3 -B native12/test_accents.py
python3 -B native12/test_level.py
python3 -B native12/test_status_slots.py
python3 -B native12/test_tiers.py
python3 -B native12/test_wardrobe.py
python3 -B native12/check_pointers.py
python3 -B native12/test_pointers.py
python3 -B native12/test_gods_exp.py
python3 -B native12/test_jobintro.py
python3 -B native12/test_skirmish_relevel.py
python3 -B native12/test_part3_mix.py
python3 -B native12/test_army_match.py
python3 -B native12/test_elite_encounters.py
python3 -B native12/test_levelup_quote.py
python3 -B native12/test_mount_capes.py
python3 -B native12/test_rider_outfits.py
python3 -B native12/test_patrols.py
python3 -B native12/test_protect_full.py
# Preserve manifest.csv from the installed build before running package.py.
python3 -B native12/package.py
```

FW_GAME selects the game root, FW12 the patch dump and FW_WIP the input ZIP. Use the 1.2 RomFS overlay above the 131072 RomFS. Keep the local decoded segments under deliver195/patch12. Each stage creates a fresh directory under deliver195/native12. latest.txt identifies the current stage. package.py --install checks the archive and active profile, backs up the executable and ExeFS, and accepts only an empty mods directory. Run ObeliskChamber Set up with the same dumps after installing unless the executable has already been rebuilt for these IPS files.

## Audit

- romfs.csv records each source path, the three additional P2 tables and Theodora's four generated hair files. The gameplay variants use the main AssetTable. On the development PC run `blender -b -t 3 --python-exit-code 1 --python blendwork/test_theodora.py` after staging for the static cape intersection test. A dash for the staged digest means the game provides that file. layers.csv, overlay.csv, members.csv and p2-keys.csv record layer, field, container and ID decisions. Edit the main AssetTable. The one exception is AssetTable_P0.bin with the flying Breidablik rows, because a P0 row overrides the main table (tables12.py, flying_gun()). The seven support and seven spell backports now use native data.
- coverage.csv and relocations.csv account for the legacy IPS records. extra-words.csv tracks rebuilt code. The root Gentler Burst duplicate was never a runtime module. Only its exefs copy is used. The stock appearance menu replaces the preview backport and the six-owner discount runs inside native pricing.
- manifest.csv gives the SHA-256 of each deployed file. Offline checks cover formats, branches, selected emulated hooks and archive contents. They cannot establish runtime register assumptions, indirect calls or save compatibility.

For an existing 1.2 profile, close the game and run `python3 -B native12/update.py <previous-manifest.csv>` without an install flag to review the diff. Use the same command with `--install` to back up and apply it. Keep the previous stage and backup. If an IPS file changed, run the following in WSL with the game and launcher closed. It runs ObeliskChamber Set up, keeps the [compiler evidence](AUDIT.md#recheck) and then runs the compiler check and the two scripts below it.

```sh
python3 -B native12/setup_live.py
python3 -B native12/check_recruits.py
python3 -B native12/audit_live.py
```

The first compares the installed skill expansion, growths and all four Part 1 recruit gates with the archived profile. The second archives successful final checks under `deliver195/native12/history/`. The temporary `--building` check does not write a history entry. The dated ZIP contains proof and a manifest, not the game or a rollback package.

## Battle outfits and accents

In the per-unit Outfit menu, set the cosmetic costume to None and choose the special variant in the normal outfit row for Mars, Kalla or Credna. Their battle outfits use the emission colors of the Smoldering Sword, Kalla’s Bow and Credna’s Mallet. Weapon and shield paint follows the handle color where a paint region is detected. Metallic trim and glowing details can retain their original colors.

Rebuilding the models requires scipy, Pillow and astcenc. After staging, run Blender in background mode on blendwork/test_divine.py and blendwork/render_battle.py for pose comparisons and outfit studies.

## In-game checks

Verify a fresh start, recruitment and P2 grant order, Prestige and personals, the outfit picker and colors, Eishet riding, Growth Method and both sliders, free versus paid blessings, Protect in both animation modes, Dual Wield after a Fortuna rewind, and save/reload using a separate 1.2 slot.
