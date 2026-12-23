# Battle outfits for the 1.2 compatibility update

Open the packed files in Blender 5.0.1. Each contains the fitted outfit, its rig,
a hidden weapon preview and studio lighting. The earlier comparison below shows Kalla, Mars
and Credna before the December 20 fitting pass.

![Kalla in jade, Mars in navy and ember, Credna in plum and white](Front.jpg)

| Rigged source | Battle ID | Class | Personal details | Linked glow |
| --- | --- | --- | --- | --- |
| [Kalla](Kalla.blend) | CD_x07 | Apsaras · CD_419a | Gold necklace, shoulder fans, pale back ornament and crossed ties, arm coils, belt, rear ribbon, ten hip jewels, green vines and folded leaves, one rose in the gold waist clasp | W4_017_Bw · jade |
| [Mars](Mars.blend) | CD_x04 | Blade · CD_420a | Original coat, belt, sword and sheath, eight-ray sun, sash, cuff and unlit sandal ties | W1_020 · ember |
| [Credna](Credna.blend) | CD_x06 | Eternal · CD_414a | White and gold breastplate, blue channels, folded hood, silver sleeve studs, shell chain, stole and winged buckle | W3_020 · blue |

## Inspect a fit

- The **Battle** collection has seven meshes on Kalla, six on Mars and five on Credna.
  Reveal the armature
  in the Outliner to pose them. Kalla’s **Rear ribbon and gold drops** and
  Mars’s **Full-length coat** can each be selected independently.
- Use **F12** to see emission. The **Weapon glow** shader group shares one
  color and master brightness across the outfit and handheld weapon. The
  outfit strength is 5.5 as on Aurora, Jurah and Smyrnos. The bow and hammer
  use archive masks at 7. Mars’s sword uses a fitted preview mask at 5.
  Scene lighting affects the lit material independently of the emission mask.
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

Use the current packed scenes for edits. The optional extractor below is for
updated comparison scenes with the same fitted geometry and glow groups.
Earlier comparison scenes lack the added parts and will fail validation.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/prepare.py -- --source /path/to/battle --output /path/to/new-directory
```

## Motion review

The earlier fitting pass used 371 Kalla, 165 Mars and 155 Credna poses including rest.
The widest gap across 27,855 paired seam vertices was 0.0084 mm or less.
The seam test excludes layered pieces. Motion uses captured body transforms
and approximated class cloth where captures are missing.

- Kalla’s battle row now hides the quiver. Check the restored middle skirt
  and ribbon during Attack SC and Attack S2. Check the drawing hand in
  IdleDStart and the spacing between the vines on each hip. Check the upper band under the right ruffle.
- Inspect Mars’s heel at sample 16 and the inner wrap at samples 22 and 35.
  The coat retains its original proportions. Watch the sheath as the coat
  swings forward in IdleStart and Attack C.
- Credna’s hood stays seated against the chest and stole. The side folds follow
  the clavicles, the rim bends with the neck and head, and the back chain stays
  anchored to the upper spine. Check the hammer against the lower robe.

### Kalla’s leaf garlands and hip ornaments

This section and the passes below it describe earlier scenes. The last pass
removed the middle skirt and replaced the garlands. check_vines.py applies
only to scenes before it and is kept in Git at 6096baef.

The **Leaf garlands** mesh combines the asymmetric Apsaras pattern with
Kalla’s own green vines. The top band connects ten stems below the right
ruffle. Their folded leaves cross the two lower vines and alternate with
eleven hanging leaves. The opposite hip carries a shorter double vine
with eleven leaves. Check the drawing arm and heel against the whole
mesh during AttackSC, including frames 138–168 and 192–204.

The green and sage surfaces sample the personal half of the battle
atlas. CD_007 shape 1 vertices 9651 and 9045 supply the vine and leaf
color flags. The right fan uses the existing skirt bones. Keep the
fitted flounce weights at each stem and verify all 32 connections. Measure
spacing at the widest part of each leaf. The drawing hand in IdleDStart
36 and wrist in AttackSC 204 clear the outward and inward curves of the
leaves. Keep the stems at regular intervals along each vine.

The two **Apsaras hip jewels** retain all 1,044 class triangles and their
original UVs. The back of each ornament attaches to the teal waistband
with two concealed fasteners. Check the forward right fastener in AttackS1
12 and 66. The gold pleats share a texture area with the feather tips.
Use the two original pleat strips for the gold material. Keep the feather
tips green. Recheck all ten inlays separately against the class glow mask.
Measure each lit patch in 3D against CD_419a within 5% of its class area.
Check the end tips in AttackSC 72 and 162 and AttackS2 72. Fit the backing
under the ties without reducing the entire ornament. The mint flounce uses the
outer face only. Keep the dark inner lining. The silhouette pass below
applies the plain class weave after the earlier waist material pass.

To rebuild both ornaments and the waist materials, run these commands
from the root with the local 1.2 class archives available. Use the resulting
scene as input to the vine step if both features need rebuilding.

```sh
PYTHONPATH=native12 python3 -B blendwork/battle12/kalla_hips.py --source /tmp/hips.npz
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/kalla_hips.py -- blendwork/battle12/Kalla.blend /tmp/hips.npz /tmp/plated.blend
```

To refit the vines, run the first command on a copy of the packed file.
Compare the result before replacing Kalla.blend. The second check uses
the local 220-pose cloth capture after the game export. Use --kalla
with export_game.py and --kalla --atlas with native12/battle_fit12.py
for this update. The atlas step is necessary for waist material changes.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/kalla_vines.py -- blendwork/battle12/Kalla.blend /tmp/Kalla.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/check_vines.py -- deliver195/native12/battle12/CD_x07 deliver195/native12/battle12/credna-review/kmotion2.npz
```

