# Battle outfits for the 1.2 compatibility update

Open the packed files in Blender 5.0.1. Each contains the fitted outfit, its rig,
a hidden weapon preview and studio lighting. The comparison shows Kalla, Mars
and Credna from left to right.

![Kalla in jade, Mars in navy and ember, Credna in plum and white](Front.jpg)

| Rigged source | Battle ID | Class | Personal details | Linked glow |
| --- | --- | --- | --- | --- |
| [Kalla](Kalla.blend) | CD_x07 | Apsaras · CD_419a | Original arm coils and belt, full rear ribbon, 15 rose hearts with jade drops | W4_017_Bw · jade |
| [Mars](Mars.blend) | CD_x04 | Blade · CD_420a | Original full-size coat, sun disk, sash and cuff | W1_020 · ember |
| [Credna](Credna.blend) | CD_x06 | Eternal · CD_414a | Folded hood, shell chain, stole and winged buckle | W3_020 · blue |

## Inspect a fit

- The **Battle** collection contains five skinned meshes. Reveal the armature
  in the Outliner to pose them. Kalla’s **Rear ribbon and gold drops** and
  Mars’s **Full-length coat** can each be selected independently.
- Use **F12** to see emission. The **Weapon glow** shader group shares one
  color and master brightness across the outfit and handheld weapon. The
  mask strengths are 5 for cloth and 7 for the weapon. The bow and hammer
  use archive masks. Mars’s sword uses a fitted preview mask.
- Enable **Equipment • fitted preview** for the viewport and render to see
  the weapon at rest. For Credna, select **Battle with hammer** as the scene
  camera to include the entire hammer. The weapon is a placement reference.
- The battle IDs identify the intended 1.2 assets. For each mesh,
  `source_asset`, `source_shape` and the point attribute `fw_vertex` retain
  its mapping back to the source. Mars’s coat keeps all 3,132 vertices,
  5,636 triangles and the 23 original cloth channels.

## Verify or extract

Run from the repository root. The default check opens the files read-only
and checks the rig links, vertex weights, topology counts, packed textures,
glow links, ribbon and coat dimensions. On Credna it also checks the two
shoulder folds, the chain and stole anchors, the concealed top of the stole
and matching weights across the hood's UV seams.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/prepare.py
```

For a new fitting pass, use the directory containing the approved three-view
Blender scenes as input. Choose a new output directory. The script isolates
the battle fits, recenters each complete rig and checks the saved files.
Review those files before replacing the checked-in copies.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/prepare.py -- --source /path/to/battle --output /path/to/new-directory
```

## Motion review

The fitting pass used 371 Kalla, 165 Mars and 155 Credna poses including rest.
The widest gap across 27,855 paired seam vertices was 0.0084 mm or less.
The seam test excludes layered pieces. Motion uses captured body transforms
and approximated class cloth where captures are missing.

- Kalla’s ribbon clears the petal train. Inspect its contact with the quiver
  in seven samples and the raised ruffle in twelve.
- Inspect Mars’s heel at sample 16 and the inner wrap at samples 22 and 35.
  The coat retains its original proportions.
- Credna’s hood stays seated against the chest and stole. The side folds follow
  the clavicles, the rim bends with the neck and head, and the back chain stays
  anchored to the upper spine. Check the hammer against the lower robe.

### Credna’s hood

In the original fit (ee72de4), the hood crossed the skin in seven source
poses and the shoulder guards in 140. The first refit (41574de) cleared
both. The hair reference still reached the lining in 27 of 900 checks.

The lining now sits deeper at the nape. Two concealed rows at the top of
the stole tuck down by up to 19 mm inside the hood. The exposed length of
the stole, its attachment points, the chain, all 900 hood triangles and the
original UVs are intact.

The saved rig cleared the arms, shoulder guards, head, glasses, hair,
hammer and the hood's own folds in 155 supplied poses and 745 interpolated
frames within the same clips. The smallest measured gaps were 4.56 mm to
the skin, 2.88 mm to the guards and 1.41 mm to the hair reference.

The head and hair were temporary fitting references. Check the final hair
motion in game, especially during the recovery in Attack C. The packed-file
check above covers the saved rig and mesh. The motion captures are separate.

## Game integration

These are LOD0 authoring sources. The fitted meshes have different topology
and bone palettes from the older outfits. Use the local 1.2 toolchain to
build the remaining LODs, bind the game materials, pack the models and test
them in game. The current package and its outfit table are unchanged.
