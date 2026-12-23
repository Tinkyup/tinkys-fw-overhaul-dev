# Tinky's FW Overhaul: dev project

This is a mod for **Fire Emblem: Fortune's Weave** (Switch, title `04007EF01F8AE000`, update `131072`). The [pack README](out143/04007EF01F8AE000/README.md) sets the version. The December 16 handoff covers **v2.0.0b**.

- **Start with [HANDOFF.md §12](HANDOFF.md#12-transition-checklist)** and the latest dev log entries. The per-unit Outfit button replaced the global boon. Edit only the main AssetTable. Keep retired builders outside the pack.
- Full handoff: [HANDOFF.md](HANDOFF.md). It covers the layout, the build steps, how patches are written and the verified game-code addresses.
- Dev log: [out143/04007EF01F8AE000/CHANGES.md](out143/04007EF01F8AE000/CHANGES.md). It lists every change with its script, its backup and the order to run code scripts in. **Read it before saying something can't be done, and before redoing work.**

## Environment (this PC)

- The scripts run in **WSL Ubuntu**. `/home/claude` is a symlink to this folder (`/mnt/c/Fortune's Weave/TinkyFW`), so the absolute paths in the scripts work unchanged.
- The game dump (update) is at `C:\Switch\Fire Emblem Fortune's Weave\updates\131072`, which WSL sees as `/mnt/user-data/uploads/131072` through a symlink. The base game is at `C:\Switch\Fire Emblem Fortune's Weave\base` (exefs, romfs). Both are read-only for us: never write there.
- Run commands through WSL. PowerShell 5.1 strips embedded double quotes, and the apostrophe in "Fortune's" breaks inline quoting, so put anything non-trivial in a `.sh` file and run `wsl -d Ubuntu -- bash /mnt/c/.../script.sh`.
  - System setup that needs root uses `wsl -d Ubuntu -u root` (sudo asks for a password).
  - Python packages (apt): python3-numpy, python3-zstandard, python3-capstone; Ubuntu 26.04 has Python 3.14.
- `gd/x/GameData` is a **copy** of the update's `romfs/GameData`: the vanilla tables the scripts compare against (`VAN`/`V`), copied on 2026-12-02.
  - It was checked to be the right base: the mod's AssetTable has all 5 update-only rows and none of the 5 base-only rows.
- The "dev kit addon" zip (2026-12-03) supplied `work33/`, `deploy/` and `ts_orig/`. Its `gd/x/GameData` was byte-identical to the copy above.
- First local build (2026-12-03) of `package.sh release`:
  - It passed: 4 × `problems [] 0`, `exit 0`.
  - The rebuilt "with outfits" zip matches the released v1.6 zip: all 362 entries have the same size and CRC.
- `capework/` (cape tools: skl.py, ud.py, resdic.py, cape_like_*.py, bird_col.py, fan_col.py, cape_eshmel_grow.py) and `capein/` (its input models) were added by the owner on 2026-12-04.
- Still missing, but only older scripts use them: `repo/fefw-editor` (`fefw_core`, `fefw_save`, `fefw_layer`), `lord195`, `save143`, `work160`, `animtool`, `asf`, `work155`, `sync193`, `work68`.
- Build the WIP from `/home/claude/p1rec` with `bash package.sh`. Use `release` for a release build. See [HANDOFF.md §3](HANDOFF.md#3-build-and-package) for validation and output paths.

## Git / GitHub / cloud sessions

- The project repo is **Tinkyup/tinkys-fw-overhaul-dev** (baseline pushed on 2026-12-03 as strawpedro/tinkys-fw-overhaul-dev; GitHub redirects the old name). It is **public** by the owner's decision (2026-12-05), although it contains game data and code (`main.mem`, `gd/x`, the arcs).
- Ignored by `.gitignore`: the build outputs (`deliver195/`, `excl/`, `nodiff/`), caches, and `repo/fefw-editor/.git_upstream/` (that folder's upstream clone history, kept on disk only).
- On this PC, git and gh run in WSL. gh is logged in as strawpedro; the token is stored in plain text in WSL `~/.config/gh/hosts.yml`. Commits use the GitHub noreply address.
- In a **cloud session**: run `bash cloud_setup.sh` from the repo root. It links `/home/claude` to the checkout and installs numpy, zstandard, capstone and zip. Then build with `package.sh` as usual.
  - Not in the repo: the full game dump (`/mnt/user-data/uploads/131072`). Scripts that read the update romfs directly fail without it: `iconjob/`, the sound-file checks, and the Layout/Msg sources of some older scripts. `gd/x/GameData` covers the vanilla tables.
- Work done in the cloud reaches this PC only through git: push there, then `git pull` here (in WSL, from `/home/claude`).
- One commit per fix. Keep CHANGES.md in the same commit as the change it logs.

## Owner's standing rules (always follow)

- Don't give wrong information, and don't infer. Say what was checked, and label anything that wasn't verified.
- When tracing behaviour, check the **game code** (`exefs/main.mem`, `disasm.py`, `callers.py`, `sref.py`), not only the save.
- Always write files in the correct format: schema field types, the **schema's** list entry size, msbt.
- **Ask for approval before changing abilities or learnsets.** A reply that isn't a clear "approve" means no change, or ask again.
- When loadouts are edited, update **all saves**.
- Don't touch cutscenes.
- Game text keeps the game's own wording style. Never put English in Chinese (CNzh) text.
- Always keep both US and UK text updated (owner, 2026-12-10). The zips get Msg/EUen = the mod's Msg/USen from `package.sh`; a direct install into the live mods folder must copy every changed USen file to EUen too.
- Help-text limits: 3 lines, at most 55 characters per line in EN and 24 in CN.
- Zip names have no underscores.
- Keep base AI, growths and skirmish enemies in the Original Difficulty reference tree.
- Player-facing changelogs never say "untested". CHANGES.md is the dev log and does mark untested items.
- When the owner says a version is released, log it in CHANGES.md.
- "Always set up obelisk for me if any code patch changes" (owner, 2026-12-20). After every install that changes an IPS file, make sure the game is closed, then run `python3 -B native12/setup_live.py` in WSL. The launcher may stay open ("YOU DONT NEED TO CLOSE THE LAUNCHER TO INSTALL", owner, 2026-12-23): add `--allow-launcher` then. It runs ObeliskChamber's Set up, keeps the compiler evidence and runs check_recruits.py and audit_live.py. Report the result.
- "if it crashes check crash log", "ALWAYS" (owner, 2026-12-22). After any crash of the game, the launcher, Set up or a script, read its crash log before retrying or guessing a cause, and report what the log says.
- Untrusted downloads go in their own directory, and Python runs on them with `-I`.

## Patch conventions (short; details in HANDOFF.md §4)

- Every data script makes a backup before its first run (`X.before_<tag>.bin` / `bak_<tag>/`), is idempotent, and diffs its result against the backup.
- Code goes into the IPS32 at `Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77...ips`. Record offset = game address + 0x100. Each code script keeps its records in `bak_<tag>/written.json`.
- **Order matters** for code scripts: some rebuild the IPS from an older backup, and the in-place scripts must run again after them. CHANGES.md gives the order per script.
- Log every change in CHANGES.md, including its script, its backup and whether it was tested in game.