### Kalla’s necklace, shoulder leaves and class train

Use the saved scene for normal edits. To recreate this fitting pass, start
from the hip and garland fit at d1eb6755, also backed up locally under
`deliver195/native12/trainfit`. The source step reads the native class and
personal models. The Blender step copies a previously fitted scene unchanged
after checking the mesh identities. For new design parameters, use the
pre-fit backup as input.

```sh
D=deliver195/native12/trainfit
B=deliver195/native12/battle12
S=blendwork/battle12
PYTHONPATH=native12 python3 -B "$S/kalla_silhouette.py" --source "$D/shape.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_silhouette.py" -- "$D/before.blend" "$D/shape.npz" "$D/Kalla.blend"
```

After comparing the result and updating the packed scene, export and check
the actual outfit. Use the same cloth capture for both checks.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/export_game.py" -- "$B" --kalla
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/check_silhouette.py" -- "$B/CD_x07" "$B/credna-review/kmotion2.npz" "$D/shape.npz" "$D/../leafrestore/tie.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/check_vines.py" -- "$B/CD_x07" "$B/credna-review/kmotion2.npz"
python3 -B native12/battle_fit12.py --kalla --atlas
```

The personal necklace and fan share the back clasp. The Apsaras palette
lacks the original cloak pivots. Check the four exported influences on
each leaf and test against the whole skirt in AttackSC 138, 144 and 198.
Use all 2,558 class train vertices. The final train pass moves the
heart to the waist clasp. The teal ruffle gets the class gold hem. Both waist ties and the
mint fabric behind the garlands stay plain. Check for residual glow on
the ties and retain all ten hip inlays after texture compression.

### Kalla’s upper-back fitting

To rebuild the ornament, use the output of the silhouette step above or
the archived scene at 5b437be8. The local backup is in `backfit`. Reusing
a finished back fitting copies it unchanged. The personal back and belt
share color islands in CD_007. Keep the separate back UVs and copy the
normal and material maps to the same offset in the atlas.

```sh
F=deliver195/native12/backfit
PYTHONPATH=native12 python3 -B "$S/kalla_back.py" --source "$F/back.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_back.py" -- "$F/before.blend" "$F/back.npz" "$F/Kalla.blend"
```

After replacing the packed scene and exporting it, repeat both motion
checks above and run the additional fitting check below. It tests the
24 joins between the gold buds, scrolls, drop and ties, and the three
anchor points on the back of the bodice. Check the hair separately
in game. Run the atlas step after export to rebuild the model.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/check_back.py" -- "$B/CD_x07" "$B/credna-review/kmotion2.npz" "$F/back.npz"
```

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

