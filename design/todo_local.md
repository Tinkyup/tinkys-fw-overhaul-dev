# To do once development moves to the owner's PC (owner 2026-12-04)

Owner's wording kept in quotes. Status 2026-12-04: items 1-3 built (untested in game, see CHANGES.md); item 4 findings only, blocked.

## Queued 2026-12-19

[Mars, Kalla and Credna battle outfits](divine_battle_outfits.md) including the reference comparison, Blender collision checks and particle bindings.

## 1. Maria and Castor outfit cycles: same approach as playable Lyrah — BUILT 2026-12-04 (outfit_alt_data.py MARIA_CASTOR; Castor knight = CD_348a, owner)
"fix maria and castor exactly the way you fixed lyrah in outfit switching"
- **Maria:** "class outfit (add if not present), outfit/hair/accessories 104, outfit/hair/accessories 105".
  - The cycle is class outfit → the 104 look (body, hair, accessories) → the 105 look.
  - Add a class outfit step if she has none today.
  - Maria = `PID_マーナ` in outfit_alt_data.py; her current alternate is Martila, `AID_マルティラ`. Check which AssetTable rows use model 104 / 105 before building.
- **Castor:** "class outift, part1/2 look, knight look".
  - The cycle is class outfit → Part 1-2 look → knight look (`AID_カストール騎士`, today his alternate step).
- **How Lyrah was done** (p1rec/outfit_alt_data.py, LYRAH step; CHANGES.md "Outfit switch removed; playable Lyrah"):
  - **Step 2 rows:** her step-2 look's rows got an alternative keyed `!FWT3`.
  - **Step 3 rows:** her own rows got `FWT3`.
  - **Body row:** her body moved into its own row keyed `FWT3` + `JID_無職` / `デフォルト衣装` / `デモ` / `拠点`, so the class outfit shows on value 1.
  - **Button lists:** she joined `P3_PIDS` and left the alternate list `PICKS`.
  - **Row order matters:** a later matching AssetTable row wins field by field, and `null` clears (0x7ece40 / 0x7f1ac0).
- **Known issue this fixes:** with the old outfit boon off, Maria's / Castor's alternates looked the same as their normal look (noted 2026-12-03).

## 2. Fortuna, Eishet and Solel have no class outfits — BUILT 2026-12-04 (outfit_alt_data.py CLASS_BODY; also Eishet's riding pose)
- Owner: "fortuna, eishet and solel have no class outfits".
- The class-outfit step (value 1) shows no class outfit for them.
- Look at their AssetTable rows:
  - Is their body row keyed without `デフォルト衣装` (as Lyrah's row 2218 was)?
  - Do generic class body rows exist for their body type (体格)?
- PIDs: Fortuna `PID_フォトナ`, Eishet `PID_イシエト`, Solel `PID_ソレル`.

## 3. Outfit button looks greyed out but works — BUILT 2026-12-04 (outfit_cycle_code.py: display query 0x1496230)
- Owner: "for some units the class switch option is greyed out but you can still press it and make it switch".
- outfit_cycle_code.py made the button usable for any person with a 衣装 variable:
  - 0x14962F4: the enable query that sets +0xF2.
  - 0x149D828: the toggle gate.
- The grey look probably comes from a separate display check that still uses the game's availability bits (avail & 3 / avail & 0xC). Not traced: find what draws the disabled state and give it the same condition.

## 4. Capes clipping into mounts — BUILT 2026-12-04 for Gilchris, Klapka, Majide, Nathan, Creek (CHANGES.md "Capes clipping into mounts: Gilchris, ..."; untested). Mounts all have colliders; the fix is the rider cape setup of CD_348a. Other units: owner names them after testing
- Owner: "fix units with capes but no collision markers on mounted classes so the cape does not clip into the mount".
- Starting points (key names found in the vanilla AssetTable conditions; what each key does is not traced):
  - 女性兵前方干渉 (16 alternatives), 女性兵後方干渉 (11), 男性兵前方干渉 (4): look like front / back interference (collision) markers;
  - マント (2) and マント無し (10): cape / no cape.
- First steps:
  - List the units whose look has a cape and compare their mounted rows with a unit whose cape doesn't clip.
  - Then check which rows set those keys, and on which units or classes.
- Related earlier work: the riding-pose fix for Solel, Lyrah, Gladius, Maria and Eishet (CHANGES.md; eishet_anim_gate_code.py).

## Also open (from this session)
- **Prestige abilities:**
  - All 89 are built (parts 0-13, 2026-12-04; untested in game). Code patches they need: closecall_anyhp_code.py (Simon) and spread_status_code.py (Fortuna, Lyrah), both in-place IPS scripts. (design/prestige_abilities.md; p1rec/prestige_data.py / prestige_skills.py). The rest are tracked in CHANGES.md "Prestige abilities".
  - Skill numbers are at the 12-bit cap (pad 4095); 54 freed game numbers left for new rows (part 13).
  - Owner's answers: Cirnesh Killing Angle+ = Dex ÷ 2 % effective against armor, Crit+15. Ganshin's Furnace Heart rolls after each combat.
- **Benditz extra-pip bug:** waiting for the vanilla bmap scripts (p1rec/copy_vanilla_bmap.sh, run on the PC).
- **Release:** the test zip is still named 1.7.1, but it holds work done after the released 1.7.1. Ask the owner for the version number when releasing.
