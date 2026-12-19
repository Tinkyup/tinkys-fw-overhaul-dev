# Weapon and shield accents, native 1.2.0

Theodora's Silver Gauntlets use W5_004. The blue inlay is in the base color texture, outside the red change-color mask. There is no emissive texture on this material. The installed BFRES and MATB match the previous mod after decompression. The 1.2 hook at 0x10af9cc dispatches to the relocated weapon-color selection code, including the explicit-color exceptions. Changing the unit's primary color cannot tint unmasked pixels.

Run `python3 -B native12/audit_accents.py` in WSL with astcenc installed. See `deliver195/native12/accent-audit.csv`. The tool resolves the installed W and S trees above both update layers and base. It compares each pair with mods-131072 and samples UV-covered texels at mip zero, excluding shadow shapes. Includes arrows, quivers, class gear and props. This is an asset census, not a list of player items.

- 180 W models and 20 S models. The 199 pairs with both files match the previous mod. W8_000 lacks a companion material. 208 material rows have measurements. One W8_165 eye material has no matching base color.
- 119 weapons and 11 shields pass the mask binding checks. A filename alone is insufficient. Check shader, slot, embedded texture and ChangeColorR0. S_352 has a CM name but fails this combined check.
- W5_004 has 166,872 covered texels, 4,655 strongly masked and 2,614 fixed cyan candidates. Inspect W5_010, W5_011 and W5_013 next for the same color family. Other candidates include W2_022, W3_014, W3_015, W3_021, W4_013_Qv and W4_015_Qv.
- S_000 through S_004 have little saturated unmasked color left. S_005 through S_008, S_098, S_099, S_306 and S_306l lack a CM binding. S_006 and S_008 include blue candidates. Review S_388 and S_390 for fixed colored regions despite a binding.
- FixedColour and FixedCyan are separate visual heuristics. They discount mask and emission values of 32 or higher. Masked uses 128 as its cutoff. Texture size affects counts. Heraldry, painted metal, leather, gems and magic can be intentionally colored. Inspect regions individually before extending masks, keep neutral metal, shadows and glow separate, and compare red and blue units in battle. No recoloring was applied.