### Kalla’s arm wraps and train

Start with the battle scene from f9910cf6 in leafrestore/before.blend.
The armfit/before-x07 input is the matching export for 98aa61a7, used
to identify the original shoulder vertices. Keep the files separate.

```sh
S=blendwork/battle12
B=deliver195/native12/battle12
D=deliver195/native12/leafrestore
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_vines.py" -- "$D/before.blend" "$D/Leaves.blend"
PYTHONPATH=native12 python3 -B "$S/kalla_train.py" --source "$D/all.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_train.py" -- "$D/Leaves.blend" "$D/all.npz" "$D/Heart.blend"
PYTHONPATH=native12 python3 -B "$S/kalla_arms.py" --source "$D/../armfit/before-x07" "$B/credna-review/kmotion2.npz" "$D/tie.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_arms.py" -- "$D/Heart.blend" "$D/tie.npz" "$D/Kalla.blend"
```

Heart.blend corresponds to 1d960ac9, with both close-set garlands,
32 leaves, a uniform class train and one rose on the gold waist clasp.
The last command produces the intermediate six-cord scene at de4ccda0.
For the current fit, start with that scene and its export. Local backups
are in petalseat. Rebuild from the project root.

```sh
S=blendwork/battle12
D=deliver195/native12/petalseat
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_seat.py" -- "$D/before.blend" "$D/before-x07" "$D/tie.npz" "$D/Kalla.blend"
```

This pass removes all six purple cords. It mounts the original shoulder
leaves to the scrolls on the back of the bodice and extends each CD_007
arm vine from its existing tip to the underside of the corresponding fan.
The original spirals keep their personal positions and weights. The
battle skeleton lacks the personal leaf chains, so the tips follow the
upper arms and twist joints. Compare the result, update Kalla.blend and
run the export, silhouette, back and garland checks above. The motion
tests use estimated cloth. Verify hair, draw and recovery in game.

### Kalla’s studio colors

The fitted scene from 6bf45888 and its export are in
`deliver195/native12/kallacolor/before`. The color pass uses CD_419a’s
cloth regions and CD_007’s existing leaf and belt swatches. The pink
tips follow each gold outline. The waist clasp retains its single rose.
The two packed base colors share one game texture.

```sh
S=blendwork/battle12
B=deliver195/native12/battle12
C=deliver195/native12/kallacolor
PYTHONPATH=native12 python3 -B "$S/kalla_palette.py" --source "$C/before/CD_x07" "$C/dye.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_palette.py" -- "$C/before/Kalla.blend" "$C/dye.npz" "$C/Kalla.blend"
```

