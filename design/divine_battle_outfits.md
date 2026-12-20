# Battle outfits for Mars, Kalla and Credna

Native 1.2.0, 2026-12-19. Rejected the first pass that recolored full class bodies. The second pass starts with personal rigs. Compare the three Blender outfit studies in deliver195/native12/studio after running blendwork/render_battle.py.

Aurora keeps hip jewelry and a blue to rose skirt, adding Trident shoulders and a split front. Jurah carries the Avatar fan behind a jewel sash. Smyrnos keeps his neck ring and dark indigo gold trim with the Avatar bodice and no large wings. The three new looks apply the same selective borrowing.

- Mars retains the sun pendant, open chest, striped cape, tassels and terracotta skirt. Blade contributes one raised pauldron, a sword arm guard and paired articulated hip panels. The Smoldering Sword lights the edge and belt tabs.
- Kalla keeps the necklace, crossed straps, lower leaves and diagonal heart border. Apsaras contributes a short winged cape, one flared sleeve and the petal skirt. Fit the cape to the necklace, leave both braids clear and match the metal to the necklace. Keep the white silk above the turquoise hem.
- Credna keeps the hood, gold chevrons, jewel belt and long plum robe. Eternal plates frame the stole and hips. The mallet supplies the cobalt light. The oversized halo and ropes stay on the class uniform.

The checks below remain useful for live testing. Blender approximates cloth settling. Static contact measurements include layered garments. Dynamic collision, mounts, the in-game shader and emitter brightness still require playtesting.

## Reference comparison

The current main AssetTable selects a distinct personal battle body through FWALT. The three references retain individual identities even where two share Avatar. Study the silhouette and material differences in matching poses before modeling. These are the verified body, class template and detailed effect bindings. Resolve # and part exclusions for the actual unit before rendering.

| Unit | Original → battle | Divine template | Detailed particles |
|---|---|---|---|
| Aurora | CD_010 → CD_010x | Trident CD_423# | Aquamarine RadialA on Loc_L_Weapon, Loc_R_Shield and Jnt_R_Hand, RadialB on Jnt_C_Spine2 |
| Jurah | CD_002 → CD_002x | Avatar CD_429# | SkyBlue RadialB on Jnt_C_Spine1 and Jnt_C_ClothCD1__Mt_10 |
| Smyrnos | CD_005 → CD_005x | Avatar CD_428# | LimeGreen RadialB on Jnt_C_Spine2 |

The matched front and rear views in deliver195/native12/Refit show three different ways of simplifying a class uniform. At LOD 0 the counts below include apparel and omit body, shadow and gradation shapes. The rear height is the lowest triangle centre behind z = −0.10 in model space. These numbers are useful for comparing silhouettes. They cannot identify which vertices the artists reused.

| Original, class and battle | Apparel triangles | Rear height |
|---|---|---|
| Aurora 010, 423a, 010x | 25,417 / 25,404 / 25,477 | 0.01 / 0.19 / 0.19 |
| Jurah 002, 429a, 002x | 17,794 / 29,889 / 29,322 | 0.00 / 0.30 / 0.30 |
| Smyrnos 005, 428a, 005x | 21,886 / 27,055 / 15,096 | 0.06 / 0.14 / 0.10 |

Aurora lifts the floor-length gradient gown to the Trident hem. The white mantle, star fringe and large pearl swags give way to an asymmetric opening, a smaller pearl accent and a gold floral edge. The blue-to-rose gradient and crown still identify her at a distance. Kalla follows that hem treatment. The floor train becomes a curved silk underskirt and the longer pink-tipped petals frame the boots. The leaf tips emerge from the gold rim below the crossed straps.

Jurah loses the broad white collar and long red-lined cape. The Avatar robe ends near the knee and the fan sits on the back. A small collar, the central pink accent and fitted gloves leave a clean outline around the arms. This is why Kalla loses the feather ruff and separate shoulder plate. Her folded cape, gold fastening and sleeve carry the wing as a single design.

Smyrnos trades the cropped top and long sash for a narrower split robe. The dark geometric stole and bracers frame the torso, and his thin crescent survives without the class wings. Credna follows that hierarchy with a narrow rear ring and a quieter stole. Mars uses one dominant shoulder, a clear sun pendant and an uninterrupted diagonal fold.

| Unit | Source and class | Outfit study |
|---|---|---|
| Mars | CD_004 and Blade CD_420# | Carry the blade edge through the guard and hip plates. Warm the metal edges and retain the unit colour masks. Tuck the lower edge of the sash under the red fold. |
| Kalla | CD_007, CD_z07 and Apsaras CD_419#(-A) | Keep one wing and remove the raised back appliqué. Seat the original pale leaves low in the rear waistband. Check silk, outer petals, waist and thighs separately during turns. |
| Credna | CD_006 and Eternal CD_414# | Repeat the original clasp's gold chevrons and blue centre on the shoulder and hip plates. Keep the hood and clasp dominant. |

## Acceptance checks

- Preserve Kalla's CD_z07 improvements as a comparison baseline. Check Bk_00, Ig_ stiffness and right arm colliders against the new geometry. The earlier score went from 316 to 230 and still warrants review.
- Use the full skinned mesh, rig, inverse binds and cloth metadata in Blender. Inspect capsules, stiffness, limits, weighted tips, hair, body, hems, sleeves, hands, weapons, shields, quivers, mounts and armor. Measure intersections and review motion through idle, run, guard, charge, damage, normal and critical attacks, mounts and dismounts. Include all supported class and weapon combinations. Save the clips, pose list, before/after scores and remaining issues. Follow blendwork/survey.py, fixer.py, captest.py and bl_render.py and capework/clothfix.py.
- Use existing Model_Legend_God* particles that suit the palette. Verify each target joint, the matching SectionGodParticle pack, data_effect.elf registration and detailed aura entry in the main AssetTable. Check the simplified map view independently. See p1rec/backport_looks.py.
- Use gameplay-only copies with matching BFRES dictionaries, MATB texture keys, masks, shadows and LODs. Preserve cutscenes. Check p1rec/outfit_alt_data.py and the native outfit selector, preview, cancel, persistence, equip and class switches. Rebuild, audit, and verify in battle before marking complete.
