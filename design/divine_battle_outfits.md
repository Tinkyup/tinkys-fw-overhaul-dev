# Battle outfits for Mars, Kalla and Credna

Native 1.2.0, 2026-12-19. Rejected the first pass that recolored full class bodies. The second pass starts with personal rigs. Compare the three Blender outfit studies in deliver195/native12/studio after running blendwork/render_battle.py.

Aurora keeps hip jewelry and a blue to rose skirt, adding Trident shoulders and a split front. Jurah carries the Avatar fan behind a jewel sash. Smyrnos keeps his neck ring and dark indigo gold trim with the Avatar bodice and no large wings. The three new looks apply the same selective borrowing.

- Mars retains the sun pendant, open chest, striped cape, tassels and terracotta skirt. Blade contributes one raised pauldron, a sword arm guard and paired articulated hip panels. The Smoldering Sword lights the edge and belt tabs.
- Kalla keeps the peacock shoulders and diagonal heart border under a graduated petal fan. Apsaras contributes the forearm flare, shoulder leaves and luminous breast ornament. Her bow supplies the jade tone.
- Credna keeps the hood, gold chevrons, jewel belt and long plum robe. Eternal plates frame the stole and hips. The mallet supplies the cobalt light. The oversized halo and ropes stay on the class uniform.

The checks below remain useful for live testing. Blender approximates cloth settling. Static contact measurements include layered garments. Dynamic collision, mounts, the in-game shader and emitter brightness still require playtesting.

## Reference comparison

The current main AssetTable selects a distinct personal battle body through FWALT. The three references retain individual identities even where two share Avatar. Study the silhouette and material differences in matching poses before modeling. These are the verified body, class template and detailed effect bindings. Resolve # and part exclusions for the actual unit before rendering.

| Unit | Original → battle | Divine template | Detailed particles |
|---|---|---|---|
| Aurora | CD_010 → CD_010x | Trident CD_423# | Aquamarine RadialA on Loc_L_Weapon, Loc_R_Shield and Jnt_R_Hand, RadialB on Jnt_C_Spine2 |
| Jurah | CD_002 → CD_002x | Avatar CD_429# | SkyBlue RadialB on Jnt_C_Spine1 and Jnt_C_ClothCD1__Mt_10 |
| Smyrnos | CD_005 → CD_005x | Avatar CD_428# | LimeGreen RadialB on Jnt_C_Spine2 |

1. Render front, side, rear and attack poses for each three-way comparison in Blender. Mark which original features survive, which armor lines or cloth shapes come from the class, and which motifs are unique to the battle body. Record the material, color mask, skin weights, collision and emitter differences beside the images.
2. Build the same comparisons for the new designs. Preserve each personal palette, head, signature ornament and overall silhouette. Borrow a recognizable construction detail from the divine uniform. Treat the following as design proposals until those renders are reviewed.

| Unit | Source and class | Proposed focus |
|---|---|---|
| Mars | CD_004 and Blade CD_420# | Echo the blade edge in a single shoulder guard and overlapping hip plates. Keep the weapon sweep clear. Try a compact hand flare and a quieter upper back pulse. |
| Kalla | CD_007, current CD_z07 and Apsaras CD_419#(-A) | Sweep the cloth away from the drawing arm, carry the class trim through the opposite shoulder, and frame the quiver with a narrow back panel. Try a draw-hand flare and a restrained spine effect. |
| Credna | CD_006 and Eternal CD_414# | Repeat a circular clasp motif through layered mantle borders. Keep an open outline around the casting hands. Try a paired upper spine and outer mantle pulse. |

## Acceptance checks

- Preserve Kalla's CD_z07 improvements as a comparison baseline. Check Bk_00, Ig_ stiffness and right arm colliders against the new geometry. The earlier score went from 316 to 230 and still warrants review.
- Use the full skinned mesh, rig, inverse binds and cloth metadata in Blender. Inspect capsules, stiffness, limits, weighted tips, hair, body, hems, sleeves, hands, weapons, shields, quivers, mounts and armor. Measure intersections and review motion through idle, run, guard, charge, damage, normal and critical attacks, mounts and dismounts. Include all supported class and weapon combinations. Save the clips, pose list, before/after scores and remaining issues. Follow blendwork/survey.py, fixer.py, captest.py and bl_render.py and capework/clothfix.py.
- Use existing Model_Legend_God* particles that suit the palette. Verify each target joint, the matching SectionGodParticle pack, data_effect.elf registration and detailed aura entry in the main AssetTable. Check the simplified map view independently. See p1rec/backport_looks.py.
- Use gameplay-only copies with matching BFRES dictionaries, MATB texture keys, masks, shadows and LODs. Preserve cutscenes. Check p1rec/outfit_alt_data.py and the native outfit selector, preview, cancel, persistence, equip and class switches. Rebuild, audit, and verify in battle before marking complete.
