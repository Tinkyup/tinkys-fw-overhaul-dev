# FE:FW skill index limit: 4096 -> 32768

## What it does
The game packs every skill reference into a 32-bit handle: index in bits 0-11 (hence 4096), then a 7-bit modifier,
a 5-bit stack/level and a 5-bit counter. This mod repacks it: index in bits 0-14, the three fields shifted up by 3 bits,
and widens the per-unit has-skill bitset to match. Result: up to 32768 Skill rows.

It is a single exefs patch: `exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77.ips`, 4655 single-instruction swaps for game version 1.1.0
(build id DB93B0125F4850601D61C3EDDE012F8EB2ECFE77). There is no fixed skill list: it works with whatever number of Skill rows the installed mods
end up with. 11 of the swaps rewrite the game's skill save writer and reader so save files keep the vanilla format
(skills are stored by name hash, as the game already does).

`src/` has the patch as reviewable per-instruction lists, the script that builds the `.ips` from them, and `BUILD.md`.
Runtimes ignore this folder.

## Install
- **fefw-recomp / Obelisk Chamber / EmblemWeave**: copy the `skill_limit` folder into the runtime's `mods/` folder, then
  run Set up / Build in the launcher. Run it again whenever the mod is added or removed.
- **Emulators (Fortune's Eden, Eden, yuzu-based)**: copy the `skill_limit` folder into the game's mod folder, e.g.
  `user/load/04007EF01F8AE000/skill_limit/exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77.ips` for Fortune's Eden. Keep the file name as it is.
  The `src` folder can be left out.

## Tested
On fefw-recomp 0.5.2, Obelisk Chamber 0.3.2 and Fortune's Eden 1.7.6 (Windows):
- Without extra skills, units' skills, modifiers and has-skill bits are identical with and without the patch (vanilla
  game and a heavily modded one).
- With 32768 Skill rows: skills at 4200, 8191, 8192, 16383, 16384 and 32767 are learned with their own index, shown with
  name and help text, can be equipped, and give the same stats as the same skill below 4096.
- Saving and reloading with such skills equipped keeps them. Saves stay in the vanilla format and can be moved between
  these runtimes.
- A save made this way loads on an unpatched game (skills that no longer exist are dropped).

Not tested: battles using skills at 4096 or above, EmblemWeave, Switch hardware.

## Rules for users
- Do not remove this mod while a mod that pushes Skill rows past 4096 stays installed, and never save in that state:
  the unpatched game aliases those skills (4096 -> none, 4097 -> the second row, ...).
- On the recomp runtimes, run Set up / Build again after removing the mod.

## Plugins and code mods
Code that decodes skill handles itself with a 12-bit mask (`& 0xfff`) keeps working for skills below 4096, and misreads
skills at 4096 or above. Fix: read the index with `& 0x7fff` and, where the upper fields are used, the new positions
(modifier bits 15-21, stack 22-26, counter 27-31; has-skill bitset word index `idx >> 5`, up to 1024 words). A plugin
can also read the index width from the game code (the `bfxil` at main+0x849660), so it works with or without this mod.
The RNC FEFW Mod Pack does this from its next release.

## Known limits
- The class-change compare list sorts with a key that assumes learn level <= 63 and skill level <= 15 (true for all
  vanilla rows); beyond that only the display order of that list changes.

## License
GPL-3.0, see `skill_limit/LICENSE`.

## Files
- `exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77.ips` sha256 `845869102471eef21c1e1d5c4c3efda8367df9e94b01dfdca1e27683b6fb167d`
