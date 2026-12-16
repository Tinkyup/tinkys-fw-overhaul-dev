> Historical snapshot. Start with the [current transition checklist](../HANDOFF.md#12-transition-checklist) before following these notes.

DESIGN PROPOSAL: ONE PACK WITH TWO IN-GAME SWITCHES (Outfits, Difficulty changes)

This is static analysis only. No repo files were changed and nothing was tested in game.

My own checks in this pass:
- gd/x/GameData/Dispos has 171 files, out143 Mods Dispos has 163 and nodiff/w has 146. So base copies of the 17 Dispos files that are dropped in no-difficulty are available locally. That they are byte-identical to the dump was not checked.
- Job.bin field 16 敵軍スキル in out143 contains more than SID_難易度_強化. For example, 18 rows hold [SID_直前防御, SID_必殺守備, SID_難易度_強化] and 7 rows hold [SID_暗月, SID_魔防の大防御, SID_難易度_強化]. In nodiff/w, all 138 rows are [].
- p1rec/package.sh lines 8 and 16-19 build the excl and nodiff trees.

0. CORE MECHANISM (shared)

Switch storage:
- Two Boons of Salvation rows (the menu tracer's plan), cloned from the Carry-Over row 83:
  - kind 65, variables 因果報酬_レベル_5章以降 / 因果報酬_状態_5章以降
  - kind 66, variables 因果報酬_レベル_6章以降 / 因果報酬_状態_6章以降
- Data and text only: a Reward.bin row, plus Achievement.msbt in USen and CNzh, following the carry_boon.py pattern. No IPS table change is needed, because N=80 already covers kinds 65-79.
- Read in code with the existing elite_code.py pattern: 0x65CD00([[0x220AB10]+0x30], &FNV1-64(name)), then level at +0x20 must be >= 1 and state must not be 1.
- Wording: "owned and ON" means the vanilla behaviour, e.g. "Original Outfits" and "Original Difficulty". An unbought row (level 0) then gives the mod default, which is the current with-outfits + difficulty pack.

Shared code helper:
- Add one helper, FWSW(n) -> 0/1, in a code cave, and call it from every hook.
- It should cache the variable pointer per call, not across calls, because the store is rebuilt on save load.

"Apply on demand" pattern for the memory-rewrite items (3, 4, 5):
- The difficulty tracer said these need a post-save-load hook it could not find. I propose avoiding that hook.
- Keep one global byte, "applied_state" (init 0xFF). In each reader stub, compare FWSW to applied_state. If they differ, run the rewrite routine and store the new state.
- This fires lazily on the first read after any toggle or save load.
- This is my proposal. Its cost per read is one variable lookup, which is acceptable at level-up and unit-setup frequency. Untested.

Where the switch can be changed, and when it takes effect:
- It can only be changed in the Obelisk boon menu (MID_ObeliskMenu_Causation).
- UNVERIFIED: how early in a new game that menu is reachable. The prologue very likely runs with the default (mod) settings.
- UNVERIFIED: the save scope. 共有 is in both the slot mask 0x7FF6 and the system mask 0x27C00, and is not in the reset mask 0x396. Which value wins after loading a slot made under the other setting is unknown. Toggling ON/OFF for any kind above 31 has never been tested in game; the recruit switches are still marked untested.

1. OUTFIT AXIS

1a. AssetTable.bin: merged table with code keys (the outfit tracer's "code key" design)
- Code: a stub in the global-key builder 0x7F0920, at 0x7F0E08 (replacing a `bl 0x7F7860`, then re-issuing it). It adds:
  - key FWSW when the outfit switch gives "mod outfits";
  - key FWTS when (mod outfits) OR Part [[0x220AB10]+0x3C] == 3.
  - Insertion uses the node pattern at 0x7F09E0-0x7F0A20 (0x7F7D00, bucket hash&0xFFF, 0x7DA440).
  - Note the polarity: if the boon is "Original Outfits", mod outfits = NOT(boon owned and ON).
  - Effort: about 30-40 instructions.
- Data: start from N (the excl table, 6201 rows), then:
  - in the 191 rows, '3部' → 'FWTS';
  - in the 41 rows, the vanilla '!3部' → '!FWTS', which drops the AID_無効_三部化 trick;
  - Maria 2228/2230: W-only alternatives get +FWSW and N-only alternatives get +!FWSW;
  - the 4 appended rows: '3部' → 'FWTS';
  - about 236 cells in total.
- Equivalence: with the switch off, FWTS is exactly 3部, so the table behaves as N. With it on, FWTS is always present, so it behaves as W. The logic is sound.
- Two pieces are only inferred:
  - that keys added in 0x7F0920 enter the resolver's cache hash (0x7ED3CC). If they don't, cached looks will not change until the cache is cleared; CLR at 0x178C62C exists as a fallback;
  - that AssetTable_P0.bin layering does not undo the edits. It is identical in both packs, and replace-vs-append was not checked.
- Takes effect: the next key-set rebuild (scene or hub load). Whether models already on screen refresh is UNVERIFIED.
- Residual mismatches that need owner decisions:
  - Maria: W's row 2227 applies to every AID_マーナ, while N's appended row needs the marker skill SID_[e]FW_mk_MariaLook. The cleaner option is to edit 2227/2228 with FWSW alternatives instead of relying on the appended row.
  - Castor 2248 (騎士, CD_348a vs CD_348d) needs 1 new row, or an accepted difference.
  - 4 name-only Castor rows (3727, 5554, 5639, 5893 CS_カストール) cannot be switched by data. Either pick one body for both modes (5893 is a cutscene look, and the rule is "don't touch cutscenes") or add a name-lookup hook (unscoped; skip).
- ROW COUNT: this design keeps N's 4 extra rows, plus possibly 1. The owner rejected adding AssetTable rows once for a single unit, and N already ships those 4 rows today. Decision: OWNER.
- Effort: medium, about 1-2 days including the script and verification against both packs.

1b. Person.bin 前期/後期デフォルト兵種 (outfit lock and class-change list)
- Data: ship the vanilla/N lists, except PID_フォトナ and PID_FW_ライラー, which are identical in both packs.
- Orpheus and SC11_14 Castor have empty lists in N, so they need a one-entry list (their own class) for the stub to see a non-empty vector.
  - Check that a one-entry list does not change their N behaviour. It plausibly does, because a non-empty list gates the class change list. UNVERIFIED.
- Look stub at 0x7F016C (inside 0x7EFCC0): when mod outfits are on and the chosen vector is non-empty, add key デフォルト衣装 unconditionally.
  - This is equivalent to the 137-class lock only if the unit's class key is always present in the set. Inferred, not verified.
  - Effort: about 15 instructions.
- Class change list (0x96A7C0, flag 0x10 at 0x96AAE8-0x96AB80; flag 0x10 = unavailable is inferred): the 137-class lock also widens which classes are selectable. Two options:
  - (i) A second stub at 0x96AB28 treats the job as listed when the switch is on. This reproduces W exactly.
  - (ii) Leave it at vanilla in both modes.
  - Decision: OWNER. The two packs currently differ here, and this is gameplay, not cosmetics. That makes it adjacent to the rule "ask before changing abilities/learnsets", so ask before changing it.
- Effort: small, about 0.5 day.

1c. Folder "Timeskip looks in Part 1"
- Delete it from the pack.
- It differs from Mods in rows 599 and 603 (Cavalier glow marker) and row 2249 (Gilchris mask swap), so it is already stale.
- A leftover install would override the merged table and break the switch. Add a README/changelog line telling users to delete the old folder.

2. DIFFICULTY AXIS

Owner rule: the no-difficulty state must equal base AI, growths and skirmish enemies. Every gate below must reproduce nodiff exactly when the switch is off.

GOAL-text discrepancy: the GOAL lists "base-game skills' growth bonuses". The difficulty tracer found 0 differing cells in Skill cells 108-116. Re-check this before dropping it. I did not verify it.

2.1 Dispos (105 files, 17 dropped)
- Mechanism: a path redirect in 0x6BAFE0 at 0x6BB14C: "GameData/Dispos/" → "GameData/DispoN/". Both strings are 16 characters, so the 8+8 `ldp` stays valid.
- Data: a new folder holding the full nodiff set (146 files) plus base copies of the 17 dropped files from gd/x/GameData/Dispos. About 3.4 MB.
- Do not hook the shared 0x66CC80: it has about 100 callers and is a needless risk.
- Takes effect at the next chapter or encounter load. Maps that are already deployed or suspended keep their units.
- UNVERIFIED:
  - which caller handles resuming a suspended map, and the battle-hint preview caller 0x16DA000 (it would just show the other set);
  - the role of "Data/Dispos/" at 0xA2EDE4;
  - the _P0/_2nd variant search runs on the redirected path too. Fine, but check that no vanilla Dispos_P* files exist that the mod relies on.
- Effort: small, about 0.5 day. Risk: low.

2.2 Gmap 勢力 メンバー (189 rows; must switch together with Tr*E)
- Mechanism: lazy rewrite of the u16 count at row+0x88: the base count, or 10. Every mod list is base + extras, as the tracer stated; not re-checked.
- BLOCKER: the reader of メンバー was not located, so it is unknown whether readers honour the count. Find the reader first. If it uses the count, the rewrite works; if not, cap the count at the reader.
- Effort: small to medium (0.5-1 day, most of it finding the reader).

2.3 SID_難易度_強化 multipliers and Job 敵軍スキル (treat as one item)
- My check: the mod's 敵軍スキル lists hold real skills as well as SID_難易度_強化, and the base lists are all empty. So enemies of every difficulty get these skills and probably SID_難易度_強化 itself.
- The tracer's Hard-only stub at 0x6D85D8 alone does not cover this. Whether the multipliers apply outside Hard via the class list is UNVERIFIED.
- Mechanism:
  - restore the SID_難易度_強化 row to base;
  - clone the mod values into SID_FW_難易度_強化 and point the Job lists to the clone;
  - a stub at 0x6D85D8 selects the clone's index when the switch is on;
  - gates at the 5 "army−1 < 2 → +0xC0" sites (0x6C6DA8, 0x6C7034, 0x7418F8, 0x757D18, 0x851228) use the +0x0 set when the switch is off.
- BLOCKER: the meaning of the +0x0/+0x60/+0xC0 sets is inferred, and their builder was not found. If +0x0 is not "所持 only", the gate breaks base behaviour.
  - Fallback: a lazy rewrite of each class's 敵軍スキル list count to 0 before the sets are built. But the sets are prebuilt at load, so this probably needs a rebuild. Locate the builder first.
- Owner rule: moving the multipliers into a new skill row changes skill data. The net behaviour is unchanged, but get owner approval before doing it.
- Effort: medium, 1-2 days. Risk: medium.

2.4 Person 難易度差分 rows and links (54 links; 17 changed + 6 new rows)
- Mechanism: the tracer's Proposal A.
  - Ship the base links.
  - Add the 17 changed rows under new DID names, and keep the 6 DID_FW_Hard rows.
  - A lazy rewrite of person+0x140 for 54 persons from a (person hash, DID hash) table, using the 難易度差分 map [0x22099E0]. That address was traced from only one site; confirm it.
- Trigger: lazy checks at the two unit-setup readers 0x6C750C and 0x7BC824. The 3 UI readers then see whatever was last applied, which is acceptable.
- Units created before a toggle keep their skills and items. Only new unit setups change.
- Data rows added: 17 in Person 難易度差分. These are not ability changes in effect, but they are skill-slot data, so mention them to the owner.
- Effort: medium, 1-2 days.

2.5 Growths (Person +0x21C: 4192 cells / 696 rows; Job +0x162: 973 cells; Job +0x178: 366 cells)
- Mechanism: lazy rewrite in the in-memory rows, triggered in the 0x6D77C0 stub, using a shipped blob of about 44 KB (row, offset, mod value, base value).
- Main risk: loading the blob needs the engine file loader to be called from a cave. That is the largest new code in the project (about 100+ instructions).
- Alternative: embed the blob in the IPS at a free region. But there are only about 5100 gaps of at most 7 instructions each, so no contiguous 44 KB area exists in the code. Check whether a free data region exists; UNVERIFIED.
- Simplest alternative: load a second copy of Person/Job at boot (as the game does for 難易度差分 at 0x69D298) and redirect the row pointers in 0x6D77C0 only. Then 0x6D6EB0, 0x6D3460 and the UI sites 0x18DE494/0x18DE4B0 show mod values in both modes, unless they are patched too.
- Only future level-ups are affected; existing stats stay.
- Also check interaction with the FixedGrowths folder and enemy_growth.py autolevelling. Enemy level-ups at spawn likely also use 0x6D77C0; unverified.
- Decision: OWNER, whether growth switching is worth it. It is the most expensive and riskiest item, and it only matters for future level-ups. Options: switch it, keep mod growths in both modes, or keep base growths in both modes.
  - The rule "no-difficulty packs keep base growths" means that skipping this item breaks parity with today's nodiff packs.
- Effort: high, 3-5 days.

2.6 Folder "Hard Enemies +10 Levels" (6 records: 0x6D8544 → 0x9FD8C4, 0x6D93E4 → 0x9FD8CC)
- Gate the add with FWSW, or make it a third switch (kind 67), and move it into the main IPS. Then the folder can go.
- Decision: OWNER, whether +10 follows the Difficulty switch or gets its own switch.
- Effort: small (about 20 instructions). Risk: low.

3. PACKAGING
- package.sh produces a single tree:
  - out143 Mods with the merged AssetTable/Person;
  - the GameData/DispoN folder generated by make_nodiff's Dispos logic;
  - restored SID row plus the clone, the new DID rows and the growth blob;
  - no "Timeskip looks in Part 1" folder, and no "Hard Enemies +10 Levels" folder if it is merged.
- make_exclude.py and make_nodiff.py become generators of verification references rather than shipped packs.
- Verification for each switch state: the effective data, i.e. the file plus the applied rewrites, must match the excl/nodiff trees cell by cell. I recommend a script that simulates the rewrites offline and diffs the result against the 4 existing trees.
- Also check how the other optional folders interact. They are separate IPS/romfs overrides, and none was found to touch the switched data. Only the two folders above were analysed.

4. REJECTED OR DEFERRED
- Whole-file redirect for the singleton tables (Person, Skill, Job, Gmap, AssetTable): they load once at D_Game construction (0x69BD80, guarded by 0x22096D8), before any save. It would need either a boot-readable setting plus a restart, or the reload pair 0x66A920 + 0x669520, whose safety is unverified (dangling pointers). Not recommended.
- 環境設定 (Config menu) host: no GameData table, so it needs new menu/Layout code. More work and more risk than a boon row.

5. TRACER CLAIMS I FLAG AS WEAK
- "All 7 items can be switched at runtime" (difficulty tracer): items 2.2 and 2.3 have unlocated readers or builders, so this is not established.
- "Cache-safe because keys feed the hash" (outfit tracer): inferred, not followed.
- "+0x0 = 所持 only": inferred.
- [0x22099E0] as the 難易度差分 map: one-site trace.
- The 共有 system-file save, and which value wins on slot load: inferred.
- "Skill growth bonuses: 0 diffs" contradicts the GOAL text.
- D_Game lives for the whole process: not verified. It matters only for the rejected redirect.

6. OWNER DECISIONS NEEDED
1. AssetTable rows: keep N's 4 appended rows plus possibly 1 for Castor 2248, or accept small Maria/Castor differences.
2. The 4 name-only Castor rows (including cutscene look 5893): which body both modes use.
3. Class change list: follow the outfit switch (as W/N do today) or a fixed behaviour.
4. Growth switching: worth 3-5 days, or a fixed choice (which breaks parity with nodiff).
5. Hard +10 levels: tied to Difficulty, or a separate switch.
6. Defaults and wording: proposed "Original Outfits" / "Original Difficulty", with unowned = mod behaviour. Also the CNzh text.
7. Approval for the skill-row restructure (SID_難易度_強化 clone) and the new 難易度差分 rows.
8. Accept that the prologue (before the Obelisk) always runs on the default, and that toggles apply only from the next map or level-up.

7. RECOMMENDED BUILD ORDER (with effort)
1. Boon rows and the FWSW helper, plus an in-game test that toggling works and persists across save/load and new game. About 0.5-1 day. This is the gate for everything else.
2. Dispos redirect (2.1) and the Hard +10 gate (2.6). About 1 day. Test in game.
3. Outfit axis: 1a data script + key stub, 1b look stub, then 1c folder removal. About 2-3 days. Test that looks refresh on hub/scene load.
4. Locate the set builder and the Gmap reader, then 2.3 and 2.2. About 2-3 days.
5. 2.4 難易度差分 lazy rewrite. About 1-2 days.
6. 2.5 growths, if approved. About 3-5 days.
7. package.sh single pack, offline parity checker against the 4 trees, CHANGES.md entries (one commit per fix), README note to delete the old folders. About 1 day.

Total: about 11-17 working days with growths, about 8-12 without. All of it needs in-game testing, which none of the tracers could do.

Evidence scripts from the tracers (scratch, outside repo): /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/ (at1-8.py, nd1-5.py, rw.py, secq.py, ips.py, sr.py).",
    "traces": [
      "REPORT: how and when the GameData files load, and whether a path redirect can work as the switch. This was static analysis only, on vanilla main.mem plus sref/callers. Nothing in the repo was changed.

1. SINGLETON TABLES (Person, Skill, Job, Gmap, AssetTable, Growth, Variable and so on): loaded once, when the top-level scene D_Game is created
- All the singleton DataFiles are built inside one large function, 0x69BD80. Every path-string reference falls inside it:
  - Person 0x69CBB8 and 0x69D298
  - Skill 0x69C050
  - Job 0x69C294
  - AssetTable 0x69FD50
  - Variable 0x6A0AF0
  - Gmap.bin 0x6A0D34
  - Growth 0x69C730
- Example, Person (0x69CBB8 to 0x69CC28): x1 = "GameData/Person.bin" (0x1AFFE0D), x2 = sheet name "個人" (0x1B1741E), w3 = 1, then bl 0x68A3E0 (DataFile load). At 0x69D298 the same path is loaded a second time as a separate object, with sheet "難易度差分" (0x1B32522).
- Call chain:
  - 0x69BD80 is called only by 0x66955C.
  - 0x66955C is inside the init function at 0x669520. It is guarded by the flag byte 0x22096D8: if the flag is set it returns, and it sets the flag at 0x66A518.
  - 0x669520 has one caller: 0x66BE9C, in 0x66BD90. That is the factory for the scene `scene::scenes::D_Game`: its descriptor at 0x1FCD180 holds the name "D_Game" and factory 0x66BD90, and its vtable is at 0x1FCD1B0.
  - A_Boot is the boot scene. Its name list at 0x1FCC0D8 has "Game" → D_Game, plus debug viewers.
- Unload: the D_Game destructors 0x66BC90 and 0x66BCD0 call 0x66A920. That destroys every data singleton when the flag is 1 and clears the flag at 0x66B248.
- (1) When:
  - Verified: loading happens only when D_Game is constructed. There is no other caller of 0x669520 or 0x69BD80.
  - Not verified at runtime: that D_Game lives for the whole process (title, save load and gameplay all inside it). I found no code that destroys or recreates D_Game on title return.
  - Conclusion: these tables are loaded once at boot, before the title screen and before any save exists. There is no "reload all data" on title return, and no per-save-load reload.
- An unload/reload pair does exist: 0x66A920 (destroy all) and 0x669520 (build all; its w0 argument is unused).
  - Calling them in sequence at the title screen is a possible way to reload.
  - Not verified: whether that is safe. Other systems (units, caches, the AssetTable OnBuild) may hold pointers into the old data.

2. PATH BUILDING AND OPENING (common to every DataFile)
- 0x68A3E0 is the DataFile loader. Its arguments are (this, const char* path, const char* sheet, flag).
  - It copies the path into a std::string, then calls 0x66CC80.
  - 0x66CC80 builds a vector<string> of candidate files: the base path, then "<stem>_P0", "_P1", "_P2", "_P3" and "_2nd" + ext. The suffix table is at 0x1FCD270, and "_" is at 0x1AFFE0B.
  - A variant is added to the vector only if it exists. The existence check is 0x636860(fs=[[0x216A058]], path, len, 1, 2) at 0x66CF34.
  - Back in 0x68A3E0, the loop at 0x68A4F0 calls 0x66C880(this, char* path) on each candidate. 0x66C880 runs the existence check again (0x66C8D8), then loads through 0x66CA20.
- This is how the vanilla update layers its files: gd/x/GameData has Skill_P0/P1, Item_P0/P1, AssetTable_P0/P1, Variable_P0/P1 and others, and the mod ships AssetTable_P0.bin.
  - Not checked: whether a layer replaces rows by key or appends them.
- 0x66CC80 has about 100 callers: each DataFile template instance (0x60C900, 0x612680, ... and the Dispos loader 0x6BAFE0). It takes the path as a std::string in x0, so it is the one choke point for every GameData path.
- (3) A hook at the entry of 0x66CC80 (or of 0x66C880) could rewrite "GameData/X.bin" to an alternate file such as "GameData/X_nd.bin" based on a flag.
  - For singletons this only helps if the flag is known at boot. At 0x69BD80 time no save is loaded, so the save variable map [[0x220AB10]+0x30] is not available.
  - Not verified: whether [0x220AB10] is still null at that point (very likely null). Not verified: whether the system/config save is read before D_Game is created.
  - So a menu toggle stored in the save cannot steer singleton loads unless one of these is added: (a) a forced reload (0x66A920 then 0x669520, or a per-file rebuild), or (b) a setting the game can read at boot plus "restart the game to apply".
  - Another route: load both variants at boot and pick between them at lookup time. The game already does this for Person 難易度差分: it is a separate object at 0x69D298.

3. DISPOS (per map): loaded when a map is set up, and the save is available then
- The loader is 0x6BAFE0(const char* name, bool w1).
  - It stores w1 to byte 0x220A298.
  - At 0x6BB14C to 0x6BB188 it builds "GameData/Dispos/" (0x1B080A2) + name + ".bin" (0x1B17349) in a stack std::string at sp+0x30.
  - It then calls 0x66CC80 (at 0x6BB24C), so the _P0 to _2nd variants apply too, and 0x66C880 (at 0x6BB2E0) with sheet "配置" (0x1ABE788).
  - The target object is the DisposFile singleton [[0x216AE98]]. It is cleared through 0x6C03C0 at 0x6BB1EC, and also when name is NULL.
- Callers:
  - 0x727350, in proc 0x7266AC (no direct callers, so likely a vtable proc). Probably map start; not verified.
  - 0x865D30, in 0x865B90.
  - 0x16DA0BC and 0x16DA3D8, in 0x16DA000. That function uses "MID_BattleHintMenu_MainBattle", "T_Title" and "L_Minimap", so it is the pre-battle hint/preview menu.
  - In every case the name comes from a chapter/map record (x0 = [obj+0x38] or [obj+0x40]). w1 = byte [[0x220AB10]+0xF], read only when [[0x216A7B0]] != 0 and [0x220AB10] != 0 (for example 0x727324 to 0x72733C and 0x865CF4 to 0x865D14). The meaning of +0xF was not checked.
- (1) When: Dispos is read each time a map's deployment is loaded, and by the battle hint/preview menu. It is not read at boot. Not verified: which caller handles resuming a suspended map.
- (2)+(3) A redirect is workable for Dispos:
  - The save object [0x220AB10] is already dereferenced inside 0x6BAFE0 (0x6BB020), so the variable map [[0x220AB10]+0x30] is reachable there. The lookup is 0x65CD00(map, &FNV1-64 hash), with the value at +0x20.
  - The hook would replace the prefix string at 0x6BB14C to 0x6BB188 with, for example, "GameData/Dispos_nd/" when a variable is set.
  - Alternatively, hook the shared 0x66CC80, but only for paths that start with GameData/Dispos/.
  - Both file sets can sit in the romfs side by side.
  - For files the no-difficulty pack drops, the alternate folder must contain the vanilla versions (or a fallback to the base path). Not checked: what the game does when a Dispos file is missing.
- HubDispos uses a separate path: "GameData/HubDispos/" (0x1B10319), referenced only at 0xCA43B4. Not analysed.

4. SUMMARY FOR THE SWITCH DESIGN
- Dispos (difficulty axis, the 105 files): a runtime path redirect gated by a save variable is feasible at 0x6BAFE0 / 0x66CC80. It takes effect on the next map load.
- Person, Skill, Job, Gmap, AssetTable and Growth (both axes): loaded once at D_Game creation, before any save. A path redirect only works with one of the following:
  - a boot-readable flag plus a restart
  - an explicit reload: 0x66A920 + 0x669520, safety unverified
  - keeping both variants loaded and switching at lookup or apply time
- Not checked: data copied out of these tables into save or unit structures at new game or recruit time (for example growths and class locks). Those values would not follow a later file swap in any case.",
      "IN-GAME SWITCH UI: static findings (read-only; nothing in the repo was changed). Every claim below was checked in code or data unless it is labelled UNVERIFIED.

1. Free boon slots
- Reward.bin 因果報酬 in out143/.../Mods/romfs/GameData/Reward.bin has 113 rows. Kinds in use: 1-31 (base game), 33-61 (recruit switches, rows 84-112), 62 No Level Cap (row 81, 10000), 63 Elite (row 82, 1000), 64 Carry-Over (row 83, cost 0). Kind 32 is never used (it is the init's sentinel).
- p1rec/recruit_boons_code.py sizes the tables to N = 80 (patched compares at 0x9ECF14/0x9ECF94/0x9ED33C...; name loop stub at 0x9ED4A4). From kind 32 on, kind k takes its name from the static list 0x1FD9C48[k-32].
- **Free now: kinds 65-79 (15 slots), no code change needed.** I dumped their names from main:
  - 65 5章以降, 66 6章以降, 67 7章以降, 68 8章以降, 69 9章以降, 70 10章以降, 71 11章以降, 72 12章以降, 73 13章以降
  - 74 過去, 75 未来, 76-79 選択結果0-3
- The list runs to index 53 (選択結果9, kind 85); index 54 is empty. So raising N to 86 would give 6 more slots.
- Variable.bin has no 因果報酬 rows, so there is no name clash. The boon variables are created in code, not in Variable.bin (see 3).
- Suggested keys: kind 65 = 因果報酬_レベル_5章以降 / 因果報酬_状態_5章以降, kind 66 = 因果報酬_レベル_6章以降 / 因果報酬_状態_6章以降.

2. How a switch is read and toggled
- Owned = 因果報酬_レベル_X >= 1. OFF = 因果報酬_状態_X == 1; 0 or absent means ON. The game's own test is 0x9EC5AC `ldrb w8,[x0,#0x20]; cmp w8,#1; b.eq` (state vector 0x2238638, level vector 0x2238620).
- Reading it in code is the existing pattern in elite_code.py lines 78-83 and cleardata_carry.py lines 72 and 150-152:
  - store [[0x220AB10]+0x30], key = FNV-1 64 of the name on the stack, `bl 0x65CD00`;
  - level: `ldr w,[x0,#0x20]` (zero or missing variable = not owned);
  - state: `cmp #1` (equal = OFF).
- Toggling happens in the game's own boon menu (Obelisk menu MID_ObeliskMenu_Causation; ProcObeliskCausationMenu string; list built by 0x19627D0 in row order). The row's position in Reward.bin decides where it is listed.
- A user report (CHANGES.md line 5720, "both boons on") shows that buying mod boons works in game. That ON/OFF toggling of a kind above 31 works in game is UNVERIFIED: the recruit switches are still marked untested.

3. Which variable section, and is it saved
- The boon variables are registered by 0x82F3E0 → 0x9ECEC0 → callback 0x839560, which calls `0x82C460(store, section=0xA, handle, ..., max 99999)`. Section 10 is 共有 in the name table 0x1FDBBF0:
  - 0 システム, 1 ローカル, 2 イベント, 3 区間, 4 限定, 5 日時, 6 同期, 7 中継, 8 既読, 9 状況
  - 10 共有, 11 回想, 12 環境設定, 13 実績, 14 チュートリアル, 15 ゲーム, 16 MS限定, 17 デバッグ
- Save filters (predicates of the 0x82CB50 variable walk):
  - Slot save 0x82F0C0 (called from 0x71BBE0, which also writes GameSituation): predicate 0x83BDD0, mask 0x7FF6. It writes sections 1,2,4-14, so 共有 and 環境設定 are included; システム, 区間, ゲーム, MS限定 and デバッグ are not.
  - Second writer 0x832AF0 (called from 0x71E500, same object vtable 0x1FD0228 at +0x48; reader 0x71E820 / 0x832C00): predicate 0x83D280, mask 0x27C00, i.e. 共有, 回想, 環境設定, 実績, チュートリアル, デバッグ. The same routine writes the keys GameMode, Difficulty, Causation (karma), Shareline, RideSerial, SaveCount and MakeCount.
  - Reset 0x832530 (from 0x71B040): predicate 0x83CF80, mask 0x396 for sections up to 9. It resets ローカル, イベント, 限定, 中継, 既読, 状況 and does **not** touch 共有 or 環境設定. What calls 0x71B040 (new game or chapter) is UNVERIFIED.
- Save evidence (user save set: scratchpad usersave1/000, 72 slots + Global):
  - 因果報酬_レベル_3章以降 / 4章以降 / 1章 / 2章 / 13章 / 2章以降 = 1 and レベル_経験値 = 5 are in Auto's GameUserData flag map 6. Mod kinds above 31 are therefore saved in slot files.
  - 状態 variables at their default (0) were not in the file. The saves store almost only non-zero values (Auto: 5373 non-zero, 42 zero).
  - The FNV-1 32 hashes of Causation, GameMode, SaveCount and MakeCount (the hash the block names use; GameUserData and Header match it) are in neither Auto nor Global (64 bytes, not a save tree).
  - So the 0x71E500 record goes to a third, system-level file that was not in the user's set. That this file is a cross-slot system save is inferred from its keys and is UNVERIFIED. Also UNVERIFIED: which value wins when a slot is loaded after a boon was changed in another save (the slot holds 共有 too).
- Section counts in the saves, from flag maps vs out143 Variable.bin: 共有 99/138, 環境設定 3/46 (環境_GMAPターン終了確認, 会話自動送り, ダンジョン軌跡表示), MS限定 0/446, ゲーム 0/420.

4. Cost 0, and from the start of a new game
- Cost 0 already ships: rows 83-112 have 因果値 0 and クリア数 0, and the "Boons Not Gated" folder zeroes the clear check at 0x9ECCC0 / 0x9ECDC0. A cost-0 row still has to be "bought" once (level 0 → 1) before it counts as owned.
- Persistence: 共有 is not in the reset mask, and boons sit in the same store as the clear count / karma. A switch set once should therefore carry into new games (same design as the game's boons). UNVERIFIED in game.
- How early the menu can be reached in a new game (Obelisk room / perch MID_PerchMenu_Obelisk, ProcHubSeqObeliskPerchPart1) is UNVERIFIED. Probably not before the first hub, so a prologue played before then would use the default.

5. The game's options menu (環境設定) as host
- 環境_* are 46 Variable.bin rows (out143 rows 421-467) in section 環境設定. They are in both save masks (slot 0x7FF6 and system 0x27C00), so they are saved and not reset by 0x832530.
- The Config menu has no GameData table: it is built in code (107 MID_Config_* strings in main), so a new entry needs new menu or Layout code.
- Whether 環境設定 is loaded before the title screen or boot-time table loads is UNVERIFIED (the 0x71E820 call path was not traced).
- Verdict: possible, but much more work and more risk than a boon row.

6. Recommendation
Two Boons of Salvation rows, as clones of the Carry-Over row 83 (one level, cost 0, クリア数 0), put in front of the recruit rows:
- Kind 65: key 5章以降, variables 因果報酬_レベル_5章以降 / 因果報酬_状態_5章以降.
- Kind 66: key 6章以降, variables 因果報酬_レベル_6章以降 / 因果報酬_状態_6章以降.
- The steps are the ones carry_boon.py already uses (Reward row + Achievement.msbt USen / CNzh). No IPS table change is needed.
- Unbought means level 0, so the switches should be worded so that the default (not owned) gives the mod's default pack, "with outfits + difficulty". I suggest "Original Outfits" and "Original Difficulty": owned and ON gives no-outfit / base difficulty, read as `レベル >= 1 && 状態 != 1`. The other way, keeping "Outfits" / "Difficulty changes" and reading ON as `レベル == 0 || 状態 != 1`, shows a "not owned" row that is actually active, which is confusing.
- Open issue for the data side (not part of this check): most of the switched data (AssetTable, Person, Job, Skill, Dispos, Gmap) is loaded from files. Each difference needs a code hook that reads these variables when the data is used, and the variable store must be ready by then (0x82F3E0 registration; system-file load UNVERIFIED).

Scratch scripts (outside the repo): /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/rw.py (Reward dump), /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/secq.py (section vs save stats), /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/hdr.py and /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/globchk.py. I renamed my own scratch glob.py to globchk.py because it shadowed the stdlib module and broke sr.py.",
      "OUTFIT AXIS AT RUNTIME: static findings (read-only; no repo files changed)

Method: the tables were compared with the SK/cell readers. My scripts are in /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/at1.py … at8.py, with a pickle in at.pkl. Code was read with exefs/disasm.py, callers.py and sref.py on vanilla main.mem. Row numbers below are 0-based indices in the built tables. They are 4 higher than the vanilla numbering CHANGES.md uses after row 2218: for example, my 2227 is CHANGES' Maria row 2223.

(a) AssetTable

1. Diff W→N
   - W = out143/.../Mods/romfs/GameData/AssetTable.bin, 6197 rows. N = excl/... AssetTable.bin, 6201 rows. Vanilla has 6184.
   - Rows 0-6196 align one to one. N adds 4 rows at the end (6197-6200), which W does not have. No row exists only in W.
   - 244 rows differ in some field: 236 in 条件, 9 in other fields.
   - AssetTable_P0.bin is byte-identical in the two packs (cmp).

2. What the 236 条件 diffs are
   - 191 rows: W is N with the token '3部' removed from each alternative. That removal is what puts the Part 3 looks into Part 1.
   - 41 rows: N (= vanilla) has Part-1-only alternatives containing '!3部'. W disables them, either by replacing the whole 条件 with [['AID_無効_三部化']] (a mod-only token: 40 rows in W, 0 in N and 0 in vanilla) or by dropping those alternatives (rows 1655, 2584, 2586). Affected: class rows for Dietrich, Theodora, Orchel, Anatolia, Simon and others; 女性兵前方/後方干渉 rows; the bath rows テルマエ 2661-2686.
   - Maria 2228 and 2230: W has 4 extra or changed alternatives:
     - 2228: [AID_マーナ, SID_歩兵, デフォルト衣装, !重装移動, !資格試験] in place of N's [AID_マーナ, デフォルト衣装].
     - 2230: [AID_マーナ, SID_[e]FW_mk_MariaLook], [AID_マーナ, 拠点] and [AID_マーナ, デモ, !PID_冥将_マリア].
   - 93 other rows use 3部 / !3部 and are identical in both packs.

3. The 9 rows that differ in other fields
   - Maria 2227: hair, face animation, 表情, accessory and 容姿 (105 / マルティラ in W, 104 / マリア in N). Maria 2228: body CD_105 vs CD_104.
   - Castor 2245, 2246, 2248: body CD_348a in W vs CD_110, CD_110(-B) and CD_348d in N.
   - 4 named rows with no 条件, body CD_348a in W vs CD_110 in N: 3727 カストール, 5554 カストール-槍, 5639 ルック確認_カストール, 5893 CS_カストール. Rows that have a name and no 条件 are used by name only (load loop 0x7EA938-0x7EA944, from CHANGES.md), so a condition can never switch them. 5893 is a cutscene look.
   - N's 4 appended rows: Maria [AID_マーナ, 3部, SID_[e]FW_mk_MariaLook] (105 hair/face/容姿, plus CD_105 body), and Castor [AID_カストール, 3部, …] → CD_348a (2 rows).

4. How keys and conditions work (verified in code)
   - Condition atoms are hashed with 0x7AC700 (FNV-1 64). Atoms starting with '!' go to a negative list (0x7F420C-0x7F4244). The test 0x7F7260 is a pure lookup in the key set 0x2219D98 (buckets at [0x2219DB0]): every positive must be present and every negative absent.
   - Global keys are added by 0x7F0920. It is called from the unit keys 0x7EC6B8, the person keys 0x7EE454, the hub 0xCC79A0 and others (18 call sites). It runs once per key-set build: a guard bit is set in [0x2219E2C] at 0x7F094C, and the key-set reset at 0x7EE5FC clears that word. It adds:
     - the route name, table 0x1FD9B08 (無し / カイ篇 / …);
     - the part keys, via 0x7FDB80 with Part = [[0x220AB10]+0x3C]: table 0x1FD9AC8 '0部'…'3部' and 0x1FD9AE8 'N部以前'. This is where '3部' comes from;
     - two variables, through 0x7F7860(x0 = [0x220AB10]+0x28, x1 = &hash) at 0x7F0DE4 / 0x7F0E08. 0x7F7860 looks the variable up (0x65CD00) and, if its value at +0x20 is not 0, inserts the variable's hash as a key. The game therefore already has a helper that turns a variable into a look key.
   - Insertion pattern (0x7F09E0-0x7F0A20): with x1 = hash, call 0x7F7D00(0x2219D98) for a node, link it in bucket hash & 0xFFF, then 0x7DA440(0x2219DC8, &idx).
   - The resolver 0x7ECE40 reads the key vector at 0x2219D98 (0x7ECFA8) and hashes the key list for the cache (0x7ED3CC). That keys added by 0x7F0920 are part of the hashed list is inferred from this; I did not follow it instruction by instruction.
   - There is also a variable-lookup path inside the resolver (0x7ED254-0x7ED284: 0x65CD00, then a virtual call at var+0x48). That is the "variables tested only when an entry is built" behaviour. I did not trace how an atom is classified as a variable rather than a key.

5. Can one table hold both looks? Yes, with almost no growth if a code key is used.
   - Recommended (code key, cache-safe): a stub in 0x7F0920, for example replacing the 'bl 0x7F7860' at 0x7F0E08 and running it first, adds:
     - FWSW (a new name), when the switch is on. 0x7F7860 does this directly if the switch is a Variable.bin variable.
     - FWTS (a new name), when the switch is on OR [[0x220AB10]+0x3C] == 3. This needs the inline insertion sequence above.
   - Data edits for that design, all in 条件 and with 0 new alternatives:
     - in the 191 rows, the '3部' atom → 'FWTS';
     - in the 41 rows' vanilla '!3部' alternatives, '!3部' → '!FWTS' (this replaces the AID_無効_三部化 trick);
     - Maria 2228/2230: W-only alternatives get +FWSW, N-only alternatives get +!FWSW (4 changed alternatives);
     - the 4 appended N rows: '3部' → 'FWTS'.
     - Why it is equivalent: with the switch off, FWTS is exactly 3部, so the table behaves as N. With it on, FWTS is always present, so it behaves as W.
     - Because the keys feed the cache hash, switching gives different cache entries, so no cache clear (CLR) is needed. Whether models already loaded refresh before the next scene or hub load is not verified.
   - Remaining W-only values:
     - Maria 2227/2228 and Castor 2245/2246 are covered approximately by the 4 appended rows. Not identical: those rows sit at the end of the table and Maria's carries the marker skill, while W's 2227 applies to every AID_マーナ.
     - Castor 2248 (騎士, CD_348a vs CD_348d) needs 1 new row.
     - The 4 name-only Castor rows cannot be switched by data: one version has to be chosen (including a cutscene look, CS_カストール), or a code hook on lookup by name.
     - Estimate: 0-1 new rows plus about 236 edited 条件 cells.
   - Data-only alternative (variable atom, no new key):
     - duplicate each of the 566 '3部' alternatives in the 191 rows with a copy that has the switch variable instead of '3部';
     - add '!SW' to the 131 vanilla '!3部' / N-only alternatives;
     - add 'SW' to the 4 W-only alternatives.
     - Downsides: it relies on the variable-atom path, which is unverified for new variables (FW_オルフェウス電子 is marked "not seen in game"). It needs CLR (0x178C62C, from orpheus_roam_code.py) on every toggle, because cached entries ignore variable changes. It adds about 566 alternatives. CHANGES 626 records an earlier suspicion of a size limit, but its follow-up says the real cause was in the save.

(b) Person.bin 前期/後期デフォルト兵種 (the outfit lock)

1. Fields and what the packs hold
   - 8 前期デフォルト兵種 and 9 後期デフォルト兵種, data[], 16-byte entries, row offsets 0x48 and 0x58. The runtime Person row uses the file layout: for example, 相対成長 is at file 0x1BB, matching HANDOFF's runtime +0x1BB.
   - W: 526 rows have 137/137 classes, and PID_ライラー has 3/3. W ≠ N in exactly those two fields, in 525 rows. No other Person field differs.
   - N = vanilla except PID_フォトナ ([JID_無職, JID_ジ・アプサラス]) and PID_FW_ライラー (137/137 in both packs).
   - 2 rows have the lock in W but empty lists in N: PID_オルフェウス and PID_SC11_14_カストール.

2. Loader (verified)
   - In 0x683E00 (no direct callers; run as part of the data setup), block 0x687740-0x6877AC builds vectors in the person extension object ([person+0x18]):
     - +0x6C8 ← the 前期 list (u16 count at +0x48, entries at +0x50, ref at entry+8), plus each class's [job+0x58];
     - +0x6E0 ← the 後期 list (+0x58 / +0x60).
   - These vectors are built once at load, so changing the lists at runtime would mean rebuilding them.

3. Consumers (verified)
   - Looks: 0x7EFCC0 (person keys, also called for units at 0x7EC588), 0x7F016C-0x7F02B8. It picks a vector by Part: table 0x1B3ABE0 gives 0x6E0 for Parts 0 and 3 and 0x6C8 for Parts 1-2; 0x6B0 is used for Part > 3, and I did not trace how that vector is filled. If any class in the vector has its hash in the key set, it adds the key デフォルト衣装 ([0x2219D38]).
   - Same function, 0x7EFF6C-0x7F0158: a per-person variable (hash at ext+0x570) adds the game's own priority keys: value 1 → 固有優先 + デフォルト衣装, value 2 → 兵種優先.
   - Class change: 0x96A7C0(unit, job), 0x96AAE8-0x96AB80. When variable 0x9B0840(3) is not 0 and the job is not in the same Part-chosen vector, it sets flag 0x10. Its callers include the class change menu (0x16E98B0 and others).
   - So the lists also gate the class list. Inferred: flag 0x10 = unavailable. That matches CHANGES §"Class change screen" ("those classes are in the Part 1 list because of the 137 lists"). The two packs therefore differ in class change options as well, not only in looks.

4. Hook proposal
   - Ship vanilla lists in Person.bin.
   - Look stub at 0x7F016C (in 0x7EFCC0): if the switch is on and the chosen vector is not empty, add デフォルト衣装 directly. This is equivalent to the 137-class lock, provided the unit's class key is always in the key set (not verified). It is cache-safe because デフォルト衣装 is a key.
   - Orpheus and SC11_14 Castor have empty vanilla lists. They need a data entry, for example their own class, or the stub will skip them.
   - Separately, decide whether the class change list should follow the switch. If it should, add a second stub at 0x96AB28 that treats the job as listed when the switch is on. If it should not, pick one behaviour for both modes.
   - Rejected: keeping the 137 lists and hooking to restore vanilla when the switch is off. There is no vanilla copy in memory to fall back to.

(c) Folder "Timeskip looks in Part 1"
- It is an optional romfs override holding only AssetTable.bin. Per CHANGES 600-603, it was meant to be the same table as Mods.
- Checked: it equals the Mods table except 3 rows, where it still has the vanilla values:
  - 599 and 603 (JID_ザ・キャバリアー 男/女): scar/tattoo colour marker 0x464C5743, which the separate IPS folder "Cavalier Horse Glow Follows Colors" needs (CHANGES 4162);
  - 2249 AID_ギルキルス: マスク１/２ swapped (gil_colour_swap.py line 5 edits only the Mods file).
  - So if the folder wins, the Cavalier glow marker and Gilchris' colour swap are lost. Whether that is intended is not verified.
- make_exclude.py:21 deletes the folder for the no-outfits pack.
- In a single pack with the switch, the folder is redundant (switch on = the same looks) and must not ship. A leftover install would override the merged table and leave the switch with no effect on looks.

Not verified anywhere: runtime behaviour, and whether loaded models refresh after a toggle. Inferred: that the cache hash covers the global keys, and the meaning of flag 0x10.
",
      "DIFFICULTY AXIS AT RUNTIME: static findings (read-only; nothing in the repo was changed)

Short answer: all 7 items can be switched at runtime. None of the hook sites below overlaps the main IPS (I checked all 7328 records, ±16 bytes). Nothing here was tested in game.

How the game decides difficulty (verified):
- The game's difficulty is the byte `[[0x220AB10]+0xD]` (0, 1 or 2; 2 = Hard).
- It is copied into `unit+0x270` at unit creation (0x73E6F4 and 0x7448CC), then `0x6D8460(unit)` runs. Its other caller is 0x6D8348.
- Proposed switch: one new saved Variable (for example `FW_難易度変更`), read with `0x65CD00(hash)` and its value at +0x20. Every gate below is "if the switch is off, use the base-game value". The menu itself is not part of this report.

Comparing out143 with nodiff/w, cell by cell with make_nodiff's Tab reader:
- **Skill.bin:** only the SID_難易度_強化 row differs (8 multiplier cells plus 同時習得スキル).
- **Skill growth bonuses (cells 108–116):** 0 cells differ, so nothing to switch.
- **Job.bin:** 敵軍スキル differs in 137 rows. Generic (enemy) growth, fields 56–66: 973 cells in 122 rows. Class growth, fields 67–77: 366 cells in 85 rows.
- **Person 個人:** only two things differ:
  - the 難易度差分 link: 54 rows;
  - personal growth (fields 87–95): 4192 cells in 696 rows. The enemy_growth.py rows are included.
- **Person 難易度差分:** 17 base-game rows differ, only in 初期スキル slots 2 and 3. 6 rows exist only in the mod (DID_FW_Hard_*).
- **Gmap 勢力:** メンバー differs in 189 rows.

Tables in memory keep the file's row layout (verified on Skill 種類 +0x68, タイミング +0x73, 効果 +0xFA, Person link +0x138/+0x140 and Person growth +0x21C). So the game code reads numeric cells at their file offsets.

**(1) SID_難易度_強化 multipliers**
- At startup, `0x7CC5E4` stores its skill index in `0x2219998`, which is `[0x216B370]+0x1F8`, with `[0x216B370]` = 0x22197A0.
- That index is read at only one place: 0x6D85D8, inside 0x6D8460, on the branch for `unit+0x270 == 2` (Hard).
  - There `0x8535A0` adds the skill to the unit's list (`unit+0x550`).
  - The level bonus just before it is variable 0x2B read at 0x6D8520 (the +5 / +10 setting).
- The multipliers are ordinary Skill cells (HP float at +408 and so on). In the base game they are all ×1.0, and 同時習得 = SID_内部命中＋３０.
- The mod also lists SID_難易度_強化 in the 敵軍スキル of all 137 classes (the base game's lists are all empty). Those enemies therefore probably get it on every difficulty. Not verified: whether its stat multipliers then apply outside Hard.
- **Proposal:** put SID_難易度_強化 back to base values and clone the mod values into a new row (for example SID_FW_難易度_強化). A stub at 0x6D85D8 loads the clone's index when the switch is on, using the skill handle lookup `0x849560` or a cached index. Have the Job lists name the clone; item 2 gates those lists anyway.
- Size: 1 Skill row and about 10–15 instructions. Risk: low.

**(2) Job.bin 敵軍スキル**
- The class skill sets are prebuilt per class at `[class+0x18]` with offsets +0x0, +0x60 and +0xC0. The army byte `[unit+0x1B8]+0x10` picks one of them (verified, 0x6C7018–0x6C7054):
  - armies 1 and 2 use +0xC0;
  - army 9 (or no army) uses +0x0;
  - every other army uses +0x60.
- The same "army − 1 < 2 → +0xC0" test appears at 5 places: 0x6C6DA8, 0x6C7034, 0x7418F8, 0x757D18 and 0x851228.
- Inferred, not verified: +0xC0 = 所持 + 敵軍スキル, +0x60 = 所持 + 味方スキル, +0x0 = 所持 only. I have not located the code that builds these sets.
- **Proposal:** at each of the 5 places, a gate uses +0x0 instead of +0xC0 when the switch is off. That matches the base game only if +0x0 really holds 所持 alone, since the base game's 敵軍スキル lists are empty. This must be checked first.
- Size: about 5 × 5 instructions. Risk: medium until the set layout is checked.

**(3) Person 難易度差分 rows and links**
- The links are resolved at load by `0x676620`:
  - Person: the name is at row+0x138 and the pointer is written to +0x140 (call at 0x68440C, inside 0x683E00);
  - Job: link pointer at +0x118 (call at 0x6781DC).
- They are followed at 5 places. The link is read at 0x6C750C, 0x7BC824, 0x16FF718, 0x16FF820 and 0x1707658, with the class link (+0x118) as fallback.
  - The first two are unit setup: 0x6C750C handles 初期スキル at row +0x20, and 0x7BC824 handles 障壁アイテム at +0x30. The last three are inferred to be UI.
  - Each one takes the slot as `unit+0x270 × 0x30`, and only for armies 1–3 (it skips armies whose bit is in mask 0xF1).
- **Proposal A (memory rewrite):**
  - Keep the base links in Person.bin.
  - Ship the 17 changed rows under new names (for example DID_x_FW) and keep the 6 DID_FW_Hard rows.
  - When the switch is applied, a routine writes the resolved row pointers into `person+0x140` for 54 persons. It uses a small (person hash, DID hash) table and looks rows up in the 難易度差分 map, global `[0x22099E0]` (I traced this from the loader at 0x69D260; not confirmed elsewhere).
  - All 5 readers then see the right row.
- **Proposal B:** a lookup stub at each of the 5 places. That is more code.
- Size for A: about 60–80 instructions, a table of about 1 KB and 17 extra rows. Risk: medium. The rewrite has to be done again after each save load or title return.

**(4) Growth rates**
- Verified, and also in CHANGES "Enemy growth": a stat's growth is computed by `0x6D77C0(unit, &stat, personRow, jobRow, …)`. It reads:
  - Person +0x21C (personal growth);
  - Job +0x162 (generic growth) when the personal growth is 0;
  - plus Job +0x178 (class growth).
- Places that read the growth cells:
  - Person +0x21C: 0x6D6EB0, 0x6D77EC, 0x6D3460 and 0x18DE494 (UI, inferred).
  - Job +0x162: 0x6D77F8 and 0x18DE4B0.
  - Job +0x178: 0x6D7800, 0x17ED4A8 and a few ldrh hits whose role I did not check.
- Growth is read live at each level-up (the save stores stats, not growths), so a switch affects future level-ups only.
- The number of cells (about 5.5k) rules out per-place gates with a data copy inside code padding. The free gaps are only 5100 slots of at most 7 instructions each.
- **Proposal:** a "memory rewrite" routine that writes the mod or base value into the in-memory Person and Job rows. Rows are reached by index through `[[0x2209A08]+0x40]` and `[[0x2209A00]+0x40]`.
  - The data would come from a small shipped raw file, read through the engine's file loader (the one 0x6BAFE0 uses). Each record holds row index, cell offset, mod value and base value: about 5.5k × 8 bytes, roughly 44 KB.
  - Alternative: load a second copy of Person/Job at startup and redirect the row at the 3–4 level-up places.
- Swapping whole table files is probably not usable as an in-game switch: as far as I can tell the tables load once at startup, before any save exists. Not verified.
- Risk: medium. The apply step must run after each save load; I have not located a hook for that yet.

**(5) Gmap 勢力 メンバー**
- Table global `[0x2209F40]` (from `[0x216AA98]`). Field メンバー is at row +0x88, resolved at 0xAFD090 by `0x6768A0`; メンバー_ショートバトル (+0x98) is identical in both trees.
- In all 189 changed rows, the mod list is the base list (4–6 entries) plus extra entries, for a total of 10.
- I did not locate the code that picks skirmish members from this list.
- **Proposal:** a memory rewrite of the u16 count at row+0x88 (base count or 10) for 189 rows. That works only if the readers use the list's own count, which is not verified. Otherwise, a count cap at the reader once it is found.
- This must switch together with the Tr*E maps in item 6. Size: small. Risk: low to medium.

**(6) Dispos**
- 105 files differ:
  - 42 Tr*E maps. 44 exist in both trees, and Tr022E_2 and Tr022E_4 are identical.
  - 63 files with AI changes only.
- 17 files exist only in the with-difficulty tree (DB_01–09, SC00_00/01/02 and others). All 17 are base-game files that the mod overrides; the no-difficulty pack lets the game fall back to the base romfs.
- AI logs:

  | Log | Cells |
  |---|---|
  | ai_changes.json | 119 (攻撃) |
  | ai_changes2.json | 1796 (898 条件 + 898 条件引数) |
  | ai_changes3.json | 123 (アイテム１–５ and 1 AIフラグ) |

  The 17 new_file entries are the 17 files above.
- The path is built in one place: 0x6BB14C in 0x6BAFE0, which has 4 callers. It copies the 16-character "GameData/Dispos/" (string at 0x1B080A2) with an 8+8 byte `ldp`, then adds the name and ".bin".
- **Proposal (file redirect):** when the switch is off, a stub loads a different 16-character directory, for example "GameData/DispoN/". That folder holds the full no-difficulty set: 146 files plus base copies of the 17 (about 3.4 MB).
- Size: about 6–8 instructions plus a 17-byte string. Risk: low.
  - The switch takes effect at the next chapter or encounter load; units already on a saved map are unaffected.
  - One other string, "Data/Dispos/" (used at 0xA2EDE4), has an unknown role.

**(7) Folder "Hard Enemies +10 Levels"**
- It is already a code patch of 6 records:
  - 0x6D8544 → b 0x9FD8C4, where `add w1,w1,#5 ; b 0x6D85D0`;
  - 0x6D93E4 → b 0x9FD8CC, where `add w1,w1,#5 ; b 0x6D9470`.
- **Proposal:** make the add depend on the switch (a variable read plus `cbz`), or on a separate third switch. Then move it into the main IPS and drop the folder.
- Size: about 10 instructions per stub. Risk: low.

Suggested order of work:
1. Items 6, 7 and 1, plus the item 2 gate once the +0x0 set is checked. These are small code gates.
2. Items 3 and 5 by memory rewrite.
3. Item 4 (growth) last: it needs a hook after each save load and a data blob.

Still open: what builds the +0x0/+0x60/+0xC0 sets; the reader of Gmap メンバー; a hook point after save load; and whether SID_難易度_強化 from the class lists applies its stats outside Hard.

Scratch scripts (no repo files): /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/nd1.py … nd5.py, w_ref.py and diffreads.txt."
    ]
  },
  "workflowProgress": [
    {
      "type": "workflow_phase",
      "index": 1,
      "title": "Trace"
    },
    {
      "type": "workflow_phase",
      "index": 2,
      "title": "Design"
    },
    {
      "type": "workflow_agent",
      "index": 1,
      "label": "trace:loader",
      "phaseIndex": 1,
      "phaseTitle": "Trace",
      "agentId": "acd2fac9cfca27102",
      "model": "claude-opus-5-5",
      "state": "done",
      "startedAt": 1796324638528,
      "queuedAt": 1796324638520,
      "attempt": 1,
      "lastToolName": "SubagentHandback",
      "lastToolSummary": "REPORT: how and when the GameData files load, and whether a…",
      "promptPreview": "Read-only static investigation in the private game-mod repo /home/user/tinkys-fw-overhaul-dev (Fire Emblem: Fortune's Weave mod; /home/claude is a symlink to it and scripts use /home/claude paths). DO NOT modify, create or delete repo files; do not run p1rec/*.py scripts that write; do not run package.sh; no git commit/push. Never Read binary files directly; inspect with short Python printing smal…",
      "promptFramed": true,
      "lastProgressAt": 1796324929431,
      "tokens": 117469,
      "toolCalls": 42,
      "durationMs": 290902,
      "resultPreview": "REPORT: how and when the GameData files load, and whether a path redirect can work as the switch. This was static analysis only, on vanilla main.mem plus sref/callers. Nothing in the repo was changed.

1. SINGLETON TABLES (Person, Skill, Job, Gmap, AssetTable, Growth, Variable and so on): loaded once, when the top-level scene D_Game is created
- All the singleton DataFiles are built inside one lar…"
    },
    {
      "type": "workflow_agent",
      "index": 2,
      "label": "trace:menu",
      "phaseIndex": 1,
      "phaseTitle": "Trace",
      "agentId": "a29a42e37a8a0d589",
      "model": "claude-opus-5-5",
      "state": "done",
      "startedAt": 1796324638528,
      "queuedAt": 1796324638520,
      "attempt": 1,
      "lastToolName": "SubagentHandback",
      "lastToolSummary": "IN-GAME SWITCH UI: static findings (read-only; nothing in t…",
      "promptPreview": "Read-only static investigation in the private game-mod repo /home/user/tinkys-fw-overhaul-dev (Fire Emblem: Fortune's Weave mod; /home/claude is a symlink to it and scripts use /home/claude paths). DO NOT modify, create or delete repo files; do not run p1rec/*.py scripts that write; do not run package.sh; no git commit/push. Never Read binary files directly; inspect with short Python printing smal…",
      "promptFramed": true,
      "lastProgressAt": 1796325231688,
      "tokens": 163558,
      "toolCalls": 63,
      "durationMs": 588985,
      "resultPreview": "IN-GAME SWITCH UI: static findings (read-only; nothing in the repo was changed). Every claim below was checked in code or data unless it is labelled UNVERIFIED.

1. Free boon slots
- Reward.bin 因果報酬 in out143/.../Mods/romfs/GameData/Reward.bin has 113 rows. Kinds in use: 1-31 (base game), 33-61 (recruit switches, rows 84-112), 62 No Level Cap (row 81, 10000), 63 Elite (row 82, 1000), 64 Carry-Over…"
    },
    {
      "type": "workflow_agent",
      "index": 3,
      "label": "trace:outfit",
      "phaseIndex": 1,
      "phaseTitle": "Trace",
      "agentId": "a127a638657059a5f",
      "model": "claude-opus-5-5",
      "state": "done",
      "startedAt": 1796324929435,
      "queuedAt": 1796324638520,
      "attempt": 1,
      "lastToolName": "SubagentHandback",
      "lastToolSummary": "OUTFIT AXIS AT RUNTIME: static findings (read-only; no repo…",
      "promptPreview": "Read-only static investigation in the private game-mod repo /home/user/tinkys-fw-overhaul-dev (Fire Emblem: Fortune's Weave mod; /home/claude is a symlink to it and scripts use /home/claude paths). DO NOT modify, create or delete repo files; do not run p1rec/*.py scripts that write; do not run package.sh; no git commit/push. Never Read binary files directly; inspect with short Python printing smal…",
      "promptFramed": true,
      "lastProgressAt": 1796325661450,
      "tokens": 195266,
      "toolCalls": 79,
      "durationMs": 732014,
      "resultPreview": "OUTFIT AXIS AT RUNTIME: static findings (read-only; no repo files changed)

Method: the tables were compared with the SK/cell readers. My scripts are in /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/at1.py … at8.py, with a pickle in at.pkl. Code was read with exefs/disasm.py, callers.py and sref.py on vanilla main.mem. Row numbers below are 0-based…"
    },
    {
      "type": "workflow_agent",
      "index": 4,
      "label": "trace:difficulty",
      "phaseIndex": 1,
      "phaseTitle": "Trace",
      "agentId": "ab08e09695f38a2d9",
      "model": "claude-opus-5-5",
      "state": "done",
      "startedAt": 1796325231693,
      "queuedAt": 1796324638520,
      "attempt": 1,
      "lastToolName": "SubagentHandback",
      "lastToolSummary": "DIFFICULTY AXIS AT RUNTIME: static findings (read-only; not…",
      "promptPreview": "Read-only static investigation in the private game-mod repo /home/user/tinkys-fw-overhaul-dev (Fire Emblem: Fortune's Weave mod; /home/claude is a symlink to it and scripts use /home/claude paths). DO NOT modify, create or delete repo files; do not run p1rec/*.py scripts that write; do not run package.sh; no git commit/push. Never Read binary files directly; inspect with short Python printing smal…",
      "promptFramed": true,
      "lastProgressAt": 1796325893878,
      "tokens": 182745,
      "toolCalls": 84,
      "durationMs": 662185,
      "resultPreview": "DIFFICULTY AXIS AT RUNTIME: static findings (read-only; nothing in the repo was changed)

Short answer: all 7 items can be switched at runtime. None of the hook sites below overlaps the main IPS (I checked all 7328 records, ±16 bytes). Nothing here was tested in game.

How the game decides difficulty (verified):
- The game's difficulty is the byte `[[0x220AB10]+0xD]` (0, 1 or 2; 2 = Hard).
- It is…"
    },
    {
      "type": "workflow_agent",
      "index": 5,
      "label": "design",
      "phaseIndex": 2,
      "phaseTitle": "Design",
      "agentId": "a0c807338d5a29853",
      "model": "claude-opus-5-5",
      "state": "done",
      "startedAt": 1796325893887,
      "queuedAt": 1796325893882,
      "attempt": 1,
      "lastToolName": "SubagentHandback",
      "lastToolSummary": "DESIGN PROPOSAL: ONE PACK WITH TWO IN-GAME SWITCHES (Outfit…",
      "promptPreview": "Read-only static investigation in the private game-mod repo /home/user/tinkys-fw-overhaul-dev (Fire Emblem: Fortune's Weave mod; /home/claude is a symlink to it and scripts use /home/claude paths). DO NOT modify, create or delete repo files; do not run p1rec/*.py scripts that write; do not run package.sh; no git commit/push. Never Read binary files directly; inspect with short Python printing smal…",
      "promptFramed": true,
      "lastProgressAt": 1796325996839,
      "tokens": 91002,
      "toolCalls": 5,
      "durationMs": 102951,
      "resultPreview": "DESIGN PROPOSAL: ONE PACK WITH TWO IN-GAME SWITCHES (Outfits, Difficulty changes)

This is static analysis only. No repo files were changed and nothing was tested in game.

My own checks in this pass:
- gd/x/GameData/Dispos has 171 files, out143 Mods Dispos has 163 and nodiff/w has 146. So base copies of the 17 Dispos files that are dropped in no-difficulty are available locally. That they are byt…"
    }
  ],
  "totalTokens": 750040,
  "totalToolCalls": 273
}