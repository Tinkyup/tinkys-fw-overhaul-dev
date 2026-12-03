# Per-unit outfit choice: design notes (2026-12-03, static analysis, not built)

Read-only trace report; see CHANGES.md for what is built. Preview-model fix: commit 56e909d.

TASK A REPORT: design input for a per-unit outfit toggle (static analysis only; no repo files changed)

1. What the game already has (checked in code and data)

1a. A per-person outfit variable "衣装_<name>"
- It is created by the Person loader. At 0x687A30-0x687A40 the call is `add x0,x23,#0x570; adrp/add x1 -> 0x1B1369D "衣装"; x2 = text after the first '_' of the row string at [row+8]`, then `bl 0x65C740`. 0x65C740 builds "衣装" + "_" + suffix, so the name is e.g. 衣装_カイ. Its hash sits at person-ext+0x570. Neighbouring fields built the same way: +0x520 "敵対_x" and +0x548 "行動_x".
- It is not in Variable.bin. Variable.bin has only 兵種紹介_衣装 (row 264, strings デフォルト/兵種衣装優先/固有衣装優先, initial value 1) and 衣装_着せ替え無効 (row 652, OFF/ON).
- Reads use 0x65CD00([[0x220AB10]+0x30], &hash) and the value at +0x20. Writes use 0x719980(&hash, value).
- It is saved. I decoded saves with repo/fefw-editor fefw_core (unpack + flag_maps, id_hash = low 32 bits of FNV1-64):
  - scratchpad usersave1/000/Chapter_Ism_3_6 has 衣装_カイ / ディートリヒ / イシュマール / ベルトラン / マクシム / オルヘル = 2 in the GameUserData flag store.
  - Auto and Chapter_Dit_2_6 have no entries. Unverified guess: only set values are stored.
  - Each value is a 1-byte flag value, so up to 254 is available.

1b. The values and their meaning (look key builder 0x7EFCC4, 0x7EFF6C-0x7F0160). The task text had values 1 and 2 swapped. Key globals are set at 0x7FD080-0x7FD108: 0x2219D38 = デフォルト衣装, 0x2219D68 = 兵種優先, 0x2219D78 = 固有優先.
- The block runs only if the hash at ext+0x570 is not 0. It is skipped when the global string-id 0x28 variable is non-zero (0x9B0840(0x28) -> 0x65CD00 -> cbnz at 0x7EFFA4). CHANGES (line 2797) names that variable 衣装_着せ替え無効, set on screen 0x143B660.
- Value 1: adds 兵種優先 (0x7EFFCC), then sets flag 0x100 in [x22+0xE2C] (0x7F0158). That flag skips the default-class vector test at 0x7F016C, so デフォルト衣装 is never added and the unit wears the CLASS outfit.
- Value 2: adds 固有優先 (0x7F0028) and デフォルト衣装 (0x7F00C0), then the same flag. The unit wears its OWN outfit in any class.
- Value 0: normal rule. デフォルト衣装 is added only if the class is in the person's default-class vector (+0x6E0 for Parts 0/3, +0x6C8 for Parts 1-2, +0x6B0 for Part > 3). In the mod that vector holds 137 classes (the outfit lock), or the base list when Original Outfits is ON (the DF hook at 0x7F01A4).
- So values 0/1/2 match 兵種紹介_衣装's デフォルト / 兵種衣装優先 / 固有衣装優先.
- No table uses the keys 固有優先 or 兵種優先. A grep of every file under gd/x/GameData and the onepack GameData found neither string. Their only effect is the デフォルト衣装 decision above.

1c. The vanilla outfit-change UI is in the class-change / exam scene
- 0x149D700 is slot 3 of vtable 0x207EB30, RTTI N4game8facility12_GLOBAL__N_122ProcClassExaminerSceneE.
- On scene event 9 with flag +0xF2 == 1 (0x149D7BC-0x149D888) it toggles the unit's 衣装 variable: 1 -> 2, 2 -> 1, 0 -> 2 if availability bit0 is set, else 1. It writes through 0x719980.
- Gate (0x149D80C-0x149D828): it acts only if hash != 0, (avail & 3) != 0 and (avail & 0xC) == 0.
- The availability flags come from 0xA10B50, called at 0x1495B50 / 0x149A510 / 0x149A7B0 / 0x149BE00 and stored at [ctx+0x18]. 0xA10B5C sets the variable to 0, then 2, then 1, resolves the body model each time (0x7EE7A0) and tests character [3] of the model name:
  - '0'/'1' or "Ism" = a unique model;
  - '3'/'4' = a class model (CD_3xx/4xx).
  - My bit reading: bit0 = the default look is a class model, bit1 = the default look is unique, bit3 = value 2 does not give a unique model, bit2 = the value-1 check fails. The exact meaning of bit2/bit3 is only partly decoded.
