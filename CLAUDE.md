# Tinky's FW Overhaul: dev project

This is a mod for **Fire Emblem: Fortune's Weave** (Switch, title `04007EF01F8AE000`, update `131072`). The current build is **v1.6**.

- Full handoff: [HANDOFF.md](HANDOFF.md). It covers the layout, the build steps, how patches are written and the verified game-code addresses.
- Dev log: [out143/04007EF01F8AE000/CHANGES.md](out143/04007EF01F8AE000/CHANGES.md). It lists every change with its script, its backup and the order to run code scripts in. **Read it before saying something can't be done, and before redoing work.**

## Environment (this PC)

- The scripts run in **WSL Ubuntu**. `/home/claude` is a symlink to this folder (`/mnt/c/Fortune's Weave/TinkyFW`), so the absolute paths in the scripts work unchanged.
- The game dump is at `C:\Fortune's Weave\updates\131072`, which WSL sees as `/mnt/user-data/uploads/131072` through a symlink. It is read-only for us: never write there.
- Run commands through WSL. PowerShell 5.1 strips embedded double quotes, and the apostrophe in "Fortune's" breaks inline quoting, so put anything non-trivial in a `.sh` file and run `wsl -d Ubuntu -- bash /mnt/c/.../script.sh`.
  - System setup that needs root uses `wsl -d Ubuntu -u root` (sudo asks for a password).
  - Python packages (apt): python3-numpy, python3-zstandard, python3-capstone; Ubuntu 26.04 has Python 3.14.
- `gd/x/GameData` is a **copy** of the update's `romfs/GameData`: the vanilla tables the scripts compare against (`VAN`/`V`), copied on 2026-12-02.
  - It was checked to be the right base: the mod's AssetTable has all 5 update-only rows and none of the 5 base-only rows.
- The "dev kit addon" zip (2026-12-03) supplied `work33/`, `deploy/` and `ts_orig/`. Its `gd/x/GameData` was byte-identical to the copy above.
- First local build (2026-12-03) of `package.sh release`:
  - It passed: 4 × `problems [] 0`, `exit 0`.
  - The rebuilt "with outfits" zip matches the released v1.6 zip: all 362 entries have the same size and CRC.
- Still missing, but only older scripts use them: `repo/fefw-editor` (`fefw_core`, `fefw_save`, `fefw_layer`), `lord195`, `save143`, `work160`, `animtool`, `asf`, `work155`, `sync193`, `work68`.
- Build: `cd /home/claude/p1rec && bash package.sh release`. Check that `grep -c "problems \[\] 0"` on the log prints 4 and that the log ends with `exit 0`. Zips go to `/home/claude/deliver195/`.

## Owner's standing rules (always follow)

- Don't give wrong information, and don't infer. Say what was checked, and label anything that wasn't verified.
- When tracing behaviour, check the **game code** (`exefs/main.mem`, `disasm.py`, `callers.py`, `sref.py`), not only the save.
- Always write files in the correct format: schema field types, the **schema's** list entry size, msbt.
- **Ask for approval before changing abilities or learnsets.** A reply that isn't a clear "approve" means no change, or ask again.
- When loadouts are edited, update **all saves**.
- Don't touch cutscenes.
- Game text keeps the game's own wording style. Never put English in Chinese (CNzh) text.
- Help-text limits: 3 lines, at most 55 characters per line in EN and 24 in CN.
- Zip names have no underscores.
- The no-difficulty packs keep the base AI, growths and skirmish enemies.
- Player-facing changelogs never say "untested". CHANGES.md is the dev log and does mark untested items.
- When the owner says a version is released, log it in CHANGES.md.
- Untrusted downloads go in their own directory, and Python runs on them with `-I`.

## Patch conventions (short; details in HANDOFF.md §4)

- Every data script makes a backup before its first run (`X.before_<tag>.bin` / `bak_<tag>/`), is idempotent, and diffs its result against the backup.
- Code goes into the IPS32 at `Mods/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77...ips`. Record offset = game address + 0x100. Each code script keeps its records in `bak_<tag>/written.json`.
- **Order matters** for code scripts: some rebuild the IPS from an older backup, and the in-place scripts must run again after them. CHANGES.md gives the order per script.
- Log every change in CHANGES.md, including its script, its backup and whether it was tested in game.
