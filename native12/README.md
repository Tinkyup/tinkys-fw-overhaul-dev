# Native 1.2 offline port

This branch stages a review tree only. Keep it out of both live mod folders. The active installation and save files stay on 131072. No modded save should be opened in vanilla.

## Reproduce

Start at 09be0914 or its native branch descendant with the corresponding WIP. In WSL, from /home/claude, use the commands below. The legacy package.sh builds the 131072 input only. Keep that ZIP separate from the release.

```sh
# Only if the input ZIP is missing
(cd p1rec && bash package.sh)
python3 -B native12/sites.py
python3 -B native12/stage.py
python3 -B native12/layers.py
python3 -B native12/verify.py
```

FW_GAME selects the game root, FW12 selects the **patch overlay** (default updates/1.2), and FW_WIP selects the input archive. Use the partial patch as the overlay. Check unresolved paths against a separate full installation before approving them. Both NSO headers are checked. The site scanner uses the decoded text segment from deliver195/patch12/seg00 or seg10 if LZ4 decoding fails and verifies its NSO digest. Do not disable Python assertions.

The tested input was the local 2.0.5 WIP, SHA-256 ff714bc015ea8bf4be95a3ed3641c3c098af35f9879637d6ca475e1e3cdc9d7b. ZIP timestamps may vary. Rebuild all three steps together. Reports are under deliver195/native12. latest.txt selects the most recent completed stage. Keep the verification output with the corresponding stage.

If updates/1.2/exefs/main is absent the default switches to patch 1.2.
layers.csv compares native plus base against native plus 131072 plus base
on every staged path. Matching hashes settle the choice between these
two sources. They cannot establish whether a file was deleted.

## What the review tree contains

- romfs.csv covers every override and records decoded hashes. A dash in Staged means no override. Pending paths are provisional copies. DispoN and Dispos are both included. Runtime resolution of these maps and original-difficulty behavior still need checks.
- members.csv records the message and layout decisions. Native dialogue and the native selector take priority. Custom skill and item text is carried over. EUen follows USen. The System icon atlas is rebuilt by texture name. Review attributes, text limits, visuals and CNzh wording in the client.
- The base tables inherit the native seven support pairs and seven spell entries from P2. The builder removes their backports. Main AssetTable inherits native preview rows and includes the flying animation variant from the retired P0 override. Verify layer priority, including the default female animation. No P0, P1 or P2 asset table override is installed.
- The native blessing and appearance sheets replace the old layouts. Item categories follow the native IDs for existing items. Check new custom items and native icon indexing. The staged scripts use the native Anna roam check and add the two custom shops to native Part 3. Check Anna's custom shop placement conditions and recruitment flags.
- p2-keys.csv identifies five skill and six person overlaps. The native registry and save mapping must be checked before changing IDs. Confirm which P2 records win, retained custom progression, Prestige order, the three recruitment quests, no duplicate grants, and the final exclusion pad.
- records.csv covers every WIP IPS record including the root Gentler Burst copy. modules.csv groups them. skill-limit.csv covers the entire 4,655-word original pass. Normalized window matches only identify candidates. They do not establish branch destinations, live registers, class layouts or save compatibility. The disabled directory contains only complete direct instruction candidates that passed the local context and opcode checks.

## Remaining gates

Obtain a complete effective native RomFS and matching Obelisk compiler profile, hook sites and no-mod smoke test in a separate location. Check the 565 missing-base paths and 823 potential mod-only paths. Verify add-ons, message namespaces and every table layer. Bring up expanded skill storage, masks, save and roster support before any gameplay tests. Rebuild trampolines and dispatch tables from native function boundaries. Re-run the skill-limit pass last, check branch reach, register use, native hook conflicts and collisions across modules. The main IPS and all optional modules stay disabled until verified.

Validate gear-free Change Look, palette emission and weapon accessories, XP, unit grants, recruitment and all six blessing owners. Exercise paid and free commands in both orders with expiry, rewind, resume, a fresh map and replay. Test copied saves only after the compatibility hooks pass. Validate both difficulty profiles, optional toggles and rollback. No release or live installation is produced by these scripts.