- 0xA1F500 is the class-introduction preview. It reads 兵種紹介_衣装 (handle 0x223A5F0, ref 0xA1FEB4) and temporarily writes 1 or 2 into the unit's 衣装 variable (0xA1F73C), after a variable-store snapshot (0x82E780 / 0x833A80). This is relevant to the exam / class preview bug.
- 0x96BE30 writes 0 to 衣装 (0x96C0B4). It is called from 0x717EB0, 0x8BFFB8, 0x8C0A18, 0x8C0E14, 0x8C1B88 and 0xEE64F8. Not traced: which event this is. If it is a class change, it would reset a per-unit choice.

1d. Costume.bin is a ban list
- Fields: 禁止キャラ (data +32), 禁止兵種 (data +48), 禁止スキル (data +64), 禁止条件 (string[] +80); 96-byte rows.
- Vanilla has 129 rows, e.g. [PID_カイ, JID_戦車兵, -, [3部]], [PID_ティアラ, -, SID_乗り降り], [PID_ティアラ, JID_戦象兵].
- The 'Outfit Unlock' folder (out143 and onepack) ships a 2-row Costume.bin: [PID_ゴライアス, -, SID_乗り降り] and [PID_ゴライアス, JID_戦象兵]. It is a data-only patch with no IPS.
- It is per person and per class/skill. It holds no models.
- Not traced: where the code reads it. It most likely feeds the outfit-availability / greying logic.

1e. How AssetTable picks a look (onepack merged table, 6207 rows)
- No row uses 固有優先 or 兵種優先. Counts: デフォルト衣装 288 rows, FWTS 234 (all AID rows), FWSW 16, 3部 125, デモ 368, 拠点 346, 資格試験 24.
- Example, Kai, rows 1644-1658:
  - base row [AID_カイ] -> head HD_017, hair HR_017;
  - [AID_カイ, JID_無職 | デフォルト衣装 | デモ | 拠点] -> CD_017;
  - [AID_カイ, FWTS] -> HD_017y / HR_017y;
  - [AID_カイ, FWTS, JID_無職 | デフォルト衣装 | デモ | 拠点] -> CD_017y;
  - variants [AID_カイ, AID_カイ赤目] -> HD_017x, [AID_カイ, SID_冥界兵 | AID_カイ冥将 | PID_冥将_カイ] -> CD_017, [AID_カイ, AID_方尖塔].
- Class outfits are the class rows. Some of them are per character in Part 3, e.g. row 511 [JID_ドルイド, 男, AID_カイ, 3部] -> CD_400#(-A).
- Not verified: that later rows override earlier ones per column. It fits the FWTS rows following the base rows, and the earlier CHANGES simulation.

1f. "Any model attributable to the unit" already in the data
- Story look variants are Variable.bin variables named AID_*, with conditions; 18 rows (874-891), e.g. AID_カイ赤目, AID_ベルトラン将校 / 将校服オフ / 黒髪 / 刺青 / ブレザラント王, AID_オルヘル仮面無し, AID_ディートリヒマント無し, AID_マジーデマント有り, AID_イシュマールフード, AID_イリアナ, AID_ジェスター.
- Event AIDs come from Timeline files, e.g. AID_カイ1章 in Timeline_Part1_Kai.bin.
- Underworld-general rows: AID_*冥将.
- 53 AIDs have rows with a second AID that set a model, e.g. Bertrand 8 variants, Orchel 6 (老オルヘル, 変装, 怖い仮面...), Maria (AID_マリア冥将, AID_マルティラ).
- Person.bin field 137 アセットフラグ gives the AID (2485 of 2925 rows); field 136 is アセット流用.

2. Proposed design