Compare the result, update the packed Kalla.blend and export to a scratch
directory. Check the mesh arrays against the previous export. Blender can
round regenerated tangents slightly differently. Use the preserved mesh
arrays in the build and copy only Kalla_BC.png and Kalla_Base.png from the
new export. Check the final game model against the previous one.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/export_game.py" -- "$C/export" --kalla
cmp "$C/before/CD_x07/Kalla_EM.png" "$C/export/CD_x07/Kalla_EM.png"
cp "$C/export/CD_x07/Kalla_BC.png" "$C/export/CD_x07/Kalla_Base.png" "$B/CD_x07/"
python3 -B native12/battle_fit12.py --kalla --atlas
PYTHONPATH=native12 python3 -B "$S/kalla_palette.py" --check "$C/before" "$B"
```

### Kalla’s bare shoulder and leg

The same edit removes both faces of the fabric at her right waist
(UV islands 4717 and 20214). Mirror the skin from the left flank and
keep its upper edge inside the bodice. The gold outline stays open.

Start from the studio colors in e69343e1. The pre-edit scene, exports,
compressed game files and manifests are under
`deliver195/native12/kalla-bare/before`. Keep that backup intact.
The body uses the exposed side of CD_419a to rebuild the missing skin.
The new leg shares the original ankle ring. UV cuts stay on the face
corners so lower detail levels keep a continuous shin. Both shorts
openings have a lining. The remaining pink comes from the train tips.

```sh
S=blendwork/battle12
B=deliver195/native12/battle12
C=deliver195/native12/kalla-bare
M="$B/credna-review/kmotion2.npz"
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_summer.py" --source "$C/before/CD_x07" "$C/fit.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_summer.py" -- "$C/before/Kalla.blend" "$C/fit.npz" "$C/Kalla.blend"
```

Review the result and update the packed Kalla.blend before exporting.
Keep the six unchanged outfit meshes from the previous export. Check
the retained faces, the seam in motion and the decoded colors.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/export_game.py" -- "$C/export" --kalla
cmp "$C/before/CD_x07/Kalla_EM.png" "$C/export/CD_x07/Kalla_EM.png"
cp "$C/export/CD_x07"/{0,1}.*.npz "$C/export/CD_x07/"{Kalla_BC.png,Kalla_Base.png,parts.json} "$B/CD_x07/"
python3 -B native12/battle_fit12.py --kalla --atlas
python3 -B "$S/check_summer.py" "$C/before" "$B" "$C/fit.npz" "$M"
```

Repeat check_silhouette.py, check_back.py and check_vines.py with the
motion samples above. Validate the remaining cloth motion in game.

### Kalla’s hip plates at the class position

This pass follows the bare shoulder and leg pass. It moves the existing
hip jewel mesh to the front of each hip, takes its weights from the skirt
beneath and restores the class glow on the plate islands. It replaces the
placement made by kalla_hips.py, so run it again after that script. The
input scene must not contain the pass already. The scene from 1cfbc6c5 and
its export are in `deliver195/native12/kalla-plates/before`.

```sh
S=blendwork/battle12
B=deliver195/native12/battle12
C=deliver195/native12/kalla-plates
M="$B/credna-review/kmotion2.npz"
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_hips.py" --source "$C/hips.npz"
python3 -B "$S/kalla_plates.py" --source "$C/hips.npz" "$C/glow.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_plates.py" -- "$C/before/Kalla.blend" "$C/hips.npz" "$C/glow.npz" "$C/before/CD_x07" "$M" "$C/after/Kalla.blend"
```

Update the packed scene, export to a scratch directory and copy only
`7.*.npz` and Kalla_EM.png into the build folder. Then run
`battle_fit12.py --kalla --atlas` and the five checks. check_vines.py
allows brief skirt contact in the bow clips, below the class outfit’s own.

### Kalla’s waist without the middle skirt

This pass follows the hip plates. It removes the mint flounce, the pink
scallops under the gold pleats and the teal middle skirt. It lines the
pleats, widens the top of the train around the hips and hangs a mirrored
garland from the waistband on each side. The scene from adb5b2c4 and its
export are in `deliver195/native12/kalla-skirt/before`. Restore both to
bring the layers back.

```sh
S=blendwork/battle12
B=deliver195/native12/battle12
C=deliver195/native12/kalla-skirt
M="$B/credna-review/kmotion2.npz"
export PYTHONPATH="$PWD/native12:$PWD/$S"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_waist.py" -- "$C/before/Kalla.blend" "$M" "$C/Kalla.blend"
```

Update the packed scene, export with `--kalla` and copy every part and
parts.json into the build folder. Remove the old `7.*.npz`. The three
textures do not change. Then run `battle_fit12.py --kalla --atlas`,
check_waist.py, check_silhouette.py, check_back.py, check_summer.py and
check_braid_tips.py. Set `HUNG` in prepare.py and the triangle total in
battle_fit12.py if the mesh changes.

### Kalla’s skirt colors, slit trim and leaf lengths

The last pass so far. It dyes the shorts, starts the petals in deep teal
at the waistband, paints a gold edge on both sides of the front opening and
varies the garland leaves. The mesh keeps its faces. The scene before it and
its export are in `deliver195/native12/kalla-design/before`.

