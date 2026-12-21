# Pointer audit of the native 1.2 pack, 2026-12-21

This audit was read-only and covers stage clearance-2lfnt49z. It found six addresses or offsets with pre-1.2 values. **All six were fixed afterwards**, in 6efcbbf3 to 22398075. None of the effects has been played.

## Inputs

| Input | Value |
|---|---|
| Old main | `DB93B0125F48…` in `updates/131072/exefs` |
| New main (1.2) | `BDE67CF40E0F…` in `updates/131072/1.2/exefs` |
| `native12/common.py` | uses exactly these two and asserts both IDs |
| Pack audited | stage `clearance-2lfnt49z` (HEAD `11cb1419`), zip SHA-256 `f749a56ffc3bd4cd723baddcdbdb4ee9ec21ae68409e55e832b9794fc4179bcf` |
| Installed profile | matches the current manifest (`audit_live.py`: 1,769 files, 32,763 records). This is the work after v2.0.6, not the v2.0.6 zip |

Addresses are old → 1.2. "Stock" is unmodified game code. Old and 1.2 stock code were aligned instruction by instruction (99.25% of the old text maps).

## Confirmed mismatches

| # | Where | In the audited pack | Fixed value | Compared with |
|---|---|---|---|---|
| 1 | Part 3 clear data at game clear (`bak_cdgameclear`), 0x1577d44 → 0x1575284 | `ldr x9,[x9,#0x350]` = 0x224a350 | `#0x358` | The stock army walk this was transcribed from reads +0x350 at 0x1331384 and +0x358 at 0x133a184 |
| 2 | Clear data gear walk (`bak_cdgear`), 0x1823b0c → 0x180adac | same | `#0x358` | same |
| 3 | Clear data gear walk (`bak_cdgear`), 0x184ebf4 → 0x1838b54 | same | `#0x358` | same |
| 4 | Army match in command battles (`bak_armymatch`), 0xf7f438 → 0xf7e818 | `add x8,x8,#0x968` = 0x2296968 | `#0xb98` (0x2296b98) | Old 0x2256968 has 14 stock references. 1.2 has 14 to 0x2296b98 and none to 0x2296968 |
| 5 | Accessory colour in the aura hook, site 0x10a73e4 → 0x10af984, replayed at 0x31822c | `add x20,x20,#0x964` = `Negotiation_SP_Scouting_Yan_m01` | `#0xa27` = `Mat_Acc` | Strings read from both mains. The page was converted, the low half was not |
| 6 | Enemy Level slider redraw (`bak_enemylvc`), 0x1966db8 → 0x1933bb8 | `ldr x8,[x8,#0x150]` | `#0x170` | Same stock sequence at 0x19641b8 (+0x150) → 0x199368c (+0x170). `growth.py` already makes this change for the other sliders |

What the code shows about each effect:

- **1 to 3.** The walk takes the unit pool from the wrong global, then follows +0x38 and +0x87c40 from it, for one of the army lists. The result could be a skipped list or a crash while clear data is written. Which one was not established. Fix these first.
- **4.** The command battle part of army matching walks a different vector from the request list. The map part does not use this address.
- **5.** `x20` is the material name for three following colour calls (0x10af998 onward), so they no longer name `Mat_Acc`.
- **6.** The row compares itself with the wrong menu field, so its selected flag is wrong on redraw.

Causes: `pages.relocate` converts one consumer per `adrp`, so a second consumer keeps its old low half (4). `adapt.operands` sets page 0x224a000 for 0x1576c70, 0x18228b8 and 0x184ebe8 and leaves the low half (1 to 3). Replayed instructions are not compared with the 1.2 instruction at the hook (5). Menu offsets inside older slider code were not all moved (6).

test_pointers.py now checks every consumer of each page, compares replayed instructions with the 1.2 site and checks the selected row field of the sliders. It reports exactly these six on the audited build and none after the fixes.

## Suspicious, needs a look in game