Values for 衣装_<name> (it is saved, so no new save data is needed):
- 0 = automatic (current behaviour)
- 1 = class outfit (vanilla, no code needed)
- 2 = own outfit, timeskip look follows the game/mod rule (vanilla; keeps existing saves meaning the same)
- 3 = own outfit, Part 1-2 look forced (new)
- 4 = own outfit, Part 3 look forced (new)
- 5..n = alternate looks (new)

Code (base IPS, in place, new records in bak_<tag>/written.json):
- (a) Hook 0x7EFFB8 (the value compare):
  - values >= 3 take the value-2 path (固有優先 + デフォルト衣装 + flag 0x100);
  - then add one extra key with the game's insertion sequence: 3 -> FWP12, 4 -> FWP3, >= 5 -> FWLk (k = value-4).
- (b) Make the timeskip choice per unit. Turn the 234 FWTS / !FWTS tokens (all in AID rows) into a person key FWT3, added in the same hook when v == 4, or when v != 3 and the current FWTS rule holds (switch OFF or Part == 3; copy the KS hook logic rather than depend on key order, since global-vs-person key order is not verified). This needs a change to pack_switch_outfit_data.py and its row checks.
- (c) Cutscene protection, needed because of the "don't touch cutscenes" rule: skip the v >= 3 overrides when the デモ key is in the set, or apply them only on the unit path (the 0x7EC588 caller). Not verified: which path cutscene actors use.
- (d) UI: extend the ProcClassExaminerScene toggle at 0x149D700 from 1<->2 to a cycle 1 -> 2 -> 3 -> 4 -> 5..n -> 1, and bypass the avail gate (0x149D81C-0x149D828) so the cycle also works under the outfit lock.
  - n per person comes from a small code-side table (person hash -> alternate count), or from scanning AssetTable for FWLk rows.
  - The button label probably cannot name the look (not checked in layout/msbt). The 3D preview shows it, which depends on the exam / class preview fix (Task B).
- (e) If 0x96BE30 turns out to be the class-change reset, patch it to keep values >= 1.

Data:
- Rows [AID_x, FWLk] -> model columns (body / head / hair / accessories as the variant row sets). They are copied from the variant rows (冥将, 赤目, 将校, 仮面無し, Part-1 event looks...) and inserted after each character's block. The merge script's row maps must handle the inserted rows.
- The owner picks which variants count per character. 53 AIDs have candidates.

Effort:
- (a)+(b)+(d): about 150-250 IPS words plus one AssetTable script change. One session to write and check statically.
- The alternate catalogue grows with the number of characters (about 53) and needs owner choices.
- Every value needs in-game testing per mode (switch ON/OFF, Parts 1-2/3, hub, battle, cutscene).

Risks:
- Cutscene leakage, if (c) is wrong.
- AssetTable size: CHANGES 620-636 suspected a limit near 67k condition terms. The FWLk rows are small, but count them.
- The reset at 0x96BE30.
- The toggle exists only in the class-change / exam scene.
- The preview bug (Task B) hides the result in Parts 1-2.
- Costume.bin bans may still block デフォルト衣装 for some person/class pairs. The Outfit Unlock folder removes most of them; it is not a default part of the pack.
- 衣装_着せ替え無効 (screen 0x143B660) disables every per-unit choice while it is on.

Unverified:
- the exact meaning of avail bits 2/3;
- why the mod's outfit button is greyed under the 137-class lock (the gate in 1c is the likely cause, not proven);
- where Costume.bin is read;
- the 0x96BE30 trigger;
- global vs person key insertion order;
- which key path cutscene actors use;
- later-row-wins in AssetTable;
- whether value 0 is stored in saves;
- the button/label text.

Files used:
- /home/claude/exefs/main.mem
- the scratchpad efcc.txt dump of 0x7EFCC0
- /home/claude/onepack/04007EF01F8AE000/Mods/romfs/GameData/AssetTable.bin
- /home/claude/out143/04007EF01F8AE000/Outfit Unlock/romfs/GameData/Costume.bin
- /home/claude/gd/x/GameData/Costume.bin and Variable.bin
- a row cache I wrote: /tmp/claude-0/-home-user-tinkys-fw-overhaul-dev/d79f5275-3781-553d-9e1d-6ec08d323693/scratchpad/at_rows_task14.pkl