```sh
S=blendwork/battle12
C=deliver195/native12/kalla-design
M=deliver195/native12/battle12/credna-review/kmotion2.npz
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_design.py" --source "$C/before/CD_x07" "$C/colors.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_design.py" -- "$C/before/Kalla.blend" "$M" "$C/colors.npz" "$C/Kalla.blend"
```

Update the packed scene, export with `--kalla`, copy the export with
Kalla_BC.png into the build folder and run `battle_fit12.py --kalla --atlas`.
That step also gives the trim its metal in the MU sheet. Then run
`kalla_design.py --check "$C/before" deliver195/native12/battle12` and the
checks of the previous section.

### Kalla’s second string of leaves

`kalla_tier.py` hangs two more vines and eleven
leaves under each garland, 95 mm lower at the side and from the same
clasps, so the leaves cover the step between the pleats and the train.
It uses the garland builder of `kalla_waist.py` with the train as the
seat, so the string is mirrored and clears the cloth in all samples. The
first version (78ec1e78) copied the first string and cut into the pleats
and train in motion. The scene before this pass and its export are in
`deliver195/native12/kalla-tier/before`.

```sh
S=blendwork/battle12
C=deliver195/native12/kalla-tier
M=deliver195/native12/battle12/credna-review/kmotion2.npz
export PYTHONPATH="$PWD/native12:$PWD/$S"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_tier.py" -- "$C/before/Kalla.blend" "$M" "$C/Kalla.blend" 95
```

Update the packed scene, export with `--kalla`, copy the export into the
build folder and run `battle_fit12.py --kalla --atlas` and the Kalla checks
above. The textures do not change. `TIERED` in prepare.py and the triangle
total in battle_fit12.py hold the new counts.

### Kalla’s gold hem trim and skirt fade

The owner chose two of the A B C E previews of
`kalla_abce.py` and `kalla_abce2.py`. `kalla_hemtrim.py` adds a thin round
gold cord (900 triangles) along the visible hem of the back ruffle. It is
appended to the garland mesh after both strings, with the gold of the belt
fittings, and each ring is pinned to the closest point of the ruffle. The
same pass bakes the deeper skirt fade into Kalla_BC. The laces and the
bodice veins were previewed only. The scene before this pass and its export
are in `deliver195/native12/kalla-hem/before`.

```sh
S=blendwork/battle12
C=deliver195/native12/kalla-hem
M=deliver195/native12/battle12/credna-review/kmotion2.npz
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_hemtrim.py" data "$C/before/CD_x07" "$M" "$C/data.npz"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_hemtrim.py" -- apply "$C/before/Kalla.blend" "$M" "$C/data.npz" "$C/Kalla.blend"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_hemtrim.py" -- check "$C/before/Kalla.blend" "$C/Kalla.blend" "$C/data.npz"
```

Then export, copy the export with Kalla_BC.png into the build folder and run
`battle_fit12.py --kalla --atlas` and the Kalla checks. `TRIMMED` in
prepare.py, `TRIM` in check_waist.py and the triangle total in
battle_fit12.py hold the new counts.

### Kalla’s open back

The owner chose option a (“nothing”) of the back
options in `kalla_backopt_preview.py`. `kalla_openback.py` removes the jade
plate (283 faces) and the four back laces (232 faces) from the original
CD_007 dress mesh. They are separate pieces, and the collar centre with the
gold heart stays. `kalla_openback.json` lists their source vertices, and
check_summer.py leaves those faces out when it compares the original dress.
The scene before this pass is in `deliver195/native12/kalla-open/before`.

```sh
S=blendwork/battle12
C=deliver195/native12/kalla-open
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_openback.py" data <export of the previous scene>/CD_x07 "$S/kalla_openback.json"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_openback.py" -- apply "$C/before/Kalla.blend" "$S/kalla_openback.json" "$C/Kalla.blend"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_openback.py" -- check "$C/before/Kalla.blend" "$C/Kalla.blend" "$S/kalla_openback.json"
```

Then export, copy the export into the build folder and run
`battle_fit12.py --kalla --atlas` and the Kalla checks. `OPENED` in
prepare.py and the triangle total in battle_fit12.py hold the new counts.