| Where | What was found | How checked |
|---|---|---|
| `FacilityScene.bin` against native `FacilityScene_P2.bin`, sheet 施設_キャラ反応 | Four reactions exist in both with different expressions: Jura (mod ニコ, native 喜び), Smyrnos (期待, None), Aurora (喜び, None), Anna (喜び, None) | Row comparison. Which one the game uses was not traced |
| Fields with no typed proof | 1,195 field words could not be tied to a known object by the tracer. All are graded now, see [Smaller field reads](#smaller-field-reads) | Register tracing plus stock shift counts, then a second pass per struct and offset |

## Checked, fine

| Area | Result |
|---|---|
| Existing scripts | All 14 exit 0: `check_pointers` (972 contexts, 10,089 branches, 468 pages), `audit_live`, `check_recruits`, `check_blaze_icons` and the ten `test_*` checks run |
| 41 changed contexts, 7 changed landings | Listed and read. Differences are inserted arguments, padding, moved neighbours and the known +0x20 menu shift. No wrong hook site found |
| New native boon kind | 1.2 raised the boon list from 32 to 33 entries and added kind 32. The mod's list of 80 covers it and the mod's own kinds start at 33, so nothing collides |
| Hook sites and branch targets | 966 sites and 1,095 targets agree with the alignment. The 6 that differ are repeated blocks or rewritten functions. 0x7f0e40 → 0x7f0aa0 is a rewrite with the same argument and table |
| Global addresses | 301 agree with stock references, 145 are mod BSS, 59 are mod data. 0x22c9748 has matching stock uses. Two string references read the same text |
| Replayed instructions | 208 unchanged, 4 changed and correct, 193 branch or page forms covered by the branch and page checks. Only row 5 is stale |
| Code duplicated by the compiler | 3 hook contexts have extra copies in 1.2. Every copy is already patched |
| Unit structure | 310 field uses compared, none moved |
| Duel, shield scene, aura, divine glow, party slot and enemy switch fields | Stock code in the host functions, or on the same object, uses the same offsets in both builds |
| Schemas and strides | 204 shipped tables equal the 1.2 schema (or the last schema where 1.2 ships none). No table pointer leaves its file. `format_check.py`: 0 problems |
| Rows | No row that is new in 1.2 is missing. The other missing rows were already missing before the port |
| References | No added SID, JID, IID, PID, AID, EID, HID, GID, VID or LID points to a missing row. No added text ID lacks a label in USen or CNzh. USen and EUen labels match. No added AssetTable model lacks a file |
| P2 keys | Four skills are in both `Skill.bin` and `Skill_P2.bin` with identical rows. The other shared keys match stock 1.2 |
| Skill IDs above 4095 | Highest is 4310. `check_recruits.py` passes on 4,663 native sites and 132 expanded masks |

Four voice line labels in `LG_1_M12` (Cle and Mys, `_003` and `_004`) are missing from the mod's text in every language. They exist in the base game too, so this is older than 1.2 and is not a pointer problem.

## Smaller field reads

Second pass over the 1,195 words, grouped by object and offset (482 groups) and compared with stock 1.2 code. One row per read is in [small-reads-2026-12-21.csv](small-reads-2026-12-21.csv).

| Grade | Reads |
|---|---|
| Right for 1.2 | 1,177 |
| Wrong | 5, all listed above (rows 1 to 5) and fixed |
| Cannot be proven | 13 |

- Of the 1,177, 489 are low halves of global addresses, 456 struct fields, 56 stack slots and 25 table columns. 110 are strings and hash data that the first pass read as instructions. The rest is mod data, string bytes and one word of unreachable code.
- The 13 are in two code bodies, from 0xea2e74 (12) and 0x168bb24 (1). No branch or pointer to them was found in either build, so nothing shows which object they use. Following every patched word from the game's code also does not reach them. They do nothing as long as that holds. 1.2 addresses: 0xea6298, 0xeb57b4, 0xecfb4c, 0xecfb58, 0xecfe88, 0xecfe94, 0xed4a78, 0xec3998, 0xed9d4c, 0xed3730, 0xed8dd0, 0xedbc90, 0x168db04.
- Row 6 above was outside this set.
- Where a read had several possible objects it was graded on those with stock accessors. 521 other reads that the first pass tied to an object without a stock check were not checked again. AssetTable, Costume restriction and Skill blessing rows are larger in 1.2. No read here was found to use them, but that was not proven for every read.

## Not covered

- Nothing was played. No effect above was reproduced in game.
- `native12/verify.py` was not run. Its format check was run directly.
- 30 stretches of old code (0.75%) have no aligned 1.2 counterpart. 6 hook or branch records fall there. 232 displaced instructions are not replayed by the mod; whether each omission is still right in 1.2 was only reviewed through the changed contexts.
- 16 addresses near 0x1379890 and 0x13c01e8 look like data read as code. They were not proven.
- Condition strings inside AssetTable, Lua scripts, animation, effect and sound files were not searched for dead names.
- Saves were not opened.

Working scripts and logs are local, in `deliver195/native12/ptraudit1221/`.
