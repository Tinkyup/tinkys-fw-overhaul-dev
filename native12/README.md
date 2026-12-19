# Native 1.2 development build

For ObeliskChamber 1.2 with main build BDE67CF40E0FE77113188F3AA9D01DD545C6B536 only. Keep the 131072 pack and saves separate. This WIP requires recompilation after installing the patches. Start with a separate 1.2 save. Save conversion is outside the scope of this build.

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
python3 -B native12/test_level.py
python3 -B native12/check_pointers.py
python3 -B native12/package.py
```

FW_GAME selects the game root, FW12 the patch dump and FW_WIP the input ZIP. Use the 1.2 RomFS overlay above the 131072 RomFS. Keep the local decoded segments under deliver195/patch12. Each stage creates a fresh directory under deliver195/native12. latest.txt identifies the current stage. package.py --install checks the archive and active profile, backs up the executable and ExeFS, and accepts only an empty mods directory. Run ObeliskChamber Set up with the same dumps after installing unless the executable has already been rebuilt for these IPS files.

## Audit

- romfs.csv records each source path and the three additional P2 tables. A dash for the staged digest means the game provides that file. layers.csv, overlay.csv, members.csv and p2-keys.csv record layer, field, container and ID decisions. The main AssetTable is the only modified AssetTable. The seven support and seven spell backports now use native data.
- coverage.csv and relocations.csv account for the legacy IPS records. extra-words.csv tracks rebuilt code. The root Gentler Burst duplicate was never a runtime module. Only its exefs copy is used. The stock appearance menu replaces the preview backport and the six-owner discount runs inside native pricing.
- manifest.csv gives the SHA-256 of each deployed file. Offline checks cover formats, branches, selected emulated hooks and archive contents. They cannot establish runtime register assumptions, indirect calls or save compatibility.

## In-game checks

Verify a fresh start, recruitment and P2 grant order, Prestige and personals, the outfit picker and colors, Eishet riding, Growth Method and both sliders, free versus paid blessings, Protect in both animation modes, Dual Wield after a Fortuna rewind, and save/reload using a separate 1.2 slot.