### Kalla’s original shoulder leaves

`kalla_fans.py` puts the 1,554 leaf vertices and the 1,636
collar scroll vertices back to their CD_007 positions, with the CD_007 weights. The
battle rig has the same upper-body bones, but not the leaf cloth chains, so those
weights go to the twist joint (or Spine2 at the back). The two stems of
`kalla_seat.py` are removed. Both sides of all 11 leaves are painted in the
light pink of the train tips, sampled from Kalla_BC, fading into teal at the stem. The veins stay. Only Kalla_Base changes.
`kalla_fans.json` lists the source vertices for check_summer.py. The scene before
this pass is in `deliver195/native12/kalla-fans/before`.

```sh
S=blendwork/battle12
C=deliver195/native12/kalla-fans
N=deliver195/native12
export PYTHONPATH="$PWD/native12:$PWD/$S"
python3 -B "$S/kalla_fans.py" data "$C/before/CD_x07" "$N/battle12/credna-review/kmotion2.npz" "$N/petalseat/tie.npz" "$N/backfit/back.npz" "$C/fans.npz"
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_fans.py" -- apply "$C/before/Kalla.blend" "$C/fans.npz" "$C/Kalla.blend"
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_fans.py" -- check "$C/before/Kalla.blend" "$C/Kalla.blend" "$C/fans.npz"
```

The flag `--python-use-system-env` lets Blender use PYTHONPATH. check_back.py and
check_silhouette.py need it too, because they now read CD_007.

Then export, copy the export into the build folder and run
`battle_fit12.py --kalla --atlas` and the Kalla checks. `FANNED` in prepare.py and
the triangle total in battle_fit12.py hold the new counts. check_back.py and
check_silhouette.py now compare the scrolls and leaves with CD_007.

### Kalla’s arm vines grown into the leaves

`kalla_vinetops.py` adds one tube per arm (416 vertices, 824
triangles in all). Each starts inside the CD_007 vine where it thins out, covers the
old tip at full thickness, winds on for 89 mm and ends in the underside of the lowest
shoulder leaf with that leaf’s weights. The CD_007 vines and leaves keep every vertex.
The scene before this pass is Kalla.blend at commit afcda92a.

```sh
E=<export of the previous scene>/CD_x07
python3 -B "$S/kalla_vinetops.py" data "$E" "$N/battle12/credna-review/kmotion2.npz" "$N/petalseat/tie.npz" "$C/tops.npz"
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_vinetops.py" -- apply before.blend "$C/tops.npz" after.blend
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_vinetops.py" -- check before.blend after.blend "$C/tops.npz"
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_vinetops.py" -- motion <new export>/CD_x07 "$N/battle12/credna-review/kmotion2.npz" "$C/tops.npz"
```

`S`, `C` and `N` are as in the pass before. `motion` needs that pass’s fans.npz beside
tops.npz. `GROWN` in prepare.py and the total in battle_fit12.py hold the new counts.

### Kalla’s back heart

The last pass so far. `kalla_backheart.py` moves the UVs of the heart on the back collar to
the waist heart’s patch, so both show the same pink inlay. The scene before this pass is
Kalla.blend at commit 39950707.

```sh
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_backheart.py" -- apply before.blend after.blend
blender -b --python-use-system-env --factory-startup --disable-autoexec --python-exit-code 1 -P "$S/kalla_backheart.py" -- check before.blend after.blend
```

## Game integration

These packed scenes supply the native 1.2 meshes and emission masks.
Run from the project root in WSL with the local battle12 inputs available.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blendwork/battle12/export_game.py -- deliver195/native12/battle12
python3 -B native12/battle_fit12.py --atlas
```

The packer preserves CD_004's separate PartsA and shadow. The personal
holster's five distance meshes use the same transform in mars_sheath.py.
Keep the fitted Blender mesh and that transform in sync. The packer checks
the render mesh against the saved scene and checks inlay coverage on the
decoded atlas. See the [native port log](../../native12/PORTING.md) for
staging, installation and remaining live checks.
